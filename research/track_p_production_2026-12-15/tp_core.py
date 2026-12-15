"""Track P core computations (pure functions of arrays; no private-file IO).

- C maps fitted on C rows only, with the C-only target (1-r) beta_native,C.
- Exact positive affine rematch on M to (1-r) beta_native,M; every failure becomes a failed candidate.
- V metrics (closure.metrics with the approved R7 VEI), displacement, complexity.
- Analysis A / B through closure.select_v; per r, per slope tolerance; B also pooled over fractions.
- Frozen-map application used identically by selection (M, V) and evaluation (M, V, E).
- E metrics and a paired cluster bootstrap that reproduces closure.paired_cluster exactly and adds
  95% intervals and percentile-bootstrap p-values.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np
import pandas as pd

from tp_freeze import HELPERS, Refused

if HELPERS not in sys.path:
    sys.path.insert(0, HELPERS)
import closure as CL  # noqa: E402
from score_maps import ScoreMap, fit_score_map  # noqa: E402
from track_p import match  # noqa: E402
from vei_approved import vei as VEI  # noqa: E402

A_FAMILIES = ("affine", "quad_mono", "quad_free", "hinge_mono", "hinge_free", "isotonic", "wiso", "resid_score",
              "resid_features", "custom_zero", "direct", "surrogate")
SCORE_ONLY_A3 = ("quad_mono", "quad_free", "hinge_mono", "hinge_free", "isotonic", "resid_score")
TRAINED_A_FAMILY = {"custom_zero": "custom_zero", "direct": "direct", "surrogate": "surrogate"}  # direct_strong: B only
VARIANTS = (("mono", True), ("free", False))
METRIC_KEYS = ("rmse", "mse", "beta", "prb", "vei", "cod", "median_ratio")


class CandidateFailure(Exception):
    pass


def _fit_errors():
    """Numerical fit failures that become failed candidates (never abort the run)."""
    import lightgbm as lgb
    return (CandidateFailure, ValueError, RuntimeError, ArithmeticError, lgb.basic.LightGBMError)


def _delta_nl_fn():
    src = open(os.path.join(HELPERS, "delta_nl_and_quadratic_check.py")).read()
    src = src[:src.index("ROOT, TASK, OUT")] + "\n" + src[src.index("_FOLD_CACHE = {}"):src.index("def first_order")]
    ns = {}
    exec(compile(src, "delta_nl_and_quadratic_check.py[slice]", "exec"), ns)  # canonical estimator, as the old runner did
    return ns["delta_nl"]


DELTA_NL = _delta_nl_fn()


# ------------------------------------------------------------------ ids
def rid(r):
    return f"r={r!r}"


def task_id(t, fam, rho):
    return f"task={t:02d}|{fam}|rho={float(rho)!r}"


# ------------------------------------------------------------------ maps
def observed_categories(series):
    """Vocabulary observed in these rows only. Dictionary-typed parquet columns arrive as pandas categoricals
    whose category set spans the whole extract (E included), so unused categories are removed explicitly."""
    if isinstance(series.dtype, pd.CategoricalDtype):
        return series.cat.remove_unused_categories().cat.categories.tolist()
    return pd.Categorical(series).categories.tolist()


def score_map_spec(sm):
    return dict(type="score_map", kind=sm.kind, center=float(sm.center), scale=float(sm.scale),
                knots=np.asarray(sm.knots, float).tolist(), limits=[float(sm.limits[0]), float(sm.limits[1])],
                qmean=np.asarray(sm.qmean, float).tolist(), qcoef=np.asarray(sm.qcoef, float).tolist(),
                qscale=np.asarray(sm.qscale, float).tolist(), a=float(sm.a), b=float(sm.b),
                theta=np.asarray(sm.theta, float).tolist())


def score_map_from_spec(spec):
    return ScoreMap(spec["kind"], spec["center"], spec["scale"], np.asarray(spec["knots"], float),
                    (spec["limits"][0], spec["limits"][1]), np.asarray(spec["qmean"], float),
                    np.asarray(spec["qcoef"], float), np.asarray(spec["qscale"], float), spec["a"], spec["b"],
                    np.asarray(spec["theta"], float), {})


def resid_frame(name, s0, X, spec):
    """Inputs for the residual learners. Category vocabulary is the frozen C-only vocabulary; unseen -> NaN."""
    if name == "resid_score":
        return pd.DataFrame({"s": np.asarray(s0, float)})
    if X is None:
        raise Refused("resid_features requires predictor features (ORIG_ROOT)")
    F = X[spec["predictors"]].copy().reset_index(drop=True)
    for col, cats in spec["cat_vocab"].items():
        F[col] = pd.Categorical(F[col], categories=cats)
    F["s"] = np.asarray(s0, float)
    return F


class Runtime:
    """Reconstructs frozen map objects once and applies them."""

    def __init__(self, maps):
        self.maps = maps
        self._obj = {}

    def _get(self, key):
        if key not in self._obj:
            spec = self.maps[key]
            if spec["type"] == "score_map":
                self._obj[key] = score_map_from_spec(spec)
            elif spec["type"] == "lgbm":
                import lightgbm as lgb
                self._obj[key] = lgb.Booster(model_str=spec["model_str"])
            else:
                self._obj[key] = None
        return self._obj[key]

    def predict(self, key, s0, X):
        spec = self.maps[key]
        if spec["type"] == "score_map":
            return self._get(key).predict(s0)
        if spec["type"] == "isotonic":
            return np.interp(np.clip(s0, spec["xmin"], spec["xmax"]), np.asarray(spec["X"], float), np.asarray(spec["Y"], float))
        if spec["type"] == "lgbm":
            F = resid_frame(spec["name"], s0, X, spec)
            return np.asarray(s0, float) + np.asarray(self._get(key).predict(F), float)
        raise Refused(f"unknown map type {spec['type']}")


def apply_post(post, h):
    k = post["kind"]
    if k == "none":
        return np.asarray(h, float)
    if k == "shift":
        return np.asarray(h, float) + post["c"]
    if k == "affine":
        return post["a"] + post["b"] * np.asarray(h, float)
    raise Refused(f"unknown post map {k}")


def source_values(cand, scores, rt, X, cache):
    src = cand["source"]
    if src["kind"] == "task":
        return scores[src["task"]]
    key = src["map"]
    if key not in cache:
        cache[key] = rt.predict(key, scores[0], X)
    return cache[key]


# ------------------------------------------------------------------ fitting (C only) and rematch (M)
def rematch(y_M, h_M, beta_star, tol):
    h_M = np.asarray(h_M, float)
    if not np.isfinite(h_M).all():
        raise CandidateFailure("nonfinite_score_on_M")
    try:
        a, b = match(y_M, h_M, beta_star)
    except ValueError as exc:
        raise CandidateFailure(f"rematch_failed: {exc}") from None
    if not (math.isfinite(a) and math.isfinite(b) and b > 0):
        raise CandidateFailure("rematch_nonpositive_factor")
    g = a + b * h_M
    mean_err = abs(float(g.mean() - y_M.mean()))
    slope_err = abs(CL.slope(y_M, g) - beta_star)
    if not (mean_err <= tol and slope_err <= tol):
        raise CandidateFailure(f"rematch_tolerance: mean_err={mean_err:.3e} slope_err={slope_err:.3e} > {tol}")
    return dict(kind="affine", a=float(a), b=float(b)), dict(M_mean_err=mean_err, M_slope_err=slope_err, b=float(b))


def fit_isotonic(s_C, y_C, w=None):
    from sklearn.isotonic import IsotonicRegression
    iso = IsotonicRegression(out_of_bounds="clip", increasing=True).fit(s_C, y_C, sample_weight=w)
    spec = dict(type="isotonic", X=np.asarray(iso.X_thresholds_, float).tolist(), Y=np.asarray(iso.y_thresholds_, float).tolist(),
                xmin=float(iso.X_min_), xmax=float(iso.X_max_))
    mine = np.interp(np.clip(s_C, spec["xmin"], spec["xmax"]), np.asarray(spec["X"]), np.asarray(spec["Y"]))
    if np.max(np.abs(mine - iso.predict(s_C))) > 1e-10:
        raise CandidateFailure("isotonic_reconstruction_mismatch")
    if np.any(np.diff(spec["Y"]) < 0):
        raise CandidateFailure("isotonic_not_monotone")
    return spec, dict(n_thresholds=len(spec["X"]), monotone=True)


def fit_resid(name, y_C, s_C, X_C, predictors, cat_cols, params, seed):
    import lightgbm as lgb
    spec = dict(type="lgbm", name=name, predictors=list(predictors) if name == "resid_features" else [],
                cat_vocab={} if name == "resid_score" else
                {c: observed_categories(X_C[c]) for c in cat_cols})
    F = resid_frame(name, s_C, X_C, spec)
    mdl = lgb.LGBMRegressor(**params, random_state=int(seed)).fit(F, np.asarray(y_C, float) - np.asarray(s_C, float))
    spec["model_str"] = mdl.booster_.model_to_string()
    spec["columns"] = list(F.columns)
    re = lgb.Booster(model_str=spec["model_str"])
    if np.max(np.abs(np.asarray(re.predict(F)) - np.asarray(mdl.predict(F)))) > 1e-12:
        raise CandidateFailure("lgbm_reconstruction_mismatch")
    return spec, dict(n_trees=int(mdl.booster_.num_trees()), n_features=int(F.shape[1]))


def _monotone_grid_ok(sm, lo, hi):
    grid = np.linspace(lo, hi, 4001)
    return float(np.min(np.diff(sm.predict(grid))))


def build_candidates(y, blk, scores, X, P, tasks, seed, predictors, cat_cols):
    """y, blk, scores[t], X: aligned work rows (C, M and V only; no T, no E).
    Returns (cands, maps, info). Fitting uses only C rows; rematch only M rows."""
    y = np.asarray(y, float)
    C, M = blk == "C", blk == "M"
    s0 = np.asarray(scores[0], float)
    yC, sC, yM = y[C], s0[C], y[M]
    XC = None if X is None else X[C].reset_index(drop=True)
    beta_C = CL.slope(yC, sC)
    beta_M = CL.slope(yM, s0[M])
    tol = P["match_tol"]
    maps, cands = {}, []
    dom = (float(s0.min()), float(s0.max()))

    def add(cid, **kw):
        c = dict(id=cid, r=None, task=None, rho=None, map=None, status="ok", reason=None, audit={}, operational=True)
        c.update(kw)
        c["mechanism"] = c["family"] in A_FAMILIES and c["form"] in ("rematched", "affine")
        cands.append(c)
        return c

    add("native", form="native", family="native", complexity=0, task=0, rho=0.0, source=dict(kind="task", task=0), post=dict(kind="none"))
    add("mean_only", form="level", family="mean_only", complexity=1, task=0, rho=0.0, source=dict(kind="task", task=0),
        post=dict(kind="shift", c=float(yM.mean() - s0[M].mean())))
    for t in range(1, len(tasks)):
        fam, rho = tasks[t]
        f = np.asarray(scores[t], float)
        base = task_id(t, fam, rho)
        add(base + "|native", form="native", family=f"{fam}:native", complexity=0, task=t, rho=rho,
            source=dict(kind="task", task=t), post=dict(kind="none"))
        c = add(base + "|level", form="level", family=f"{fam}:level", complexity=1, task=t, rho=rho,
                source=dict(kind="task", task=t), post=dict(kind="none"))
        if np.isfinite(f[M]).all():
            c["post"] = dict(kind="shift", c=float(yM.mean() - f[M].mean()))
        else:
            c.update(status="failed", reason="nonfinite_score_on_M")

    # ---- r-independent C maps: isotonic, weighted isotonic (Surrogate weights), residual learners
    rind = [("isotonic", "isotonic", 3, None), *[(f"wiso|rho={rho!r}", "wiso", 3, rho) for rho in P["surrogate"]],
            ("resid_score", "resid_score", 4, None), ("resid_features", "resid_features", 4, None)]
    map_fail = {}
    for key, fam, cx, rho in rind:
        try:
            if fam == "isotonic":
                spec, aud = fit_isotonic(sC, yC)
            elif fam == "wiso":
                w = 1.0 + rho * (yC - yC.mean()) ** 2         # Surrogate training weight, C sample mean
                spec, aud = fit_isotonic(sC, yC, w)
            else:
                spec, aud = fit_resid(fam, yC, sC, XC, predictors, cat_cols, P["resid_params"], seed)
            maps[key] = spec
        except _fit_errors() as exc:
            map_fail[key], aud = f"map_fit_failed: {exc}", {}
        c = add(f"{key}|raw", form="raw", family=f"{fam}:raw", complexity=cx, rho=rho, map=key,
                source=dict(kind="map", map=key), post=dict(kind="none"), audit=aud)
        if key in map_fail:
            c.update(status="failed", reason=map_fail[key])

    # ---- per target fraction
    beta_star = {}
    for r in P["fractions"]:
        bC, bM = (1 - r) * beta_C, (1 - r) * beta_M
        beta_star[r] = dict(beta_target_C=bC, beta_star_M=bM)
        R = rid(r)
        add(f"{R}|affine", r=r, form="affine", family="affine", complexity=2, task=0, rho=0.0,
            source=dict(kind="task", task=0), post=None)
        for kind, grid in (("quad", [(None, lam) for lam in P["lambdas"]]),
                           ("hinge", [(k, lam) for k in P["knots"] for lam in P["lambdas"]])):
            for vname, mono in VARIANTS:
                for k, lam in grid:
                    key = f"{R}|{kind}|{vname}" + (f"|k={k}" if k is not None else "") + f"|lam={lam!r}"
                    fam = f"{kind}_{vname}"
                    aud, fail = {}, None
                    try:
                        sm = fit_score_map(yC, sC, bC, kind="quadratic" if kind == "quad" else "hinge",
                                           knot_count=k if k is not None else 5, lam=lam, monotone=mono)
                        maps[key] = score_map_spec(sm)
                        if np.max(np.abs(score_map_from_spec(maps[key]).predict(s0) - sm.predict(s0))) != 0:
                            raise CandidateFailure("score_map_reconstruction_mismatch")
                        a = sm.audit
                        aud = dict(monotone_constraint=mono, min_derivative_C_segments=a["min_derivative"],
                                   kkt_stationarity=a["kkt_stationarity"], kkt_complementarity=a["kkt_complementarity"],
                                   realized_beta_C=a["realized_beta"], target_beta_C=a["target_beta"],
                                   mean_error_C=a["mean_error"], condition=a["condition"], rank=a["rank"],
                                   min_diff_on_work_domain_grid=_monotone_grid_ok(sm, *dom))
                        if mono and aud["min_diff_on_work_domain_grid"] < -1e-8:
                            del maps[key]
                            raise CandidateFailure("monotonicity_audit_failed_on_domain")
                    except _fit_errors() as exc:
                        fail = f"map_fit_failed: {exc}"
                    for form in ("raw", "rematched"):
                        c = add(f"{key}|{form}", r=r, form=form, family=fam + (":raw" if form == "raw" else ""), complexity=3,
                                map=key, source=dict(kind="map", map=key), post=dict(kind="none") if form == "raw" else None,
                                audit=dict(aud))
                        if fail:
                            c.update(status="failed", reason=fail, post=None)
        for key, fam, cx, rho in rind:
            c = add(f"{R}|{key}|rematched", r=r, form="rematched", family=fam, complexity=cx, rho=rho, map=key,
                    source=dict(kind="map", map=key), post=None)
            if key in map_fail:
                c.update(status="failed", reason=map_fail[key])
        for t in range(1, len(tasks)):
            fam, rho = tasks[t]
            add(f"{R}|{task_id(t, fam, rho)}|rematched", r=r, form="rematched",
                family=TRAINED_A_FAMILY.get(fam, f"{fam}:rematched"), complexity=2, task=t, rho=rho,
                source=dict(kind="task", task=t), post=None)

    # ---- M rematch for every pending affine post map (fits use M rows only)
    rt, cache = Runtime(maps), {}
    for c in cands:
        if c["status"] != "ok" or c["post"] is not None:
            continue
        try:
            h = source_values(c, scores, rt, X, cache)
            post, aud = rematch(yM, np.asarray(h)[M], beta_star[c["r"]]["beta_star_M"], tol)
            c["post"] = post
            c["audit"].update(aud)
        except CandidateFailure as exc:
            c.update(status="failed", reason=str(exc))
    info = dict(beta_native_C=beta_C, beta_native_M=beta_M, beta_star=beta_star, work_score_domain=list(dom))
    return cands, maps, info


# ------------------------------------------------------------------ V metrics
def candidate_values(cands, scores, maps, X, rows):
    """g for every ok candidate on the selected rows (boolean mask). Failed candidates -> None."""
    rt, cache, out = Runtime(maps), {}, {}
    for c in cands:
        if c["status"] != "ok":
            out[c["id"]] = None
            continue
        h = source_values(c, scores, rt, X, cache)
        out[c["id"]] = apply_post(c["post"], np.asarray(h)[rows])
    return out


def v_metrics(y_V, g_V, s0_V):
    if g_V is None:
        return None, "failed_before_V"
    if not np.isfinite(g_V).all():
        return None, "nonfinite_V"
    try:
        m = CL.metrics(y_V, g_V, VEI)
    except ValueError as exc:
        return None, f"V_metric_failure: {exc}"
    m = {k: m[k] for k in METRIC_KEYS + ("vei_status",)}
    m["displacement"] = float(np.sqrt(np.mean((g_V - s0_V) ** 2)))
    return m, None


# ------------------------------------------------------------------ selection
def _select_rows(ledger):
    rows = []
    for c in ledger:
        r = dict(id=c["id"], family=c["family"], mechanism=c["mechanism"], operational=c["operational"],
                 complexity=c["complexity"])
        if c["status"] == "ok" and c.get("V"):
            r.update({k: c["V"][k] for k in ("rmse", "beta", "prb", "vei", "cod", "median_ratio", "displacement")})
        else:
            r["failed"] = c["reason"] or "failed"
        rows.append(r)
    return rows


def _call_select(rows, affine_id, target, tau, P):
    return CL.select_v(rows, native_id="native", affine_id=affine_id, target_beta=target, tau=tau, budget=P["budget"],
                       prb=P["prb"], vei=P["vei"], cod_cap=P["cod_cap"], level=P["level"])


def _b_summary(res):
    op = res["operational"]
    return dict(selected=op["selected"], n_eligible=op["eligible"],
                status="feasible" if op["selected"] is not None else "infeasible_native_fallback",
                fallback=op["fallback"], fallback_label=None if op["fallback"] is None else
                "native reported as V-infeasible fallback (not a feasible selection)")


def select_all(ledger, info, P):
    """Analysis A per r x tau, Analysis B per r and pooled. Returns (selection, eligibility per candidate)."""
    by_r = {}
    for c in ledger:
        by_r.setdefault(c["r"], []).append(c)
    native = next(c for c in ledger if c["id"] == "native")
    if native["status"] != "ok" or not native.get("V"):
        raise Refused("native candidate invalid on V; the run cannot be selected")
    elig, out = {}, dict(per_r={}, B_pooled=None)
    for r in P["fractions"]:
        R = rid(r)
        pool = by_r.get(None, []) + by_r.get(r, [])
        rows = _select_rows(pool)
        aff = next(c for c in pool if c["id"] == f"{R}|affine")
        target = info["beta_star"][r]["beta_star_M"]
        rec = dict(beta_star_M=target, beta_target_C=info["beta_star"][r]["beta_target_C"], affine_id=aff["id"], A={})
        aff_ok = aff["status"] == "ok" and aff.get("V") is not None
        if aff_ok:
            drift = aff["V"]["beta"] - target
            rec.update(affine_V_beta=aff["V"]["beta"], affine_target_drift=drift,
                       target_transfer_failed=bool(abs(drift) > P["transfer_tol"]))
        else:
            rec.update(affine_V_beta=None, affine_target_drift=None, target_transfer_failed=None,
                       affine_reference_failed=aff["reason"])
        for tau in (P["tau"], P["tau_sens"]):
            if aff_ok:
                res = _call_select(rows, aff["id"], target, tau, P)
                fams = {}
                for fam in A_FAMILIES:
                    m = res["mechanism"].get(fam)
                    if m is None:
                        raise Refused(f"Analysis A family {fam} has no rematched candidate")
                    n_c = sum(1 for x in pool if x["family"] == fam and x["mechanism"])
                    fams[fam] = dict(selected=m["selected"], n_eligible=m["eligible"], n_candidates=n_c,
                                     status="selected" if m["selected"] is not None else "infeasible",
                                     reference_if_infeasible=None if m["selected"] is not None else
                                     dict(id=aff["id"], label="affine reference reported separately; not a family success"))
                extra = sorted(set(res["mechanism"]) - set(A_FAMILIES))
                if extra:
                    raise Refused(f"unexpected Analysis A families {extra}")
                rec["A"][repr(tau)] = dict(tau=tau, families=fams, target_transfer_failed_at_tau=res["target_transfer_failed"])
            else:
                res = _call_select(rows, "native", target, tau, P)   # B only; A undefined without the affine reference
                rec["A"][repr(tau)] = dict(tau=tau, families=None, status="affine_reference_failed")
            own = {x["id"] for x in by_r.get(r, [])}
            for a in res["audit"]:
                e = elig.setdefault(a["id"], {})
                if aff_ok and (a["id"] in own or r == P["primary_r"]):
                    e[f"A_tau={tau!r}"] = dict(eligible=a["A"], reasons=a["A_reasons"])
                if tau == P["tau"]:
                    e[f"B_{R}"] = dict(eligible=a["B"], reasons=a["B_reasons"])
            if tau == P["tau"]:
                rec["B"] = _b_summary(res)
        out["per_r"][R] = rec
    rows_all = _select_rows(ledger)
    prim_aff = f"{rid(P['primary_r'])}|affine"
    aff = next(c for c in ledger if c["id"] == prim_aff)
    res = _call_select(rows_all, prim_aff if aff["status"] == "ok" else "native",
                       info["beta_star"][P["primary_r"]]["beta_star_M"], P["tau"], P)
    out["B_pooled"] = _b_summary(res)
    for a in res["audit"]:
        elig.setdefault(a["id"], {})["B_pooled"] = dict(eligible=a["B"], reasons=a["B_reasons"])
    return out, elig


# ------------------------------------------------------------------ E metrics and inference
def e_metrics(y, g, s0):
    m = CL.metrics(y, g, VEI)
    P_, A_ = np.exp(y), np.exp(g)
    v = VEI(P_, A_, method="R7")
    ratio = A_ / P_
    out = {k: m[k] for k in METRIC_KEYS}
    out.update(mean_e=float(np.mean(g - y)), vei_lo=v["lo"], vei_hi=v["hi"], vei_status=v["status"],
               vei_point_check=v["point"], prd=float(ratio.mean() / (A_.sum() / P_.sum())),
               displacement=float(np.sqrt(np.mean((g - s0) ** 2))))
    d = DELTA_NL(np.arange(len(y)), y, g)
    out.update(delta_nl=float(d["Delta_NL"]), delta_nl_raw=float(d["Delta_NL_raw"]), G=float(d["G"]))
    try:
        out["direction"] = CL.direction_diagnostics(y, g)
    except ValueError as exc:
        out["direction"] = dict(error=str(exc))
    return out


NAMES = ["mse_diff", "relative_rmse", "beta_diff", "abs_prb_diff", "abs_vei_diff_pp", "cod_diff_pp"]


def paired_cluster_ext(y, candidate, reference, cluster, *, reps=999, seed=2025):
    """closure.paired_cluster, same draws and same 90% intervals, plus 95% two-sided intervals and
    percentile-bootstrap two-sided p-values. Any failed replicate raises (never silently dropped)."""
    y, c = CL.arrays(y, candidate)
    _, r = CL.arrays(y, reference)
    cluster = np.asarray(cluster)
    if cluster.shape != y.shape or reps < 1:
        raise ValueError("invalid clusters or reps")
    _, inv = np.unique(cluster, return_inverse=True)
    K = int(inv.max() + 1)
    if K < 2:
        raise ValueError("need >=2 clusters")
    order = np.argsort(inv, kind="stable")
    groups = np.split(order, np.cumsum(np.bincount(inv))[:-1])
    rng = np.random.default_rng(seed)

    def difference(idx):
        a, b = CL.metrics(y[idx], c[idx], VEI), CL.metrics(y[idx], r[idx], VEI)
        return np.array([a["mse"] - b["mse"], a["rmse"] / b["rmse"] - 1, a["beta"] - b["beta"], abs(a["prb"]) - abs(b["prb"]),
                         abs(a["vei"]) - abs(b["vei"]), a["cod"] - b["cod"]])

    point = difference(np.arange(len(y)))
    samples, failures = [], 0
    for _ in range(reps):
        idx = np.concatenate([groups[j] for j in rng.integers(K, size=K)])
        try:
            samples.append(difference(idx))
        except ValueError:
            failures += 1
    if failures:
        raise ValueError(f"{failures} invalid bootstrap replicates; investigate, do not silently drop")
    S = np.asarray(samples)
    lo, hi = np.quantile(S, [.05, .95], axis=0)
    hi95 = np.quantile(S, .95, axis=0)
    lo2, hi2 = np.quantile(S, [.025, .975], axis=0)
    p = np.minimum(1.0, 2 * np.minimum((1 + (S <= 0).sum(0)) / (reps + 1), (1 + (S >= 0).sum(0)) / (reps + 1)))
    return dict(clusters=K, reps=reps, n_valid_reps=int(len(S)), seed=seed, largest_cluster=int(max(map(len, groups))),
                intervals={k: dict(point=float(pt), lo90=float(a), hi90=float(b), upper_one_sided95=float(u), lo95=float(a2),
                                   hi95=float(b2), p_two_sided=float(pp))
                           for k, pt, a, b, u, a2, b2, pp in zip(NAMES, point, lo, hi, hi95, lo2, hi2, p)})


def holm(pvals):
    p = np.asarray(pvals, float)
    order = np.argsort(p, kind="stable")
    m = len(p)
    adj = np.empty(m)
    run = 0.0
    for i, j in enumerate(order):
        run = max(run, min(1.0, (m - i) * p[j]))
        adj[j] = run
    return adj.tolist()


def classify(lo90, hi90, margin):
    if -margin <= lo90 and hi90 <= margin:
        return "equivalent_90pct_CI_within_margin"
    if hi90 < -margin or lo90 > margin:
        return "different_90pct_CI_outside_margin"
    return "inconclusive"
