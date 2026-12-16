#!/usr/bin/env python3
"""S1/S2 stage 2: evaluate the sealed S1 selection on E (never reselects, never refits).

Refuses unless the S1 SEALED.json and every sealed hash verify and the p1 bank/selection still verify. Only then
opens the sealed E labels (same hash checks as tp_evaluate.prepare). Gates: frozen S1 maps reproduce M rematch and V
metrics; native-affine and native-flexible E metrics equal the p1 E metrics; parity: the shared-draw routine with
A1's original seed reproduces the p1 A1 PIN interval exactly. Then: E metrics for every S1 candidate; shared-draw
bootstrap (999 x PIN/township/sale_month; one index vector per replicate for all eight cells) for the focal estimand,
objective-control contrasts, calibration gains and interactions.

Usage: python3 -I s1_evaluate.py --origin O --seed S --priv-root D --agg-out OUT
"""
from __future__ import annotations

import argparse
import json
import os
import socket
import sys
import time
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.realpath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import ext_common as X  # noqa: E402
import s1_core as S1  # noqa: E402
from ext_common import TC, Refused  # noqa: E402
from s1_select import V_KEYS, verify_p1_bank  # noqa: E402
from tp_evaluate import contrast_seed  # noqa: E402
from tp_freeze import content_digest  # noqa: E402
from tp_select import load_dev, load_metas, verify_sealed  # noqa: E402

CELL_METRICS = ("mse", "rmse", "beta", "prb", "vei", "cod", "median_ratio")
SEL_FILES = ("candidate_ledger.json", "maps.json", "selection.json", "qc.json")


def verify_s1_sealed(d):
    p = os.path.join(d, "SEALED.json")
    if not os.path.isfile(p):
        raise Refused(f"no S1 SEALED.json in {d}")
    sealed = json.load(open(p))
    arts = sealed.get("artifacts", {})
    if set(arts) != set(SEL_FILES) or set(os.listdir(d)) - {"SEALED.json"} != set(SEL_FILES):
        raise Refused("S1 selection directory content differs from SEALED.json")
    for n, h in arts.items():
        if X.sha256_file(os.path.join(d, n)) != h:
            raise Refused(f"S1 sealed artifact {n} sha256 mismatch")
    qc = json.load(open(os.path.join(d, "qc.json")))
    if qc.get("all_gates_passed") is not True:
        raise Refused("S1 selection QC gates did not pass")
    return sealed


def cell_metrics(y, f):
    m = TC.CL.metrics(y, f, TC.VEI)
    return {k: m[k] for k in CELL_METRICS}


def pair(A, B):
    """Exactly the six tp_core.paired_cluster_ext differences, same floating expressions."""
    return {"mse_diff": A["mse"] - B["mse"], "relative_rmse": A["rmse"] / B["rmse"] - 1, "beta_diff": A["beta"] - B["beta"],
            "abs_prb_diff": abs(A["prb"]) - abs(B["prb"]), "abs_vei_diff_pp": abs(A["vei"]) - abs(B["vei"]),
            "cod_diff_pp": A["cod"] - B["cod"]}


def plan_contrasts(A, cells):
    """Planned contrasts restricted to available cells. Returns (fn, planned, unavailable, gains, interactions)."""
    C2 = A["S2_shared_bootstrap"]["contrasts"]
    pairs = [C2["focal"]] + [c for c in C2["objective_controls"] if c != C2["focal"]]
    planned, unavailable = [], []
    for p in pairs:
        a, b = [x.strip() for x in p.split("-")]
        if a in cells and b in cells:
            planned.append((p, a, b))
        else:
            unavailable.append(p)
    gains = [j for j in ("N", "Z", "D", "S") if f"{j}_a" in cells and f"{j}_f" in cells]
    inter = []
    for spec in C2["interactions"]["primary_descriptive"] + C2["interactions"]["secondary"]:
        l, r = [x.strip()[2] for x in spec.split("-")]
        if l in gains and r in gains:
            inter.append((spec, l, r))
        else:
            unavailable.append(spec)

    def fn(x):
        out = {}
        for p, a, b in planned:
            for k, v in pair(x[a], x[b]).items():
                out[f"{p}::{k}"] = v
        G = {j: x[f"{j}_a"]["mse"] - x[f"{j}_f"]["mse"] for j in gains}
        for j in gains:
            out[f"G_{j}"] = G[j]
        for spec, l, r in inter:
            out[spec] = G[l] - G[r]
        return out
    return fn, [p for p, _, _ in planned], unavailable, gains, [s_ for s_, _, _ in inter]


def classify(lo90, hi90, margin):
    return TC.classify(lo90, hi90, margin)


