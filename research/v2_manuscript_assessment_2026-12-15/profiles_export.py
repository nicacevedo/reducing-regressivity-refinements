#!/usr/bin/env python3
"""30 equal-count bins of median valuation ratio for the five v1 Table 6 configurations and the
D1-matched C-posthoc affine map (b = 1.027315619576 about ybar_T), binned (a) by the IAAO proxy
V = (P + A/m)/2 [the VEI grouping variable] and (b) by observed sale price [v2 Figure 2].
Aggregates only (bin counts, bin median of the binning variable, median ratio, quartiles).
Usage: python3 -I profiles_export.py ORIG_ROOT OUT_CSV"""
import os, sys
import numpy as np, pandas as pd
ROOT, OUTF = sys.argv[1:3]
P0 = os.path.join(ROOT, "analysis/p0_major_revision_validation")
cmap = pd.read_csv(os.path.join(P0, "configs/frozen_config_map.csv"))
CFG = {"Custom-zero": "1fb838f7d6bfda88", "Direct constrained": "66c49831fa352361",
       "Direct Nash": "242dca1bc7c219d1", "Surrogate constrained": "40412032702e9593",
       "Surrogate Nash": "4a39ef84979943f2"}
rows = []
for ev in ("heldout", "forward_2025"):
    preds, y = {}, None
    for lab, cid in CFG.items():
        r = cmap[(cmap.stage == ev) & (cmap.config_id == cid)].iloc[0]
        d = pd.read_parquet(os.path.join(ROOT, r.pred_file), columns=["row_id", "y_true_log", "y_pred_log"]).sort_values("row_id")
        if y is None:
            y = d.y_true_log.to_numpy(float)
        assert np.array_equal(d.y_true_log.to_numpy(float), y)
        preds[lab] = d.y_pred_log.to_numpy(float)
    ybar = float(pd.read_csv(os.path.join(P0, f"tables/centered_spread_path__C__{ev}.csv")).ybar_T.iloc[0])
    preds["Affine b=1.0273"] = ybar + 1.027315619576 * (preds["Custom-zero"] - ybar)
    for lab, f in preds.items():
        P, A = np.exp(y), np.exp(f); r = A / P; m = np.median(r)
        for key, z in (("proxy_V", 0.5 * (P + A / m)), ("sale_price", P)):
            for b, idx in enumerate(np.array_split(np.argsort(z, kind="stable"), 30), start=1):
                q1, med, q3 = np.percentile(r[idx], [25, 50, 75])
                rows.append(dict(evaluation=ev, config=lab, binning=key, bin=b, n=len(idx),
                                 bin_median_value=float(np.median(z[idx])), median_ratio=med,
                                 q25_ratio=q1, q75_ratio=q3, overall_median=m))
pd.DataFrame(rows).to_csv(OUTF, index=False, float_format="%.10g")
print(len(rows))
