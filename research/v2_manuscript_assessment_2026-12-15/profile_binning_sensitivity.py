#!/usr/bin/env python3
"""Sensitivity of the v2 Figure 2 interpretation to the binning variable. v2 bins by OBSERVED sale
price; sale-price noise alone makes low-price bins look over-assessed (regression-to-the-mean
artefact, the reason the IAAO standard groups VEI by the proxy V=(P+A/m)/2). Recompute the
30-bin median ratios binned by (a) sale price [v2], (b) proxy V, (c) the prediction itself.
Aggregates only. Usage: python3 -I profile_binning_sensitivity.py ORIG_ROOT OUT_CSV"""
import os, sys
import numpy as np, pandas as pd
ROOT, OUTF = sys.argv[1:3]
P0 = os.path.join(ROOT, "analysis/p0_major_revision_validation")
cmap = pd.read_csv(os.path.join(P0, "configs/frozen_config_map.csv"))
CFG = {"custom-zero": "1fb838f7d6bfda88", "Direct 1.677": "66c49831fa352361", "Surrogate 0.409": "40412032702e9593"}
rows = []
for ev in ("heldout", "forward_2025"):
    preds = {}
    for lab, cid in CFG.items():
        r = cmap[(cmap.stage == ev) & (cmap.config_id == cid)].iloc[0]
        d = pd.read_parquet(os.path.join(ROOT, r.pred_file), columns=["row_id", "y_true_log", "y_pred_log"]).sort_values("row_id")
        y = d.y_true_log.to_numpy(float); preds[lab] = d.y_pred_log.to_numpy(float)
    ybar = float(pd.read_csv(os.path.join(P0, f"tables/centered_spread_path__C__{ev}.csv")).ybar_T.iloc[0])
    preds["C-posthoc 1.0273"] = ybar + 1.027315619576 * (preds["custom-zero"] - ybar)
    for lab, f in preds.items():
        P, A = np.exp(y), np.exp(f); r = A / P; m = np.median(r)
        for key, z in (("sale_price", P), ("proxy_V", 0.5 * (P + A / m)), ("prediction", A)):
            bins = np.array_split(np.argsort(z, kind="stable"), 30)
            meds = [np.median(r[b]) for b in bins]
            rows.append(dict(evaluation=ev, config=lab, binning=key, lowest_bin=meds[0], highest_bin=meds[-1],
                             low_minus_high=meds[0] - meds[-1], n_bins_gt_110=int(np.sum(np.array(meds) > 1.10)),
                             n_bins_lt_090=int(np.sum(np.array(meds) < 0.90)), overall_median=m))
pd.DataFrame(rows).to_csv(OUTF, index=False)
print(pd.DataFrame(rows).round(3).to_string())
