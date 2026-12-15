#!/usr/bin/env python3
"""Independent recomputation of arXiv:2611.27009v1 Table 6 (tab:cv_selected_comparison)
from the authors' frozen per-sale prediction arrays.

Independent = written from the v1 formulas (Sec. 3 and App. metrics) in plain numpy; it does
NOT import the original project's metric code. Delta_NL is not recomputed (it needs the
original cross-fitted spline estimator); it is reported as not checked.

Also reports, per evaluation cohort, Var(log sale price), MSE_log and the log-scale slope
beta_log = Cov(f - y, y) / Var(y) of the rho = 0 fit, to check the critical review's R03
approximation Var(Y) ~= MSE / |beta_0|.

Usage (read-only on the original project; writes aggregates only):
    python3 -I recompute_v1_table6.py ORIGINAL_PROJECT_ROOT OUTPUT_CSV

ORIGINAL_PROJECT_ROOT is a checkout of the original research project containing
analysis/p0_major_revision_validation/configs/frozen_config_map.csv and the untracked
output/ prediction arrays it references. No per-sale value is written.
"""
import hashlib
import os
import sys

import numpy as np
import pandas as pd

ROOT, OUT = sys.argv[1], sys.argv[2]
MAP = os.path.join(ROOT, "analysis/p0_major_revision_validation/configs/frozen_config_map.csv")

# v1 Table 6 configurations (rho rounded to 3 decimals in the paper).
CONFIGS = [("rho0", "LGBCovPenalty", 0.0),
           ("Direct constrained", "LGBCovPenalty", 1.677),
           ("Direct Nash", "LGBCovPenalty", 2.223),
           ("Surrogate constrained", "LGBSmoothPenalty", 0.409),
           ("Surrogate Nash", "LGBSmoothPenalty", 0.954)]

# Published v1 values (Table 6), transcribed from the arXiv v1 source (main.tex lines 1311-1338).
PUB = {
 "heldout": {
  "rho0": dict(R2_P=.8928, MAE=75976, RMSE_log=.2894, COD=21.60, PRD=1.0690, PRB=-.0884, VEI=-26.17, MKI=.9230),
  "Direct constrained": dict(R2_P=.9006, MAE=74167, RMSE_log=.2900, COD=21.57, PRD=1.0541, PRB=-.0655, VEI=-18.59, MKI=.9505),
  "Direct Nash": dict(R2_P=.9001, MAE=74008, RMSE_log=.2896, COD=21.57, PRD=1.0512, PRB=-.0620, VEI=-17.85, MKI=.9556),
  "Surrogate constrained": dict(R2_P=.8948, MAE=75831, RMSE_log=.2948, COD=21.36, PRD=1.0555, PRB=-.0609, VEI=-16.62, MKI=.9426),
  "Surrogate Nash": dict(R2_P=.8967, MAE=75468, RMSE_log=.2982, COD=21.36, PRD=1.0486, PRB=-.0454, VEI=-12.60, MKI=.9527)},
 "forward_2025": {
  "rho0": dict(R2_P=.9039, MAE=79139, RMSE_log=.2791, COD=21.23, PRD=1.0775, PRB=-.1028, VEI=-28.41, MKI=.9093),
  "Direct constrained": dict(R2_P=.9104, MAE=76831, RMSE_log=.2780, COD=21.09, PRD=1.0618, PRB=-.0785, VEI=-19.90, MKI=.9362),
  "Direct Nash": dict(R2_P=.9105, MAE=76755, RMSE_log=.2781, COD=21.05, PRD=1.0594, PRB=-.0751, VEI=-19.14, MKI=.9405),
  "Surrogate constrained": dict(R2_P=.9073, MAE=78121, RMSE_log=.2805, COD=21.03, PRD=1.0674, PRB=-.0803, VEI=-20.15, MKI=.9226),
  "Surrogate Nash": dict(R2_P=.9083, MAE=78196, RMSE_log=.2837, COD=20.94, PRD=1.0598, PRB=-.0623, VEI=-15.32, MKI=.9319)}}
