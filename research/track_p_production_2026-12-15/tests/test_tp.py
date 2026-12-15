"""Synthetic, login-node-light tests for the Track P production pipeline (no CCAO data).

Run:  ~/.conda/envs/fairness_env/bin/python3 -I tests/test_tp.py      (pytest-compatible test_* functions)
Covers: approval schema, run ids and protocol pin; private paths; bank validation; C-only targets; rematch
tolerance and failure handling; selection fixtures (affine drift, infeasible family, ties, A exclusions, every
B guard, native fallback); E isolation (mutated E labels, E predictions incl. NaN, and E features leave every
selection artifact byte identical); no-clobber outputs; evaluation refusals (missing/tampered SEALED, anchor,
incomplete or conflicting bootstrap jobs); R7 parity; bootstrap parity with closure.paired_cluster.
"""
from __future__ import annotations

import copy
import json
import os
import shutil
import sys
import tempfile
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
sys.path.insert(0, HERE)
import tp_core as TC  # noqa: E402
import tp_evaluate as EV  # noqa: E402
import tp_fit as FIT  # noqa: E402
import tp_freeze as F  # noqa: E402
import tp_select as S  # noqa: E402
from tp_data import feature_rows_digest  # noqa: E402
from tp_freeze import Refused  # noqa: E402

PROTO_PATH = os.path.join(HERE, "protocol_frozen.json")
BASE = json.load(open(PROTO_PATH))
COUNTS = dict(T=300, C=900, M=700, V=700, E=600)
ORIGIN, SEED = "heldout_primary", 2025
TMP_PARENT = os.environ.get("TP_TEST_TMP") or None
_TMP = []
NCHECK = [0]


def quiet(*a, **k):
    pass


def check(cond, msg="check failed"):
    assert cond, msg
    NCHECK[0] += 1


def refuses(fn, exc=Refused):
    try:
        fn()
    except exc:
        NCHECK[0] += 1
        return
    raise AssertionError("expected refusal")


def tmpdir():
    d = tempfile.mkdtemp(prefix="tp_test_", dir=TMP_PARENT)
    _TMP.append(d)
    return d


def synthetic_protocol(d, reps=19):
    p = copy.deepcopy(BASE)
    p["expected_block_counts"][ORIGIN] = dict(COUNTS)
    p["inference"]["replicates"] = reps
    path = os.path.join(d, "protocol_synthetic.json")
    with open(path, "w") as fh:
        fh.write(json.dumps(p, indent=1))
    return path


class FakeOrig:
    """Stands in for tp_data.OrigRoot (same interface) on synthetic data."""

    def __init__(self, feats):
        self.feats = feats

    def data_sha256(self):
        return "d" * 64

    def predictors(self):
        return ["x1", "x2", "cat1"], ["cat1"]

    def feature_sha256(self):
        return F.canonical_json_hash(dict(predictors=["x1", "x2", "cat1"], categorical=["cat1"]))

    def lgbm_params(self, seed, smoke):
        return dict(n_estimators=20 if smoke else 994, random_state=seed)

    def config_sha256(self, seed, smoke):
        return F.canonical_json_hash(self.lgbm_params(seed, smoke))

    def sources(self):
        return {"params.yaml": "e" * 64}, "deadbeef"

    def load_predictors_by_key(self, keys):
        return self.feats.loc[np.asarray(keys).astype(str)].reset_index(drop=True)


def make_world(seed=7):
    rng = np.random.default_rng(seed)
    n = sum(COUNTS.values())
    blk = np.concatenate([np.full(c, b) for b, c in COUNTS.items()])[rng.permutation(n)]
    keys = np.array([f"doc{i:06d}" for i in range(n)])
    y = 12 + 0.6 * rng.normal(size=n)
    x1, x2 = y + rng.normal(0, .3, n), rng.normal(size=n)
    cats = np.array(["a", "b", "c", "d"], dtype=object)[rng.integers(4, size=n)]
    cats[(blk == "E") & (rng.random(n) < .1)] = "e_only"
    feats = pd.DataFrame({"x1": x1, "x2": x2, "cat1": pd.Categorical(cats, categories=["a", "b", "c", "d", "e_only", "never"])},
                         index=keys)
    noise = {t: rng.normal(0, .2, n) for t in range(22)}
    return dict(n=n, blk=blk, keys=keys, y=y, feats=feats, cats=cats, noise=noise, rng=rng,
                pins=np.array([f"pin{i // 2:05d}" for i in range(n)]), towns=np.array([f"t{i % 8}" for i in range(n)]),
                months=np.array([f"2024-{i % 12 + 1:02d}" for i in range(n)]))


def task_scores(w, t, fam, rho):
    y = w["y"]
    bump = 0.05 * (w["cats"] == "a")
    slope = 0.7 + {"native": 0.0, "custom_zero": 0.0, "direct": 0.15 * np.tanh(rho / 3), "surrogate": 0.12 * np.tanh(rho),
                   "direct_strong": 0.2}[fam]
    noise = w["noise"][0] if fam in ("native", "custom_zero") else w["noise"][t]
    return 12 + slope * (y - 12) + bump + noise + (1e-4 * w["noise"][1] if fam == "custom_zero" else 0)


