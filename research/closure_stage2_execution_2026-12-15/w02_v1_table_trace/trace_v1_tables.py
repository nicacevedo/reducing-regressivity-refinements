#!/usr/bin/env python3
"""W02 claim-to-evidence trace: every numeric cell of every table in the arXiv v1 source
(2611.27009v1 = original-project commit 7f8b3db1, paper_final_revision/v43.tex) is matched against an
aggregate artifact of the original project, or marked untraced.

Read-only on both inputs.  Only aggregate CSV/JSON/YAML artifacts are read (no row-level predictions,
no training data, no parquet).  Outputs (in this directory):
  v1_table_cell_trace.csv, v1_table_trace_summary.csv

Status vocabulary
  TRACED                   artifact value (after the stated transform) rounds to the displayed value
  DISAGREES                the best semantically matching artifact value does NOT round to the displayed value
  AMBIGUOUS                several unrelated artifact values match and semantics cannot decide
  UNTRACED                 no aggregate artifact value found (see note)
  TEXT_OR_COUNT_VERIFIED   sample sizes / counts, verified against an artifact count
  NOT_ARTIFACT_DERIVED     normative reference constants (Table 1); not counted as numeric results
Match rule: |transform(raw) - displayed| <= 0.5 * 10^-decimals (+1e-12), i.e. either rounding direction
at an exact tie is accepted.
"""
import os
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from texparse import TABLE_NUMBER, body_rows, numbers  # noqa: E402

ROOT = Path(os.environ["ORIG_ROOT"])  # original project checkout
PATH_TABLE = ("output/paper_v12_lower_rho_extension_994_v2/analysis/data_id=d4929d43ec19badf/"
              "split_id=3d464d4a611b131b/penalty_path_analysis/transition_regions_paper_assets_v4_delta_nl_bends/"
              "tables/combined_path_table_v4_analysis_view.csv")
DECADE_MAP = PATH_TABLE.replace("combined_path_table_v4_analysis_view.csv", "decade_anchor_mapping.csv")
LB1 = "analysis/linear_baseline_reproduction_v1/tables/lb_table1_main_baseline.csv"
LB2 = "analysis/linear_baseline_reproduction_v1/tables/lb_table2_complementary_baseline.csv"
P0 = "analysis/p0_major_revision_validation/tables/"
MB = P0 + "matched_beta_comparison.csv"
MBX = P0 + "matched_beta_ext_targets.csv"
CSP = P0 + "centered_spread_path.csv"
ZC = P0 + "zero_control_full.csv"
ZQC = P0 + "zero_reference_reproduction_qc.csv"
OSA = P0 + "objective_scaling_audit.csv"
INTERIM = "paper_final_revision/analysis/combined_posthoc_profiles/interim_metrics.csv"
EXT = "paper_final_revision/cleaned_external_v3/analysis/"
P0CH = EXT + "v29c_simplify/tables/p0_changes.csv"
MARI = "paper_final_revision/maricopa_anchor_fix_v1/tables/maricopa_direct_change.csv"
FBS = EXT + "forward_2025/tables/forward_baseline_summary.csv"
PHF = EXT + "posthoc_addendum/tables/posthoc_forward_2025.csv"
EXTSEL = "paper_final_revision/analysis/v38_appendix/tables/external_selected_v38.csv"
BANDPTS = "paper_final_revision/analysis/v38_appendix/tables/ccao_band_points.csv"
REGJSON = "analysis/ccao_results_figures_v27/exports/regions_selections.json"
SCREEN = ("output/paper_v12_lower_rho_extension_994_v2/analysis/data_id=d4929d43ec19badf/split_id=3d464d4a611b131b/"
          "penalty_path_analysis/rho_screening_candidate_regions_v2_1_surrogate_harm_nl/tables/")
LOFO = SCREEN + "rho_lofo_endpoints_v2_1.csv"
SURRREG = SCREEN + "surrogate_candidate_region_v2_1.csv"
SS = "paper_final_revision/selection_study_v1/"
JSEL = SS + "results_beta/joint_ccao_sel.csv"
CONS = SS + "results/ccao_cons.csv"
DEVBP = SS + "results/deviation_band_protocols.csv"
SMINV = "analysis/p1_inferential_reporting/tables/smearing_apply_invariance.csv"
FPC = "extra_corrections/experiments/final_publication_closure/output/metrics/"
LVL = FPC + "level_offsets.csv"
OOS = FPC + "oos_metrics.csv"
LOG37 = "paper_final_revision/analysis/v37_figures/table7_four_picks_output.txt"
TWN2 = "paper_final_revision/experiments/subregion_errors_v1/appendix_v1/township_table_v2.csv"
TWN1 = "paper_final_revision/experiments/subregion_errors_v1/appendix_v1/township_table.csv"
PARAMS = "params.yaml"
LBREC = "analysis/linear_baseline_reproduction_v1/provenance/lb_reproducibility_record.json"

RC = dict(float_precision="round_trip")
_sha: dict[str, str] = {}
_csv: dict[str, pd.DataFrame] = {}
OUT: list[dict] = []


def sha(rel: str) -> str:
    if rel not in _sha:
        _sha[rel] = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
    return _sha[rel]


def csv(rel: str, **kw) -> pd.DataFrame:
    key = rel + repr(sorted(kw.items()))
    if key not in _csv:
        _csv[key] = pd.read_csv(ROOT / rel, **{**RC, **kw})
    return _csv[key]


def one(df: pd.DataFrame, **eq) -> pd.Series:
    m = pd.Series(True, index=df.index)
    for k, v in eq.items():
        if isinstance(v, float):
            m &= (df[k] - v).abs() <= 1e-9 * max(1.0, abs(v))
        else:
            m &= df[k] == v
    r = df[m]
    if len(r) < 1:
        raise KeyError(f"no row for {eq}")
    return r.iloc[0]


def unit_of(cell: str, default: str = "plain") -> str:
    if "\\$" in cell:
        return "$"
    if "pp" in cell:
        return "pp"
    if "%" in cell:
        return "%"
    return default


def rec(table, row, col, cell, k=0, raw=None, rel="", selector="", transform="identity", fn=None, note="",
        unit=None, status=None):
    toks = numbers(cell)
    tok, val, dec = toks[k]
    if "e" in tok.lower():
        exp = int(tok.lower().split("e")[1])
        tol = 0.5 * 10 ** (-dec) * 10 ** exp
    else:
        tol = 0.5 * 10 ** (-dec)
    x = None
    if raw is not None and not (isinstance(raw, float) and math.isnan(raw)):
        x = fn(raw) if fn else raw
    if status is None:
        if x is None:
            status = "UNTRACED"
        else:
            status = "TRACED" if abs(x - val) <= tol * (1 + 1e-9) + 1e-12 else "DISAGREES"
    if status == "DISAGREES":
        note = (f"DISPLAYED {tok} but transformed artifact value = {x:.10g} (rounds to "
                f"{x:.{dec}f}). " + note).strip()
    rels = [r for r in rel.split(";") if r]
    OUT.append(dict(
        table_label=table, table_number_in_v1=TABLE_NUMBER[table], row=row, col=col, displayed=tok, value=val, decimals=dec, unit=unit or unit_of(cell), status=status,
        artifact_relpath=";".join(rels), artifact_sha256=";".join(sha(r) for r in rels), selector=selector,
        raw_value="" if raw is None else (repr(float(raw)) if not isinstance(raw, str) else raw),
        transform=transform, note=note))


