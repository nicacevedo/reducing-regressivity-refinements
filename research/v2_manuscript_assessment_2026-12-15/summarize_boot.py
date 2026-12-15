#!/usr/bin/env python3
"""Aggregate the paired PIN-cluster bootstrap chunks into point estimates and percentile intervals.
Usage: python3 -I summarize_boot.py BOOT_DIR OUT_CSV"""
import glob, os, sys
import numpy as np, pandas as pd
B, OUTF = sys.argv[1:3]
rows = []
for cohort in ("heldout", "forward_2025"):
    d = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(os.path.join(B, f"boot_{cohort}_*.csv")))])
    full = d[d.rep == -1].iloc[0]; reps = d[d.rep >= 0]
    assert reps.rep.nunique() == len(reps) == 999, len(reps)
    for c in d.columns:
        if c in ("rep", "cohort"): continue
        v = reps[c].to_numpy(float)
        lo, hi = np.percentile(v, [5, 95]); lo95, hi95 = np.percentile(v, [2.5, 97.5])
        pair, metric = c.split("|")
        rows.append(dict(cohort=cohort, pair=pair, metric=metric, estimate=full[c], lo90=lo, hi90=hi,
                         lo95=lo95, hi95=hi95, excl0_90=bool(lo > 0 or hi < 0), n_rep=len(v)))
pd.DataFrame(rows).to_csv(OUTF, index=False)
