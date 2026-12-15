#!/usr/bin/env python3
"""Generate the LaTeX tables added to the revised v2 manuscript from committed aggregates only:
  out/per_config.csv, out/selected_configs.csv, out/standards_scorecard_paths.csv,
  out/pin_cluster_bootstrap.csv, out/township_summary.csv,
  ../closure_stage2_execution_2026-12-15/w02_v1_table_trace/v1_table_cell_trace.csv.
Every printed number is read from those files (no hand transcription). Writes out/tex/*.tex.
Usage: python3 -I make_manuscript_tables.py   (run from this folder)"""
import os
import numpy as np
import pandas as pd

O = "out"
T = os.path.join(O, "tex")
os.makedirs(T, exist_ok=True)
EV = [("heldout", "Held-out"), ("forward_2025", "2025 forward")]


def w(name, s):
    open(os.path.join(T, name), "w").write(s)


# ---------------- 1. adopted-range status of the selected configurations -----------------
S = pd.read_csv(os.path.join(O, "selected_configs.csv"))
ok = lambda b: r"\checkmark" if b else r"--"
lines = [r"\begin{tabular}{llrrrrrcc}", r"\toprule",
         r" & & \multicolumn{2}{c}{VEI} & & & & \multicolumn{2}{c}{Level and uniformity}\\",
         r"\cmidrule(lr){3-4}\cmidrule(lr){8-9}",
         r"Cohort & Configuration & Point & Step 6 & $|\mathrm{PRB}|\le.05$ & PRD & COD & Median & COD$\le15$\\",
         r"\midrule"]
for ev, evl in EV:
    s = S[S.evaluation == ev]
    first = True
    for _, r in s.iterrows():
        st = {"within_band": "acceptable", "outside_point_interval_overlaps_band": "acceptable",
              "unacceptable_regressive": "unacc.\ regr.", "unacceptable_progressive": "unacc.\ progr."}[r.VEI_R7_status]
        lines.append(f"{evl if first else ''} & {r.config} & {r.VEI_R7:.2f} & {st} & "
                     f"{ok(abs(r.PRB) <= 0.05)} & {r.PRD:.3f} & {r.COD:.2f} & {r.median_ratio:.3f} & {ok(5 <= r.COD <= 15)}\\\\")
        first = False
    if ev == "heldout":
        lines.append(r"\midrule")
lines += [r"\bottomrule", r"\end{tabular}"]
w("standards_table.tex", "\n".join(lines) + "\n")

# ---------------- 2. path minima for each adopted criterion --------------------------------
SC = pd.read_csv(os.path.join(O, "standards_scorecard_paths.csv"))
crit = [("VEI_point", r"VEI point band"), ("VEI_accept", r"VEI Step 6 acceptable"),
        ("PRB", r"$|\mathrm{PRB}|\le0.05$"), ("PRD", r"PRD in $[0.98,1.03]$"),
        ("COD", r"COD in $[5,15]$"), ("all_five_point", r"All five ranges")]
lines = [r"\begin{tabular}{lrrrr}", r"\toprule",
         r" & \multicolumn{2}{c}{Held-out} & \multicolumn{2}{c}{2025 forward}\\",
         r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}",
         r"Criterion (native predictions) & Direct & Surrogate & Direct & Surrogate\\", r"\midrule"]
for c, lab in crit:
    cells = []
    for ev, _ in EV:
        for fam in ("Direct", "Surrogate"):
            r = SC[(SC.evaluation == ev) & (SC.family == fam) & (SC.convention == "native") & (SC.criterion == c)].iloc[0]
            cells.append("none (0/82)" if r.n_pass == 0 else f"{r.min_cost_pct:+.2f}\\% ({int(r.n_pass)}/82)")
    lines.append(lab + " & " + " & ".join(cells) + r"\\")
lines += [r"\bottomrule", r"\end{tabular}"]
w("path_criteria_table.tex", "\n".join(lines) + "\n")

# ---------------- 3. level-guard + acceptance table (replaces level_guard_table) ------------
P = pd.read_csv(os.path.join(O, "per_config.csv"))
ref = P[P.config_id == "1fb838f7d6bfda88"].drop_duplicates("evaluation").set_index("evaluation")
pen = P[P.family.isin(["Direct", "Surrogate"]) & (P.rho > 0)].copy()
def costs(df, r0):
    med = lambda x: np.sqrt(x.sd_e ** 2 + (x.mean_e - x.log_median_ratio) ** 2)
    return {"native": 100 * (df.rmse / r0.rmse - 1), "mean": 100 * (df.sd_e / r0.sd_e - 1),
            "median": 100 * (med(df) / med(r0) - 1)}
