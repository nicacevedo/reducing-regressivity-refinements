#!/usr/bin/env python3
"""Review of the 'CCAO v2 research closure package' (zip sha256 f70f09f2...): test its empirical
claims on the canonical frozen arrays. Prediction-only; no fits; aggregates only.

TASK 0..17  dCor(e, y) for every penalty-path configuration in one (root, block), using the package's
            independent O(n log n) estimator (distance_audit.py), vs the canonical path table.
TASK 18     mechanism audits on held-out and 2025 for the principal configurations:
            (a) exact PRB proxy decomposition (package N8) vs the v1 PRB;
            (b) beta decomposition: -MSE/B, mean-residual term, Cov(e,f) term (package N7 / R03 fix);
            (c) affine shape law on the canonical Delta_NL folds: b=1.07 map of rho=0, historical
                constant-extrapolation estimator vs exact finite-operator prediction (package N1);
            (d) Direct path vs the affine law: G_Direct / G_0 against b_eff^2 with
                b_eff = (1 + beta_Direct) / (1 + beta_0) on the same cohort.

Usage: python3 -I audit_closure_claims.py ORIGINAL_PROJECT_ROOT PACKAGE_CODE_DIR CANONICAL_RUN_DIR TASK OUT_DIR
  PACKAGE_CODE_DIR  directory holding the package's shape_transfer.py and distance_audit.py
  CANONICAL_RUN_DIR research/canonical_data_map_2026-12-14 (for its helper functions)
"""
import hashlib
import json
import os
import sys

import numpy as np
import pandas as pd

ROOT, PKG, CAN, TASK, OUT = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
sys.path.insert(0, PKG)
from distance_audit import distance_correlation          # noqa: E402
from shape_transfer import prb_proxy_decomposition, affine_shape_audit, cov  # noqa: E402

argv_saved = sys.argv
sys.argv = ["x", ROOT, "18", "/dev/null"]
NS = {}
exec(open(os.path.join(CAN, "delta_nl_and_quadratic_check.py")).read()
     .replace('if __name__ == "__main__":', "if False:"), NS)
sys.argv = argv_saved
load, block_files, ROOTS, BLOCKS = NS["load"], NS["block_files"], NS["ROOTS"], NS["BLOCKS"]
quad_constants = NS["quad_constants"]
PT = pd.read_csv(NS["PATH_TABLE"])


def dcor_task():
    root_name, block = ROOTS[TASK // 9], BLOCKS[TASK % 9]
    rows = []
    for cid, path in sorted(block_files(root_name, block).items()):
        _, y, f = load(path)
        hit = PT[PT.config_id == cid]
        ref = float(hit[f"dCor_e_y__{block}"].iloc[0]) if len(hit) else np.nan
        v = distance_correlation(f - y, y)
        rows.append(dict(root=root_name, block=block, config_id=cid,
                         family=hit.family.iloc[0] if len(hit) else None,
                         rho=float(hit.rho.iloc[0]) if len(hit) else np.nan,
                         dcor=v, dcor_path_table=ref, abs_diff=abs(v - ref)))
    return {"dcor": pd.DataFrame(rows)}


def pick(family, rho):
    s = PT[PT.family == family]
    return s.iloc[(s.rho - rho).abs().argsort()[:1]].config_id.iloc[0]


def mechanism_task():
    zr = os.path.join(ROOT, "output/p0_major_revision_validation/zero_reference_fits/cell=C")
    fit_block = {"heldout": "development_pool", "forward_2025": "production_2016_2024"}
    prb_rows, beta_rows, affine_rows, direct_rows = [], [], [], []
    for ev, fb in fit_block.items():
        files = block_files(ROOTS[0], ev)
        _, yT, fT = load(os.path.join(zr, f"block={fb}", "train_predictions.parquet"))
        ybar = yT.mean()
        m1, m2, kap, sq = quad_constants(fT - ybar)
        ids, y, f0 = load(files[pick("Direct", 0.0)])
        z = f0 - ybar
        configs = {"rho0": f0,
                   "first-order b=1.07": ybar + 1.07 * z,
                   "quad b=1.13 c=-0.06": ybar + 1.13 * z - 0.06 * (z ** 2 - m2 - kap * (z - m1)) / sq,
                   "Direct rho=1.677": load(files[pick("Direct", 1.677)])[2],
                   "Surrogate rho=0.954": load(files[pick("Surrogate", 0.954)])[2],
                   "Surrogate rho=2.56": load(files[pick("Surrogate", 2.56)])[2]}
        B = np.var(y)
        for name, f in configs.items():
            d = prb_proxy_decomposition(y, f)
            prb_rows.append(dict(evaluation=ev, config=name, **d))
            e = f - y
            beta = cov(e, y) / B
            beta_rows.append(dict(evaluation=ev, config=name, beta=beta, neg_mse_over_B=-np.mean(e ** 2) / B,
                                  mean_sq_term=e.mean() ** 2 / B, cov_e_f_term=cov(e, f) / B,
                                  check=-np.mean(e ** 2) / B + e.mean() ** 2 / B + cov(e, f) / B - beta))
        # (c) affine law with canonical Delta_NL folds (sha256(salt|row_id) % 5)
        folds = np.array([int(hashlib.sha256(f"paper_v6_delta_nl_v1|{int(r)}".encode()).hexdigest()[:16], 16) % 5
                          for r in ids])
        a, b = ybar * (1 - 1.07), 1.07
        for mode, explicit in (("constant", False), ("linear", False), ("constant", True)):
            res = affine_shape_audit(y, f0, folds, a, b, extrapolation=mode, explicit_affine=explicit)
            affine_rows.append(dict(evaluation=ev, extrapolation=mode, explicit_affine=explicit, **res))
        # (d) Direct path vs affine law on the same cohort (G from the published estimator)
        g0 = None
        for fam in ("Direct", "Surrogate"):
            sub = PT[PT.family == fam].sort_values("rho")
            for r in sub.itertuples():
                if r.config_id not in files:
                    continue
                _, yy, ff = load(files[r.config_id])
                G = NS["delta_nl"](ids, yy, ff)["G"]
                beta = cov(ff - yy, yy) / np.var(yy)
                if g0 is None and fam == "Direct" and r.rho == 0:
                    g0, beta0 = G, beta
                direct_rows.append(dict(evaluation=ev, family=fam, rho=r.rho, G=G, beta=beta))
        dr = pd.DataFrame([x for x in direct_rows if x["evaluation"] == ev])
        dr["b_eff"] = (1 + dr.beta) / (1 + beta0)
        dr["G_ratio"] = dr.G / g0
        dr["affine_law_ratio"] = dr.b_eff ** 2
        for i, x in enumerate([x for x in direct_rows if x["evaluation"] == ev]):
            x.update(b_eff=dr.b_eff.iloc[i], G_ratio=dr.G_ratio.iloc[i], affine_law_ratio=dr.affine_law_ratio.iloc[i])
    return {"prb_decomposition": pd.DataFrame(prb_rows), "beta_decomposition": pd.DataFrame(beta_rows),
            "affine_law_estimator": pd.DataFrame(affine_rows), "path_vs_affine_law": pd.DataFrame(direct_rows)}


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    res = mechanism_task() if TASK == 18 else dcor_task()
    for k, df in res.items():
        df.to_csv(os.path.join(OUT, f"{k}_task{TASK:02d}.csv"), index=False)
    print(json.dumps({k: len(v) for k, v in res.items()}))
