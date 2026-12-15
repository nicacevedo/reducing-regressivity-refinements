#!/usr/bin/env python3
"""Level decomposition of log error for the quadratic post-hoc maps vs Surrogate (held-out, 2025):
mean residual and level-free residual SD, so RMSE_log differences can be split into level and shape/spread.
Reuses the functions of delta_nl_and_quadratic_check.py. Aggregates only.
Usage: python3 -I quadratic_level_check.py ORIGINAL_PROJECT_ROOT OUT_CSV"""
import os, sys
here = os.path.dirname(os.path.abspath(__file__))
root, out_csv = sys.argv[1], sys.argv[2]
sys.argv = ["x", root, "18", "/dev/null"]
ns = {}
exec(open(os.path.join(here, "delta_nl_and_quadratic_check.py")).read().replace('if __name__ == "__main__":', "if False:"), ns)
import numpy as np, pandas as pd
zr = os.path.join(root, "output/p0_major_revision_validation/zero_reference_fits/cell=C")
pt = pd.read_csv(ns["PATH_TABLE"]); rows = []
for ev, fb in [("heldout", "development_pool"), ("forward_2025", "production_2016_2024")]:
    _, yT, fT = ns["load"](os.path.join(zr, f"block={fb}", "train_predictions.parquet"))
    ybar = yT.mean(); m1, m2, k, sq = ns["quad_constants"](fT - ybar)
    ids, y, f = ns["load"](os.path.join(zr, f"block={fb}", "eval_predictions.parquet")); z = f - ybar
    for name, b, c in [("rho0", 1, 0), ("quad b=1.10 c=-0.06", 1.10, -.06), ("quad b=1.13 c=-0.06", 1.13, -.06),
                       ("quad b=1.16 c=-0.06", 1.16, -.06)]:
        e = ybar + b * z + c * (z ** 2 - m2 - k * (z - m1)) / sq - y
        rows.append(dict(evaluation=ev, config=name, mean_e=e.mean(), sd_e=e.std(), rmse_log=np.sqrt(np.mean(e ** 2))))
    for rho in (0.954, 2.56):
        s = pt[pt.family == "Surrogate"]; cid = s.iloc[(s.rho - rho).abs().argsort()[:1]].config_id.iloc[0]
        _, y2, f2 = ns["load"](ns["block_files"](ns["ROOTS"][0], ev)[cid]); e = f2 - y2
        rows.append(dict(evaluation=ev, config=f"Surrogate rho={rho}", mean_e=e.mean(), sd_e=e.std(), rmse_log=np.sqrt(np.mean(e ** 2))))
pd.DataFrame(rows).to_csv(out_csv, index=False)
print(pd.DataFrame(rows).round(4).to_string(index=False))