def rowlabel(c: str) -> str:
    import re
    s = re.sub(r"\\(baselineprimarymetric|baselinecompmetric|metriclabel|textbf)\{", "", c)
    return s.replace("}", "").replace("{", "").strip()


# ---------------------------------------------------------------- metric transforms
def imp(metric, m0, m):
    """Table 6/7 improvement convention (percent, positive = better)."""
    if metric == "R2_price":
        return 100 * (m - m0) / (1 - m0)
    if metric in ("MAE_price", "RMSE_log", "COD", "Delta_NL"):
        return 100 * (m0 - m) / m0
    if metric in ("PRD", "MKI"):
        return 100 * (abs(m0 - 1) - abs(m - 1)) / abs(m0 - 1)
    if metric in ("PRB", "VEI"):
        return 100 * (abs(m0) - abs(m)) / abs(m0)
    raise KeyError(metric)


IMP_TXT = {"R2_price": "100*(R2-R2_0)/(1-R2_0)", "MAE_price": "100*(m0-m)/m0", "RMSE_log": "100*(m0-m)/m0",
           "COD": "100*(m0-m)/m0", "Delta_NL": "100*(m0-m)/m0", "PRD": "100*(|m0-1|-|m-1|)/|m0-1|",
           "MKI": "100*(|m0-1|-|m-1|)/|m0-1|", "PRB": "100*(|m0|-|m|)/|m0|", "VEI": "100*(|m0|-|m|)/|m0|"}


def path_row(family, rho=None):
    d = csv(PATH_TABLE)
    if rho is None:
        return one(d, family=family)
    return one(d, family=family, rho=float(rho))


def pv(family, rho, metric, ev):
    return float(path_row(family, rho)[f"{metric}__{ev}"])


RHO = {"D1.677": ("Direct", 1.6768329368110082), "D2.223": ("Direct", 2.2229964825261943),
       "S0.409": ("Surrogate", 0.4094915062380425), "S0.954": ("Surrogate", 0.954095476349994),
       "rho0": ("Direct", 0.0)}


# ====================================================================== Table 1
def t_assessment_metrics_summary():
    t = "tab:assessment_metrics_summary"
    for r in body_rows(t):
        lab = rowlabel(r[0])
        if lab.startswith("Measure") or all(not x for x in r[1:]):
            continue
        for ci, cname in ((1, "Ideal value"), (2, "Reference range")):
            for k in range(len(numbers(r[ci]))):
                rec(t, lab, cname + (f" [{k}]" if len(numbers(r[ci])) > 1 else ""), r[ci], k=k,
                    status="NOT_ARTIFACT_DERIVED", transform="none",
                    note="Normative reference value (IAAO 2013 / May 2026 exposure draft per the table); not a "
                         "computed result. Not checked against the IAAO documents in this trace.")


# ====================================================================== Table 2
MAIN_METRICS = [("R2_price", 1, None), ("MAE_price", 1, None), ("MAPE", 100, "x100 (fraction->percent)"),
                ("RMSE_log", 1, None), ("PRD", 1, None), ("PRB", 1, None), ("MKI", 1, None), ("VEI", 1, None)]


def t_ccao_baseline_results():
    t = "tab:ccao_baseline_results"
    d = csv(LB1)
    rows = [r for r in body_rows(t) if len(r) == 5 and numbers(r[1]) and "multicolumn" not in r[1]]
    assert len(rows) == 8
    cols = [("heldout", "Linear"), ("heldout", "LightGBM"), ("forward_2025", "Linear"), ("forward_2025", "LightGBM")]
    for (metric, mult, tr), r in zip(MAIN_METRICS, rows):
        for ci, (ev, model) in enumerate(cols, start=1):
            m = d[(d.evaluation == ev) & d.model.str.contains("linear" if model == "Linear" else "LightGBM")]
            raw = float(m.iloc[0][metric])
            pfam = "Linear" if model == "Linear" else "LightGBM"
            same = abs(pv(pfam, None, metric, ev) - raw) <= 1e-9 * max(1.0, abs(raw))
            rec(t, rowlabel(r[0]), f"{ev} {model}", r[ci], raw=raw, rel=LB1,
                selector=f"evaluation={ev};model~{model};col={metric}", transform=tr or "identity",
                fn=(lambda x, m_=mult: x * m_),
                note=f"Cross-check: path table family={pfam} {metric}__{ev} " +
                     ("is identical (1e-9 rel)." if same else "DIFFERS from this value."))


# ====================================================================== Table 3
def t_ccao_samples():
    t = "tab:ccao_samples"
    d = csv(LB1)
    h = d[d.evaluation == "heldout"].iloc[0]
    f = d[d.evaluation == "forward_2025"].iloc[0]
    src = {"Development": (h.n_fitting_block, "evaluation=heldout;col=n_fitting_block"),
           "Held-out": (h.n, "evaluation=heldout;col=n"),
           "Full 2016": (f.n_fitting_block, "evaluation=forward_2025;col=n_fitting_block"),
           "2025-forward": (f.n, "evaluation=forward_2025;col=n")}
    for r in body_rows(t)[1:]:
        key = next(k for k in src if r[0].startswith(k))
        raw, sel = src[key]
        rec(t, r[0], "Observations", r[2], raw=float(raw), rel=LB1, selector=sel, transform="count",
            note="Count; period/date cells are text and not traced.")
        OUT[-1]["status"] = "TEXT_OR_COUNT_VERIFIED" if OUT[-1]["status"] == "TRACED" else OUT[-1]["status"]


