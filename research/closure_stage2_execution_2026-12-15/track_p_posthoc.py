#!/usr/bin/env python3
"""Track P post-hoc stage for one origin (compact bank). Consumes the PRIVATE outputs of track_p_fit.py;
writes AGGREGATE tables only.

Blocks: C fits score maps; M sets the common target and freezes exact positive affine rematching; V selects
within each family (stage II track_p.select_mechanism); E is evaluated only after every selection is frozen.
Families:
  native, mean_only (M mean), affine (M mean + slope target),
  quad_map / hinge_map (C-fitted monotone moment-neutral maps of the native score, then M rematch),
  isotonic (C-fitted isotonic regression of y on the native score, clipped tails, then M rematch),
  resid_score / resid_features (C-fitted LightGBM on y - s with inputs [s] vs [s + the 95 v1 predictors],
    IDENTICAL configuration: 7 leaves, 100 rounds, learning rate 0.05, >= 200 rows per leaf, seed 2025,
    then M rematch) -- features joined by the private stable key (requires --orig-root),
  custom_zero, direct_*, surrogate_*: native / level (M mean) / rematched (M mean + slope) forms.
Target: beta* = (1 - r) * beta_native,M with r = protocol primary_target_fraction.

QC gates (fail closed): identical stable keys and outcomes across tasks; M matching exact (<= 1e-9);
C moment constraints and monotonicity from score_maps audit; selection computed before any E metric.

Usage: python3 -I track_p_posthoc.py PRIVATE_FIT_DIR PROTOCOL_JSON ORIGIN STAGE2_CODE_DIR CANONICAL_RUN_DIR OUT_DIR [ORIGINAL_PROJECT_ROOT]
"""
import glob
import json
import os
import sys

import numpy as np
import pandas as pd

FIT, PROTO, ORIGIN, S2, CAN, OUT = sys.argv[1:7]
ORIG = sys.argv[7] if len(sys.argv) > 7 else None
sys.path.insert(0, S2)
from score_maps import fit_score_map          # noqa: E402
from track_p import match, select_mechanism    # noqa: E402
from vei_approved import vei                   # noqa: E402

sys.argv = ["x", "/nonexistent", "18", "/dev/null"]
NS = {}
src = open(os.path.join(CAN, "delta_nl_and_quadratic_check.py")).read()
src = src[:src.index("ROOT, TASK, OUT")] + "\n" + src[src.index("_FOLD_CACHE = {}"):src.index("def first_order")]
exec(src, NS)
delta_nl = NS["delta_nl"]

proto = json.load(open(PROTO))
metas, preds = [], {}
for d in sorted(glob.glob(os.path.join(FIT, f"origin={ORIGIN}", "task=*"))):
    m = json.load(open(os.path.join(d, "meta.json"))); metas.append(m)
    preds[m["task"]] = pd.read_parquet(os.path.join(d, "predictions.parquet"))
if 0 not in preds:
    sys.exit("REFUSED: native task 0 required")
ref = preds[0]
for t, p in preds.items():                       # lineage gate
    if not (np.array_equal(p.stable_key.to_numpy(), ref.stable_key.to_numpy())
            and np.array_equal(p.y_true_log.to_numpy(), ref.y_true_log.to_numpy())
            and np.array_equal(p.block.to_numpy(), ref.block.to_numpy())):
        sys.exit(f"REFUSED: task {t} misaligned with task 0")
blk = ref.block.to_numpy(); y = ref.y_true_log.to_numpy(float)
I = {b: np.flatnonzero(blk == b) for b in "TCMVE"}


def beta(f, idx):
    yy, ff = y[idx], f[idx]
    return float(np.mean((ff - ff.mean()) * (yy - yy.mean())) / np.var(yy) - 1)