def write_bank(root, run_id, w, proto_path, mode="substantive"):
    P = F.validate_protocol(json.load(open(proto_path)), mode)
    tasks = F.task_table(P)
    smoke = mode == "technical_smoke"
    orig = FakeOrig(w["feats"])
    keys, blk, y = w["keys"], w["blk"], w["y"]
    run = os.path.join(root, f"run={run_id}")
    bank = os.path.join(run, f"origin={ORIGIN}", f"seed={SEED}")
    os.makedirs(bank)
    common = dict(run_id=run_id, origin=ORIGIN, seed=SEED, protocol_sha256=F.sha256_file(proto_path), code_sha256="c" * 64,
                  data_sha256=orig.data_sha256(), feature_sha256=orig.feature_sha256(), config_sha256=orig.config_sha256(SEED, smoke),
                  alignment_sha256="a" * 64, key_order_sha256=F.key_order_digest(keys, blk), block_counts=dict(COUNTS),
                  technical_smoke=smoke, not_for_analysis=smoke, n_estimators=orig.lgbm_params(SEED, smoke)["n_estimators"],
                  orig_sources_sha256=F.canonical_json_hash(orig.sources()[0]),
                  feature_rows_sha256={b: feature_rows_digest(orig.load_predictors_by_key(keys[blk == b])) for b in "TCMVE"})
    dev, E = blk != "E", blk == "E"
    for t, (fam, rho) in enumerate(tasks):
        f = task_scores(w, t, fam, rho)
        d = os.path.join(bank, f"task={t:02d}")
        os.makedirs(d)
        pp = os.path.join(d, "predictions.parquet")
        pd.DataFrame({"stable_key": keys, "block": blk, "y_pred_log": f}).to_parquet(pp, index=False)
        meta = dict(common, task=t, family=fam, rho=rho, t_prediction_gate=dict(passed=True, max_abs_diff=0.0),
                    pred_sha256=F.sha256_file(pp), pred_dev_content_sha256=F.content_digest(keys[dev], f[dev]),
                    pred_E_content_sha256=F.content_digest(keys[E], f[E]))
        if t == 0:
            ld = pd.DataFrame({"stable_key": keys[dev], "block": blk[dev], "y_true_log": y[dev]})
            ld.to_parquet(os.path.join(d, "labels_dev.parquet"), index=False)
            le = pd.DataFrame({"stable_key": keys[E], "y_true_log": y[E], "meta_pin": w["pins"][E], "meta_township_code": w["towns"][E],
                               "sale_month": w["months"][E]})
            sd = os.path.join(run, "sealed_E", f"origin={ORIGIN}")
            os.makedirs(sd)
            le.to_parquet(os.path.join(sd, "labels_E.parquet"), index=False)
            meta.update(labels_dev_sha256=F.sha256_file(os.path.join(d, "labels_dev.parquet")), labels_dev_rows_sha256=feature_rows_digest(ld),
                        labels_E_sha256=F.sha256_file(os.path.join(sd, "labels_E.parquet")), labels_E_rows_sha256=feature_rows_digest(le),
                        sealed_E_relpath=os.path.join("sealed_E", f"origin={ORIGIN}", "labels_E.parquet"))
        with open(os.path.join(d, "meta.json"), "wb") as fh:
            fh.write(F.canonical_json_bytes(meta))
    return bank


def select(root, run_id, proto, w, agg, feats=None, mode="substantive"):
    return S.run_select(protocol=proto, run_id=run_id, origin=ORIGIN, seed=SEED, priv_root=root,
                        orig=FakeOrig(w["feats"] if feats is None else feats), mode=mode, agg_out=agg, pin=False,
                        allow_tmp=True, log=quiet)


def ev_kw(root, run_id, proto, agg, mode="substantive"):
    return dict(protocol=proto, run_id=run_id, origin=ORIGIN, seed=SEED, priv_root=root, mode=mode, agg_out=agg, pin=False,
                allow_tmp=True, log=quiet)


def prepare(root, run_id, proto, w, agg):
    return EV.run_prepare(orig=FakeOrig(w["feats"]), **ev_kw(root, run_id, proto, agg))


def dir_bytes(d):
    return {n: open(os.path.join(d, n), "rb").read() for n in sorted(os.listdir(d))}