# ====================================================================== Table 4
def t_feature_groups():
    import yaml
    t = "tab:feature_groups"
    p = yaml.safe_load((ROOT / PARAMS).read_text())

    def find(o):
        if isinstance(o, dict):
            if "predictor" in o and isinstance(o["predictor"], dict) and "all" in o["predictor"]:
                return o["predictor"]
            for v in o.values():
                r = find(v)
                if r:
                    return r
        return None
    pr = find(p)
    allp, cat = pr["all"], pr["categorical"]
    groups = {"Assessor/property": [x for x in allp if x.startswith(("meta_", "char_", "other_"))],
              "Location": [x for x in allp if x.startswith("loc_")],
              "Proximity": [x for x in allp if x.startswith("prox_")],
              "ACS": [x for x in allp if x.startswith("acs5_")],
              "Time": [x for x in allp if x.startswith("time_")],
              "Parcel-shape": [x for x in allp if x.startswith("shp_")]}
    lbrec = json.loads((ROOT / LBREC).read_text())
    params_sha_match = lbrec.get("sha256", {}).get("params.yaml") == sha(PARAMS) if isinstance(lbrec, dict) else None
    if params_sha_match is None:
        s = json.dumps(lbrec)
        params_sha_match = sha(PARAMS) in s
    shanote = (f"params.yaml sha256 {'MATCHES' if params_sha_match else 'does NOT match'} the sha recorded in "
               f"{LBREC} (95 raw predictors, 23 categorical).")
    for r in body_rows(t)[1:]:
        key = next((k for k in groups if r[0].startswith(k)), None)
        if key is not None:
            raw, sel = len(groups[key]), f"len(model.predictor.all with prefix for {key})"
            note = ("Assessor/property = meta_ (3) + char_ (26) + other_tax_bill_rate (1): grouping inferred from "
                    "prefixes, not from a stored group map. " if key == "Assessor/property" else
                    "Group inferred from column-name prefix. ") + shanote
        else:
            rec(t, r[0], "Count", r[1], raw=float(len(allp)), rel=PARAMS, selector="len(model.predictor.all)",
                transform="count", note=shanote)
            OUT[-1]["status"] = "TEXT_OR_COUNT_VERIFIED" if OUT[-1]["status"] == "TRACED" else OUT[-1]["status"]
            rec(t, r[0], "Examples (categorical count)", r[2], raw=float(len(cat)), rel=PARAMS,
                selector="len(model.predictor.categorical)", transform="count", note=shanote)
            OUT[-1]["status"] = "TEXT_OR_COUNT_VERIFIED" if OUT[-1]["status"] == "TRACED" else OUT[-1]["status"]
            continue
        rec(t, r[0], "Count", r[1], raw=float(raw), rel=PARAMS, selector=sel, transform="count", note=note)
        OUT[-1]["status"] = "TEXT_OR_COUNT_VERIFIED" if OUT[-1]["status"] == "TRACED" else OUT[-1]["status"]


# ====================================================================== Table 5
def t_path_anchor_frozen():
    t = "tab:path_anchor_frozen"
    dm = csv(DECADE_MAP)
    nominal = {str(int(x)) if float(x).is_integer() else str(x): float(y)
               for x, y in zip(dm.nominal_rho, dm.tested_rho)}
    cols = [("R2_price", 2), ("MAE_price", 3), ("COD", 4), ("PRD", 5), ("PRB", 6), ("VEI", 7), ("MKI", 8)]
    rows = [r for r in body_rows(t) if r[0] in ("Linear regression", "Ordinary LightGBM", "Custom-objective (any)",
                                                "Direct", "Surrogate")]
    assert len(rows) == 26, len(rows)
    for i, r in enumerate(rows):
        ev = "heldout" if i < 13 else "forward_2025"
        if r[0] == "Linear regression":
            fam, rho, rl = "Linear", None, "Linear regression"
        elif r[0] == "Ordinary LightGBM":
            fam, rho, rl = "LightGBM", None, "Ordinary LightGBM"
        elif r[0].startswith("Custom"):
            fam, rho, rl = "Direct", 0.0, "Custom-objective rho=0"
        else:
            nom = r[1].replace("$", "").strip()
            fam, rho, rl = r[0], nominal[nom], f"{r[0]} rho~{nom}"
        for metric, ci in cols:
            raw = pv(fam, rho, metric, ev)
            rec(t, f"{ev} | {rl}", metric, r[ci], raw=raw, rel=PATH_TABLE + (";" + DECADE_MAP if rho else ""),
                selector=f"family={fam};rho={rho!r};col={metric}__{ev}",
                note=("COD stored in percent in the path table. " if metric == "COD" else "") +
                     (f"Nominal rho mapped to tested grid rho via decade_anchor_mapping.csv. " if rho else "") +
                     ("Custom-objective rho=0: Direct and Surrogate rho=0 rows are identical in the path table."
                      if rho == 0.0 else ""))


# ====================================================================== Table 6
T6M = ["R2_price", "MAE_price", "RMSE_log", "COD", "PRD", "PRB", "VEI", "MKI", "Delta_NL"]


def t_cv_selected_comparison():
    t = "tab:cv_selected_comparison"
    rows = [r for r in body_rows(t) if len(r) == 10 and numbers(r[1]) and r[0] != "Metric"]
    assert len(rows) == 18, len(rows)
    cfgs = [(2, "D1.677"), (4, "D2.223"), (6, "S0.409"), (8, "S0.954")]
    for i, r in enumerate(rows):
        ev = "heldout" if i < 9 else "forward_2025"
        metric = T6M[i % 9]
        m0 = pv("Direct", 0.0, metric, ev)
        rec(t, f"{ev} | {metric}", "rho=0", r[1], raw=m0, rel=PATH_TABLE,
            selector=f"family=Direct;rho=0;col={metric}__{ev}")
        for ci, key in cfgs:
            fam, rho = RHO[key]
            m = pv(fam, rho, metric, ev)
            rec(t, f"{ev} | {metric}", f"{fam} rho={rho:.3f}", r[ci], raw=m, rel=PATH_TABLE,
                selector=f"family={fam};rho={rho!r};col={metric}__{ev}")
            rec(t, f"{ev} | {metric}", f"{fam} rho={rho:.3f} Improve.", r[ci + 1], raw=m, rel=PATH_TABLE,
                selector=f"family={fam};rho={rho!r} vs family=Direct;rho=0;col={metric}__{ev}",
                transform=IMP_TXT[metric], fn=(lambda x, m0_=m0, mt=metric: imp(mt, m0_, x)))


# ====================================================================== Table 7
T7M = ["R2_price", "MAE_price", "COD", "PRD", "PRB", "VEI", "MKI", "Delta_NL"]


def t_joint_posthoc_comparison():
    t = "tab:joint_posthoc_comparison"
    rows = [r for r in body_rows(t) if len(r) == 9 and numbers(r[1]) and "shortstack" not in "".join(r)]
    assert len(rows) == 22, len(rows)
    mb = csv(MB)
    it = csv(INTERIM)
    bpost = 1.0273156195762976

    def src(model, ev, metric):
        if model == "Baseline":
            return pv("Direct", 0.0, metric, ev), PATH_TABLE, f"family=Direct;rho=0;col={metric}__{ev}"
        if model == "Direct":
            return pv(*RHO["D1.677"], metric, ev), PATH_TABLE, f"family=Direct;rho=1.6768;col={metric}__{ev}"
        if model == "Surrogate":
            return pv(*RHO["S0.954"], metric, ev), PATH_TABLE, f"family=Surrogate;rho=0.9541;col={metric}__{ev}"
        if model == "Post-hoc":
            r = one(mb, family="C-posthoc", j=2, evaluation=ev)
            return float(r[metric]), MB, f"family=C-posthoc;j=2;b={r.b!r};evaluation={ev};col={metric}"
        fam = "Direct" if model.startswith("Direct") else "Surrogate"
        r = one(it, family=fam, b=bpost, sample=ev)
        return float(r[metric]), INTERIM, f"family={fam};rho={r.rho!r};b={bpost!r};sample={ev};col={metric}"
    i, panel, model = 0, -1, None
    for r in rows:
        if r[0] == "Baseline":
            panel += 1
        ev = ("heldout", "forward_2025")[panel]
        if r[0]:
            model = r[0]
            for k, metric in enumerate(T7M, start=1):
                raw, rel, sel = src(model, ev, metric)
                rec(t, f"{ev} | {model}", metric, r[k], raw=raw, rel=rel, selector=sel)
        else:
            for k, metric in enumerate(T7M, start=1):
                raw, rel, sel = src(model, ev, metric)
                m0 = pv("Direct", 0.0, metric, ev)
                if metric == "R2_price":
                    fn, tr = (lambda x, m0_=m0: 100 * (x - m0_)), "100*(R2-R2_0) percentage points"
                else:
                    fn, tr = (lambda x, m0_=m0, mt=metric: imp(mt, m0_, x)), IMP_TXT[metric]
                rec(t, f"{ev} | {model} (change)", metric, r[k], raw=raw, rel=rel + ";" + PATH_TABLE,
                    selector=sel + f" vs path family=Direct;rho=0;col={metric}__{ev}", transform=tr, fn=fn)