def metrics(f, idx, tag):
    yy, ff = y[idx], f[idx]; e = ff - yy; P, A = np.exp(yy), np.exp(ff); r = A / P; m = np.median(r)
    V = .5 * P + .5 * A / m; x = np.log2(V / np.median(V))
    prb = np.cov(x, (r - m) / m, ddof=1)[0, 1] / np.var(x, ddof=1)
    v = vei(P, A, method="R7")
    d = delta_nl(np.arange(len(yy)), yy, ff)
    return dict(block=tag, n=len(yy), rmse_log=float(np.sqrt(np.mean(e ** 2))), mean_e=float(e.mean()), sd_e=float(e.std()),
                beta=beta(f, idx), prb=float(prb), vei_r7=v["point"], vei_lo=v["lo"], vei_hi=v["hi"], vei_status=v["status"],
                cod=float(100 * np.mean(np.abs(r - m)) / m), median_ratio=float(m), delta_nl=d["Delta_NL"], G=d["G"])


task_name = {m["task"]: (m["family"], m["rho"]) for m in metas}
s0 = preds[0].y_pred_log.to_numpy(float)
beta_star = (1 - float(proto["primary_target_fraction"])) * beta(s0, I["M"])
cands = {}                                      # id -> (family, full prediction vector, info)


def add(cid, fam, f, info):
    cands[cid] = (fam, np.asarray(f, float), info)


def rematch(f):
    a, b = match(y[I["M"]], f[I["M"]], beta_star)
    g = a + b * f
    if abs(beta(g, I["M"]) - beta_star) > 1e-9 or abs(g[I["M"]].mean() - y[I["M"]].mean()) > 1e-9:
        sys.exit("REFUSED: M matching not exact")
    return g, dict(a=a, b=b)


add("native", "native", s0, {})
add("mean_only", "mean_only", s0 + (y[I["M"]].mean() - s0[I["M"]].mean()), {})
g, inf = rematch(s0); add("affine", "affine", g, inf)
for kind, grid in (("quadratic", [dict(lam=l) for l in proto["score_shape_lambdas"]]),
                   ("hinge", [dict(lam=l, knot_count=k) for l in proto["score_shape_lambdas"] for k in proto["hinge_interior_knots"]])):
    for spec in grid:
        cid = f"{kind}_" + "_".join(f"{k}{v}" for k, v in spec.items())
        try:
            sm = fit_score_map(y[I["C"]], s0[I["C"]], beta_star, kind=kind, monotone=True, **spec)
        except (RuntimeError, ValueError) as exc:          # recorded as ineligible, never silently dropped
            add(cid, kind + "_map", np.full_like(y, np.nan), dict(failed=str(exc))); continue
        g, inf = rematch(sm.predict(s0)); inf.update(min_derivative_C=sm.audit["min_derivative"], realized_beta_C=sm.audit["realized_beta"])
        add(cid, kind + "_map", g, inf)
from sklearn.isotonic import IsotonicRegression   # noqa: E402
iso = IsotonicRegression(out_of_bounds="clip").fit(s0[I["C"]], y[I["C"]])
g, inf = rematch(iso.predict(s0)); add("isotonic", "isotonic", g, inf)
if ORIG is not None:                              # feature-aware vs score-only residual learners, same capacity
    import copy, lightgbm as lgb                   # noqa: E401
    sys.path[:0] = [ORIG, os.path.join(ORIG, "analysis/p0_major_revision_validation/code")]
    cwd = os.getcwd(); os.chdir(ORIG)
    import p0_common as P0                         # noqa: E402
    from run_temporal_cv import _load_and_split_data  # noqa: E402
    pp = copy.deepcopy(P0.load_params()); ids = ["meta_sale_document_num"]
    pp["model"]["predictor"]["all"] = list(pp["model"]["predictor"]["all"]) + ids
    tv, te, asm, pcols, ccols = _load_and_split_data(data_path=str(P0.DATA_PATH), params=pp, target_column=P0.TARGET_COL,
        date_column=P0.DATE_COL, assessment_year=2025, heldout_test_mode="pre_assessment_tail", sample_frac=None,
        sample_seed=2025, universe_start="2016-01-01", pre_assessment_end="2024-12-31")
    os.chdir(cwd)
    feats = pd.concat([tv, te, asm], ignore_index=True)
    feats = feats.set_index(feats["meta_sale_document_num"].astype(str)).loc[ref.stable_key.to_numpy()]
    if not np.allclose(np.log(feats[P0.TARGET_COL].to_numpy(float)), y, atol=1e-12, rtol=0):
        sys.exit("REFUSED: feature join misaligned with outcomes")
    pcols = [c for c in pcols if c not in ids]
    Xf = feats[pcols].copy()
    for col in [c for c in ccols if c in Xf.columns]:
        Xf[col] = Xf[col].astype("category")
    rp = dict(n_estimators=100, learning_rate=0.05, num_leaves=7, min_child_samples=200, random_state=2025,
              n_jobs=1, verbosity=-1)
    for name, X in (("resid_score", pd.DataFrame({"s": s0}, index=Xf.index)), ("resid_features", Xf.assign(s=s0))):
        mdl = lgb.LGBMRegressor(**rp).fit(X.iloc[I["C"]], (y - s0)[I["C"]])
        g, inf = rematch(s0 + np.asarray(mdl.predict(X), float)); add(name, name, g, inf)
