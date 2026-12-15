#!/usr/bin/env python3
"""Convert the E15 break-even noise shares (research/consolidated/published_ccao_sensitivity.csv) into
transaction-noise SDs (log points) using the ACTUAL log-sale-price variances of the CCAO cohorts,
replacing the R03 approximation Var(Y) ~= MSE/|beta_0|. Variances (ddof 0) were computed from the frozen
rho = 0 arrays by recompute_v1_table6.py (evaluation cohorts) and from the fitting-block in-sample arrays
(development pool 344,607 sales; 2016-2024 production block 382,897 sales). Arithmetic only.
Usage: python3 -I r03_noise_sd.py OUT_CSV"""
import sys
import numpy as np
import pandas as pd

VAR = {"held_out": dict(evaluation=0.493632, fitting_block=0.627032, r03_implied=0.568257),
       "forward_2025": dict(evaluation=0.502627, fitting_block=0.621174, r03_implied=0.483129)}
d = pd.read_csv("research/consolidated/published_ccao_sensitivity.csv")
d["sample_key"] = d["sample"].map(lambda s: "held_out" if "held" in s else "forward_2025")
for k in ("evaluation", "fitting_block", "r03_implied"):
    d[f"noise_sd_{k}_var"] = np.sqrt(d.noise_share_break_even_pct / 100 * d.sample_key.map(lambda s: VAR[s][k]))
d.drop(columns="sample_key").to_csv(sys.argv[1], index=False)
print(d[["sample", "anchor", "noise_share_break_even_pct"] + [c for c in d.columns if c.startswith("noise_sd")]].round(4).to_string(index=False))