# ====================================================================== Table 8
def ext_changes():
    d = csv(P0CH)
    mc = one(csv(MARI), anchor="corrected_1.576")
    d = d[d.county_key != "cook"].copy()
    for c in ("dev_pct", "slope_red_pct", "absPRB_red_pct", "dR2P", "RMSE_chg_pct", "dVEI", "dDNL"):
        d.loc[(d.county_key == "maricopa") & (d.method == "direct"), c] = float(mc[c])
    d.loc[(d.county_key == "maricopa") & (d.method == "direct"), "setting"] = float(mc["setting"])
    return d


def t_external_summary():
    t = "tab:external_summary"
    d = ext_changes()
    cols = [("absPRB_red_pct", 1), ("dR2P", 2), ("RMSE_chg_pct", 3), ("dDNL", 4)]
    meth = {"Direct": "direct", "Surrogate": "surrogate", "Post-hoc (reference)": "posthoc"}
    for r in body_rows(t)[1:]:
        m = meth[r[0]]
        x = d[d.method == m]
        assert len(x) == 8
        for c, ci in cols:
            for k, (stat, f) in enumerate((("median", "median"), ("min", "min"), ("max", "max"))):
                raw = float(getattr(x[c], f)())
                rel = P0CH + (";" + MARI if m == "direct" else "")
                rec(t, r[0], f"{c} {stat}", r[ci], k=k, raw=raw, rel=rel,
                    selector=f"method={m};county_key!=cook (8 counties);col={c}",
                    transform=f"{stat} over the 8 external counties",
                    note=("Maricopa Direct taken from maricopa_direct_change.csv anchor=corrected_1.576 "
                          "(the p0_changes.csv row is the superseded 1.347 anchor). " if m == "direct" else ""),
                    unit="%" if c in ("absPRB_red_pct", "RMSE_chg_pct") else "plain")


# ====================================================================== Table 9
def t_rho_zero_control():
    t = "tab:rho_zero_control"
    zc, qc = csv(ZC), csv(ZQC)
    for r in body_rows(t)[1:]:
        ev = "heldout" if r[0] == "Held-out" else "forward_2025"
        cell = "A" if r[1].startswith("Ordinary") else "C"
        z = one(zc, cell_id=cell, evaluation=ev)
        for ci, metric in ((2, "R2_price"), (3, "RMSE_log"), (4, "beta_log")):
            rec(t, f"{r[0]} | {r[1]}", metric, r[ci], raw=float(z[metric]), rel=ZC,
                selector=f"cell_id={cell};evaluation={ev};col={metric}",
                note="" if cell == "A" else ("Cell C = custom-objective rho=0 origin; Direct and Surrogate rho=0 "
                                             "share it (regions_selections.json: 'Direct and Surrogate rho=0 "
                                             "predictions are identical')." if "Surrogate" in r[1] else
                                             "Cell C = custom-objective rho=0 origin."))
        if cell == "C":
            q = one(qc, cell_id="A<->C", eval_name=ev)
            for ci, metric in ((5, "mean_abs_delta_log"), (6, "max_abs_delta_log")):
                rec(t, f"{r[0]} | {r[1]}", metric, r[ci], raw=float(q[metric]), rel=ZQC,
                    selector=f"cell_id=A<->C;eval_name={ev};col={metric}",
                    note=("Artifact records only A<->C (ordinary LightGBM vs custom rho=0 origin); the Surrogate "
                          "row reuses it on the stated identity of the rho=0 fits." if "Surrogate" in r[1] else ""))


# ====================================================================== Table 10
def t_ccao_baseline_complementary():
    t = "tab:ccao_baseline_complementary"
    d = csv(LB2)
    ms = [("median_ratio", 1, None), ("mean_ratio", 1, None), ("weighted_mean_ratio", 1, None), ("COD", 1, None),
          ("COV", 100, "x100 (fraction->percent)"), ("beta_log", 1, None), ("Delta_NL", 1, None),
          ("dCor_e_y", 1, None)]
    rows = [r for r in body_rows(t) if numbers(r[1]) and len(r) == 5 and "multicolumn" not in r[1]]
    assert len(rows) == 8
    cols = [("heldout", "Linear"), ("heldout", "LightGBM"), ("forward_2025", "Linear"), ("forward_2025", "LightGBM")]
    for (metric, mult, tr), r in zip(ms, rows):
        for ci, (ev, model) in enumerate(cols, start=1):
            m = d[(d.evaluation == ev) & d.model.str.contains("linear" if model == "Linear" else "LightGBM")]
            rec(t, rowlabel(r[0]), f"{ev} {model}", r[ci], raw=float(m.iloc[0][metric]), rel=LB2,
                selector=f"evaluation={ev};model~{model};col={metric}", transform=tr or "identity",
                fn=(lambda x, m_=mult: x * m_))


# ====================================================================== Table 11
def t_fold_structure():
    t = "tab:fold_structure"
    osa, zc = csv(OSA), csv(ZC)
    for r in body_rows(t)[1:]:
        k = int(r[0])
        a = one(osa, block_id=f"fold_{k}_train")
        rec(t, f"fold {k}", "n_train", r[2], raw=float(a.n_T), rel=OSA, selector=f"block_id=fold_{k}_train;col=n_T",
            transform="count", note="Window dates are text and not traced.")
        OUT[-1]["status"] = "TEXT_OR_COUNT_VERIFIED" if OUT[-1]["status"] == "TRACED" else OUT[-1]["status"]
        z = one(zc, cell_id="A", evaluation=f"fold_{k}")
        rec(t, f"fold {k}", "n_val", r[3], raw=float(z.n), rel=ZC, selector=f"cell_id=A;evaluation=fold_{k};col=n",
            transform="count")
        OUT[-1]["status"] = "TEXT_OR_COUNT_VERIFIED" if OUT[-1]["status"] == "TRACED" else OUT[-1]["status"]


