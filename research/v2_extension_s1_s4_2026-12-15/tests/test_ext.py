#!/usr/bin/env python3
"""Synthetic tests for the v2 extension (no private data). Run:
OMP_NUM_THREADS=1 ~/.conda/envs/fairness_env/bin/python3 -I tests/test_ext.py
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import numpy as np  # noqa: E402

import ext_common as X  # noqa: E402
import s1_core as S1  # noqa: E402
from ext_common import TC  # noqa: E402

CHECKS = []


def check(cond, name):
    CHECKS.append(name)
    if not cond:
        raise AssertionError(name)


def synth(n=6000, seed=0):
    rng = np.random.default_rng(seed)
    x = rng.normal(size=n)
    y = 12 + 0.8 * x + 0.1 * x ** 2 + rng.normal(scale=0.4, size=n)
    s0 = 12 + 0.75 * x + rng.normal(scale=0.05, size=n)
    s1 = s0 + 0.02 * x ** 2
    blk = np.array(["C"] * (n // 3) + ["M"] * (n // 3) + ["V"] * (n - 2 * (n // 3)))
    return y, blk, {0: s0, 1: s1}


def test_shared_draws():
    y = np.array([0., 1., 2., 3., 4., 5., 6.])
    cl = np.array(["a", "a", "b", "c", "c", "c", "d"])
    pred = {"Z_a": y + 2, "Z_f": y + 1, "S_a": y + 3, "S_f": y + 2, "same": y + 1}

    def m(yy, f):
        return {"mse": np.mean((yy - f) ** 2)}

    def c(x):
        R = lambda k: x[k]["mse"]  # noqa: E731
        return {"delta": R("S_f") - R("Z_f"), "interaction": (R("S_a") - R("S_f")) - (R("Z_a") - R("Z_f")),
                "zero": R("Z_f") - R("same")}
    seed = X.bank_seed(20251215, "heldout_primary/2025", "pin")
    a = X.evaluate_shared(y, pred, cl, m, c, 999, seed)
    b = X.evaluate_shared(y, dict(reversed(list(pred.items()))), cl, m, c, 999, seed)
    check(a["draw_hashes"] == b["draw_hashes"] and np.array_equal(a["samples"], b["samples"]), "shared: candidate-order invariance")
    check(np.array_equal(a["samples"], np.tile([3., 2., 0.], (999, 1))), "shared: known interaction and zero contrast")
    p2 = {k: v + np.arange(len(y)) * .13 * (i + 1) for i, (k, v) in enumerate(pred.items())}
    a2 = X.evaluate_shared(y, p2, cl, m, c, 999, seed)
    for (rep, idx), h in zip(X.draw_indices(cl, 999, seed), a2["draw_hashes"]):
        manual = c({k: m(y[idx], v[idx]) for k, v in p2.items()})
        if not (X.idx_hash(idx) == h and np.array_equal(a2["samples"][rep], [manual[k] for k in sorted(manual)])):
            raise AssertionError("shared: direct parity")
    check(True, "shared: replicate-level parity with direct computation and draw fingerprints")
    calls = []

    def spy(yy, ff):
        calls.append((yy.copy(), ff.copy()))
        return m(yy, ff)
    X.evaluate_shared(y, p2, cl, spy, c, 10, seed)
    order = sorted(p2)
    for j, (_, idx) in enumerate(X.draw_indices(cl, 10, seed)):
        for i, k in enumerate(order):
            yy, ff = calls[(j + 1) * len(order) + i]
            if not (np.array_equal(yy, y[idx]) and np.array_equal(ff, p2[k][idx])):
                raise AssertionError("shared: identical rows in every cell")
    check(True, "shared: identical rows in every cell")
    for bad in ({"a": y[:-1]}, {"a": y * np.nan}):
        try:
            X.evaluate_shared(y, bad, cl, m, c, 5, seed)
            raise AssertionError("bad prediction accepted")
        except ValueError:
            pass
    check(True, "shared: invalid predictions refused")
    for bad in (np.array(["a"] * len(y)), np.array([""] * len(y)), np.arange(len(y))):
        try:
            list(X.draw_indices(bad, 5, seed))
            raise AssertionError("bad cluster accepted")
        except ValueError:
            pass
    check(True, "shared: invalid clusters refused")
    try:
        X.evaluate_shared(y, pred, cl, lambda yy, f: {"mse": float("nan")}, c, 5, seed)
        raise AssertionError("invalid metric accepted")
    except ValueError:
        pass
    check(True, "shared: invalid metric refused, never dropped")


def test_parity_with_paired_cluster_ext():
    """Same seed -> the shared routine reproduces tp_core.paired_cluster_ext exactly (all six metrics)."""
    rng = np.random.default_rng(3)
    n = 900
    y = 12 + rng.normal(size=n)
    a = y + rng.normal(scale=.3, size=n)
    b = 0.9 * y + 1.2 + rng.normal(scale=.3, size=n)
    cl = np.array([f"p{i}" for i in rng.integers(0, 300, size=n)])
    ref = TC.paired_cluster_ext(y, a, b, cl, reps=99, seed=77)
    vei = TC.VEI

    def met(yy, f):
        mm = TC.CL.metrics(yy, f, vei)
        return {k: mm[k] for k in ("mse", "rmse", "beta", "prb", "vei", "cod")}

    def con(x):
        A, B = x["a"], x["b"]
        return {"mse_diff": A["mse"] - B["mse"], "relative_rmse": A["rmse"] / B["rmse"] - 1, "beta_diff": A["beta"] - B["beta"],
                "abs_prb_diff": abs(A["prb"]) - abs(B["prb"]), "abs_vei_diff_pp": abs(A["vei"]) - abs(B["vei"]),
                "cod_diff_pp": A["cod"] - B["cod"]}
    out = X.evaluate_shared(y, {"a": a, "b": b}, cl, met, con, 99, 77)
    for k in TC.NAMES:
        for f in ("point", "lo90", "hi90", "lo95", "hi95", "p_two_sided"):
            if out["intervals"][k][f] != ref["intervals"][k][f]:
                raise AssertionError(f"parity mismatch {k} {f}")
    check(True, "parity: shared routine == paired_cluster_ext bitwise with the same seed (6 metrics x 6 fields)")


def test_s1_core():
    proto, psha, P = X.load_original_protocol()
    tasks = X.task_table(P)
    y, blk, sc = synth()
    C, M, V = blk == "C", blk == "M", blk == "V"
    bC, bM = TC.CL.slope(y[C], sc[0][C]), TC.CL.slope(y[M], sc[0][M])
    cands0, maps0 = S1.build_source(0, tasks, y, blk, sc[0], P, 2025, bC, bM)
    check(len(cands0) == 27 and len(S1.settings(P)) == 26, "s1: 26 flexible + affine per source")
    for c in cands0:
        if c["status"] == "ok":
            g = S1.candidate_values(c, maps0, sc[0])
            if not (abs(g[M].mean() - y[M].mean()) <= 1e-9 and abs(TC.CL.slope(y[M], g[M]) - (1 - P["primary_r"]) * bM) <= 1e-9):
                raise AssertionError(f"rematch not exact: {c['id']}")
    check(True, "s1: every ok candidate exactly rematched on M")
    cands1, maps1 = S1.build_source(1, tasks, y, blk, sc[1], P, 2025, bC, bM)
    # maps are refit per source: knots/coefficients differ from native
    k0 = maps0[S1.map_key(0, tasks, "hinge|mono|k=5|lam=0.0")]["knots"]
    k1 = maps1[S1.map_key(1, tasks, "hinge|mono|k=5|lam=0.0")]["knots"]
    check(k0 != k1, "s1: maps refit on each source's own C scores (no coefficient transfer)")
    # selection rule
    for cs, s in ((cands0, sc[0]), (cands1, sc[1])):
        for c in cs:
            if c["status"] == "ok":
                g = S1.candidate_values(c, maps0 if cs is cands0 else maps1, s)
                c["V"], _ = TC.v_metrics(y[V], g[V], sc[0][V])
    naff = next(c for c in cands0 if c["setting"] == "affine")
    sel = S1.select_per_source({0: cands0, 1: cands1}, naff["V"], P)
    for t, cs in ((0, cands0), (1, cands1)):
        el = [c for c in cs if c["setting"] != "affine" and c["status"] == "ok"
              and abs(c["V"]["beta"] - naff["V"]["beta"]) <= P["tau"] + 1e-12 and c["V"]["rmse"] <= naff["V"]["rmse"] * 1.02 + 1e-12]
        best = min(el, key=lambda c: (c["V"]["rmse"], abs(c["V"]["beta"] - naff["V"]["beta"]), c["id"]))["id"] if el else None
        check(sel[t]["selected"] == best, f"s1: V selection rule source {t}")
    # no-eligible case
    sel2 = S1.select_per_source({0: cands0}, dict(naff["V"], beta=naff["V"]["beta"] + 1.0), P)
    check(sel2[0]["selected"] is None and sel2[0]["status"].startswith("unavailable"), "s1: unavailable arm, no substitution")


def test_no_E_access_in_selection():
    src = open(os.path.join(os.path.dirname(HERE), "s1_select.py")).read()
    check(not re.search(r"sealed_E|labels_E|boot_inputs|e_metrics", src), "s1_select: no reference to sealed E artifacts")
    src4 = open(os.path.join(os.path.dirname(HERE), "s4_trend.py")).read() if os.path.exists(os.path.join(os.path.dirname(HERE), "s4_trend.py")) else ""
    fit_part = src4.split("def run_evaluate")[0] if src4 else ""
    check(not re.search(r"labels_E|sealed_E", fit_part), "s4 fit stage: no reference to sealed E artifacts")


if __name__ == "__main__":
    test_shared_draws()
    test_parity_with_paired_cluster_ext()
    test_s1_core()
    test_no_E_access_in_selection()
    print(f"PASS {len(CHECKS)} checks")
    for c in CHECKS:
        print(" -", c)