# =========================================================================== approval schema
def test_approval_schema():
    P = F.validate_protocol(copy.deepcopy(BASE), "substantive")
    check(len(F.task_table(P)) == 22 and F.task_table(P)[18][0] == "direct_strong")
    F.validate_protocol(copy.deepcopy(BASE), "technical_smoke")

    def bad(mut, mode="substantive"):
        p = copy.deepcopy(BASE)
        mut(p)
        refuses(lambda: F.validate_protocol(p, mode))

    def good(mut, mode):
        p = copy.deepcopy(BASE)
        mut(p)
        F.validate_protocol(p, mode)
        NCHECK[0] += 1
    for k in sorted(F.TOP_KEYS):                                   # every missing top-level key
        bad(lambda p, k=k: p.pop(k))
    bad(lambda p: p.update(notes="x"))                            # extra key
    bad(lambda p: p["approvals"].update(extra=True))
    bad(lambda p: p["signoffs"].pop("archive"))
    bad(lambda p: p.update(matching_tolerance="1e-9"))           # mistyped
    bad(lambda p: p["seeds"].update(primary=2025.0))
    bad(lambda p: p["signoffs"].update(archive=1))                # truthy but not True
    bad(lambda p: p["signoffs"].update(archive="true"))
    bad(lambda p: p["approvals"].update(private_retrospective_execution="yes"))
    bad(lambda p: p.update(target_fractions=[0.25, "0.5"]))
    bad(lambda p: p.update(direct_rho=p["direct_rho"][:7]))       # grids exactly 8/8/4
    bad(lambda p: p.update(surrogate_rho=p["surrogate_rho"][:7] + [p["surrogate_rho"][6]]))
    bad(lambda p: p.update(direct_rho=[-0.1] + p["direct_rho"][1:]))
    bad(lambda p: p.update(direct_rho=[True] + p["direct_rho"][1:]))
    bad(lambda p: p.update(direct_rho_strong_B_only=[18.420699693267164, 24.420530945486497]))
    for v in ("false", 0, None, 1):                               # publication must be bool
        bad(lambda p, v=v: p["approvals"].update(publication=v))
    good(lambda p: p["approvals"].update(publication=True), "substantive")   # gates nothing here
    bad(lambda p: p["approvals"].update(fresh_cohort_nonexposure=True))       # fresh misuse
    bad(lambda p: p["approvals"].update(fresh_cohort_nonexposure="approved"))
    bad(lambda p: p.update(all_origins_exposed=False))
    bad(lambda p: p.update(fresh_origin="fresh_2026"))
    bad(lambda p: p["approvals"].update(private_retrospective_execution=False))
    good(lambda p: p["approvals"].update(private_retrospective_execution=False), "technical_smoke")
    bad(lambda p: p.update(status="PROPOSED"))
    good(lambda p: p.update(status="PROPOSED"), "technical_smoke")
    bad(lambda p: p["signoffs"].update(as_of_scope=False))
    good(lambda p: p["signoffs"].update(as_of_scope=False), "technical_smoke")
    bad(lambda p: p["analysis_A"].update(slope_guard="abs(beta_V(g) - beta_V(affine)) <= 0.03"))
    bad(lambda p: p["analysis_B"]["guards"].update(rmse_max_rel_native=0.03))
    bad(lambda p: p["analysis_B"]["guards"].update(cod_max_increase_abs_points_vs_native="1"))
    bad(lambda p: p["inference"].update(interval_levels=[0.9]))
    bad(lambda p: p.update(status="FROZEN"), mode="other")
    for rid_, mode, ok in (("smoke-202612151800", "technical_smoke", True), ("p1-20261215", "technical_smoke", False),
                           ("smoke-x", "substantive", False), ("p1-20261215", "substantive", True), ("a/b", "substantive", False),
                           ("", "substantive", False), ("../x", "technical_smoke", False)):
        if ok:
            F.check_run_id(rid_, mode)
            NCHECK[0] += 1
        else:
            refuses(lambda r=rid_, m=mode: F.check_run_id(r, m))
    _, sha, _ = F.load_protocol(PROTO_PATH, "substantive", pin=True)
    check(sha == F.FROZEN_PROTOCOL_SHA256)
    d = tmpdir()
    refuses(lambda: F.load_protocol(synthetic_protocol(d), "substantive", pin=True))
    nanp = os.path.join(d, "nan.json")
    open(nanp, "w").write(open(PROTO_PATH).read().replace('"matching_tolerance": 1e-09', '"matching_tolerance": NaN'))
    refuses(lambda: F.load_protocol(nanp, "substantive", pin=False))
    Pq = F.validate_protocol(copy.deepcopy(BASE), "substantive")
    refuses(lambda: F.check_identity(Pq, "fresh", 2025))
    refuses(lambda: F.check_identity(Pq, ORIGIN, 2030))


def test_private_paths():
    refuses(lambda: F.resolve_private_root(os.path.join(F.REPO_ROOT, "research", "x")))
    d = tmpdir()
    link = os.path.join(d, "link_into_repo")
    os.symlink(os.path.join(F.REPO_ROOT, "research"), link)
    refuses(lambda: F.resolve_private_root(os.path.join(link, "out"), allow_tmp=True))   # symlink resolved first
    g = os.path.join(d, "gitroot")
    os.makedirs(os.path.join(g, ".git"))
    refuses(lambda: F.resolve_private_root(os.path.join(g, "a", "b"), allow_tmp=True))
    refuses(lambda: F.resolve_private_root("/tmp/whatever"))
    check(F.resolve_private_root(os.path.join(d, "ok"), allow_tmp=True) == os.path.realpath(os.path.join(d, "ok")))


