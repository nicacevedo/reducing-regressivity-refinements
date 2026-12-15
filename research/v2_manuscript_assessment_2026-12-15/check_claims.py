#!/usr/bin/env python3
"""Check every quantitative claim of the v2 historical-core manuscript (and of the remote
VEI-acceptance review, commit eee74b2) against out/per_config.csv produced by
recompute_v2_numbers.py from the frozen per-sale arrays. Also computes an exploratory,
retrospective 'full adopted-standard scorecard' along the paths (VEI, PRB, PRD, COD, level),
which the v2 manuscript does not report. Writes aggregates only.

Usage: python3 -I check_claims.py OUTDIR
"""
import json
import os
import sys

import numpy as np
import pandas as pd

OUT = sys.argv[1]
d = pd.read_csv(os.path.join(OUT, "per_config.csv"))
pen = d[d.family.isin(["Direct", "Surrogate"])].copy()
ref = pen[(pen.rho == 0) & (pen.config_id == "1fb838f7d6bfda88")].set_index("evaluation")
pen = pen[pen.rho > 0].copy()
assert pen.groupby(["evaluation", "family"]).size().eq(82).all()

# convention-specific RMSE
def conv(df):
    return {"native": df.rmse, "mean": df.sd_e,
            "median": np.sqrt(df.sd_e ** 2 + (df.mean_e - df.log_median_ratio) ** 2)}
def conv_median_ratio(df):
    return {"native": df.median_ratio, "mean": df.median_ratio * np.exp(-df.mean_e),
            "median": pd.Series(1.0, index=df.index)}

for c in ("native", "mean", "median"):
    pen[f"cost_{c}"] = np.nan
    pen[f"mr_{c}"] = np.nan
for ev in ("heldout", "forward_2025"):
    m = pen.evaluation == ev
    r0 = ref.loc[[ev]]
    c0 = {k: float(v.iloc[0]) for k, v in conv(r0).items()}
    cs = conv(pen[m])
    ms = conv_median_ratio(pen[m])
    for c in c0:
        pen.loc[m, f"cost_{c}"] = 100 * (cs[c] / c0[c] - 1)
        pen.loc[m, f"mr_{c}"] = ms[c]

res = {}
# 1. point band and acceptance minima, all conventions, R7 and R6
for meth in ("R7", "R6"):
    for (ev, fam), g in pen.groupby(["evaluation", "family"]):
        pb = g[g[f"VEI_{meth}"].abs() <= 10]
        acc = g[g[f"VEI_{meth}_status"].isin(["within_band", "outside_point_interval_overlaps_band"])]
        key = f"{meth}|{ev}|{fam}"
        res[key] = dict(point_band=len(pb), accepted=len(acc))
        for c in ("native", "mean", "median"):
            for lab, s in (("point", pb), ("accept", acc)):
                if len(s):
                    i = s[f"cost_{c}"].idxmin()
                    res[key][f"{lab}_min_{c}"] = round(float(s.loc[i, f"cost_{c}"]), 4)
                    res[key][f"{lab}_argmin_{c}_rho"] = round(float(s.loc[i, "rho"]), 4)
        # is every accepted config at rho >= smallest accepted (monotone onset)?
        res[key]["min_rho_accepted"] = float(acc.rho.min()) if len(acc) else None
        res[key]["min_rho_point_band"] = float(pb.rho.min()) if len(pb) else None

# 2. level-guard counts (|VEI|<=10, cost<=B, median ratio in [0.9,1.1])
guard = {}
for B in (2, 3):
    for (ev, fam), g in pen.groupby(["evaluation", "family"]):
        guard[f"{B}%|{ev}|{fam}"] = {c: int(((g.VEI_R7.abs() <= 10) & (g[f"cost_{c}"] <= B)
                                             & g[f"mr_{c}"].between(0.9, 1.1)).sum())
                                     for c in ("native", "mean", "median")}
res["level_guard_counts"] = guard

# 3. selected configs
sel = {"Direct constrained": ("Direct", 1.677), "Direct Nash": ("Direct", 2.223),
       "Surrogate constrained": ("Surrogate", 0.409), "Surrogate Nash": ("Surrogate", 0.954)}
rows = []
for ev in ("heldout", "forward_2025"):
    r0 = ref.loc[ev]
    rows.append(dict(evaluation=ev, config="Custom-zero", rho=0.0, **{k: r0[k] for k in
                ["rmse", "sd_e", "mean_e", "median_ratio", "COD", "PRB", "PRD", "R2_P", "VEI_R7",
                 "VEI_R7_lo", "VEI_R7_hi", "VEI_R7_status", "beta", "cov_e_f",
                 "PRB_linear", "PRB_ratio", "PRB_proxy"]}))
    for lab, (fam, rho) in sel.items():
        g = pen[(pen.evaluation == ev) & (pen.family == fam)]
        i = (g.rho - rho).abs().idxmin()
        x = g.loc[i]
        rows.append(dict(evaluation=ev, config=lab, rho=x.rho, **{k: x[k] for k in
                    ["rmse", "sd_e", "mean_e", "median_ratio", "COD", "PRB", "PRD", "R2_P", "VEI_R7",
                     "VEI_R7_lo", "VEI_R7_hi", "VEI_R7_status", "beta", "cov_e_f",
                     "PRB_linear", "PRB_ratio", "PRB_proxy", "cost_native", "cost_mean", "cost_median",
                     "oracle_rel_centered_rmse_pct", "h_rms", "oracle_risk_diff_identity",
                     "oracle_risk_diff_direct", "oracle_mean_match", "oracle_cov_match"]},
                         prb_reduction_pct=100 * (1 - abs(x.PRB) / abs(r0.PRB))))
