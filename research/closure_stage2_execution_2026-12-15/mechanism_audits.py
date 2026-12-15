#!/usr/bin/env python3
"""Stage C prediction-only mechanism audits on the canonical frozen arrays (no fits; aggregates only).

(A) Exact PRB decomposition for the 12 principal cohort x configuration cells, in covariance-numerator
    AND PRB units (method-specific proxy variance), with the moment-matched Gaussian reference
    (stage II mechanism.prb_audit), within/between decomposition over PREDETERMINED price groups
    (deciles of the fitting-block log sale price, i.e. development pool for held-out and the 2016-2024
    block for 2025; no evaluation labels used to set cut points), fixed residual groups on
    l = e - log median(exp e) with cut points log(0.5), log(0.8), log(1.25), log(2) declared before
    running, and a diagnostic PRB recomputed without |l| > log 2 (never a replacement for the official PRB).
(B) Signed cross-fitted shape polarization along BOTH penalty-path roots: f_rho = a + b f0 + h with
    (a, b) matching f_rho's evaluation mean and Cov(., Y) (descriptive, uses evaluation labels; never a
    deployable map). Affine-preserving estimator (explicit affine, canonical Delta_NL folds); historical
    estimator value also reported.
(C) Level / spread / slope / transfer summary for every path configuration: mean residual, residual SD,
    test beta, CV-mean beta from the canonical path table, tau = (1 + beta_test)/(1 + beta_CV).

Usage: python3 -I mechanism_audits.py ORIGINAL_PROJECT_ROOT STAGE1_CODE_DIR STAGE2_CODE_DIR CANONICAL_RUN_DIR OUT_DIR
"""
import hashlib
import os
import sys

import numpy as np
import pandas as pd

ROOT, S1, S2, CAN, OUT = sys.argv[1:6]
sys.path[:0] = [S2, S1]
from mechanism import prb_audit                       # stage II (noqa: E402)
from shape_transfer import oof_residuals, cov          # stage I  (noqa: E402)

sys.argv = ["x", ROOT, "18", "/dev/null"]
NS = {}
exec(open(os.path.join(CAN, "delta_nl_and_quadratic_check.py")).read().replace('if __name__ == "__main__":', "if False:"), NS)
load, block_files, ROOTS, qc, delta_nl = NS["load"], NS["block_files"], NS["ROOTS"], NS["quad_constants"], NS["delta_nl"]
PT = pd.read_csv(NS["PATH_TABLE"])
ZR = os.path.join(ROOT, "output/p0_major_revision_validation/zero_reference_fits/cell=C")
FIT = {"heldout": "development_pool", "forward_2025": "production_2016_2024"}
TAIL_CUTS = np.log([0.5, 0.8, 1.25, 2.0])


def pick(fam, rho):
    s = PT[PT.family == fam]
    return s.iloc[(s.rho - rho).abs().argsort()[:1]].config_id.iloc[0]


def folds_for(ids):
    return np.array([int(hashlib.sha256(f"paper_v6_delta_nl_v1|{int(r)}".encode()).hexdigest()[:16], 16) % 5 for r in ids])


def part_a():
    summ, groups = [], []
    for ev, fb in FIT.items():
        files = block_files(ROOTS[0], ev)
        _, yT, fT = load(os.path.join(ZR, f"block={fb}", "train_predictions.parquet"))
        price_cuts = np.quantile(yT, np.linspace(0.1, 0.9, 9))          # fitting-block deciles
        ybar = yT.mean(); m1, m2, kap, sq = qc(fT - ybar)
        ids, y, f0 = load(files[pick("Direct", 0.0)]); z = f0 - ybar
        cfg = {"rho0": f0, "first-order b=1.07": ybar + 1.07 * z,
               "quad b=1.13 c=-0.06": ybar + 1.13 * z - .06 * (z ** 2 - m2 - kap * (z - m1)) / sq,
               "Direct rho=1.677": load(files[pick("Direct", 1.677)])[2],
               "Surrogate rho=0.954": load(files[pick("Surrogate", .954)])[2],
               "Surrogate rho=2.56": load(files[pick("Surrogate", 2.56)])[2]}
        for name, f in cfg.items():
            a = prb_audit(y, f, price_cuts, TAIL_CUTS)
            e = f - y; ell = e - np.log(np.median(np.exp(e))); keep = np.abs(ell) <= np.log(2)
            r = np.exp(e[keep]); mr = np.median(r); V = .5 * np.exp(y[keep]) + .5 * np.exp(f[keep]) / mr
            xx = np.log2(V / np.median(V)); prb_trim = np.cov(xx, (r - mr) / mr, ddof=1)[0, 1] / np.var(xx, ddof=1)
            g = a["gaussian"]
            summ.append(dict(evaluation=ev, config=name, prb=a["prb"], direct_prb=a["direct_prb"],
                             linear_prb=a["linear_prb"], ratio_prb=a["ratio_prb"], proxy_prb=a["proxy_prb"],
                             linear_numerator=a["linear_numerator"], ratio_numerator=a["ratio_numerator"],
                             proxy_numerator=a["proxy_numerator"], proxy_variance=a["proxy_variance"],
                             gaussian_prb=g["prb"], gaussian_ratio_prb=g["ratio_prb"],
                             share_abs_l_gt_log2=float((~keep).mean()), prb_without_abs_l_gt_log2=prb_trim,
                             ratio_within_price_prb=sum(d["within_prb"] for d in a["price_groups"]),
                             ratio_between_price_prb=sum(d["between_prb"] for d in a["price_groups"])))
            for kind in ("price_groups", "tail_groups"):
                for d in a[kind]:
                    groups.append(dict(evaluation=ev, config=name, grouping=kind, **d))
    return pd.DataFrame(summ), pd.DataFrame(groups)


