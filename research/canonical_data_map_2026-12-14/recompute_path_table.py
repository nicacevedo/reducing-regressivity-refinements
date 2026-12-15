#!/usr/bin/env python3
"""Independent recomputation of the original project's canonical penalty-path metric table
(combined_path_table_v4_analysis_view.csv), which feeds v1 Tables 5 and 12-17 and the path figures.

One task = one (path root, evaluation block). Blocks: fold_1..fold_7 (CV validation predictions),
heldout, forward_2025. Metrics follow the v1 formulas (same implementation as
recompute_v1_table6.py); dCor and Delta_NL are not recomputed (dCor is O(n^2); Delta_NL needs the
original cross-fitted spline estimator). Only aggregate comparisons are written.

Usage: python3 -I recompute_path_table.py ORIGINAL_PROJECT_ROOT TASK_ID OUT_DIR   (TASK_ID 0..17)
"""
import glob
import json
import os
import sys

import numpy as np
import pandas as pd

ROOT, TASK, OUT = sys.argv[1], int(sys.argv[2]), sys.argv[3]
ROOTS = ["paper_v6_preselection_994", "paper_v12_lower_rho_extension_994_v2"]
BLOCKS = [f"fold_{k}" for k in range(1, 8)] + ["heldout", "forward_2025"]
root_name, block = ROOTS[TASK // 9], BLOCKS[TASK % 9]
IDS = "data_id=d4929d43ec19badf/split_id=3d464d4a611b131b"
PATH_TABLE = os.path.join(ROOT, "output/paper_v12_lower_rho_extension_994_v2/analysis", IDS,
                          "penalty_path_analysis/transition_regions_paper_assets_v4_delta_nl_bends/tables/"
                          "combined_path_table_v4_analysis_view.csv")


def metrics(y_log, f_log):
    P, A = np.exp(y_log), np.exp(f_log)
    n = len(P)
    r = A / P
    m = np.median(r)
    e = f_log - y_log
    out = dict(R2_price=1 - np.sum((A - P) ** 2) / np.sum((P - P.mean()) ** 2),
               MAE_price=np.mean(np.abs(A - P)), MAPE=100 * np.mean(np.abs(r - 1)),
               RMSE_log=np.sqrt(np.mean(e ** 2)), median_ratio=m, mean_ratio=r.mean(),
               weighted_mean_ratio=A.sum() / P.sum(), COD=100 * np.mean(np.abs(r - m)) / m,
               COV=100 * np.std(r, ddof=1) / r.mean(), PRD=r.mean() / (A.sum() / P.sum()))
    V = 0.5 * (P + A / m)
    x = np.log2(V / np.median(V))
    out["PRB"] = np.cov(x, (r - m) / m, ddof=1)[0, 1] / np.var(x, ddof=1)
    g = np.array_split(np.argsort(V, kind="stable"), 10)
    out["VEI"] = 100 * (np.median(r[g[-1]]) - np.median(r[g[0]])) / m
    pi = np.lexsort((-A, P))
    q = (np.arange(1, n + 1) - 0.5) / n
    out["MKI"] = ((2 / (n * A.mean())) * np.sum(A[pi] * q) - 1) / ((2 / (n * P.mean())) * np.sum(P[pi] * q) - 1)
    vy = np.var(y_log)
    out["Cov_log_residual_log_price"] = np.mean((e - e.mean()) * (y_log - y_log.mean()))
    out["Beta_log"] = out["Cov_log_residual_log_price"] / vy
    out["n"] = n
    return out


def files_for_block():
    """Return {config_id: prediction parquet path} for this root and block."""
    base = os.path.join(ROOT, "output", root_name)
    if block.startswith("fold_"):
        k = int(block.split("_")[1]) - 1
        res = {}
        for rp in glob.glob(os.path.join(base, "runs", IDS, f"fold_id={k}", "*.parquet")):
            meta = pd.read_parquet(rp, columns=["config_id", "run_id"]).iloc[0]
            pp = os.path.join(base, "predictions", IDS, f"fold_id={k}", os.path.basename(rp))
            if os.path.exists(pp):
                res[meta.config_id] = pp
        return res
    cmap = pd.read_csv(os.path.join(ROOT, "analysis/p0_major_revision_validation/configs/frozen_config_map.csv"))
    c = cmap[(cmap.stage == block) & cmap.root.isin([root_name] + (["baseline_reporting"] if TASK < 9 else []))]
    return {r.config_id: os.path.join(ROOT, r.pred_file) for r in c.itertuples()}


def main():
    pt = pd.read_csv(PATH_TABLE)
    files = files_for_block()
    rows = []
    for cid, path in sorted(files.items()):
        hit = pt[pt.config_id == cid]
        d = pd.read_parquet(path, columns=["row_id", "y_true_log", "y_pred_log"])
        got = metrics(d.y_true_log.to_numpy(float), d.y_pred_log.to_numpy(float))
        for k, v in got.items():
            col = f"{k}__{block}"
            ref = float(hit[col].iloc[0]) if (len(hit) and col in pt.columns) else np.nan
            rows.append(dict(root=root_name, block=block, config_id=cid,
                             family=hit.family.iloc[0] if len(hit) else None,
                             rho=float(hit.rho.iloc[0]) if len(hit) else np.nan,
                             metric=k, recomputed=v, path_table=ref,
                             rel_diff=abs(v - ref) / max(abs(ref), 1e-12) if np.isfinite(ref) else np.nan))
    os.makedirs(OUT, exist_ok=True)
    pd.DataFrame(rows).to_csv(os.path.join(OUT, f"task_{TASK:02d}.csv"), index=False)
    print(json.dumps(dict(task=TASK, root=root_name, block=block, n_files=len(files), n_rows=len(rows))))


if __name__ == "__main__":
    main()
