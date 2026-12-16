#!/usr/bin/env python3
"""S3: operational accuracy-equity frontier relative to native and to the M mean shift, guard scorecard, the
pre-declared V-only reselection (RMSE cap vs mean shift), and diagnostics of the selected operational maps.

Inputs: p1 sealed selection (V ledger, maps), p1 prepared E metrics (all 217 candidates already scored on E in p1),
p1 final contrasts (B1core), and for map diagnostics the sealed E labels and E predictions (hash-verified).
Nothing is refit; no E-based selection. All nine banks in one job.

Usage: python3 -I s3_frontier.py --priv-root D --agg-out OUT
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.realpath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import ext_common as X  # noqa: E402
from ext_common import TC, Refused  # noqa: E402
from tp_freeze import content_digest  # noqa: E402
from tp_select import load_metas, verify_sealed  # noqa: E402

MK = ("rmse", "beta", "prb", "vei", "cod", "median_ratio")


def load_bank_E(pp, metas, tasks_needed):
    """Sealed E labels + E predictions for the requested tasks, every hash verified."""
    from tp_data import feature_rows_digest
    m0 = metas[0]
    ep = os.path.join(pp["run"], m0["sealed_E_relpath"])
    if X.sha256_file(ep) != m0["labels_E_sha256"]:
        raise Refused("sealed labels_E sha256 mismatch")
    labE = pd.read_parquet(ep)
    if feature_rows_digest(labE) != m0["labels_E_rows_sha256"]:
        raise Refused("sealed labels_E content mismatch")
    keysE = labE["stable_key"].astype(str).to_numpy()
    sE, sDev = {}, {}
    for t in sorted(set(tasks_needed)):
        m = metas[t]
        df = pd.read_parquet(os.path.join(pp["bank"], f"task={t:02d}", "predictions.parquet"))
        if X.sha256_file(os.path.join(pp["bank"], f"task={t:02d}", "predictions.parquet")) != m["pred_sha256"]:
            raise Refused(f"task {t}: predictions sha256 mismatch")
        b = df["block"].astype(str).to_numpy()
        e = b == "E"
        k = df["stable_key"].astype(str).to_numpy()[e]
        f = df["y_pred_log"].to_numpy(float)[e]
        if not np.array_equal(k, keysE) or content_digest(k, f) != m["pred_E_content_sha256"]:
            raise Refused(f"task {t}: E rows mismatch")
        sE[t] = f
        sDev[t] = (b[~e], df["y_pred_log"].to_numpy(float)[~e])
    return labE, sE, sDev


def guards(m, native, P, rmse_ref=None):
    """The five original B guards; rmse_ref overrides the native RMSE reference (mean-shift cap)."""
    ref = native["rmse"] if rmse_ref is None else rmse_ref
    return dict(prb=abs(m["prb"]) <= P["prb"], vei=abs(m["vei"]) <= P["vei"],
                rmse=m["rmse"] <= ref * (1 + P["budget"]) + 1e-12,
                level=P["level"][0] <= m["median_ratio"] <= P["level"][1], cod=m["cod"] <= native["cod"] + P["cod_cap"])


def bank_frontier(priv, origin, seed, P, tasks, A):
    pp = X.p1_paths(priv, origin, seed)
    verify_sealed(pp["sel"])
    led = json.load(open(os.path.join(pp["sel"], "candidate_ledger.json")))["candidates"]
    sel = json.load(open(os.path.join(pp["sel"], "selection.json")))
    maps = json.load(open(os.path.join(pp["sel"], "maps.json")))
    em = {r["id"]: r for r in json.load(open(os.path.join(pp["ev"], "prepared", "e_metrics.json")))["candidates"]}
    con = {c["contrast"]: c for c in json.load(open(os.path.join(pp["ev"], "final", "contrasts.json")))["contrasts"]}
    R = TC.rid(P["primary_r"])
    by = {c["id"]: c for c in led}
    nat, mo = by["native"], by["mean_only"]
    natE, moE = em["native"]["E"], em["mean_only"]["E"]
    strong = lambda x: x is not None and "direct_strong" in x  # noqa: E731
    rows = []
    for c in led:
        e = em.get(c["id"], {})
        r = dict(origin=origin, seed=seed, id=c["id"], family=c["family"], form=c["form"], r=c["r"], task=c.get("task"),
                 rho=c.get("rho"), exposure_informed=strong(c["id"]), status=c["status"],
                 B_eligible_r025=(c.get("eligibility", {}).get(f"B_{R}") or {}).get("eligible"),
                 in_r025_pool=c["r"] in (None, P["primary_r"]))
        if c["status"] == "ok" and c.get("V"):
            for k in MK:
                r[f"V_{k}"] = c["V"][k]
            r["V_displacement"] = c["V"]["displacement"]
            r["V_rmse_rel_native"] = c["V"]["rmse"] / nat["V"]["rmse"] - 1
            r["V_rmse_rel_mean_shift"] = c["V"]["rmse"] / mo["V"]["rmse"] - 1
        if e.get("E_status") == "ok":
            for k in MK:
                r[f"E_{k}"] = e["E"][k]
            r["E_rmse_rel_native"] = e["E"]["rmse"] / natE["rmse"] - 1
            r["E_rmse_rel_mean_shift"] = e["E"]["rmse"] / moE["rmse"] - 1
            for g, v in guards(e["E"], natE, P).items():
                r[f"E_guard_{g}"] = bool(v)
        rows.append(r)

    # ---- scorecard: original B (r=0.25), B1core, native, mean shift
    Bsel = sel["analysis"]["per_r"][R]["B"]["selected"]
    b1c = con.get("B1core_operational_excluding_strong_direct_vs_native", {}).get("candidate")
    core = b1c if strong(Bsel) else Bsel
    card = []
    for role, cid in (("B_original", Bsel), ("B_core", core), ("native", "native"), ("mean_shift", "mean_only")):
        if cid is None:
            card.append(dict(origin=origin, seed=seed, role=role, id=None, status="infeasible_native_fallback"))
            continue
        c, e = by[cid], em[cid]["E"]
        gV, gE = guards(c["V"], nat["V"], P), guards(e, natE, P)
        card.append(dict(origin=origin, seed=seed, role=role, id=cid, exposure_informed=strong(cid),
                         **{f"V_{k}": c["V"][k] for k in MK}, **{f"E_{k}": e[k] for k in MK},
                         **{f"V_guard_{k}": bool(v) for k, v in gV.items()}, V_all=bool(all(gV.values())),
                         **{f"E_guard_{k}": bool(v) for k, v in gE.items()}, E_all=bool(all(gE.values())),
                         E_rmse_rel_mean_shift=e["rmse"] / moE["rmse"] - 1, E_rmse_rel_native=e["rmse"] / natE["rmse"] - 1))

    # ---- pre-declared V-only reselection: RMSE cap 1.02 x mean-shift V RMSE; strong Direct excluded
    pool = [c for c in led if c["r"] in (None, P["primary_r"]) and not strong(c["id"]) and c["status"] == "ok" and c.get("V")
            and c.get("operational") is True]
    feas = []
    for c in pool:
        g = guards(c["V"], nat["V"], P, rmse_ref=mo["V"]["rmse"])
        if all(g.values()):
            feas.append(c)
    best = min(feas, key=lambda c: (c["V"]["rmse"], c["V"]["displacement"], c["complexity"], c["id"])) if feas else None
    resel = dict(origin=origin, seed=seed, n_pool=len(pool), n_feasible=len(feas),
                 selected=None if best is None else best["id"],
                 status="feasible" if best else "infeasible_native_fallback")
    if best is not None:
        e = em[best["id"]]["E"]
        resel.update(**{f"V_{k}": best["V"][k] for k in MK}, **{f"E_{k}": e[k] for k in MK},
                     **{f"E_guard_{k}": bool(v) for k, v in guards(e, natE, P).items()},
                     **{f"E_guard_meanshiftcap_{k}": bool(v) for k, v in guards(e, natE, P, rmse_ref=moE["rmse"]).items()},
                     E_rmse_rel_mean_shift=e["rmse"] / moE["rmse"] - 1, same_as_original_core=best["id"] == core)

    # ---- map diagnostics for the selected operational policies (original core and reselection)
    diag = []
    want = [x for x in {core, resel["selected"]} if x is not None]
    if want:
        metas, _ = load_metas(pp["bank"])
        metas.sort(key=lambda m: m["task"])
        cands = {c["id"]: dict(id=c["id"], **maps["candidates"][c["id"]]) for c in led if c["id"] in want}
        need_t = {0} | {cands[x]["source"]["task"] for x in want if cands[x]["source"]["kind"] == "task"}
        labE, sE, sDev = load_bank_E(pp, metas, need_t)
        yE = labE["y_true_log"].to_numpy(float)
        bC = sDev[0][0] == "C"
        s0C = sDev[0][1][bC]
        rt = TC.Runtime(maps["maps"])
        q = pd.qcut(yE, 5, labels=False)
        for cid in want:
            c = cands[cid]
            if c["source"]["kind"] == "map" and maps["maps"][c["source"]["map"]]["type"] == "lgbm" \
                    and maps["maps"][c["source"]["map"]]["name"] == "resid_features":
                diag.append(dict(origin=origin, seed=seed, id=cid, status="not_computed_requires_predictors"))
                continue
            gE = TC.apply_post(c["post"], np.asarray(TC.source_values(c, sE, rt, None, {}), float))
            d = dict(origin=origin, seed=seed, id=cid, role="B_core" if cid == core else "reselection", status="ok")
            if c["source"]["kind"] == "map":
                lo = float(min(s0C.min(), sE[0].min()))
                hi = float(max(s0C.max(), sE[0].max()))
                grid = np.linspace(lo, hi, 4001)
                hg = TC.apply_post(c["post"], rt.predict(c["source"]["map"], grid, None))
                dd = np.diff(hg)
                d.update(map=c["source"]["map"], grid_lo=lo, grid_hi=hi, min_grid_diff=float(dd.min()),
                         n_decreasing_steps=int((dd < -1e-12).sum()), n_flat_steps=int((np.abs(dd) <= 1e-12).sum()))
            out = (sE[0] < s0C.min()) | (sE[0] > s0C.max())
            d.update(n_E_native_outside_C=int(out.sum()), share_E_native_outside_C=float(out.mean()),
                     **{f"outside_C_share_priceq{k + 1}": float(out[q == k].mean()) for k in range(5)})
            from scipy.stats import spearmanr
            d["spearman_vs_native_E"] = float(spearmanr(gE, sE[0]).correlation)
            ratio = np.exp(gE - yE)
            d.update(**{f"ratio_q{int(p * 100):02d}": float(np.quantile(ratio, p)) for p in (.01, .05, .5, .95, .99)})
            nr = np.exp(sE[0] - yE)
            d.update(**{f"native_ratio_q{int(p * 100):02d}": float(np.quantile(nr, p)) for p in (.01, .05, .5, .95, .99)})
            diag.append(d)
    return rows, card, resel, diag


def run(priv_root, agg_out, log=print):
    A, asha = X.load_addendum()
    proto, psha, P = X.load_original_protocol()
    tasks = X.task_table(P)
    priv = X.resolve_private_root(priv_root)
    ad = os.path.join(os.path.realpath(agg_out), f"run={X.EXT_RUN}", "S3")
    if os.path.exists(os.path.join(ad, "S3_QC.json")):
        log(json.dumps(dict(status="s3_exists_not_modified", dir=ad)))
        return ad
    rows, cards, resels, diags = [], [], [], []
    for o in A["origins"]:
        for s in A["seeds"]:
            r, c, rs, d = bank_frontier(priv, o, s, P, tasks, A)
            rows += r
            cards += c
            resels.append(rs)
            diags += d
    os.makedirs(ad, exist_ok=True)
    fr = pd.DataFrame(rows)
    fr[[c for c in fr.columns if not c.startswith("E_")]].to_csv(os.path.join(ad, "S3_V_frontier.csv"), index=False)
    fr.to_csv(os.path.join(ad, "S3_E_frontier.csv"), index=False)
    pd.DataFrame(cards).to_csv(os.path.join(ad, "S3_guard_scorecard.csv"), index=False)
    pd.DataFrame(resels).to_csv(os.path.join(ad, "S3_reselection.csv"), index=False)
    pd.DataFrame(diags).to_csv(os.path.join(ad, "S3_map_diagnostics.csv"), index=False)
    qc = dict(schema="s3/1", run_id=X.EXT_RUN, addendum_sha256=asha, protocol_sha256=psha, ext_code_sha256=X.ext_code_sha256(),
              git_head=X.git_head(), n_banks=len(resels), n_rows=len(rows),
              rows_per_bank=fr.groupby(["origin", "seed"]).size().astype(int).to_dict().__repr__(),
              expected_rows_per_bank=217, all_217=bool((fr.groupby(["origin", "seed"]).size() == 217).all()),
              finished_utc=datetime.now(timezone.utc).isoformat(),
              note="E metrics of all candidates were computed in p1; S3 adds no selection on E. Reselection is a pre-declared V-only sensitivity.")
    X.write_json_once(os.path.join(ad, "S3_QC.json"), qc)
    log(json.dumps(dict(status="s3_done", dir=ad, all_217=qc["all_217"])))
    return ad


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--priv-root", required=True)
    ap.add_argument("--agg-out", required=True)
    a = ap.parse_args(argv)
    from tp_freeze import require_numeric_env
    require_numeric_env()
    run(a.priv_root, a.agg_out)


if __name__ == "__main__":
    main()