# =========================================================================== bank
def test_bank_validation():
    d = tmpdir()
    proto = synthetic_protocol(d)
    w = make_world()
    bank = write_bank(d, "fixture-bank", w, proto)
    P = F.validate_protocol(json.load(open(proto)), "substantive")
    tasks = F.task_table(P)
    metas, _ = S.load_metas(bank)
    psha = F.sha256_file(proto)
    man = S.build_manifest(dict(run_id="fixture-bank", origin=ORIGIN, seed=SEED), P, psha, "substantive", FakeOrig(w["feats"]),
                           metas[0], json.load(open(proto)))
    check(S.validate_bank22(man, metas, tasks, "substantive"))

    def bad(mut, mode="substantive"):
        ms = copy.deepcopy(metas)
        r = mut(ms)
        ms = r if isinstance(r, list) else ms
        refuses(lambda: S.validate_bank22(man, ms, tasks, mode))
    bad(lambda ms: ms[:-1])                                              # missing task
    bad(lambda ms: ms[:-1] + [ms[20]])                                   # duplicate task id
    bad(lambda ms: ms + [dict(ms[0], task=22)])                          # extra task
    bad(lambda ms: ms[3].update(family="surrogate"))                     # wrong family
    bad(lambda ms: ms[3].update(rho=ms[3]["rho"] + 1e-12))               # wrong rho (exact)
    bad(lambda ms: ms[19].update(family="direct"))                       # strong Direct mislabelled
    bad(lambda ms: ms[4].update(seed=2026))                              # mixed seed
    bad(lambda ms: ms[5].update(run_id="other"))                         # mixed run
    bad(lambda ms: ms[6].update(code_sha256="0" * 64))                   # mixed code hash
    bad(lambda ms: ms[7].update(config_sha256="1" * 64))                 # mixed config
    bad(lambda ms: ms[8].update(data_sha256="2" * 64))                   # mixed data
    bad(lambda ms: ms[9].update(protocol_sha256="3" * 64))               # other protocol
    bad(lambda ms: ms[10].update(technical_smoke=True, not_for_analysis=True))   # smoke task in substantive bank
    def all_smoke(ms):
        for m in ms:
            m.update(technical_smoke=True, not_for_analysis=True)
    bad(all_smoke, mode="technical_smoke")                               # smoke-labelled bank with 994 trees
    bad(lambda ms: ms[11].update(t_prediction_gate=dict(passed=False)))
    bad(lambda ms: ms[12].update(block_counts=dict(COUNTS, E=1)))
    bad(lambda ms: ms[0].pop("labels_E_sha256"))
    bad(lambda ms: ms[13].update(task="13"))
    os.makedirs(os.path.join(bank, "task=22"))
    refuses(lambda: S.load_metas(bank))
    os.rmdir(os.path.join(bank, "task=22"))
    shutil.move(os.path.join(bank, "task=21"), os.path.join(d, "t21"))
    refuses(lambda: S.load_metas(bank))
    shutil.move(os.path.join(d, "t21"), os.path.join(bank, "task=21"))
    open(os.path.join(bank, "task=02", "meta.json"), "a").write("garbage")
    refuses(lambda: S.load_metas(bank))


# =========================================================================== C-only target, rematch failures
def _work(w):
    m = np.isin(w["blk"], ["C", "M", "V"])
    tasks = F.task_table(F.validate_protocol(copy.deepcopy(BASE), "substantive"))
    scores = {t: task_scores(w, t, fam, rho)[m] for t, (fam, rho) in enumerate(tasks)}
    X = FakeOrig(w["feats"]).load_predictors_by_key(w["keys"][m])
    return w["y"][m].copy(), w["blk"][m], scores, X, tasks


def _small_P():
    P = F.validate_protocol(copy.deepcopy(BASE), "substantive")
    return dict(P, fractions=[0.25], lambdas=[0.0, 10.0])


def test_c_only_target_and_determinism():
    w = make_world()
    y, blk, scores, X, tasks = _work(w)
    P = _small_P()
    c1, m1, i1 = TC.build_candidates(y, blk, scores, X, P, tasks, SEED, ["x1", "x2", "cat1"], ["cat1"])
    c1b, m1b, _ = TC.build_candidates(y, blk, scores, X, P, tasks, SEED, ["x1", "x2", "cat1"], ["cat1"])
    check(F.canonical_json_bytes(m1) == F.canonical_json_bytes(m1b), "maps not deterministic")
    check(F.canonical_json_bytes([c["post"] for c in c1]) == F.canonical_json_bytes([c["post"] for c in c1b]))
    y2 = y.copy()
    mv = np.isin(blk, ["M", "V"])
    y2[mv] = y2[mv] + w["rng"].normal(0, .3, mv.sum()) + 0.2            # mutate M and V labels
    c2, m2, i2 = TC.build_candidates(y2, blk, scores, X, P, tasks, SEED, ["x1", "x2", "cat1"], ["cat1"])
    check(F.canonical_json_bytes(m1) == F.canonical_json_bytes(m2), "C maps changed when only M/V labels changed")
    check(i1["beta_native_C"] == i2["beta_native_C"] and i1["beta_star"][0.25]["beta_target_C"] == i2["beta_star"][0.25]["beta_target_C"])
    check(i1["beta_native_M"] != i2["beta_native_M"])
    posts1 = {c["id"]: c["post"] for c in c1 if c["form"] == "rematched" and c["status"] == "ok"}
    posts2 = {c["id"]: c["post"] for c in c2 if c["form"] == "rematched" and c["status"] == "ok"}
    check(any(posts1[k] != posts2[k] for k in posts1), "rematch must use M labels")
    check("e_only" not in m1["resid_features"]["cat_vocab"]["cat1"] and "never" not in m1["resid_features"]["cat_vocab"]["cat1"])
    check(TC.observed_categories(pd.Series(pd.Categorical(["a", "b"], categories=["a", "b", "c"]))) == ["a", "b"])
    fams = {c["family"] for c in c1 if c["mechanism"]}
    check(fams == set(TC.A_FAMILIES), f"A families {fams}")
    check(not any(c["mechanism"] for c in c1 if c["family"].startswith("direct_strong") or c["form"] in ("native", "level", "raw")))
    for c in c1:                                                          # M matching for every ok rematched form
        if c["status"] == "ok" and c["form"] in ("rematched", "affine"):
            check(c["audit"]["M_mean_err"] <= 1e-9 and c["audit"]["M_slope_err"] <= 1e-9)
    ids = [c["id"] for c in c1]
    check(len(ids) == len(set(ids)))
    for c in c1:                                                          # monotone C maps pass the domain audit
        if c["status"] == "ok" and c["form"] == "raw" and c["audit"].get("monotone_constraint") is True:
            check(c["audit"]["min_diff_on_work_domain_grid"] >= -1e-8 and c["audit"]["kkt_stationarity"] <= 1e-5)