# ====================================================================== Table 12
def t_candidate_region_rule():
    t = "tab:candidate_region_rule"
    reg = json.loads((ROOT / REGJSON).read_text())["regions_v2_1"]
    lofo = csv(LOFO)
    sr = csv(SURRREG).iloc[0]
    rows = {r[0]: r for r in body_rows(t)}
    for ci, fam in ((1, "Direct"), (2, "Surrogate")):
        g = reg[fam]
        cell = rows["Reported region"][ci]
        for k, (key, tr) in enumerate((("rho_activity", "identity"), ("rho_guardrail", "identity"),
                                       ("index_activity", "identity"), ("index_guardrail", "identity"),
                                       ("n_tested_points_inside", "identity"))):
            rec(t, "Reported region", f"{fam} {key}", cell, k=k, raw=float(g[key]), rel=REGJSON,
                selector=f"regions_v2_1.{fam}.{key}")
        lf = lofo[lofo.family == fam]
        cell = rows["LOFO activity onset"][ci]
        ia = lf.index_activity.astype(int)
        full = g["index_activity"]
        vals = [(0, ia.min(), "min index_activity over 7 LOFO paths"),
                (1, ia.max(), "max index_activity over 7 LOFO paths"),
                (2, int((ia == full).sum()), f"count of LOFO paths with index_activity == {full}"),
                (4, full, "full-data index_activity")]
        for k, raw, tr in vals:
            rec(t, "LOFO activity onset", f"{fam} token{k}", cell, k=k, raw=float(raw), rel=LOFO + ";" + REGJSON,
                selector=f"family={fam};col=index_activity", transform=tr)
        cell = rows["LOFO upper guardrail"][ci]
        col = "index_predictive_bend" if fam == "Direct" else "index_nl_caution"
        iv = lf[col].dropna().astype(int)
        for k, raw, tr in ((0, iv.min(), f"min {col} over LOFO paths"), (1, iv.max(), f"max {col} over LOFO paths"),
                           (2, len(iv), f"number of LOFO paths with {col} detected")):
            rec(t, "LOFO upper guardrail", f"{fam} token{k}", cell, k=k, raw=float(raw), rel=LOFO,
                selector=f"family={fam};col={col}", transform=tr,
                note="Denominator 7 (= number of folds) not traced separately.")
    cell = rows["Binding upper event"][2]
    rec(t, "Binding upper event", "Surrogate predictive bend", cell, k=0, raw=float(sr.rho_predictive_bend),
        rel=SURRREG, selector="col=rho_predictive_bend")
    rec(t, "Binding upper event", "Surrogate harm cluster", cell, k=1, raw=float(sr.rho_predictive_harm_guardrail),
        rel=SURRREG, selector="col=rho_predictive_harm_guardrail")


# ====================================================================== Table 13
def t_candidate_region_points():
    t = "tab:candidate_region_points"
    d = csv(BANDPTS)
    ms = ["R2_price", "MAE_price", "RMSE_log", "PRB", "VEI", "Beta_log", "median_ratio", "COD", "Delta_NL", "dCor"]
    rows = [r for r in body_rows(t) if len(r) == 6 and numbers(r[1])]
    assert len(rows) == 10
    for metric, r in zip(ms, rows):
        dd = one(d, family="Direct", measure=metric)
        rec(t, metric, "rho=0 CV", r[1], raw=float(dd.rho0_cv), rel=BANDPTS, selector=f"family=Direct;measure={metric};col=rho0_cv",
            note="rho0_cv is the shared custom-objective rho=0 CV (D1) value." +
                 (" Matches path-table/matched_beta CV_mean Delta_NL for rho=0 (note a)." if metric == "Delta_NL" else ""))
        for ci, fam in ((2, "Direct"), (3, "Surrogate")):
            x = one(d, family=fam, measure=metric)
            for k, c in ((0, "cv_min"), (1, "cv_max")):
                rec(t, metric, f"{fam} CV range {c}", r[ci], k=k, raw=float(x[c]), rel=BANDPTS,
                    selector=f"family={fam};measure={metric};col={c}")
        for ci, fam in ((4, "Direct"), (5, "Surrogate")):
            x = one(d, family=fam, measure=metric)
            for k, c in ((0, "n_cv"), (1, "n_heldout"), (2, "n_2025")):
                rec(t, metric, f"{fam} points improving {c}", r[ci], k=k, raw=float(x[c]), rel=BANDPTS,
                    selector=f"family={fam};measure={metric};col={c}", transform="count of band points")


# ====================================================================== Table 14
def t_cv_selection_rules():
    t = "tab:cv_selection_rules"
    jt = csv(JSEL)
    jt = jt[jt.family == jt.base]
    cons = csv(CONS)
    spec = ["ConsMin-lex25 tau2 nl5"] * 2 + ["Nash tau2 nl5"] * 2 + ["ConsMax tau5 nl1"] * 2 + \
           ["ConsMax tau10 nl1"] * 2
    rows = [r for r in body_rows(t) if len(r) > 1 and r[1] in ("Direct", "Surrogate")]
    assert len(rows) == 8
    for r, rule in zip(rows, spec):
        fam = r[1]
        j = one(jt, family=fam, rule=rule)
        lab = f"{rule} | {fam}"
        sel = f"base=family={fam};rule={rule}"
        rec(t, lab, "rho", r[2], raw=float(j.coord), rel=JSEL, selector=sel + ";col=coord")
        rec(t, lab, "|PRB| red CV", r[3], k=0, raw=float(j.cv_prb_red), rel=JSEL, selector=sel + ";col=cv_prb_red",
            transform="x100", fn=lambda x: 100 * x, unit="%")
        rec(t, lab, "|PRB| red 2025", r[3], k=1, raw=float(j.forward_2025_prb_red), rel=JSEL,
            selector=sel + ";col=forward_2025_prb_red", transform="x100", fn=lambda x: 100 * x, unit="%")
        rec(t, lab, "Largest CV cost", r[4], raw=float(j.cv_worst_rel), rel=JSEL, selector=sel + ";col=cv_worst_rel",
            transform="x100", fn=lambda x: 100 * x, unit="%")
        rec(t, lab, "LOFO same", r[5], k=0, raw=float(j.lofo_same), rel=JSEL, selector=sel + ";col=lofo_same",
            transform="count")
        rec(t, lab, "LOFO within 1", r[5], k=2, raw=float(j.lofo_w1), rel=JSEL, selector=sel + ";col=lofo_w1",
            transform="count")
        if rule.startswith("ConsMin"):
            c = cons[(cons.family == fam) & (cons.cand == "band") & (cons.pred == "P4") & (cons["eq"] == "PRB")
                     & (cons["mode"] == "min") & ((cons.theta - 0.25).abs() < 1e-12) & ((cons.tau - 0.02).abs() < 1e-12)]
            c = c.iloc[0]
            rec(t, lab, "Boot +-1", r[6], raw=float(c.boot_w1), rel=CONS,
                selector=f"family={fam};cand=band;pred=P4;eq=PRB;mode=min;theta=0.25;tau=0.02;col=boot_w1",
                note="Constrained rows use the B=499/500 run in results/ccao_cons.csv (as in build_v37.py); "
                     f"coord there = {c.sel_coord!r}.")
        else:
            rec(t, lab, "Boot +-1", r[6], raw=float(j.boot_w1), rel=JSEL, selector=sel + ";col=boot_w1",
                note="Rounded half-up in v1 (build_v37.py).")