def part_b():
    rows = []
    for ev in FIT:
        base_files = block_files(ROOTS[0], ev)
        ids, y, f0 = load(base_files[pick("Direct", 0.0)])
        folds = folds_for(ids)
        ra0, rs0 = oof_residuals(y, f0, folds, explicit_affine=True)
        g0_hist = delta_nl(ids, y, f0)["G"]
        for root in ROOTS:
            files = block_files(root, ev)
            for cid, path in files.items():
                hit = PT[PT.config_id == cid]
                if not len(hit) or hit.family.iloc[0] not in ("Direct", "Surrogate"):
                    continue
                ids2, y2, f = load(path)
                assert np.array_equal(ids2, ids) and np.array_equal(y2, y)
                b = cov(f, y) / cov(f0, y); a = f.mean() - b * f0.mean(); h = f - a - b * f0
                rah, rsh = oof_residuals(y, h, folds, explicit_affine=True)
                raf, rsf = oof_residuals(y, f, folds, explicit_affine=True)
                g_aff = b * b * np.mean(ra0 ** 2 - rs0 ** 2)
                cross = 2 * b * np.mean(ra0 * rah - rs0 * rsh)
                g_h = np.mean(rah ** 2 - rsh ** 2)
                g_f = np.mean(raf ** 2 - rsf ** 2)
                rows.append(dict(evaluation=ev, root=root, family=hit.family.iloc[0], rho=float(hit.rho.iloc[0]),
                                 config_id=cid, b=b, G0_affine_preserving=np.mean(ra0 ** 2 - rs0 ** 2),
                                 affine_term=g_aff, cross_term=cross, direction_term=g_h, total=g_aff + cross + g_h,
                                 G_direct_affine_preserving=g_f, identity_error=abs(g_f - (g_aff + cross + g_h)),
                                 G_historical=delta_nl(ids, y, f)["G"], G0_historical=g0_hist,
                                 h_rms=float(np.sqrt(np.mean(h ** 2)))))
    return pd.DataFrame(rows)


def part_c():
    rows = []
    for ev in FIT:
        for root in ROOTS:
            for cid, path in block_files(root, ev).items():
                hit = PT[PT.config_id == cid]
                if not len(hit):
                    continue
                _, y, f = load(path); e = f - y
                bt = cov(e, y) / np.var(y); bcv = float(hit["Beta_log__CV_mean"].iloc[0])
                rows.append(dict(evaluation=ev, root=root, family=hit.family.iloc[0], rho=float(hit.rho.iloc[0]),
                                 config_id=cid, mean_e=e.mean(), sd_e=e.std(), rmse=np.sqrt(np.mean(e ** 2)),
                                 level_share_of_mse=e.mean() ** 2 / np.mean(e ** 2), beta_test=bt, beta_cv_mean=bcv,
                                 tau=(1 + bt) / (1 + bcv), cov_e_f_over_B=cov(e, f) / np.var(y),
                                 mean_sq_over_B=e.mean() ** 2 / np.var(y)))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    a, g = part_a(); a.to_csv(os.path.join(OUT, "prb_mechanism_summary.csv"), index=False)
    g.to_csv(os.path.join(OUT, "prb_mechanism_groups.csv"), index=False)
    part_c().to_csv(os.path.join(OUT, "level_slope_transfer.csv"), index=False)
    part_b().to_csv(os.path.join(OUT, "shape_polarization.csv"), index=False)
    print("done")