def _ledgerize(cands, y, blk, scores, maps, X):
    V = blk == "V"
    gV = TC.candidate_values(cands, scores, maps, X, V)
    for c in cands:
        m, why = TC.v_metrics(y[V], gV[c["id"]], scores[0][V]) if c["status"] == "ok" else (None, None)
        if c["status"] == "ok" and m is None:
            c.update(status="failed", reason=why)
        c["V"] = m
    return cands


def test_rematch_failure_handling():
    w = make_world()
    y, blk, scores, X, tasks = _work(w)
    P = _small_P()
    scores = dict(scores)
    scores[5] = 24 - y                                                   # negative covariance on M
    scores[6] = np.where(blk == "V", np.nan, scores[6])                  # non-finite on V only
    cands, maps, info = TC.build_candidates(y, blk, scores, X, P, tasks, SEED, ["x1", "x2", "cat1"], ["cat1"])
    bad = [c for c in cands if c["task"] == 5 and c["form"] == "rematched"]
    check(bad and all(c["status"] == "failed" and c["reason"].startswith("rematch_failed") for c in bad))
    check(next(c for c in cands if c["id"].startswith("task=05") and c["form"] == "level")["status"] == "ok")
    cands = _ledgerize(cands, y, blk, scores, maps, X)
    check(all(c["status"] == "failed" and c["reason"] == "nonfinite_V" for c in cands if c["task"] == 6))
    sel, elig = TC.select_all(cands, info, P)                            # run continues
    check(sel["per_r"]["r=0.25"]["A"]["0.02"]["families"]["direct"]["n_candidates"] == 8)
    orig_match = TC.match
    try:
        TC.match = lambda yy, ss, bb: (orig_match(yy, ss, bb)[0] + 1e-6, orig_match(yy, ss, bb)[1])
        refuses(lambda: TC.rematch(y[blk == "M"], scores[0][blk == "M"], -0.2, 1e-9), TC.CandidateFailure)
    finally:
        TC.match = orig_match
    refuses(lambda: TC.rematch(y[blk == "M"], np.full((blk == "M").sum(), 12.0), -0.2, 1e-9), TC.CandidateFailure)


# =========================================================================== selection fixtures
def _row(cid, fam, beta, rmse, form="rematched", r=0.25, prb=-0.03, vei=-5.0, cod=20.0, med=1.0, disp=0.1, cx=2, status="ok"):
    mech = fam in TC.A_FAMILIES and form in ("rematched", "affine")
    return dict(id=cid, r=r, form=form, family=fam, mechanism=mech, operational=True, complexity=cx, status=status,
                reason=None if status == "ok" else "x",
                V=None if status != "ok" else dict(rmse=rmse, mse=rmse ** 2, beta=beta, prb=prb, vei=vei, cod=cod, median_ratio=med,
                                                   displacement=disp, vei_status="within_band"))


def _fixture_ledger(aff_beta=-0.15, target=-0.20):
    L = [_row("native", "native", -0.30, 0.300, form="native", r=None, prb=-0.08, vei=-20, cx=0, disp=0.0),
         _row("r=0.25|affine", "affine", aff_beta, 0.302, form="affine")]
    for fam in TC.A_FAMILIES[1:]:
        L.append(_row(f"r=0.25|{fam}|a", fam, aff_beta + 0.01, 0.301))
    return L, dict(beta_star={0.25: dict(beta_star_M=target, beta_target_C=target)})


