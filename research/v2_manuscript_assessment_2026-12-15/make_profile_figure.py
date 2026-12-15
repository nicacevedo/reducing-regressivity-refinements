#!/usr/bin/env python3
"""Figure 2 of the revised v2 manuscript: median valuation ratio in 30 equal-count bins of the IAAO
proxy V (top row, primary; the VEI grouping variable) and of observed sale price (bottom row,
sensitivity; the v2 package's binning), for custom-zero, Direct and Surrogate constrained and the
D1-matched affine map. Input: out/profiles_proxy_and_price.csv (aggregates).
Usage: python3 -I make_profile_figure.py IN_CSV OUT_PDF"""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
d = pd.read_csv(sys.argv[1])
STY = {"Custom-zero": dict(color="#333333", ls="--", marker="s"),
       "Direct constrained": dict(color="#3a6e9e", ls="-", marker="o"),
       "Surrogate constrained": dict(color="#c0692b", ls="-", marker="^"),
       "Affine b=1.0273": dict(color="#3f8a6b", ls="-.", marker="x")}
LAB = {"Custom-zero": "Custom-zero", "Direct constrained": r"Direct $\rho=1.677$",
       "Surrogate constrained": r"Surrogate $\rho=0.409$", "Affine b=1.0273": r"Affine $b=1.0273$"}
plt.rcParams.update({"font.family": "serif", "font.size": 8.5})
fig, ax = plt.subplots(2, 2, figsize=(7.4, 5.6), sharey="row")
for j, (ev, evl) in enumerate([("heldout", "Held-out"), ("forward_2025", "2025 forward")]):
    for i, (b, bl) in enumerate([("proxy_V", "IAAO value proxy $V$"), ("sale_price", "observed sale price")]):
        a = ax[i, j]
        a.axhspan(0.9, 1.1, color="#e8f0ec", zorder=0)
        a.axhline(1.0, color="0.5", lw=0.7, ls=":")
        for c, st in STY.items():
            s = d[(d.evaluation == ev) & (d.binning == b) & (d.config == c)].sort_values("bin")
            a.plot(s.bin_median_value, s.median_ratio, lw=1.2, ms=3, label=LAB[c], **st)
        a.set_xscale("log")
        a.set_xticks([7e4, 1.5e5, 3e5, 6e5, 1.2e6]); a.set_xticklabels(["70k", "150k", "300k", "600k", "1.2m"])
        a.set_title(f"{evl}: bins of {bl}", fontsize=8.5, loc="left")
        a.set_xlabel("Bin median of binning variable ($)")
        if j == 0:
            a.set_ylabel("Median valuation-to-sale ratio")
        a.spines[["top", "right"]].set_visible(False)
ax[0, 1].legend(frameon=False, fontsize=7.5, loc="upper right")
fig.tight_layout()
fig.savefig(sys.argv[2])