lines = [r"\begin{tabular}{llrrrrrrr}", r"\toprule",
         r" & & 2\% guard count & \multicolumn{3}{c}{Point-band minimum (\%)} & \multicolumn{3}{c}{Step 6 acceptance minimum (\%)}\\",
         r"\cmidrule(lr){4-6}\cmidrule(lr){7-9}",
         r"Cohort & Method & Raw/Mean/Median & Raw & Mean & Median & Raw & Mean & Median\\", r"\midrule"]
for ev, evl in EV:
    for i, fam in enumerate(("Direct", "Surrogate")):
        g = pen[(pen.evaluation == ev) & (pen.family == fam)]
        c = costs(g, ref.loc[ev])
        mr = {"native": g.median_ratio, "mean": g.median_ratio * np.exp(-g.mean_e), "median": pd.Series(1.0, index=g.index)}
        pb = g.VEI_R7.abs() <= 10
        acc = g.VEI_R7_status.isin(["within_band", "outside_point_interval_overlaps_band"])
        cnt = "/".join(str(int((pb & (c[k] <= 2) & mr[k].between(0.9, 1.1)).sum())) for k in ("native", "mean", "median"))
        pm = " & ".join(f"{c[k][pb].min():.2f}" for k in ("native", "mean", "median"))
        am = " & ".join(f"{c[k][acc].min():.2f}" for k in ("native", "mean", "median"))
        lines.append(f"{evl if i == 0 else ''} & {fam} & {cnt} & {pm} & {am}\\\\")
lines += [r"\bottomrule", r"\end{tabular}"]
w("level_guard_table.tex", "\n".join(lines) + "\n")

# ---------------- 4. paired PIN-cluster bootstrap -----------------------------------------
B = pd.read_csv(os.path.join(O, "pin_cluster_bootstrap.csv"))
def cell(pair_ratio, pair_abs, ev, metric, scale=1.0, fmt="{:+.2f}"):
    pair = pair_ratio if metric.endswith("rel_pct") else pair_abs
    r = B[(B.cohort == ev) & (B.pair == pair) & (B.metric == metric)].iloc[0]
    est, lo, hi = r.estimate * scale, r.lo90 * scale, r.hi90 * scale
    star = "$^{*}$" if r.excl0_90 else ""
    return f"{fmt.format(est)} [{fmt.format(lo)}, {fmt.format(hi)}]{star}"
comps = [("Direct 1.677", "Direct 1.677 oracle", r"D con.\ vs eval.\ oracle"),
         ("Direct 2.223", "Direct 2.223 oracle", r"D Nash vs eval.\ oracle"),
         ("Direct 1.677", "C-posthoc 1.0273", r"D con.\ vs dev.\ affine"),
         ("Surrogate 0.409", "C-posthoc 1.0273", r"S con.\ vs dev.\ affine"),
         ("Surrogate 0.409", "Surrogate 0.409 oracle", r"S con.\ vs eval.\ oracle"),
         ("Surrogate 0.954", "Surrogate 0.954 oracle", r"S Nash vs eval.\ oracle"),
         ("Direct 1.677", "Surrogate 0.409", r"D con.\ vs S con.\ (same target)"),
         ("Direct 2.223", "Surrogate 0.954", r"D Nash vs S Nash")]
lines = [r"\begin{tabular}{llrrr}", r"\toprule",
         r"Comparison & Cohort & Log-RMSE (\%) & $|\mathrm{PRB}|$ ($\times100$) & $|\mathrm{VEI}|$ (pp)\\", r"\midrule"]
for a, b, lab in comps:
    for j, (ev, evl) in enumerate(EV):
        lines.append(f"{lab if j == 0 else ''} & {'Held-out' if ev == 'heldout' else '2025'} & "
                     f"{cell(f'{a} / {b}', None, ev, 'rmse_rel_pct')} & "
                     f"{cell(None, f'{a} vs {b}', ev, 'absPRB_diff', 100)} & "
                     f"{cell(None, f'{a} vs {b}', ev, 'absVEI_diff')}\\\\")
    lines.append(r"\addlinespace[2pt]")