def test_selection_fixtures():
    P = dict(F.validate_protocol(copy.deepcopy(BASE), "substantive"), fractions=[0.25])
    L, info = _fixture_ledger(aff_beta=-0.15, target=-0.20)             # affine drifted 0.05 from beta*
    L.append(_row("r=0.25|direct|far", "direct", -0.25, 0.250))          # rmse best but slope off -> ineligible
    for i in range(len(L)):
        if L[i]["family"] == "direct":
            L[i]["V"]["beta"] = -0.25                                    # whole family infeasible
    L.append(_row("r=0.25|surrogate|b", "surrogate", -0.155, 0.2995))    # ties: same rmse and |dbeta|
    L.append(_row("r=0.25|surrogate|a2", "surrogate", -0.145, 0.2995))
    L.append(_row("native|level", "native:level", -0.15, 0.200, form="level", r=None, cx=1))       # would win, excluded from A
    L.append(_row("r=0.25|task=18|direct_strong|rematched", "direct_strong:rematched", -0.15, 0.200))
    L.append(_row("task=03|direct|native", "direct:native", -0.15, 0.200, form="native", r=None, cx=0))
    sel, elig = TC.select_all(copy.deepcopy(L), info, P)
    rec = sel["per_r"]["r=0.25"]
    check(rec["target_transfer_failed"] is True and abs(rec["affine_target_drift"] - 0.05) < 1e-12)
    A = rec["A"]["0.02"]["families"]
    check(A["quad_mono"]["selected"] == "r=0.25|quad_mono|a", "relative guard should still select")
    check(A["direct"]["status"] == "infeasible" and A["direct"]["selected"] is None
          and A["direct"]["reference_if_infeasible"]["id"] == "r=0.25|affine")
    check(A["surrogate"]["selected"] == "r=0.25|surrogate|a2", "deterministic tie-break by stable id")
    for x in ("native|level", "r=0.25|task=18|direct_strong|rematched", "task=03|direct|native", "native"):
        check(elig[x]["A_tau=0.02"]["eligible"] is False and "not_rematched" in elig[x]["A_tau=0.02"]["reasons"])
        check(all(d["selected"] != x for d in A.values()))
    sel2, _ = TC.select_all(copy.deepcopy(L[::-1]), info, P)             # input order irrelevant
    check(F.canonical_json_bytes(sel2) == F.canonical_json_bytes(sel))
    A01 = rec["A"]["0.01"]["families"]
    check(A01["surrogate"]["selected"] == "r=0.25|surrogate|a2")

    # ---- Analysis B: each guard alone excludes a candidate that would otherwise win
    L, info = _fixture_ledger(aff_beta=-0.20, target=-0.20)
    nat = L[0]["V"]
    viol = dict(prb=dict(prb=-0.06), vei=dict(vei=-10.5), rmse=dict(rmse=nat["rmse"] * 1.021), level=dict(med=0.89),
                cod=dict(cod=nat["cod"] + 1.01))
    for name, kw in viol.items():
        base = dict(beta=-0.2, rmse=0.2 if name != "rmse" else kw.pop("rmse"), form="level", r=None, cx=1)
        base.update(kw)
        L.append(_row(f"viol|{name}", "x:level", **base))
    L.append(_row("pass|best", "x:level", -0.2, 0.2995, form="level", r=None, cx=1))
    sel, elig = TC.select_all(L, info, P)
    expect = dict(prb="prb", vei="vei_point", rmse="rmse_vs_native", level="level", cod="cod")
    for name, reason in expect.items():
        e = elig[f"viol|{name}"]["B_r=0.25"]
        check(e["eligible"] is False and e["reasons"] == [reason], f"B guard {name}: {e}")
    check(sel["per_r"]["r=0.25"]["B"]["selected"] == "pass|best" and sel["B_pooled"]["selected"] == "pass|best")
    check(elig["native"]["B_r=0.25"]["eligible"] is False)               # native fails PRB/VEI here
    for c in L:                                                          # every candidate infeasible -> native fallback
        if c["V"]:
            c["V"]["prb"] = -0.2
    sel, _ = TC.select_all(L, info, P)
    b = sel["per_r"]["r=0.25"]["B"]
    check(b["selected"] is None and b["status"] == "infeasible_native_fallback" and b["fallback"] == "native")
    L2, info2 = _fixture_ledger()
    L2[1].update(status="failed", reason="rematch_failed", V=None)       # affine reference failed
    sel, _ = TC.select_all(L2, info2, P)
    check(sel["per_r"]["r=0.25"]["A"]["0.02"]["status"] == "affine_reference_failed")
    L3, _ = _fixture_ledger()
    L3[0].update(status="failed", V=None)
    refuses(lambda: TC.select_all(L3, info2, P))


