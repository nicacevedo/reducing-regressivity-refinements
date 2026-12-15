#!/usr/bin/env python3
"""Track P stage 2: build the candidate bank for one run/origin/seed, compute V metrics, run Analysis A and
Analysis B, and freeze every selection artifact BEFORE any E label exists in this process.

Reads: the 22 task directories (meta.json, predictions.parquet), task=00/labels_dev.parquet (T/C/M/V labels),
and predictor columns by sale key (no price column). Prediction rows of block E are dropped immediately after
the key-order lineage check. The sealed E directory is never opened here.

Writes (no-clobber; temp dir + atomic rename): PRIV/run=<id>/selection/origin=<o>/seed=<s>/
  candidate_ledger.json  every candidate (failed ones included), V metrics, A/B eligibility and reasons
  maps.json              frozen C maps (score maps, isotonic, weighted isotonic, residual LightGBM + C vocab)
                         and per-candidate post maps (M level shifts, M rematch a/b)
  qc_R9.json             R9 QC record
  selection.json         A per r x tau, B per r and pooled, hashes of the three files above
  SEALED.json            sha256 of every selection artifact
No timestamps, hostnames or paths inside these files: they are byte-reproducible.
An aggregate copy (no row-level data, no maps) goes to AGG_OUT/run=<id>/origin=<o>/seed=<s>/selection/.

Usage:
  python3 -I tp_select.py --orig-root R --protocol P --run-id ID --origin O --seed S --priv-root D
                          --agg-out OUT [--technical-smoke]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import tp_core as TC  # noqa: E402  (imports the copied helpers first)
from tp_freeze import (HEX64, N_TASKS, SMOKE_MAX_TREES, Refused, canonical_json_bytes, canonical_json_hash,  # noqa: E402
                       check_identity, check_run_id, code_sha256, content_digest, key_order_digest, load_protocol,
                       make_tmp_dir, publish_dir, resolve_existing_dir, resolve_private_root, sha256_bytes, sha256_file,
                       task_table)

SELECTION_FILES = ("candidate_ledger.json", "maps.json", "qc_R9.json", "selection.json")
COMMON = ("run_id", "origin", "seed", "protocol_sha256", "code_sha256", "data_sha256", "feature_sha256", "config_sha256",
          "alignment_sha256", "key_order_sha256", "block_counts", "technical_smoke", "n_estimators", "orig_sources_sha256",
          "feature_rows_sha256")


def paths(priv, run_id, origin, seed):
    run = os.path.join(priv, f"run={run_id}")
    return dict(run=run, bank=os.path.join(run, f"origin={origin}", f"seed={seed}"),
                sel=os.path.join(run, "selection", f"origin={origin}", f"seed={seed}"),
                ev=os.path.join(run, "evaluation", f"origin={origin}", f"seed={seed}"))


def verify_sealed(sel_dir):
    """Every listed artifact present, nothing extra, every sha256 verifies."""
    p = os.path.join(sel_dir, "SEALED.json")
    if not os.path.isfile(p):
        raise Refused(f"no SEALED.json in {sel_dir}")
    try:
        sealed = json.load(open(p))
    except ValueError:
        raise Refused("SEALED.json is not valid JSON") from None
    arts = sealed.get("artifacts")
    if type(arts) is not dict or set(arts) != set(SELECTION_FILES):
        raise Refused("SEALED.json does not list exactly the selection artifacts")
    present = set(os.listdir(sel_dir)) - {"SEALED.json"}
    if present != set(SELECTION_FILES):
        raise Refused(f"selection directory content differs from SEALED.json: {sorted(present ^ set(SELECTION_FILES))}")
    for name, sha in arts.items():
        if sha256_file(os.path.join(sel_dir, name)) != sha:
            raise Refused(f"sha256 mismatch for sealed artifact {name}")
    sel = json.load(open(os.path.join(sel_dir, "selection.json")))
    for name in ("candidate_ledger.json", "maps.json", "qc_R9.json"):
        if sel.get("artifacts", {}).get(name) != arts[name]:
            raise Refused(f"selection.json and SEALED.json disagree on {name}")
    return sealed, sel


def load_metas(bank_dir):
    if not os.path.isdir(bank_dir):
        raise Refused(f"bank directory {bank_dir} missing")
    entries = sorted(os.listdir(bank_dir))
    tdirs = [e for e in entries if e.startswith("task=")]
    expected = [f"task={t:02d}" for t in range(N_TASKS)]
    if tdirs != expected:
        raise Refused(f"bank task directories {tdirs} != exactly task=00..task={N_TASKS - 1:02d}")
    metas = []
    for e in tdirs:
        try:
            metas.append(json.load(open(os.path.join(bank_dir, e, "meta.json"))))
        except (OSError, ValueError):
            raise Refused(f"{e}: meta.json missing or malformed") from None
    return metas, [e for e in entries if e.startswith(".tmp-")]


def validate_bank22(manifest, metas, tasks, mode):
    """closure.validate_bank extended to the 22-task bank: exact tasks once each, identical common identity and
    hashes, exact family/rho, mode-consistent smoke flags, passing T-prediction gates."""
    def ishash(h):
        return isinstance(h, str) and bool(HEX64.match(h))
    for k in COMMON:
        if k not in manifest:
            raise Refused(f"manifest missing {k}")
    for k in COMMON:
        if k.endswith("_sha256") and k != "feature_rows_sha256" and not ishash(manifest[k]):
            raise Refused(f"manifest {k} is not a sha256")
    if type(manifest["feature_rows_sha256"]) is not dict or set(manifest["feature_rows_sha256"]) != set("TCMVE") \
            or not all(ishash(v) for v in manifest["feature_rows_sha256"].values()):
        raise Refused("manifest feature_rows_sha256 invalid")
    ids = [m.get("task") for m in metas]
    if len(metas) != N_TASKS or any(type(t) is not int for t in ids) or sorted(ids) != list(range(N_TASKS)):
        raise Refused(f"bank must contain tasks 0..{N_TASKS - 1} exactly once (got {ids})")
    smoke = mode == "technical_smoke"
    for m in metas:
        t = m["task"]
        for k in COMMON:
            if m.get(k) != manifest[k]:
                raise Refused(f"task {t}: {k} differs from the bank manifest (stale, mixed or tampered task)")
        if (m.get("family"), m.get("rho")) != tasks[t] or type(m.get("rho")) is not float:
            raise Refused(f"task {t}: family/rho {(m.get('family'), m.get('rho'))} != {tasks[t]}")
        if m.get("technical_smoke") is not smoke or m.get("not_for_analysis") is not smoke:
            raise Refused(f"task {t}: technical_smoke flag inconsistent with {mode} mode")
        if smoke and not m.get("n_estimators", 10 ** 9) <= SMOKE_MAX_TREES:
            raise Refused(f"task {t}: smoke task with more than {SMOKE_MAX_TREES} trees")
        if not (type(m.get("t_prediction_gate")) is dict and m["t_prediction_gate"].get("passed") is True):
            raise Refused(f"task {t}: T-prediction consistency gate not passed")
        for k in ("pred_sha256", "pred_dev_content_sha256", "pred_E_content_sha256"):
            if not ishash(m.get(k)):
                raise Refused(f"task {t}: {k} missing")
    m0 = next(m for m in metas if m["task"] == 0)
    for k in ("labels_dev_sha256", "labels_dev_rows_sha256", "labels_E_sha256", "labels_E_rows_sha256"):
        if not ishash(m0.get(k)):
            raise Refused(f"task 0: {k} missing")
    return True


def build_manifest(args, P, psha, mode, orig, m0, proto):
    params = orig.lgbm_params(args["seed"], mode == "technical_smoke")
    sources, _ = orig.sources()
    return dict(run_id=args["run_id"], origin=args["origin"], seed=args["seed"], protocol_sha256=psha,
                block_counts=dict(proto["expected_block_counts"][args["origin"]]), technical_smoke=mode == "technical_smoke",
                data_sha256=orig.data_sha256(), feature_sha256=orig.feature_sha256(),
                config_sha256=orig.config_sha256(args["seed"], mode == "technical_smoke"),
                n_estimators=int(params["n_estimators"]), orig_sources_sha256=canonical_json_hash(sources),
                # lineage fields: consistency across all 22 tasks (from task 0)
                code_sha256=m0.get("code_sha256"), alignment_sha256=m0.get("alignment_sha256"),
                key_order_sha256=m0.get("key_order_sha256"), feature_rows_sha256=m0.get("feature_rows_sha256"))


def load_dev(bank_dir, metas):
    """labels_dev + development prediction rows. E prediction rows are dropped right after the lineage check."""
    from tp_data import feature_rows_digest
    m0 = metas[0]
    lp = os.path.join(bank_dir, "task=00", "labels_dev.parquet")
    if sha256_file(lp) != m0["labels_dev_sha256"]:
        raise Refused("labels_dev.parquet sha256 mismatch")
    lab = pd.read_parquet(lp)
    if list(lab.columns) != ["stable_key", "block", "y_true_log"] or feature_rows_digest(lab) != m0["labels_dev_rows_sha256"]:
        raise Refused("labels_dev.parquet content mismatch")
    keys = lab["stable_key"].astype(str).to_numpy()
    blk = lab["block"].astype(str).to_numpy()
    if set(blk) - set("TCMV"):
        raise Refused("labels_dev contains a non-development block")
    scores = {}
    for m in metas:
        df = pd.read_parquet(os.path.join(bank_dir, f"task={m['task']:02d}", "predictions.parquet"))
        if list(df.columns) != ["stable_key", "block", "y_pred_log"]:
            raise Refused(f"task {m['task']}: predictions schema")
        k_all, b_all = df["stable_key"].astype(str).to_numpy(), df["block"].astype(str).to_numpy()
        if key_order_digest(k_all, b_all) != m["key_order_sha256"]:
            raise Refused(f"task {m['task']}: key/block order differs from meta (lineage)")
        dev = b_all != "E"
        f = df["y_pred_log"].to_numpy(float)[dev]
        del df                                              # E prediction rows dropped here
        if not (np.array_equal(k_all[dev], keys) and np.array_equal(b_all[dev], blk)):
            raise Refused(f"task {m['task']}: development rows misaligned with labels_dev")
        if content_digest(keys, f) != m["pred_dev_content_sha256"]:
            raise Refused(f"task {m['task']}: development prediction content mismatch")
        scores[m["task"]] = f
    return keys, blk, lab["y_true_log"].to_numpy(float), scores


def custom_zero_parity(blk, scores):
    out = {}
    for b in "TCMV":
        d = scores[1][blk == b] - scores[0][blk == b]
        out[b] = dict(rms_diff=float(np.sqrt(np.mean(d ** 2))), max_abs_diff=float(np.max(np.abs(d))), mean_diff=float(d.mean()))
    return out


def run_select(*, protocol, run_id, origin, seed, priv_root, orig, mode, agg_out, pin=True, allow_tmp=False, log=print):
    proto, psha, P = load_protocol(protocol, mode, pin=pin)
    check_run_id(run_id, mode)
    check_identity(P, origin, seed)
    tasks = task_table(P)
    priv = resolve_private_root(priv_root, allow_tmp=allow_tmp)
    agg = None if agg_out is None else os.path.realpath(agg_out)
    pth = paths(priv, run_id, origin, seed)
    smoke = mode == "technical_smoke"
    if os.path.lexists(pth["sel"]):
        verify_sealed(pth["sel"])
        if agg is not None:
            write_aggregate(agg, run_id, origin, seed, pth["sel"], smoke)
        log(json.dumps(dict(status="selection_already_sealed_not_modified", selection_dir=pth["sel"])))
        return pth["sel"]
    metas, stray = load_metas(pth["bank"])
    metas.sort(key=lambda m: m["task"])
    manifest = build_manifest(dict(run_id=run_id, origin=origin, seed=seed), P, psha, mode, orig, metas[0], proto)
    validate_bank22(manifest, metas, tasks, mode)
    keys, blk, y, scores = load_dev(pth["bank"], metas)

    # ---- work rows: C, M, V only (T is not used for selection)
    work = np.isin(blk, ["C", "M", "V"])
    wkeys, wblk, wy = keys[work], blk[work], y[work]
    wscores = {t: s[work] for t, s in scores.items()}
    pred_cols, cat_cols = orig.predictors()
    X = orig.load_predictors_by_key(wkeys)
    from tp_data import feature_rows_digest
    for b in "CMV":
        if feature_rows_digest(X[wblk == b]) != metas[0]["feature_rows_sha256"][b]:
            raise Refused(f"predictor rows for block {b} differ from the fit-time canonical loader")

    cands, maps, info = TC.build_candidates(wy, wblk, wscores, X, P, tasks, seed, pred_cols, cat_cols)
    V = wblk == "V"
    gV = TC.candidate_values(cands, wscores, maps, X, V)
    s0V = wscores[0][V]
    for c in cands:
        if c["status"] == "ok":
            m, why = TC.v_metrics(wy[V], gV[c["id"]], s0V)
            if m is None:
                c.update(status="failed", reason=why)
            c["V"] = m
        else:
            c["V"] = None
    sel, elig = TC.select_all(cands, info, P)

    # ---- artifacts
    selected_by = {}
    for R, rec in sel["per_r"].items():
        for tk, a in rec["A"].items():
            for fam, d in (a["families"] or {}).items():
                if d["selected"]:
                    selected_by.setdefault(d["selected"], []).append(f"A|{R}|tau={tk}|{fam}")
        if rec["B"]["selected"]:
            selected_by.setdefault(rec["B"]["selected"], []).append(f"B|{R}")
    if sel["B_pooled"]["selected"]:
        selected_by.setdefault(sel["B_pooled"]["selected"], []).append("B|pooled")
    ledger = []
    for c in sorted(cands, key=lambda c: c["id"]):
        ledger.append(dict(id=c["id"], r=c["r"], form=c["form"], family=c["family"], mechanism=c["mechanism"],
                           operational=c["operational"], complexity=c["complexity"], task=c["task"], rho=c["rho"],
                           map=c["map"], status=c["status"], reason=c["reason"], audit=c["audit"], V=c["V"],
                           eligibility=elig.get(c["id"], {}), selected_in=sorted(selected_by.get(c["id"], []))))
    failed = [d for d in ledger if d["status"] != "ok"]
    ident = dict(run_id=run_id, origin=origin, seed=seed, mode=mode, technical_smoke=smoke, not_for_analysis=smoke,
                 protocol_sha256=psha)
    code_sha, code_per = code_sha256()
    ledger_doc = dict(schema="track_p_candidate_ledger/1", **ident, n_candidates=len(ledger), n_failed=len(failed),
                      candidates=ledger)
    maps_doc = dict(schema="track_p_frozen_maps/1", **ident, beta=info, maps=maps,
                    candidates={c["id"]: dict(source=c["source"], post=c["post"], status=c["status"]) for c in cands})
    rem = [d for d in ledger if d["status"] == "ok" and d["form"] in ("rematched", "affine")]
    qc = dict(schema="track_p_qc_R9/1", **ident,
              lineage_identical_all_tasks=True, block_counts=manifest["block_counts"], block_counts_equal_expected=True,
              custom_zero_vs_native=custom_zero_parity(blk, scores),
              custom_zero_vs_native_V_rmse=[next(d["V"] for d in ledger if d["id"] == x) for x in
                                           ("native", TC.task_id(1, "custom_zero", 0.0) + "|native")],
              M_matching=dict(tolerance=P["match_tol"], n_rematched_ok=len(rem),
                              max_mean_err=max((d["audit"]["M_mean_err"] for d in rem if "M_mean_err" in d["audit"]), default=None),
                              max_slope_err=max((d["audit"]["M_slope_err"] for d in rem if "M_slope_err" in d["audit"]), default=None),
                              n_failed_rematch=sum(1 for d in failed if str(d["reason"]).startswith("rematch"))),
              C_map_audit={d["map"]: d["audit"] for d in ledger if d["form"] == "raw" and d["status"] == "ok"},
              failed_candidates=[dict(id=d["id"], reason=d["reason"]) for d in failed],
              A_infeasible=[dict(r=R, tau=tk, family=fam) for R, rec in sel["per_r"].items() for tk, a in rec["A"].items()
                            for fam, d in (a["families"] or {}).items() if d["status"] != "selected"],
              B_status={R: rec["B"]["status"] for R, rec in sel["per_r"].items()} | {"pooled": sel["B_pooled"]["status"]},
              t_prediction_gates={m["task"]: m["t_prediction_gate"] for m in metas},
              naive_category_max_abs_diff={m["task"]: m.get("naive_category_max_abs_diff") for m in metas},
              predictor_rows_verified_blocks=["C", "M", "V"], E_prediction_rows_dropped_before_computation=True,
              sealed_E_opened=False)
    b_ledger, b_maps, b_qc = canonical_json_bytes(ledger_doc), canonical_json_bytes(maps_doc), canonical_json_bytes(qc)
    selection = dict(schema="track_p_selection/1", **ident, select_code_sha256=code_sha, select_code_files=code_per,
                     bank=dict({k: manifest[k] for k in COMMON}, labels_dev_sha256=metas[0]["labels_dev_sha256"],
                               labels_dev_rows_sha256=metas[0]["labels_dev_rows_sha256"],
                               tasks=[dict(task=m["task"], family=m["family"], rho=m["rho"],
                                           pred_dev_content_sha256=m["pred_dev_content_sha256"]) for m in metas]),
                     beta=info, analysis=sel, primary=dict(r=P["primary_r"], tau=P["tau"]),
                     artifacts={"candidate_ledger.json": sha256_bytes(b_ledger), "maps.json": sha256_bytes(b_maps),
                                "qc_R9.json": sha256_bytes(b_qc)})
    b_sel = canonical_json_bytes(selection)
    sealed = dict(schema="track_p_sealed/1", **ident, artifacts={"candidate_ledger.json": sha256_bytes(b_ledger),
                  "maps.json": sha256_bytes(b_maps), "qc_R9.json": sha256_bytes(b_qc), "selection.json": sha256_bytes(b_sel)})
    tmp = make_tmp_dir(os.path.dirname(pth["sel"]), f"seed={seed}")
    for name, b in (("candidate_ledger.json", b_ledger), ("maps.json", b_maps), ("qc_R9.json", b_qc),
                    ("selection.json", b_sel), ("SEALED.json", canonical_json_bytes(sealed))):
        with open(os.path.join(tmp, name), "xb") as fh:
            fh.write(b)
    published = publish_dir(tmp, pth["sel"])
    verify_sealed(pth["sel"])
    if agg is not None:
        write_aggregate(agg, run_id, origin, seed, pth["sel"], smoke)
    if not published:
        log(json.dumps(dict(status="another_writer_sealed_first", selection_dir=pth["sel"])))
        return pth["sel"]
    rc_dir = os.path.join(pth["bank"], "redundant_checks")      # environment info: log only, never sealed
    rcs = [json.load(open(os.path.join(rc_dir, n))) for n in sorted(os.listdir(rc_dir))] if os.path.isdir(rc_dir) else []
    log(json.dumps(dict(status="sealed", selection_dir=pth["sel"], n_candidates=len(ledger), n_failed=len(failed),
                        SEALED_sha256=sha256_file(os.path.join(pth["sel"], "SEALED.json")), n_stray_tmp_dirs_in_bank=len(stray),
                        redundant_checks_so_far=len(rcs), redundant_mismatches=[r["task"] for r in rcs if not r["match_all"]])))
    return pth["sel"]


def write_aggregate(agg, run_id, origin, seed, sel_dir, smoke):
    """Aggregate copy: ledger/selection/qc/SEALED (no maps, no row-level data). Identical bytes or refuse."""
    ledger = json.load(open(os.path.join(sel_dir, "candidate_ledger.json")))["candidates"]
    d = os.path.join(agg, f"run={run_id}", f"origin={origin}", f"seed={seed}", "selection")
    os.makedirs(d, exist_ok=True)
    rows = []
    for c in ledger:
        v = c["V"] or {}
        rows.append(dict(id=c["id"], r=c["r"], form=c["form"], family=c["family"], mechanism=c["mechanism"],
                         complexity=c["complexity"], status=c["status"], reason=c["reason"],
                         **{f"V_{k}": v.get(k) for k in ("rmse", "beta", "prb", "vei", "cod", "median_ratio", "displacement")},
                         **{k: (e.get("eligible"), ";".join(e.get("reasons", []))) for k, e in c["eligibility"].items()},
                         selected_in=";".join(c["selected_in"])))
    csv = pd.DataFrame(rows).to_csv(index=False).encode()
    items = [(n, open(os.path.join(sel_dir, n), "rb").read()) for n in ("candidate_ledger.json", "selection.json", "qc_R9.json", "SEALED.json")]
    items.append(("candidate_ledger_V.csv", csv))
    if smoke:
        items.append(("NOT_FOR_ANALYSIS.txt", b"technical smoke (<=20 trees): pipeline check only, not for analysis\n"))
    for name, b in items:
        p = os.path.join(d, name)
        if os.path.exists(p):
            if open(p, "rb").read() != b:
                raise Refused(f"aggregate {p} exists with different bytes; never overwritten")
            continue
        with open(p, "xb") as fh:
            fh.write(b)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    for a in ("--orig-root", "--protocol", "--run-id", "--origin", "--priv-root", "--agg-out"):
        ap.add_argument(a, required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--technical-smoke", action="store_true")
    A = ap.parse_args(argv)
    mode = "technical_smoke" if A.technical_smoke else "substantive"
    priv = resolve_private_root(A.priv_root)
    from tp_freeze import require_numeric_env
    print(json.dumps(dict(numeric_env=require_numeric_env())))
    orig_root = resolve_existing_dir(A.orig_root, "ORIG_ROOT")
    from tp_data import OrigRoot
    run_select(protocol=os.path.realpath(A.protocol), run_id=A.run_id, origin=A.origin, seed=A.seed, priv_root=priv,
               orig=OrigRoot(orig_root), mode=mode, agg_out=os.path.realpath(A.agg_out))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Refused as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        sys.exit(3)