for t, p in preds.items():
    if t == 0:
        continue
    fam, rho = task_name[t]; f = p.y_pred_log.to_numpy(float); base = f"{fam}_{rho:.6g}"
    add(base + "_native", fam + "_native", f, dict(rho=rho))
    add(base + "_level", fam + "_level", f + (y[I["M"]].mean() - f[I["M"]].mean()), dict(rho=rho))
    g, inf = rematch(f); inf["rho"] = rho; add(base + "_rematched", fam + "_rematched", g, inf)

# ---- V selection (no E access) ----
aff_v = float(np.sqrt(np.mean((cands["affine"][1][I["V"]] - y[I["V"]]) ** 2)))
vrows = []
for cid, (fam, f, info) in cands.items():
    ok = np.isfinite(f).all()
    vrows.append(dict(id=cid, family=fam, rmse=float(np.sqrt(np.mean((f[I["V"]] - y[I["V"]]) ** 2))) if ok else np.nan,
                      beta=beta(f, I["V"]) if ok else np.nan, **{k: v for k, v in info.items() if np.isscalar(v)}))
V = pd.DataFrame(vrows)
sel = []
for fam, g in V.groupby("family"):
    rows = [dict(id=r.id, rmse=r.rmse, beta=r.beta) for r in g.itertuples() if np.isfinite(r.rmse)]
    out = select_mechanism(rows, affine_rmse=aff_v, target_beta=beta_star,
                           transfer_tolerance=float(proto["V_transfer_tolerance_beta_proposed"]),
                           rmse_budget=float(proto["V_rmse_budget_vs_affine_proposed"])) if rows else dict(selected=None, fallback=True, eligible=[])
    sel.append(dict(family=fam, selected=out["selected"], fallback=out["fallback"], n_candidates=len(g), n_eligible=len(out["eligible"])))
S = pd.DataFrame(sel)
os.makedirs(OUT, exist_ok=True)
V.to_csv(os.path.join(OUT, f"{ORIGIN}_candidates_V.csv"), index=False)
S.to_csv(os.path.join(OUT, f"{ORIGIN}_selection_V.csv"), index=False)       # frozen before any E metric
json.dump(dict(origin=ORIGIN, beta_star=beta_star, beta_native_M=beta(s0, I["M"]), block_counts={b: int(len(v)) for b, v in I.items()},
               technical_smoke=any(m.get("technical_smoke") for m in metas), tasks=sorted(preds)),
          open(os.path.join(OUT, f"{ORIGIN}_run.json"), "w"), indent=1)

# ---- E evaluation of every candidate (selected ones flagged) ----
selected = set(S.selected.dropna()) | {"native", "mean_only", "affine"}
erows = []
for cid, (fam, f, info) in cands.items():
    if not np.isfinite(f).all():
        continue
    for b in ("V", "E"):
        erows.append(dict(id=cid, family=fam, selected=cid in selected, **metrics(f, I[b], b)))
pd.DataFrame(erows).to_csv(os.path.join(OUT, f"{ORIGIN}_metrics_V_E.csv"), index=False)
print(json.dumps(dict(origin=ORIGIN, n_candidates=len(cands), beta_star=beta_star, selected=S.selected.tolist())))