S = pd.DataFrame(rows)
S.to_csv(os.path.join(OUT, "selected_configs.csv"), index=False)

# 4. weakest positive strength h_rms (dev-scale references)
weak = pen.loc[pen.groupby(["evaluation", "family"]).rho.idxmin(),
               ["evaluation", "family", "rho", "h_rms"]]
res["weakest_h_rms"] = weak.to_dict("records")

# 5. linear and ordinary baselines
base = d[d.family.isin(["Linear", "OrdinaryLGBM"])][["evaluation", "family", "R2_P", "rmse", "PRB",
                                                       "VEI_R7", "VEI_R7_lo", "VEI_R7_hi", "VEI_R7_status",
                                                       "median_ratio", "COD", "PRD"]]
res["baselines"] = base.to_dict("records")

# 6. EXPLORATORY: full adopted-standard scorecard along the tested paths (retrospective;
#    evaluation-cohort minima, NOT selections). Standard bands: VEI point |.|<=10 (or Step-6
#    acceptance), |PRB|<=0.05, PRD in [0.98,1.03], COD in [5,15] (residential improved),
#    median ratio in [0.90,1.10].
sc = []
for (ev, fam), g in pen.groupby(["evaluation", "family"]):
    for c in ("native", "mean", "median"):
        mr = g[f"mr_{c}"]
        vei_pt = g.VEI_R7.abs() <= 10
        vei_acc = g.VEI_R7_status.isin(["within_band", "outside_point_interval_overlaps_band"])
        prb = g.PRB.abs() <= 0.05
        prd = g.PRD.between(0.98, 1.03)
        cod = g.COD.between(5, 15)
        lvl = mr.between(0.90, 1.10)
        for lab, mask in (("VEI_point", vei_pt), ("VEI_accept", vei_acc), ("PRB", prb),
                          ("VEI_point+PRB", vei_pt & prb), ("VEI_point+PRB+level", vei_pt & prb & lvl),
                          ("VEI_accept+PRB+level", vei_acc & prb & lvl), ("PRD", prd), ("COD", cod),
                          ("all_five_point", vei_pt & prb & prd & cod & lvl)):
            s = g[mask]
            sc.append(dict(evaluation=ev, family=fam, convention=c, criterion=lab, n_pass=len(s),
                           min_cost_pct=float(s[f"cost_{c}"].min()) if len(s) else np.nan,
                           argmin_rho=float(s.loc[s[f"cost_{c}"].idxmin(), "rho"]) if len(s) else np.nan))
SC = pd.DataFrame(sc)
SC.to_csv(os.path.join(OUT, "standards_scorecard_paths.csv"), index=False)
# ranges along the path (to explain PRD/COD)
rng = pen.groupby(["evaluation", "family"]).agg(PRD_min=("PRD", "min"), PRD_max=("PRD", "max"),
                                               COD_min=("COD", "min"), COD_max=("COD", "max"),
                                               PRB_absmin=("PRB", lambda s: s.abs().min()),
                                               mr_min=("median_ratio", "min"), mr_max=("median_ratio", "max"))
rng.to_csv(os.path.join(OUT, "path_metric_ranges.csv"))

# 7. config details at the acceptance minimiser rho ~ 7.906
x = pen[(pen.family == "Direct") & ((pen.rho - 7.906).abs() < 0.01)]
x[["evaluation", "rho", "rmse", "cost_native", "cost_mean", "cost_median", "median_ratio", "COD",
   "PRB", "PRD", "VEI_R7", "VEI_R7_lo", "VEI_R7_hi", "VEI_R7_status"]].to_csv(
    os.path.join(OUT, "direct_rho7906.csv"), index=False)

# 8. VEI monotonicity in rho (is the path monotone? affects 'onset' statements)
mono = {}
for (ev, fam), g in pen.sort_values("rho").groupby(["evaluation", "family"]):
    dv = np.diff(g.VEI_R7.to_numpy())
    mono[f"{ev}|{fam}"] = dict(n_decreases=int((dv < 0).sum()), n_steps=len(dv),
                               max_decrease=float(dv.min()))
res["vei_monotonicity"] = mono

# 9. PRB decomposition identity check
res["prb_decomp_max_abs_err"] = float((d.PRB_decomp_sum - d.PRB).abs().max())
res["oracle_identity_max_abs_err"] = float((pen.oracle_risk_diff_identity - pen.oracle_risk_diff_direct).abs().max())
json.dump(res, open(os.path.join(OUT, "claims_check.json"), "w"), indent=1, default=float)
print(json.dumps(res, indent=1, default=float)[:6000])
