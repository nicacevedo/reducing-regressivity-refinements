"""S1 core: symmetric calibration of every core source score (pure functions of arrays; no file IO).

For source task t (score s_t), on work rows C/M/V only:
  affine reference  : positive affine rematch of s_t on M to beta*_M = (1-r) beta_native,M
  26 flexible maps  : fitted on C rows of (y, s_t) with the native-anchored C target (1-r) beta_native,C
                      (quadratic/hinge), isotonic, score-only residual LightGBM; then the same M rematch.
Maps are fitted by exactly the p1 functions (tp_core / score_maps), so for t = 0 they must reproduce p1.
"""
from __future__ import annotations

import numpy as np

from ext_common import TC

FLEX_FAMILIES = ("quad_mono", "quad_free", "hinge_mono", "hinge_free", "isotonic", "resid_score")


def settings(P):
    """26 flexible settings, in a fixed order, with the p1 native map key for each (r=0.25 prefix where p1 uses one)."""
    R = TC.rid(P["primary_r"])
    out = []
    for kind, grid in (("quad", [(None, lam) for lam in P["lambdas"]]),
                       ("hinge", [(k, lam) for k in P["knots"] for lam in P["lambdas"]])):
        for vname, mono in TC.VARIANTS:
            for k, lam in grid:
                tail = f"{kind}|{vname}" + (f"|k={k}" if k is not None else "") + f"|lam={lam!r}"
                out.append(dict(setting=tail, family=f"{kind}_{vname}", kind=kind, mono=mono, k=k, lam=lam,
                                p1_map=f"{R}|{tail}", complexity=3))
    out.append(dict(setting="isotonic", family="isotonic", kind="isotonic", p1_map="isotonic", complexity=3))
    out.append(dict(setting="resid_score", family="resid_score", kind="resid_score", p1_map="resid_score", complexity=4))
    return out


def src_label(t, tasks):
    fam, rho = tasks[t]
    return f"task={t:02d}|{fam}|rho={float(rho)!r}"


def cand_id(t, tasks, setting):
    return f"S1|{src_label(t, tasks)}|{setting}|rematched"


def map_key(t, tasks, setting):
    return f"S1|{src_label(t, tasks)}|{setting}"


def predict_map(spec, s):
    """Apply a frozen map spec to the score array s (resid_score uses only s)."""
    rt = TC.Runtime({"k": spec})
    return rt.predict("k", np.asarray(s, float), None)


def build_source(t, tasks, y, blk, s, P, seed, beta_C_native, beta_M_native):
    """Candidates and maps for one source. y, blk, s: work rows (C, M, V). Returns (cands, maps)."""
    y = np.asarray(y, float)
    s = np.asarray(s, float)
    C, M = blk == "C", blk == "M"
    yC, sC, yM = y[C], s[C], y[M]
    r, tol = P["primary_r"], P["match_tol"]
    bC, bM = (1 - r) * beta_C_native, (1 - r) * beta_M_native
    fam_t, rho_t = tasks[t]
    dom = (float(s.min()), float(s.max()))
    errs = TC._fit_errors()
    cands, maps = [], {}

    def add(setting, family, complexity, key):
        c = dict(id=cand_id(t, tasks, setting), task=t, source_family=fam_t, rho=float(rho_t), setting=setting,
                 family=family, complexity=complexity, map=key, status="ok", reason=None, audit={}, post=None)
        cands.append(c)
        return c

    # affine reference: rematch of the raw source
    c = add("affine", "affine", 2, None)
    if not np.isfinite(s[M]).all():
        c.update(status="failed", reason="nonfinite_score_on_M")
    else:
        try:
            post, aud = TC.rematch(yM, s[M], bM, tol)
            c["post"], c["audit"] = post, aud
        except TC.CandidateFailure as exc:
            c.update(status="failed", reason=str(exc))

    for st in settings(P):
        key = map_key(t, tasks, st["setting"])
        c = add(st["setting"], st["family"], st["complexity"], key)
        try:
            if st["kind"] in ("quad", "hinge"):
                sm = TC.fit_score_map(yC, sC, bC, kind="quadratic" if st["kind"] == "quad" else "hinge",
                                      knot_count=st["k"] if st["k"] is not None else 5, lam=st["lam"], monotone=st["mono"])
                spec = TC.score_map_spec(sm)
                if np.max(np.abs(TC.score_map_from_spec(spec).predict(s) - sm.predict(s))) != 0:
                    raise TC.CandidateFailure("score_map_reconstruction_mismatch")
                a = sm.audit
                aud = dict(monotone_constraint=st["mono"], min_derivative_C_segments=a["min_derivative"],
                           kkt_stationarity=a["kkt_stationarity"], kkt_complementarity=a["kkt_complementarity"],
                           realized_beta_C=a["realized_beta"], target_beta_C=a["target_beta"],
                           mean_error_C=a["mean_error"], condition=a["condition"], rank=a["rank"],
                           min_diff_on_work_domain_grid=TC._monotone_grid_ok(sm, *dom))
                if st["mono"] and aud["min_diff_on_work_domain_grid"] < -1e-8:
                    raise TC.CandidateFailure("monotonicity_audit_failed_on_domain")
            elif st["kind"] == "isotonic":
                spec, aud = TC.fit_isotonic(sC, yC)
            else:
                spec, aud = TC.fit_resid("resid_score", yC, sC, None, [], [], P["resid_params"], seed)
            maps[key] = spec
            c["audit"] = dict(aud)
        except errs as exc:
            c.update(status="failed", reason=f"map_fit_failed: {exc}")
            continue
        try:
            h = predict_map(spec, s)
            post, aud2 = TC.rematch(yM, h[M], bM, tol)
            c["post"] = post
            c["audit"].update(aud2)
        except TC.CandidateFailure as exc:
            c.update(status="failed", reason=str(exc))
    return cands, maps


def candidate_values(c, maps, s):
    """g for one ok candidate on the rows of s."""
    h = np.asarray(s, float) if c["map"] is None else predict_map(maps[c["map"]], s)
    return TC.apply_post(c["post"], h)


def select_per_source(rows_by_task, native_affine_V, P):
    """V-only selection per source among its flexible candidates (exact p1 Analysis A rule, native-affine reference).
    rows_by_task: {t: [candidate dicts with 'V' or failure]}. Returns {t: dict(selected, n_eligible, eligibility)}."""
    tau, budget = P["tau"], P["budget"]
    aV = native_affine_V
    out = {}
    for t, rows in rows_by_task.items():
        elig, audit = [], {}
        for c in rows:
            if c["setting"] == "affine":
                continue
            why = []
            V = c.get("V")
            if c["status"] != "ok" or V is None:
                why.append("invalid")
            else:
                if abs(V["beta"] - aV["beta"]) > tau + 1e-12:
                    why.append("relative_slope")
                if V["rmse"] > aV["rmse"] * (1 + budget) + 1e-12:
                    why.append("rmse_vs_native_affine")
            audit[c["id"]] = dict(eligible=not why, reasons=why)
            if not why:
                elig.append(c)
        best = min(elig, key=lambda c: (c["V"]["rmse"], abs(c["V"]["beta"] - aV["beta"]), c["id"])) if elig else None
        out[t] = dict(selected=None if best is None else best["id"], n_eligible=len(elig),
                      status="selected" if best is not None else "unavailable_no_eligible_flexible_map", eligibility=audit)
    return out
