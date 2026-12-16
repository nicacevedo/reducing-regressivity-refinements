#!/usr/bin/env python3
"""Frozen addendum gate S1.reproduction_gates.e_isolation, run post hoc (2026-12-15) after the independent audit found
that only a static scan had been implemented: copy one p1 bank to a scratch root, mutate EVERY E prediction value and
permute/perturb the sealed E labels, rerun the S1 selection there, and require the candidate ledger, maps and per-source
selections to be identical to the sealed S1 selection (ignoring run-identity fields such as host and timestamps).
Also reports whether V native scores fall outside the C/E range used by the S3 map-diagnostic grid.
Usage (Slurm, not the login node): python3 -I tests/e_mutation_check.py PRIV_ROOT ORIGIN SEED
"""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import ext_common as X  # noqa: E402
import s1_select  # noqa: E402

IDENT = {"host", "slurm_job_id", "finished_utc", "seconds", "git_head", "ext_code_sha256", "numeric_env"}


def strip(d):
    if isinstance(d, dict):
        return {k: strip(v) for k, v in d.items() if k not in IDENT}
    if isinstance(d, list):
        return [strip(x) for x in d]
    return d


def main(priv, origin, seed):
    seed = int(seed)
    src = X.p1_paths(priv, origin, seed)
    root = os.path.join(priv, "mutcheck_ext", f"{origin}_{seed}")
    if os.path.exists(root):
        shutil.rmtree(root)
    dst = X.p1_paths(root, origin, seed)
    shutil.copytree(src["bank"], dst["bank"])
    shutil.copytree(src["sel"], dst["sel"])
    os.makedirs(os.path.join(dst["run"], "sealed_E"), exist_ok=True)
    shutil.copytree(os.path.join(src["run"], "sealed_E", f"origin={origin}"), os.path.join(dst["run"], "sealed_E", f"origin={origin}"))
    rng = np.random.default_rng(1)
    n_mut = 0
    for t in range(22):
        p = os.path.join(dst["bank"], f"task={t:02d}", "predictions.parquet")
        df = pd.read_parquet(p)
        e = df["block"].astype(str).to_numpy() == "E"
        df.loc[e, "y_pred_log"] = df.loc[e, "y_pred_log"].to_numpy() + rng.normal(0, 1.0, e.sum())
        n_mut += int(e.sum())
        df.to_parquet(p, index=False)
    lp = os.path.join(dst["run"], "sealed_E", f"origin={origin}", "labels_E.parquet")
    lab = pd.read_parquet(lp)
    lab["y_true_log"] = rng.permutation(lab["y_true_log"].to_numpy()) + 5.0
    lab.to_parquet(lp, index=False)
    out = s1_select.run(origin, seed, root, None, log=lambda *_: None)
    sealed = X.ext_paths(priv, "s1_selection", origin, seed)
    res = {}
    for name in ("candidate_ledger.json", "maps.json", "selection.json", "qc.json"):
        a = strip(json.load(open(os.path.join(sealed, name))))
        b = strip(json.load(open(os.path.join(out, name))))
        res[name] = X.canonical_json_bytes(a) == X.canonical_json_bytes(b)
    # S3 grid coverage: V native range vs the C U E range used by s3_frontier
    df0 = pd.read_parquet(os.path.join(src["bank"], "task=00", "predictions.parquet"))
    b0, s0 = df0["block"].astype(str).to_numpy(), df0["y_pred_log"].to_numpy(float)
    lo, hi = min(s0[b0 == "C"].min(), s0[b0 == "E"].min()), max(s0[b0 == "C"].max(), s0[b0 == "E"].max())
    v = s0[b0 == "V"]
    rep = dict(origin=origin, seed=seed, E_prediction_values_mutated=n_mut, E_labels_permuted_and_shifted=True,
               identical_after_mutation=res, all_identical=all(res.values()),
               V_native_outside_CuE_grid=int(((v < lo) | (v > hi)).sum()), V_range=[float(v.min()), float(v.max())], CuE_grid=[float(lo), float(hi)])
    shutil.rmtree(root)
    print(json.dumps(rep))
    return 0 if rep["all_identical"] else 1


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:4]))
