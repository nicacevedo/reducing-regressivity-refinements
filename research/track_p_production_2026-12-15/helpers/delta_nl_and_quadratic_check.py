#!/usr/bin/env python3
"""(1) Independent Delta_NL from the published estimator spec (spec_hash e8506915...), for every frozen
penalty-path configuration and block, compared with the canonical path table; also the unnormalised gap
G = MSE_aff - MSE_spl and a common-denominator version G / Var_e(rho=0 Direct-path fit, same block),
as requested in the 2026-12-14 second-pass review (point ii).
(2) TASK 18: re-derivation of the authors' unpublished exploratory second-order post-hoc result
(extra_corrections/cook_county_correction_frontiers, 2026-10-23) from the frozen rho=0 arrays:
T2(f; b, c) = ybar_T + b z + c q(z), z = f - ybar_T, q = (z^2 - m2 - kappa (z - m1)) / s_q, constants from
the same fit's in-sample predictions on its fitting block. Evaluated on held-out, 2025 and the seven
development folds (fold-specific constants).

Spec implemented from analysis JSON only (not by importing the original estimator):
  e = f - y; Z = standardised y on the evaluation sample; 5 folds by
  int(sha256(salt|row_id)[:16], 16) % 5, salt 'paper_v6_delta_nl_v1'; affine = OLS of e on Z; spline =
  cubic B-spline, 8 quantile knots, no bias column, OLS head with intercept, fitted on fold-train only;
  MSE = mean squared OOF residual; Delta_NL_raw = (MSE_aff - MSE_spl) / Var_e (ddof 0); Delta_NL = max(0, .).

Usage: python3 -I delta_nl_and_quadratic_check.py ORIGINAL_PROJECT_ROOT TASK_ID OUT_DIR   (0..18)
Writes aggregates only.
"""
import glob
import hashlib
import json
import os
import sys

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import SplineTransformer

ROOT, TASK, OUT = sys.argv[1], int(sys.argv[2]), sys.argv[3]
IDS = "data_id=d4929d43ec19badf/split_id=3d464d4a611b131b"
ROOTS = ["paper_v6_preselection_994", "paper_v12_lower_rho_extension_994_v2"]
BLOCKS = [f"fold_{k}" for k in range(1, 8)] + ["heldout", "forward_2025"]
PATH_TABLE = os.path.join(ROOT, "output/paper_v12_lower_rho_extension_994_v2/analysis", IDS,
                          "penalty_path_analysis/transition_regions_paper_assets_v4_delta_nl_bends/tables/"
                          "combined_path_table_v4_analysis_view.csv")
_FOLD_CACHE = {}


def folds_for(row_ids):
    key = hashlib.sha256(np.asarray(row_ids).tobytes()).hexdigest()
    if key not in _FOLD_CACHE:
        _FOLD_CACHE[key] = np.array([int(hashlib.sha256(f"paper_v6_delta_nl_v1|{int(r)}".encode())
                                         .hexdigest()[:16], 16) % 5 for r in row_ids])
    return _FOLD_CACHE[key]


def delta_nl(row_ids, y, f):
    e = f - y
    Z = ((y - y.mean()) / y.std()).reshape(-1, 1)
    folds = folds_for(row_ids)
    ra, rs = np.empty_like(e), np.empty_like(e)
    for k in range(5):
        tr, te = folds != k, folds == k
        ra[te] = e[te] - LinearRegression().fit(Z[tr], e[tr]).predict(Z[te])
        st = SplineTransformer(n_knots=8, degree=3, knots="quantile", include_bias=False).fit(Z[tr])
        rs[te] = e[te] - LinearRegression().fit(st.transform(Z[tr]), e[tr]).predict(st.transform(Z[te]))
    mse_a, mse_s, ve = np.mean(ra ** 2), np.mean(rs ** 2), np.var(e)
    return dict(G=mse_a - mse_s, MSE_aff=mse_a, MSE_spl=mse_s, var_e=ve,
                Delta_NL_raw=(mse_a - mse_s) / ve, Delta_NL=max(0.0, (mse_a - mse_s) / ve))


def first_order(y, f):
    P, A = np.exp(y), np.exp(f)
    r = A / P
    m = np.median(r)
    V = 0.5 * (P + A / m)
    x = np.log2(V / np.median(V))
    g = np.array_split(np.argsort(V, kind="stable"), 10)
    e = f - y
    return dict(RMSE_log=np.sqrt(np.mean(e ** 2)),
                PRB=np.cov(x, (r - m) / m, ddof=1)[0, 1] / np.var(x, ddof=1),
                VEI=100 * (np.median(r[g[-1]]) - np.median(r[g[0]])) / m,
                beta_log=np.mean((e - e.mean()) * (y - y.mean())) / np.var(y), median_ratio=m)


def load(path):
    d = pd.read_parquet(path, columns=["row_id", "y_true_log", "y_pred_log"]).sort_values("row_id")
    return d.row_id.to_numpy(), d.y_true_log.to_numpy(float), d.y_pred_log.to_numpy(float)