DECIMALS = dict(R2_P=4, MAE=0, RMSE_log=4, COD=2, PRD=4, PRB=4, VEI=2, MKI=4)


def metrics(y_log, f_log):
    P, A = np.exp(y_log), np.exp(f_log)
    n = len(P)
    r = A / P
    m = np.median(r)
    out = {}
    out["R2_P"] = 1 - np.sum((A - P) ** 2) / np.sum((P - P.mean()) ** 2)
    out["MAE"] = np.mean(np.abs(A - P))
    out["RMSE_log"] = np.sqrt(np.mean((f_log - y_log) ** 2))
    out["COD"] = 100 * np.mean(np.abs(r - m)) / m
    out["PRD"] = r.mean() / (A.sum() / P.sum())
    V = 0.5 * (P + A / m)                                   # eq. market_value_proxy
    x = np.log2(V / np.median(V))
    yy = (r - m) / m
    out["PRB"] = np.cov(x, yy, ddof=1)[0, 1] / np.var(x, ddof=1)
    order = np.argsort(V, kind="stable")                    # deciles of the proxy (n >= 501)
    groups = np.array_split(order, 10)                      # contiguous near-equal groups (v1 code convention)
    out["VEI"] = 100 * (np.median(r[groups[-1]]) - np.median(r[groups[0]])) / m
    pi = np.lexsort((-A, P))                                # sale price ascending, ties by decreasing prediction
    q = (np.arange(1, n + 1) - 0.5) / n
    C = 2.0 / (n * A.mean()) * np.sum(A[pi] * q) - 1
    G = 2.0 / (n * P.mean()) * np.sum(P[pi] * q) - 1
    out["MKI"] = C / G
    return out


def main():
    cmap = pd.read_csv(MAP)
    rows, cohort = [], []
    for stage in ("heldout", "forward_2025"):
        ref_ids = None
        for label, model, rho in CONFIGS:
            c = cmap[(cmap.stage == stage) & (cmap.model_name == model) & (cmap.root != "baseline_reporting")]
            c = c.iloc[(c.rho - rho).abs().argsort()[:1]]
            rho_exact = float(c.rho.iloc[0])
            assert abs(rho_exact - rho) < 5e-4, (label, rho_exact)
            path = os.path.join(ROOT, c.pred_file.iloc[0])
            sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
            d = pd.read_parquet(path, columns=["row_id", "y_true_log", "y_pred_log"]).sort_values("row_id")
            ids = d.row_id.to_numpy()
            if ref_ids is None:
                ref_ids = ids
            same_rows = bool(np.array_equal(ids, ref_ids))
            y, f = d.y_true_log.to_numpy(float), d.y_pred_log.to_numpy(float)
            got = metrics(y, f)
            for k, v in got.items():
                pub = PUB[stage][label][k]
                rows.append(dict(stage=stage, config=label, model=model, rho_exact=rho_exact,
                                 n=len(d), same_rows_as_rho0=same_rows, metric=k,
                                 recomputed=v, recomputed_rounded=round(v, DECIMALS[k]), published=pub,
                                 match_at_published_precision=bool(round(v, DECIMALS[k]) == pub),
                                 abs_diff=abs(v - pub), pred_sha256=sha))
            if label == "rho0":
                e = f - y
                vy = np.var(y)
                cohort.append(dict(stage=stage, n=len(y), var_log_price=vy, mse_log=np.mean(e ** 2),
                                   beta_log=np.cov(e, y, ddof=0)[0, 1] / vy,
                                   mean_residual=e.mean()))
    out = pd.DataFrame(rows)
    out.to_csv(OUT, index=False)
    coh = pd.DataFrame(cohort)
    coh["implied_var_mse_over_abs_beta"] = coh.mse_log / coh.beta_log.abs()
    coh.to_csv(OUT.replace(".csv", "_cohort_moments.csv"), index=False)
    print(out.groupby("stage").match_at_published_precision.agg(["sum", "size"]))
    print(out.loc[~out.match_at_published_precision,
                  ["stage", "config", "metric", "recomputed", "published", "abs_diff"]].to_string())
    print(coh.to_string())


if __name__ == "__main__":
    main()