# ====================================================================== Table 15
def t_cv_selection_ci():
    t = "tab:cv_selection_ci"
    d = csv(DEVBP)
    pick = {"Direct": "CMIN25band_t2", "Surrogate": "NSQband"}
    ms = ["R2_price", "MAE_price", "MAPE", "RMSE_log", "COD", "PRD", "PRB", "VEI", "MKI", "Beta_log", "Delta_NL",
          "median_ratio", "depth"]
    rows = [r for r in body_rows(t) if len(r) == 5 and numbers(r[1]) and r[0] != "Measure"]
    assert len(rows) == 13, len(rows)
    for m, r in zip(ms, rows):
        for ci, fam in ((1, "Direct"), (3, "Surrogate")):
            x = one(d, unit="ccao", family=fam, label=pick[fam], metric=m)
            den = 1 - x.cv_ref if m == "R2_price" else abs(x.cv_ref - 1) if m in ("PRD", "MKI", "median_ratio") \
                else abs(x.cv_ref)
            sel = f"unit=ccao;family={fam};label={pick[fam]};metric={m}"
            rec(t, m, f"{fam} change", r[ci], raw=float(x.rel), rel=DEVBP, selector=sel + ";col=rel",
                transform="x100", fn=lambda v: 100 * v, unit="%",
                note=f"pick coord={x.coord!r}")
            for k, c in ((0, "ci05"), (1, "ci95")):
                rec(t, m, f"{fam} 90% interval {c}", r[ci + 1], k=k, raw=float(x[c]), rel=DEVBP,
                    selector=sel + f";col={c}", transform=f"100*{c}/den, den={'1-cv_ref' if m == 'R2_price' else '|cv_ref-1|' if m in ('PRD', 'MKI', 'median_ratio') else '|cv_ref|'}",
                    fn=(lambda v, den_=den: 100 * v / den_), unit="%")