def block_files(root_name, block):
    base = os.path.join(ROOT, "output", root_name)
    if block.startswith("fold_"):
        k = int(block.split("_")[1]) - 1
        res = {}
        for rp in glob.glob(os.path.join(base, "runs", IDS, f"fold_id={k}", "*.parquet")):
            cid = pd.read_parquet(rp, columns=["config_id"]).config_id.iloc[0]
            pp = os.path.join(base, "predictions", IDS, f"fold_id={k}", os.path.basename(rp))
            if os.path.exists(pp):
                res[cid] = pp
        return res
    cmap = pd.read_csv(os.path.join(ROOT, "analysis/p0_major_revision_validation/configs/frozen_config_map.csv"))
    c = cmap[(cmap.stage == block) & (cmap.root == root_name)]
    return {r.config_id: os.path.join(ROOT, r.pred_file) for r in c.itertuples()}


def path_task():
    root_name, block = ROOTS[TASK // 9], BLOCKS[TASK % 9]
    pt = pd.read_csv(PATH_TABLE)
    files = block_files(root_name, block)
    # common denominator: rho = 0 of the Direct path (shared custom-objective origin), same block
    rho0 = pt[(pt.family == "Direct") & (pt.rho == 0)].config_id.iloc[0]
    v6_files = block_files(ROOTS[0], block)
    _, y0, f0 = load(v6_files[rho0])
    var_e0 = np.var(f0 - y0)
    rows = []
    for cid, path in sorted(files.items()):
        hit = pt[pt.config_id == cid]
        ids, y, f = load(path)
        got = delta_nl(ids, y, f)
        ref = float(hit[f"Delta_NL__{block}"].iloc[0]) if len(hit) else np.nan
        rows.append(dict(root=root_name, block=block, config_id=cid,
                         family=hit.family.iloc[0] if len(hit) else None,
                         rho=float(hit.rho.iloc[0]) if len(hit) else np.nan, n=len(y),
                         Delta_NL_path_table=ref, abs_diff=abs(got["Delta_NL"] - ref),
                         var_e_rho0=var_e0, Delta_NL_common_den=got["G"] / var_e0, **got))
    return pd.DataFrame(rows)


def quad_constants(z):
    m1, m2 = z.mean(), np.mean(z ** 2)
    kappa = np.mean((z ** 2 - m2) * (z - m1)) / np.var(z)
    u = z ** 2 - m2 - kappa * (z - m1)
    return m1, m2, kappa, u.std()


def quad_task():
    zr = os.path.join(ROOT, "output/p0_major_revision_validation/zero_reference_fits/cell=C")
    blocks = [("heldout", "development_pool"), ("forward_2025", "production_2016_2024")] + \
             [(f"fold_{k}", f"fold_{k}_train") for k in range(1, 8)]
    maps = [("rho0", 1.0, 0.0), ("first-order b=1.07", 1.07, 0.0), ("quad b=1.10 c=-0.06", 1.10, -0.06),
            ("quad b=1.13 c=-0.06", 1.13, -0.06), ("quad b=1.16 c=-0.06", 1.16, -0.06),
            ("quad b=1.10 c=-0.03", 1.10, -0.03)]
    pt = pd.read_csv(PATH_TABLE)
    rows = []
    for ev, fb in blocks:
        _, yT, fT = load(os.path.join(zr, f"block={fb}", "train_predictions.parquet"))
        ybar = yT.mean()
        m1, m2, kappa, sq = quad_constants(fT - ybar)
        zT = fT - ybar
        ids, y, f = load(os.path.join(zr, f"block={fb}", "eval_predictions.parquet"))
        z = f - ybar
        var_e0 = np.var(f - y)
        for name, b, c in maps:
            g = ybar + b * z + c * (z ** 2 - m2 - kappa * (z - m1)) / sq
            slope_fit = b + c * (2 * zT - kappa) / sq           # derivative over the fitting-block range
            row = dict(evaluation=ev, config=name, b=b, c=c, min_slope_fitting_range=slope_fit.min(),
                       **first_order(y, g), **delta_nl(ids, y, g))
            row["Delta_NL_common_den"] = row["G"] / var_e0
            rows.append(row)
        # Surrogate comparators from the frozen path, same block
        for rho in (0.954, 2.56):
            cid = pt[(pt.family == "Surrogate")].iloc[(pt[pt.family == "Surrogate"].rho - rho).abs().argsort()[:1]].config_id.iloc[0]
            src = ROOTS[0]
            files = block_files(src, ev)
            ids2, y2, f2 = load(files[cid])
            assert np.array_equal(ids2, ids)
            row = dict(evaluation=ev, config=f"Surrogate rho={rho}", b=np.nan, c=np.nan,
                       min_slope_fitting_range=np.nan, **first_order(y2, f2), **delta_nl(ids2, y2, f2))
            row["Delta_NL_common_den"] = row["G"] / var_e0
            rows.append(row)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    df = quad_task() if TASK == 18 else path_task()
    df.to_csv(os.path.join(OUT, f"task_{TASK:02d}.csv"), index=False)
    print(json.dumps(dict(task=TASK, rows=len(df))))