def run(origin, seed, priv_root, agg_out, log=print):
    A, asha = X.load_addendum()
    proto, psha, P = X.load_original_protocol()
    S = A["S1"]
    B2 = A["S2_shared_bootstrap"]
    priv = X.resolve_private_root(priv_root)
    pp = X.p1_paths(priv, origin, seed)
    sdir = X.ext_paths(priv, "s1_selection", origin, seed)
    out_dir = X.ext_paths(priv, "s1_evaluation", origin, seed)
    if os.path.lexists(out_dir):
        log(json.dumps(dict(status="s1_evaluation_exists_not_modified", dir=out_dir)))
        return out_dir
    t0 = time.time()
    sealed = verify_s1_sealed(sdir)
    sel = json.load(open(os.path.join(sdir, "selection.json")))
    if sel["addendum_sha256"] != asha or sel["origin"] != origin or sel["seed"] != seed:
        raise Refused("S1 selection identity differs")
    ledger = json.load(open(os.path.join(sdir, "candidate_ledger.json")))["candidates"]
    maps = json.load(open(os.path.join(sdir, "maps.json")))["maps"]
    metas, _ = load_metas(pp["bank"])
    metas.sort(key=lambda m: m["task"])
    _, sel_p1, tasks = verify_p1_bank(pp, metas, P, psha)
    for t, h in sel["pred_dev_content_sha256"].items():
        if metas[int(t)]["pred_dev_content_sha256"] != h:
            raise Refused("dev predictions differ from those sealed in the S1 selection")

    # ---- E opened here (after all seals verified)
    m0 = metas[0]
    ep = os.path.join(pp["run"], m0["sealed_E_relpath"])
    if X.sha256_file(ep) != m0["labels_E_sha256"]:
        raise Refused("sealed labels_E.parquet sha256 mismatch")
    from tp_data import feature_rows_digest
    labE = pd.read_parquet(ep)
    if feature_rows_digest(labE) != m0["labels_E_rows_sha256"]:
        raise Refused("sealed labels_E content mismatch")
    keysE = labE["stable_key"].astype(str).to_numpy()
    yE = labE["y_true_log"].to_numpy(float)
    keys, blk, y, sdev = load_dev(pp["bank"], metas)
    sE = {}
    for m in metas:
        if m["task"] not in S["core_tasks"]:
            continue
        df = pd.read_parquet(os.path.join(pp["bank"], f"task={m['task']:02d}", "predictions.parquet"))
        e = df["block"].astype(str).to_numpy() == "E"
        k = df["stable_key"].astype(str).to_numpy()[e]
        f = df["y_pred_log"].to_numpy(float)[e]
        if not np.array_equal(k, keysE) or content_digest(k, f) != m["pred_E_content_sha256"]:
            raise Refused(f"task {m['task']}: E prediction rows mismatch")
        sE[m["task"]] = f
    w = np.isin(blk, ["C", "M", "V"])
    wy, wblk = y[w], blk[w]
    C, M, V = wblk == "C", wblk == "M", wblk == "V"
    s0C = sdev[0][w][C]
    s0V, s0E = sdev[0][w][V], sE[0]
    bM = (1 - P["primary_r"]) * TC.CL.slope(wy[M], sdev[0][w][M])

    # ---- reproduction gate on M and V from the frozen maps; E metrics for every candidate
    erows, valsE = [], {}
    for c in ledger:
        row = dict(id=c["id"], task=c["task"], source_family=c["source_family"], rho=c["rho"], setting=c["setting"],
                   family=c["family"], selection_status=c["status"], selected=c["selected"],
                   V_eligible=None if c.get("eligibility") is None else c["eligibility"]["eligible"], V=c.get("V"))
        if c["status"] != "ok":
            row.update(E_status="not_evaluated_failed_at_selection", E_reason=c["reason"])
            erows.append(row)
            continue
        t = c["task"]
        sw = sdev[t][w]
        g = S1.candidate_values(c, maps, sw)
        if abs(g[M].mean() - wy[M].mean()) > P["match_tol"] or abs(TC.CL.slope(wy[M], g[M]) - bM) > P["match_tol"]:
            raise Refused(f"{c['id']}: frozen M rematch not reproduced")
        mv, _ = TC.v_metrics(wy[V], g[V], s0V)
        if mv is None or not all(np.isclose(mv[k], c["V"][k], rtol=1e-9, atol=1e-12) for k in V_KEYS):
            raise Refused(f"{c['id']}: V metrics not reproduced from frozen maps")
        gE = S1.candidate_values(c, maps, sE[t])
        if not np.isfinite(gE).all():
            row.update(E_status="nonfinite_E", E_reason=f"{int((~np.isfinite(gE)).sum())} non-finite")
        else:
            try:
                em = TC.e_metrics(yE, gE, s0E)
                em.pop("direction", None)
                row.update(E_status="ok", E_reason=None, E=em)
                valsE[c["id"]] = gE
            except ValueError as exc:
                row.update(E_status="E_metric_failure", E_reason=str(exc))
        sC = sdev[t][w][C]
        row["E_source_outside_C_range"] = int(((sE[t] < sC.min()) | (sE[t] > sC.max())).sum())
        erows.append(row)
    by = {r["id"]: r for r in erows}

    # ---- cells
    fixed = sel["fixed_cross_tasks"]
    cell_task = dict(N=fixed["native"], Z=fixed["custom_zero"], D=fixed["selected_direct"], S=fixed["selected_surrogate"])
    cells, cell_ids, cell_status = {}, {}, {}
    for j, t in cell_task.items():
        if t is None:
            cell_status[f"{j}_a"] = cell_status[f"{j}_f"] = "unavailable_no_p1_selection"
            continue
        aid = S1.cand_id(t, tasks, "affine")
        fid = sel["per_source"][str(t)]["selected"]
        for nm, cid in ((f"{j}_a", aid), (f"{j}_f", fid)):
            if cid is None:
                cell_status[nm] = "unavailable_no_eligible_flexible_map"
            elif cid not in valsE:
                cell_status[nm] = f"unavailable_{by[cid]['E_status']}"
            else:
                cells[nm], cell_ids[nm], cell_status[nm] = valsE[cid], cid, "ok"

    # ---- consistency with p1 E metrics (affine native and native flexible selection)
    e_p1 = {r["id"]: r for r in json.load(open(os.path.join(pp["ev"], "prepared", "e_metrics.json")))["candidates"]}
    R = TC.rid(P["primary_r"])
    cons = {}
    for nm, p1id in (("N_a", f"{R}|affine"),):
        cons[nm] = all(np.isclose(by[cell_ids[nm]]["E"][k], e_p1[p1id]["E"][k], rtol=1e-12, atol=1e-14)
                       for k in ("rmse", "beta", "prb", "vei", "cod", "median_ratio")) if nm in cell_ids else None
    if "N_f" in cell_ids:
        p1nf = cell_ids["N_f"].replace(f"S1|{S1.src_label(0, tasks)}|", f"{R}|")
        cons["N_f"] = all(np.isclose(by[cell_ids["N_f"]]["E"][k], e_p1[p1nf]["E"][k], rtol=1e-12, atol=1e-14)
                          for k in ("rmse", "beta", "prb", "vei", "cod", "median_ratio"))
    for j in ("Z", "D", "S"):
        nm = f"{j}_a"
        if nm in cell_ids:
            t = cell_task[j]
            fam, rho = tasks[t]
            p1id = f"{R}|{TC.task_id(t, fam, rho)}|rematched"
            cons[nm] = all(np.isclose(by[cell_ids[nm]]["E"][k], e_p1[p1id]["E"][k], rtol=1e-12, atol=1e-14)
                           for k in ("rmse", "beta", "prb", "vei", "cod", "median_ratio"))
    if not all(v for v in cons.values() if v is not None):
        raise Refused(f"S1 E metrics differ from p1 E metrics for the shared cells: {cons}")

    # ---- clusters
    clus = dict(pin=np.asarray(labE["meta_pin"].astype(str), dtype=str),
                township=np.asarray(labE["meta_township_code"].astype(str), dtype=str),
                sale_month=np.asarray(labE["sale_month"].astype(str), dtype=str))

    # ---- parity gate: A1 PIN interval reproduced with A1's original seed
    c_p1 = {c["contrast"]: c for c in json.load(open(os.path.join(pp["ev"], "final", "contrasts.json")))["contrasts"]}
    a1 = c_p1["A1_surrogate_vs_affine"]
    parity = dict(status="not_applicable", p1_A1_status=a1["status"])
    if a1["status"] == "estimated":
        # mandatory (addendum amendment ii): A1 was estimated in p1, so the gate must run and pass
        if not ("S_a" in cells and "N_a" in cells
                and a1["candidate"] == f"{R}|{TC.task_id(cell_task['S'], *tasks[cell_task['S']])}|rematched"
                and a1["reference"] == f"{R}|affine"):
            raise Refused("parity gate cannot run although p1 A1 was estimated: cell/candidate mismatch")
        pr = X.evaluate_shared(yE, {"a": cells["S_a"], "b": cells["N_a"]}, clus["pin"], cell_metrics,
                               lambda x: pair(x["a"], x["b"]), P["reps"], contrast_seed("A1_surrogate_vs_affine", "pin"),
                               keep_samples=False)
        ref = a1["results"]["pin"]["intervals"]
        mism = {f"{k}.{f}": [pr["intervals"][k][f], ref[k][f]] for k in TC.NAMES
                for f in ("point", "lo90", "hi90", "lo95", "hi95", "p_two_sided") if pr["intervals"][k][f] != ref[k][f]}
        parity = dict(status="passed" if not mism else "FAILED", mismatches=mism, seed=pr["seed"], clusters=pr["clusters"])
        if mism:
            raise Refused(f"parity gate failed: {mism}")

    # ---- shared-draw bootstrap
    fn, planned, unavailable, gains, inter = plan_contrasts(A, cells)
    boot = {}
    bank = f"{origin}/{seed}"
    for cl in B2["clusters"]:
        sd = X.bank_seed(B2["master_seed"], bank, cl)
        res = X.evaluate_shared(yE, cells, clus[cl], cell_metrics, fn, B2["reps"], sd, keep_samples=True)
        hashes = res.pop("draw_hashes")
        res.pop("samples")
        for k, iv in res["intervals"].items():
            if k.endswith("::relative_rmse"):
                iv["classification_vs_margin"] = classify(iv["lo90"], iv["hi90"], B2["relative_rmse_margin"])
        res["draw_hashes_sha256"] = res.pop("draws_fingerprint")
        boot[cl] = res
        boot[cl]["_hashes"] = hashes

    ident = dict(schema="s1_evaluation/1", run_id=X.EXT_RUN, source_run=X.SOURCE_RUN, origin=origin, seed=seed,
                 addendum_sha256=asha, protocol_sha256=psha, ext_code_sha256=X.ext_code_sha256(), git_head=X.git_head(),
                 S1_SEALED_sha256=X.sha256_file(os.path.join(sdir, "SEALED.json")), labels_E_sha256=m0["labels_E_sha256"],
                 host=socket.gethostname(), slurm_job_id=os.environ.get("SLURM_JOB_ID"),
                 finished_utc=datetime.now(timezone.utc).isoformat(), seconds=round(time.time() - t0, 1))
    from tp_freeze import numeric_env
    ident["numeric_env"] = numeric_env()
    n_status = pd.Series([r["E_status"] for r in erows]).value_counts().to_dict()
    qc = dict(**ident, M_V_reproduced_from_frozen_maps=True, E_status_counts=n_status, n_candidates=len(erows),
              consistency_with_p1_E=cons, parity_gate=parity, cells=cell_ids, cell_status=cell_status,
              planned_contrasts=planned, unavailable_contrasts=unavailable, gains=gains, interactions=inter,
              n_E=int(len(yE)), E_native_outside_C_range=int(((s0E < s0C.min()) | (s0E > s0C.max())).sum()),
              boot_summary={cl: dict(clusters=b["clusters"], largest_cluster=b["largest_cluster"], cluster_size_cv=b["cluster_size_cv"],
                                     n_unique_draws=b["n_unique_draws"], seed=b["seed"], draws_sha256=b["draw_hashes_sha256"])
                            for cl, b in boot.items()})
    boot_doc = dict(**ident, cells=cell_ids, cell_task=cell_task,
                    results={cl: {k: v for k, v in b.items() if k != "_hashes"} for cl, b in boot.items()})
    tmp = X.make_tmp_dir(os.path.dirname(out_dir), "s1eval")
    arts = {}
    for name, doc in (("e_metrics.json", dict(**ident, candidates=erows)), ("shared_boot.json", boot_doc), ("qc.json", qc)):
        arts[name] = X.write_json_once(os.path.join(tmp, name), doc)
    hp = os.path.join(tmp, "shared_draw_hashes.csv")
    pd.DataFrame([dict(cluster=cl, rep=i, sha256=h) for cl, b in boot.items() for i, h in enumerate(b["_hashes"])]).to_csv(hp, index=False)
    arts["shared_draw_hashes.csv"] = X.sha256_file(hp)
    X.write_json_once(os.path.join(tmp, "EVAL_DONE.json"), dict(**ident, artifacts=arts))
    if not X.publish_dir(tmp, out_dir):
        log(json.dumps(dict(status="another_writer_first")))
    if agg_out:
        ad = os.path.join(os.path.realpath(agg_out), f"run={X.EXT_RUN}", "S1", f"origin={origin}", f"seed={seed}")
        os.makedirs(ad, exist_ok=True)
        for name, doc in (("e_metrics.json", dict(**ident, candidates=erows)), ("shared_boot.json", boot_doc), ("eval_qc.json", qc)):
            p = os.path.join(ad, name)
            if not os.path.exists(p):
                X.write_json_once(p, doc)
    log(json.dumps(dict(status="s1_evaluated", dir=out_dir, E_status=n_status, parity=parity["status"], cells=cell_status,
                        seconds=ident["seconds"])))
    return out_dir


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--origin", required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--priv-root", required=True)
    ap.add_argument("--agg-out", default=None)
    a = ap.parse_args(argv)
    from tp_freeze import require_numeric_env
    require_numeric_env()
    run(a.origin, a.seed, a.priv_root, a.agg_out)


if __name__ == "__main__":
    main()