lines[-1] = r"\bottomrule"
lines += [r"\end{tabular}"]
w("bootstrap_table.tex", "\n".join(lines) + "\n")

# ---------------- 5. v1 Table 5 path anchors (MKI transcription fix) + recomputed log-RMSE ---
TR = pd.read_csv("../closure_stage2_execution_2026-12-15/w02_v1_table_trace/v1_table_cell_trace.csv")
t5 = TR[TR.table_number_in_v1 == 5]
ANCH = [0.0104811, 0.1, 0.954095, 10.4811, 100.0]
rowsets = [("Linear regression", None, None), ("Ordinary LightGBM", None, None),
           ("Custom-objective rho=0", "Custom-zero", 0.0)] + \
          [(f"Direct rho~{x}", "Direct", a) for x, a in zip(["0.01", "0.1", "1", "10", "100"], ANCH)] + \
          [(f"Surrogate rho~{x}", "Surrogate", a) for x, a in zip(["0.01", "0.1", "1", "10", "100"], ANCH)]
basemap = {"Linear regression": "Linear", "Ordinary LightGBM": "OrdinaryLGBM"}
lines = [r"\begin{tabular}{lrrrrrrrrr}", r"\toprule",
         r"Model & $\rho$ & $R^2_P$ & Log-RMSE & MAE (\$) & COD & PRD & PRB & VEI & MKI\\", r"\midrule"]
for ev, evl in EV:
    lines.append(r"\multicolumn{10}{l}{\textit{" + evl + r"}}\\")
    for lab, fam, rho in rowsets:
        cells = t5[t5.row == f"{ev} | {lab}"].set_index("col")
        if fam is None:
            pr = P[(P.evaluation == ev) & (P.family == basemap[lab])].iloc[0]
            rtxt = "--"
        elif rho == 0.0:
            pr = ref.loc[ev]; rtxt = "0"
        else:
            g = P[(P.evaluation == ev) & (P.family == fam)]
            pr = g.loc[(g.rho - rho).abs().idxmin()]; rtxt = f"{pr.rho:.4g}"
            assert abs(pr.rho - rho) / rho < 1e-4
        # consistency with v1 displayed values for recomputed quantities
        for col, val, dec in (("COD", pr.COD, 1), ("PRB", pr.PRB, 3), ("PRD", pr.PRD, 3), ("VEI", pr.VEI_R7, 1), ("R2_price", pr.R2_P, 3)):
            disp = float(str(cells.loc[col, "displayed"]).replace(",", ""))
            assert abs(round(val, dec) - disp) < 1e-9 or abs(val - disp) <= 0.5 * 10 ** -dec + 1e-9, (ev, lab, col, val, disp)
        mki = str(cells.loc["MKI", "displayed"])
        if ev == "forward_2025" and lab == "Surrogate rho~10":
            mki = f"{float(cells.loc['MKI', 'raw_value']):.3f}$^{{\\dagger}}$"
        name = lab.replace("rho~", r"").replace("Custom-objective rho=0", "Custom-zero")
        if fam in ("Direct", "Surrogate"):
            name = fam
        lines.append(f"{name} & {rtxt} & {cells.loc['R2_price','displayed']} & {pr.rmse:.4f} & {cells.loc['MAE_price','displayed']} & "
                     f"{cells.loc['COD','displayed']} & {cells.loc['PRD','displayed']} & {cells.loc['PRB','displayed']} & "
                     f"{cells.loc['VEI','displayed']} & {mki}\\\\")
    if ev == "heldout":
        lines.append(r"\midrule")
lines += [r"\bottomrule", r"\end{tabular}"]
w("path_anchor_table.tex", "\n".join(lines) + "\n")

# ---------------- 6. township summary numbers (for text) ----------------------------------
TS = pd.read_csv(os.path.join(O, "township_summary.csv"))
TS.round(4).to_csv(os.path.join(T, "township_numbers.csv"), index=False)
print(open(os.path.join(T, "standards_table.tex")).read())
print(open(os.path.join(T, "path_criteria_table.tex")).read())
print(open(os.path.join(T, "level_guard_table.tex")).read())
print(open(os.path.join(T, "bootstrap_table.tex")).read())
print(open(os.path.join(T, "path_anchor_table.tex")).read()[:1500])