# ====================================================================== Table 16
def t_centered_spread():
    t = "tab:centered_spread"
    d = csv(CSP)
    cols = [("b", 1), ("R2_price", 2), ("MAE_price", 3), ("RMSE_log", 4), ("COD", 5), ("PRD", 6), ("MKI", 7),
            ("VEI", 8), ("beta_log", 9), ("Delta_NL", 10), ("dCor_e_y", 11)]
    rows = [r for r in body_rows(t) if len(r) == 12 and numbers(r[1])]
    assert len(rows) == 12
    panels = [("C", "heldout"), ("C", "forward_2025"), ("A", "heldout")]
    for i, r in enumerate(rows):
        ref, ev = panels[i // 4]
        anchor = {"$b=1$ (no rescaling)": "b_1", "D1 root": f"b_zero_cvmean_{ref}",
                  "D2 root": f"b_zero_pooled_oof_{ref}", "$b_{\\max}$": "b_max"}[r[0]]
        x = d[(d.reference == ref) & (d.evaluation == ev) & (d.special_anchors == anchor)]
        assert len(x) == 1, (ref, ev, anchor, len(x))
        x = x.iloc[0]
        for metric, ci in cols:
            rec(t, f"{ref} {ev} | {r[0]}", metric, r[ci], raw=float(x[metric]), rel=CSP,
                selector=f"reference={ref};evaluation={ev};special_anchors={anchor};col={metric}")


# ====================================================================== Table 17
def t_matched_beta():
    t = "tab:matched_beta"
    d = csv(MB)
    rows = body_rows(t)
    pa = [r for r in rows if len(r) == 6 and r[0].isdigit()]
    pb = [r for r in rows if len(r) == 8 and r[1] in ("Direct", "Surrogate", "C-posthoc")]
    assert len(pa) == 6 and len(pb) == 18
    for r in pa:
        j = int(r[0])
        x = one(d, j=j, family="Direct", evaluation="heldout")
        rec(t, f"A j={j}", "Target beta_log (D1)", r[1], raw=float(x.target), rel=MB,
            selector=f"j={j};family=Direct;col=target")
        for ci, fam, col in ((2, "Direct", "rho"), (3, "Surrogate", "rho"), (4, "C-posthoc", "b"), (5, "A-posthoc", "b")):
            x = one(d, j=j, family=fam, evaluation="heldout")
            rec(t, f"A j={j}", f"{fam} {col}", r[ci], raw=None if pd.isna(x[col]) else float(x[col]), rel=MB,
                selector=f"j={j};family={fam};col={col}")
    cols = [("R2_price", 2), ("MAE_price", 3), ("RMSE_log", 4), ("COD", 5), ("Delta_NL", 6), ("dCor_e_y", 7)]
    j = None
    for r in pb:
        if r[0]:
            j = int(r[0])
        x = one(d, j=j, family=r[1], evaluation="heldout")
        for metric, ci in cols:
            rec(t, f"B j={j} | {r[1]}", metric, r[ci], raw=float(x[metric]), rel=MB,
                selector=f"j={j};family={r[1]};evaluation=heldout;col={metric}")


# ====================================================================== Table 18
def t_matched_beta_ext():
    t = "tab:matched_beta_ext"
    d = csv(MBX)
    cols = [("R2_price", 5), ("MAE_price", 6), ("RMSE_log", 7), ("COD", 8), ("Delta_NL", 9), ("dCor_e_y", 10)]
    tgt = None
    for r in body_rows(t)[1:]:
        if r[0]:
            tgt = float(numbers(r[0])[0][1])
            x = one(d, target=tgt, family=r[1], evaluation="heldout")
            rec(t, f"target={r[0]}", "Target beta_log (D1)", r[0], raw=float(x.target), rel=MBX,
                selector=f"target={tgt};col=target")
        fam = r[1]
        x = one(d, target=tgt, family=fam, evaluation="heldout")
        lab = f"target={tgt} | {fam}"
        sel = f"target={tgt};family={fam};evaluation=heldout"
        if numbers(r[2]):
            col = "rho" if fam == "Surrogate" else "b"
            rec(t, lab, "Configuration", r[2], raw=float(x[col]), rel=MBX, selector=sel + f";col={col}")
        if numbers(r[4]):
            rec(t, lab, "Max attained beta_log", r[4], raw=float(x.achieved_dev_beta), rel=MBX,
                selector=sel + ";attained=False;col=achieved_dev_beta")
        for metric, ci in cols:
            if numbers(r[ci]):
                rec(t, lab, metric, r[ci], raw=float(x[metric]), rel=MBX, selector=sel + f";col={metric}")


# ====================================================================== Table 19
def t_smearing_matched_beta():
    t = "tab:smearing_matched_beta"
    d = csv(SMINV)
    key = {"Direct": "fit:LGBCovPenalty:3edb8b904025b2c0", "Surrogate": "fit:LGBSmoothPenalty:668324412c04438f",
           "C-posthoc": "posthoc:C:b=1.0691861972161865"}
    for r in body_rows(t)[1:]:
        k = key[r[0]]
        a = one(d, realization_key=k, evaluation="heldout", metric="R2_price")
        b = one(d, realization_key=k, evaluation="heldout", metric="MAE_price")
        sel = f"realization_key={k};evaluation=heldout"
        rec(t, r[0], "s", r[1], raw=float(a.s), rel=SMINV, selector=sel + ";col=s",
            note="Matched-beta j=5 configuration (Direct rho=86.851, Surrogate rho=2.560, C-posthoc b=1.069186).")
        rec(t, r[0], "R2_P base", r[2], raw=float(a.baseline), rel=SMINV, selector=sel + ";metric=R2_price;col=baseline")
        rec(t, r[0], "R2_P smeared", r[3], raw=float(a.smeared), rel=SMINV, selector=sel + ";metric=R2_price;col=smeared")
        rec(t, r[0], "MAE base", r[4], raw=float(b.baseline), rel=SMINV, selector=sel + ";metric=MAE_price;col=baseline")
        rec(t, r[0], "MAE smeared", r[5], raw=float(b.smeared), rel=SMINV, selector=sel + ";metric=MAE_price;col=smeared")


# ====================================================================== Table 20
def t_level_cv_selected():
    t = "tab:level_cv_selected"
    lvl, oos = csv(LVL), csv(OOS)
    cfg = {"$\\rho=0$": ("rho0", "C0", "C0"), "Direct $\\rho=1.677$": ("D1.677", "D_1.677", "D_1.67683"),
           "Direct $\\rho=2.223$": ("D2.223", None, None), "Surrogate $\\rho=0.409$": ("S0.409", None, None),
           "Surrogate $\\rho=0.954$": ("S0.954", "S_0.954", "S_0.954095")}
    log = (ROOT / LOG37).read_text()
    for r in body_rows(t)[1:]:
        if r[0] not in cfg:
            continue
        key, role, cid = cfg[r[0]]
        fam, rho = RHO[key]
        for ci, ev in ((2, "heldout"), (5, "forward_2025")):
            rec(t, r[0], f"{ev} Direct exp.", r[ci], raw=pv(fam, rho, "R2_price", ev), rel=PATH_TABLE,
                selector=f"family={fam};rho={rho!r};col=R2_price__{ev}")
        if role is None:
            in_log = r[0].replace("$", "") and (" & ".join(c.strip() for c in r) in log)
            for ci, col in ((1, "c_med"), (3, "heldout Median"), (4, "heldout Smeared"), (6, "forward_2025 Median"),
                            (7, "forward_2025 Smeared")):
                rec(t, r[0], col, r[ci], raw=None, rel=LOG37 if in_log else "",
                    selector="v37 generator stdout, LEVEL ROWS block" if in_log else "",
                    note=("ROUNDED_LOG_MATCH: the identical rounded row appears in the generator stdout log "
                          "table7_four_picks_output.txt (table7_four_picks.py, computed from row-level "
                          "selection_study_v1/ccao/data_*.npz, not read here); no unrounded aggregate artifact "
                          "found." if in_log else "No aggregate artifact found."))
            continue
        lo = one(lvl, role=role)
        rec(t, r[0], "c_med", r[1], raw=float(lo.c_med), rel=LVL, selector=f"role={role};col=c_med")
        for ci, ev, col in ((3, "heldout", "median__R2_price"), (4, "heldout", "smear__R2_price"),
                            (6, "forward_2025", "median__R2_price"), (7, "forward_2025", "smear__R2_price")):
            o = one(oos, config_id=cid, evaluation=ev)
            rec(t, r[0], f"{ev} {col}", r[ci], raw=float(o[col]), rel=OOS,
                selector=f"config_id={cid};evaluation={ev};col={col}",
                note="final_publication_closure output (not in the brief's list of sources; located via "
                     "table7_four_picks.py docstring).")


# ====================================================================== Table 21
def t_townships():
    t = "tab:townships"
    v2 = pd.read_csv(ROOT / TWN2, header=[0, 1, 2], index_col=0)
    v1 = csv(TWN1)
    name = {"$\\rho=0$ fit": "ρ=0 fit", "Direct, $\\rho=1.677$": "Direct ρ=1.677",
            "Surrogate, $\\rho=0.954$": "Surrogate ρ=0.954",
            "Surrogate, $\\rho=0.954$ + post-hoc": "Surrogate ρ=0.954 + post-hoc"}
    rows = [r for r in body_rows(t) if r[0] in name]
    assert len(rows) == 8
    stats = ["Gradient", "Cheapest 5", "Priciest 5", "SD"]
    for i, r in enumerate(rows):
        ev = "heldout" if i < 4 else "forward_2025"
        cfg = name[r[0]]
        for b, kind in enumerate(("mean", "median")):
            for s_i, st in enumerate(stats):
                ci = 1 + 4 * b + s_i
                raw = float(v2.loc[cfg, (kind, st, ev)])
                rec(t, f"{ev} | {cfg}", f"{kind} {st}", r[ci], raw=raw, rel=TWN2,
                    selector=f"index={cfg};columns=({kind},{st},{ev})", unit="pp" if st != "SD" else "pp",
                    note="Artifact stored with float_format %.6g.")
        x = one(v1, Configuration=cfg)
        rec(t, f"{ev} | {cfg}", "MAPE", r[9], raw=float(x[f"median_area_mean_abs_pct|{ev}"]), rel=TWN1,
            selector=f"Configuration={cfg};col=median_area_mean_abs_pct|{ev}", unit="%")


# ====================================================================== Table 22
CKEY = {"Wayne": "wayne", "Philadelphia": "philadelphia", "St.": "st_louis_county", "Allegheny": "allegheny",
        "Maricopa": "maricopa", "King": "king", "Miami": "miami_dade", "Middlesex": "middlesex", "Cook": "cook"}


def ckey(s):
    return next(v for k, v in CKEY.items() if s.startswith(k))


def t_external_baselines():
    t = "tab:external_baselines"
    f, p = csv(FBS), csv(PHF)
    for r in body_rows(t)[1:]:
        c = ckey(r[0])
        x = one(f, county_key=c, family="direct", role="baseline_rho0")
        n = one(p, county_key=c)
        rec(t, r[0], "2025 sales", r[1], raw=float(n.n_2025), rel=PHF, selector=f"county_key={c};col=n_2025",
            transform="count")
        OUT[-1]["status"] = "TEXT_OR_COUNT_VERIFIED" if OUT[-1]["status"] == "TRACED" else OUT[-1]["status"]
        for ci, col in ((2, "PRB_2025"), (3, "beta_log_2025"), (4, "R2_price_2025"), (5, "RMSE_log_2025"),
                        (6, "VEI_2025")):
            rec(t, r[0], col, r[ci], raw=float(x[col]), rel=FBS,
                selector=f"county_key={c};family=direct;role=baseline_rho0;col={col}",
                unit="%" if col == "VEI_2025" else "plain",
                note="Direct-family rho=0 fit (the Surrogate-family rho=0 row differs slightly, e.g. Wayne VEI "
                     "-34.34); cross-check: same R2/PRB in posthoc_forward_2025.csv *_rho0.")


# ====================================================================== Table 23
def t_external_full():
    t = "tab:external_full"
    d = csv(P0CH)
    mc = one(csv(MARI), anchor="corrected_1.576")
    cols = [("dev_pct", 3), ("slope_red_pct", 4), ("absPRB_red_pct", 5), ("dR2P", 6), ("RMSE_chg_pct", 7),
            ("dVEI", 8), ("dDNL", 9)]
    county = None
    for r in body_rows(t):
        if len(r) != 10 or r[1] not in ("Direct", "Surrogate", "Post-hoc"):
            continue
        if r[0]:
            county = ckey(r[0])
        meth = r[1].lower().replace("-", "")
        x = one(d, county_key=county, method=meth)
        rel, sel0 = P0CH, f"county_key={county};method={meth}"
        note = ""
        if county == "maricopa" and meth == "direct":
            x, rel, sel0 = mc, MARI, "anchor=corrected_1.576"
            note = "Corrected Maricopa Direct anchor (v41 fix); p0_changes.csv still holds the superseded 1.347 row."
        rec(t, f"{r[0] or county} | {r[1]}", "Setting", r[2], raw=float(x.setting), rel=rel, selector=sel0 + ";col=setting",
            note=note)
        for col, ci in cols:
            rec(t, f"{r[0] or county} | {r[1]}", col, r[ci], raw=float(x[col]), rel=rel, selector=sel0 + f";col={col}",
                unit="%" if col in ("dev_pct", "slope_red_pct", "absPRB_red_pct", "RMSE_chg_pct") else
                ("pp" if col == "dVEI" else "plain"), note=note)


# ====================================================================== Table 24
def t_external_selected_full():
    t = "tab:external_selected_full"
    d = csv(EXTSEL)
    county = fam = None
    for r in body_rows(t):
        if len(r) < 5:
            continue
        if r[0]:
            county = ckey(r[0])
        if r[1]:
            fam = r[1]
        rule = r[3]
        x = one(d, unit=county, family=fam, rule=rule)
        lab = f"{county} | {fam} | {rule}"
        sel = f"unit={county};family={fam};rule={rule}"
        if r[2]:
            rec(t, lab, "Band lo", r[2], k=0, raw=float(x.band_lo), rel=EXTSEL, selector=sel + ";col=band_lo")
            rec(t, lab, "Band hi", r[2], k=1, raw=float(x.band_hi), rel=EXTSEL, selector=sel + ";col=band_hi")
        if "abstain" in r[4]:
            assert bool(x.abstain), lab
            continue
        for col, ci in (("rho", 4), ("R2", 5), ("PRB", 6), ("dR2", 7), ("prb_red", 8), ("rmse_chg", 9), ("dNL", 10)):
            rec(t, lab, col, r[ci], raw=float(x[col]), rel=EXTSEL, selector=sel + f";col={col}",
                unit="%" if col in ("prb_red", "rmse_chg") else "plain")


FUNCS = [t_assessment_metrics_summary, t_ccao_baseline_results, t_ccao_samples, t_feature_groups,
         t_path_anchor_frozen, t_cv_selected_comparison, t_joint_posthoc_comparison, t_external_summary,
         t_rho_zero_control, t_ccao_baseline_complementary, t_fold_structure, t_candidate_region_rule,
         t_candidate_region_points, t_cv_selection_rules, t_cv_selection_ci, t_centered_spread, t_matched_beta,
         t_matched_beta_ext, t_smearing_matched_beta, t_level_cv_selected, t_townships, t_external_baselines,
         t_external_full, t_external_selected_full]

MAIN_SOURCE = {
    "tab:assessment_metrics_summary": "none (normative reference constants)",
    "tab:ccao_baseline_results": LB1, "tab:ccao_samples": LB1, "tab:feature_groups": PARAMS,
    "tab:path_anchor_frozen": PATH_TABLE, "tab:cv_selected_comparison": PATH_TABLE,
    "tab:joint_posthoc_comparison": PATH_TABLE + ";" + MB + ";" + INTERIM, "tab:external_summary": P0CH + ";" + MARI,
    "tab:rho_zero_control": ZC + ";" + ZQC, "tab:ccao_baseline_complementary": LB2,
    "tab:fold_structure": OSA + ";" + ZC, "tab:candidate_region_rule": REGJSON + ";" + LOFO + ";" + SURRREG,
    "tab:candidate_region_points": BANDPTS, "tab:cv_selection_rules": JSEL + ";" + CONS,
    "tab:cv_selection_ci": DEVBP, "tab:centered_spread": CSP, "tab:matched_beta": MB, "tab:matched_beta_ext": MBX,
    "tab:smearing_matched_beta": SMINV, "tab:level_cv_selected": PATH_TABLE + ";" + LVL + ";" + OOS,
    "tab:townships": TWN2 + ";" + TWN1, "tab:external_baselines": FBS + ";" + PHF,
    "tab:external_full": P0CH + ";" + MARI, "tab:external_selected_full": EXTSEL,
}


def main() -> int:
    for f in FUNCS:
        f()
    df = pd.DataFrame(OUT)
    df.to_csv(HERE / "v1_table_cell_trace.csv", index=False)
    rows = []
    for lab, n in sorted(TABLE_NUMBER.items(), key=lambda kv: kv[1]):
        x = df[df.table_label == lab]
        num = x[x.status != "NOT_ARTIFACT_DERIVED"]
        rows.append(dict(table_number_in_v1=n, table_label=lab, n_numeric_cells=len(num),
                         traced=int((num.status == "TRACED").sum()),
                         count_verified=int((num.status == "TEXT_OR_COUNT_VERIFIED").sum()),
                         ambiguous=int((num.status == "AMBIGUOUS").sum()),
                         untraced=int((num.status == "UNTRACED").sum()),
                         disagrees=int((num.status == "DISAGREES").sum()),
                         not_artifact_derived=int((x.status == "NOT_ARTIFACT_DERIVED").sum()),
                         main_source=MAIN_SOURCE[lab]))
    s = pd.DataFrame(rows)
    s.to_csv(HERE / "v1_table_trace_summary.csv", index=False)
    print(s.drop(columns="main_source").to_string(index=False))
    print(df.status.value_counts().to_string())
    bad = df[df.status.isin(["DISAGREES", "UNTRACED", "AMBIGUOUS"])]
    if len(bad):
        print(bad[["table_number_in_v1", "row", "col", "displayed", "status", "raw_value", "note"]].to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