# =========================================================================== E isolation, outputs, evaluation
def test_e_isolation_outputs_and_evaluation():
    d = tmpdir()
    proto = synthetic_protocol(d, reps=19)
    w = make_world()
    r1, r2, r3 = (os.path.join(d, x) for x in ("root1", "root2", "root3"))
    a1, a2, a3 = (os.path.join(d, x) for x in ("agg1", "agg2", "agg3"))
    for r in (r1, r2, r3):
        os.makedirs(r)
    run = "fixture-1"
    write_bank(r1, run, w, proto)
    t0 = time.time()
    sel1 = select(r1, run, proto, w, a1)
    t_sel = time.time() - t0
    b1 = dir_bytes(sel1)
    check(set(b1) == set(S.SELECTION_FILES) | {"SEALED.json"})
    led = json.loads(b1["candidate_ledger.json"])
    check(led["n_candidates"] == len(led["candidates"]) and led["n_candidates"] > 200)
    sel_doc = json.loads(b1["selection.json"])
    check(set(sel_doc["analysis"]["per_r"]) == {"r=0.25", "r=0.5"})
    check(not any(b"\"host" in v or d.encode() in v for v in b1.values()), "no host/path inside sealed artifacts")
    # ---- mutated copy: E labels, E predictions (incl. NaN) and E features changed; metas untouched
    shutil.copytree(os.path.join(r1, f"run={run}"), os.path.join(r2, f"run={run}"), ignore=shutil.ignore_patterns("selection"))
    ep = os.path.join(r2, f"run={run}", "sealed_E", f"origin={ORIGIN}", "labels_E.parquet")
    le = pd.read_parquet(ep)
    le["y_true_log"] = le["y_true_log"] + w["rng"].normal(0, 1, len(le))
    le.to_parquet(ep, index=False)
    bank2 = os.path.join(r2, f"run={run}", f"origin={ORIGIN}", f"seed={SEED}")
    for t in range(22):
        pp = os.path.join(bank2, f"task={t:02d}", "predictions.parquet")
        df = pd.read_parquet(pp)
        e = (df["block"] == "E").to_numpy()
        v = df["y_pred_log"].to_numpy().copy()
        v[e] = w["rng"].normal(12, 2, e.sum())
        v[np.flatnonzero(e)[:5]] = np.nan
        df["y_pred_log"] = v
        df.to_parquet(pp, index=False)
    feats2 = w["feats"].copy()
    eidx = w["keys"][w["blk"] == "E"]
    feats2.loc[eidx, "x1"] = 0.0
    feats2.loc[eidx, "cat1"] = "never"
    sel2 = select(r2, run, proto, w, a2, feats=feats2)
    check(b1 == dir_bytes(sel2), "E mutation changed selection artifacts")
    agg_sel = os.path.join("run=" + run, f"origin={ORIGIN}", f"seed={SEED}", "selection")
    check(dir_bytes(os.path.join(a1, agg_sel)) == dir_bytes(os.path.join(a2, agg_sel)))
    refuses(lambda: prepare(r2, run, proto, w, a2))                      # E artifacts no longer match the bank hashes
    # ---- no-clobber: rerun is a no-op, bytes unchanged
    mt = {n: os.stat(os.path.join(sel1, n)).st_mtime_ns for n in b1}
    select(r1, run, proto, w, a1)
    check(dir_bytes(sel1) == b1 and all(os.stat(os.path.join(sel1, n)).st_mtime_ns == mt[n] for n in b1))
    agg_ledger = os.path.join(a1, agg_sel, "candidate_ledger_V.csv")
    keep = open(agg_ledger, "rb").read()
    open(agg_ledger, "ab").write(b"x")
    refuses(lambda: select(r1, run, proto, w, a1))                       # aggregate differs -> refuse, never overwrite
    open(agg_ledger, "wb").write(keep)
    check(F.publish_dir(F.make_tmp_dir(d, "x"), sel1) is False and dir_bytes(sel1) == b1)
    refuses(lambda: F.write_once_bytes(os.path.join(sel1, "selection.json"), b"{}"), FileExistsError)
    tdir = os.path.join(r1, f"run={run}", f"origin={ORIGIN}", f"seed={SEED}", "task=04")
    check(FIT.task_dir_complete(tdir, 4))
    check(not FIT.task_dir_complete(tdir, 5))
    # ---- incomplete selection dir refuses
    shutil.copytree(os.path.join(r1, f"run={run}"), os.path.join(r3, f"run={run}"), ignore=shutil.ignore_patterns("evaluation"))
    shutil.copytree(a1, a3)
    s3 = os.path.join(r3, f"run={run}", "selection", f"origin={ORIGIN}", f"seed={SEED}")
    os.rename(os.path.join(s3, "SEALED.json"), os.path.join(d, "SEALED.bak"))
    refuses(lambda: select(r3, run, proto, w, a3))
    refuses(lambda: prepare(r3, run, proto, w, a3))                      # missing SEALED
    os.rename(os.path.join(d, "SEALED.bak"), os.path.join(s3, "SEALED.json"))
    # ---- tampered artifact / consistently tampered SEALED / missing anchor
    sp = os.path.join(s3, "selection.json")
    orig_sel = open(sp, "rb").read()
    open(sp, "ab").write(b" ")
    refuses(lambda: prepare(r3, run, proto, w, a3))
    sealed_p = os.path.join(s3, "SEALED.json")
    orig_sealed = open(sealed_p, "rb").read()
    sd = json.loads(orig_sealed)
    sd["artifacts"]["selection.json"] = F.sha256_file(sp)
    open(sealed_p, "wb").write(F.canonical_json_bytes(sd))
    refuses(lambda: prepare(r3, run, proto, w, a3))                      # caught by the aggregate anchor
    open(sp, "wb").write(orig_sel)
    open(sealed_p, "wb").write(orig_sealed)
    os.unlink(os.path.join(a3, agg_sel, "SEALED.json"))
    refuses(lambda: prepare(r3, run, proto, w, a3))
    # ---- valid evaluation: prepare -> boot array -> gather (with completeness refusals)
    t0 = time.time()
    kw = ev_kw(r1, run, proto, a1)
    prep = prepare(r1, run, proto, w, a1)
    plan = json.load(open(os.path.join(prep, "boot_plan.json")))
    check(plan["max_jobs"] == 45 and 0 < len(plan["jobs"]) <= 45)
    for i in range(1, plan["max_jobs"]):
        EV.run_boot(task_index=i, **kw)
    refuses(lambda: EV.run_boot(task_index=45, **kw))
    refuses(lambda: EV.run_gather(**kw))                                 # job 0 missing
    EV.run_boot(task_index=0, **kw)
    bootd = os.path.join(r1, f"run={run}", "evaluation", f"origin={ORIGIN}", f"seed={SEED}", "boot")
    open(os.path.join(bootd, "conflict_job=000_1.json"), "w").write("{}")
    refuses(lambda: EV.run_gather(**kw))                                 # determinism conflict recorded -> refuse
    os.unlink(os.path.join(bootd, "conflict_job=000_1.json"))
    j0 = open(os.path.join(bootd, "job=000.json"), "rb").read()
    EV.run_boot(task_index=0, **kw)                                      # requeue: no-op
    check(open(os.path.join(bootd, "job=000.json"), "rb").read() == j0)
    fin = EV.run_gather(**kw)
    t_ev = time.time() - t0
    em = json.load(open(os.path.join(prep, "e_metrics.json")))
    check(len(em["candidates"]) == led["n_candidates"], "every candidate reported on E")
    ok = [c for c in em["candidates"] if c["E_status"] == "ok"]
    check(len(ok) > 150 and all(abs(c["E"]["vei"] - c["E"]["vei_point_check"]) < 1e-12 for c in ok))
    check(all(c["transfer"]["identity_abs_diff"] < 1e-8 for c in ok if c["form"] in ("rematched", "affine")))
    ct = json.load(open(os.path.join(fin, "contrasts.json")))
    names = [c["contrast"] for c in ct["contrasts"]]
    check(names[:5] == ["A1_surrogate_vs_affine", "A2_direct_vs_affine", "A3_surrogate_vs_best_score_only",
                        "A4_surrogate_vs_resid_features", "A5_resid_features_vs_resid_score"] and "B1_operational_vs_native" in names)
    b1 = next(c for c in ct["contrasts"] if c["contrast"] == "B1_operational_vs_native")
    check(b1["exposure_informed"] == ("direct_strong" in (b1["candidate"] or "")))
    if b1["exposure_informed"]:      # freeze: strong Direct never drives a primary conclusion -> companion B1core
        core = [c for c in ct["contrasts"] if c["contrast"].startswith("B1core_")]
        check(len(core) == 1 and (core[0]["candidate"] is None or "direct_strong" not in core[0]["candidate"]))
    check(ct["holm_families"]["secondary"]["m_planned"] == 4 and ct["holm_families"]["A6_family"]["m_planned"] == 8)
    for c in ct["contrasts"]:
        if c["status"] == "estimated" and c["role"] == "secondary":
            check(all("holm_p_relative_rmse_A2_A5" in r_ for r_ in c["results"].values()))
    check(sum(n.startswith("A6_") for n in names) == 8)
    for c in ct["contrasts"]:
        if c["status"] == "estimated":
            check(set(c["results"]) == set(EV.CLUSTERS))
            for res in c["results"].values():
                check(res["reps"] == 19 and res["n_valid_reps"] == 19 and "lo95" in res["intervals"]["relative_rmse"])
        else:
            check(c["status"] == "not_estimable" and c["reason"] is not None)
    a6 = [c for c in ct["contrasts"] if c["role"] == "A6_family" and c["status"] == "estimated"]
    check(all("holm_p_relative_rmse_A6" in c["results"]["pin"] for c in a6))
    evb = dir_bytes(fin)
    EV.run_gather(**kw)                                                  # rerun: no-op
    check(dir_bytes(fin) == evb)
    agg_ev = os.path.join(a1, "run=" + run, f"origin={ORIGIN}", f"seed={SEED}", "evaluation")
    check({"contrasts.json", "e_metrics.json", "e_metrics.csv", "EVAL_DONE.json", "eval_summary.json"} <= set(os.listdir(agg_ev)))
    check(not any(n.endswith(".npz") for n in os.listdir(agg_ev)))
    print(f"    (synthetic select {t_sel:.1f}s, evaluate {t_ev:.1f}s)")


# =========================================================================== R7 parity and bootstrap
def test_r7_parity_and_bootstrap():
    rng = np.random.default_rng(11)
    for n in (20, 51, 501, 2000):
        y = rng.normal(12, .5, n)
        f = y + rng.normal(0, .25, n) - 0.2 * (y - 12)
        m = TC.CL.metrics(y, f, TC.VEI)
        v = TC.VEI(np.exp(y), np.exp(f), method="R7")
        check(m["vei"] == v["point"])
        if n >= 51:
            e = TC.e_metrics(y, f, y)
            check(e["vei"] == v["point"] and e["vei_lo"] == v["lo"] and e["vei_hi"] == v["hi"] and e["vei_status"] == v["status"])
    y = rng.normal(12, .4, 300)
    f = y + rng.normal(0, .2, 300)
    g = y + rng.normal(0, .25, 300)
    cl = np.repeat(np.arange(100), 3)
    a = TC.CL.paired_cluster(y, f, g, cl, TC.VEI, reps=29, seed=5)
    b = TC.paired_cluster_ext(y, f, g, cl, reps=29, seed=5)
    for k, iv in a["intervals"].items():
        for kk in ("point", "lo90", "hi90", "upper_one_sided95"):
            check(iv[kk] == b["intervals"][k][kk], f"bootstrap parity {k} {kk}")
        check(b["intervals"][k]["lo95"] <= iv["lo90"] and b["intervals"][k]["hi95"] >= iv["hi90"])
    check(TC.holm([0.01, 0.04, 0.03]) == [0.03, 0.06, 0.06])
    check(TC.classify(-0.004, 0.004, 0.005).startswith("equivalent") and TC.classify(0.006, 0.01, 0.005).startswith("different")
          and TC.classify(-0.001, 0.01, 0.005) == "inconclusive")


def main():
    tests = [(k, v) for k, v in globals().items() if k.startswith("test_") and callable(v)]
    failed = []
    for name, fn in tests:
        t0 = time.time()
        before = NCHECK[0]
        try:
            fn()
            print(f"PASS {name}: {NCHECK[0] - before} checks ({time.time() - t0:.1f}s)")
        except Exception as exc:  # noqa: BLE001
            import traceback
            traceback.print_exc()
            failed.append(name)
            print(f"FAIL {name}: {exc!r}")
    for dd in _TMP:
        shutil.rmtree(dd, ignore_errors=True)
    print(f"{len(tests) - len(failed)}/{len(tests)} tests passed, {NCHECK[0]} checks; synthetic data only")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
