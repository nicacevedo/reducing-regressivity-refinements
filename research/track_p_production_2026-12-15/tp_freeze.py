"""Track P production gates: protocol schema, approvals, run identity, private paths, hashing and
no-clobber writes. Shared by tp_fit.py, tp_select.py and tp_evaluate.py. Fail closed: any deviation
raises Refused.

Modes
  substantive      full trees; requires status FROZEN, approvals.private_retrospective_execution True,
                   all six signoffs exactly True; run_id must NOT start with 'smoke-'.
  technical_smoke  <= 20 trees; outputs labelled not_for_analysis; run_id MUST start with 'smoke-'.
                   Schema/type validation is identical; approval values need only be well typed.
approvals.publication must be a bool in both modes. It gates nothing here (no stage publishes).
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import shutil
import uuid
from datetime import date

HERE = os.path.dirname(os.path.realpath(__file__))
REPO_ROOT = os.path.realpath(os.path.join(HERE, "..", ".."))
HELPERS = os.path.join(HERE, "helpers")
# Author-approved freeze (file bytes). The CLIs pin this; tests may pass pin=False with synthetic copies.
FROZEN_PROTOCOL_SHA256 = "48bb27dcca0f7e25406f899fe2b100a3c514c623dfc01df1838e15aa9d4c8543"
MODES = ("substantive", "technical_smoke")
SMOKE_MAX_TREES = 20
N_TASKS = 22

TOP_KEYS = frozenset("""schema_version status frozen_on decided_by derived_from block_order dates_half_open
expected_block_counts origins primary_origin all_origins_exposed fresh_origin seeds direct_rho surrogate_rho
direct_rho_strong_B_only strong_direct_label score_shape_lambdas hinge_interior_knots map_constraint_variants
target_fractions primary_target_fraction C_map_target M_rematch_target matching_tolerance
weighted_score_calibrator residual_learners analysis_A analysis_B inference qc_gate_R9 approvals signoffs
signoff_basis""".split())
SIGNOFF_KEYS = frozenset(["archive", "standard_hash_and_examples", "canonical_lineage", "as_of_scope",
                          "splits_and_budget", "endpoints_and_margins"])
# Numeric guard values that the frozen protocol encodes only inside rule strings. The strings are pinned
# exactly; any edit fails closed instead of being parsed.
A_SLOPE_GUARD = "abs(beta_V(g) - beta_V(affine)) <= 0.02"
A_RMSE_GUARD = "RMSE_V(g) <= 1.02 * RMSE_V(affine)"
A_TRANSFER_FLAG = "abs(beta_V(affine) - beta*_M) > 0.02"
A_RANK = ["V log-RMSE", "abs(beta_V(g) - beta_V(affine))", "stable id"]
B_RANK = ["V log-RMSE", "RMS displacement from native score on V", "complexity", "stable id"]
TAU_PRIMARY, RMSE_BUDGET_A, TRANSFER_FLAG_TOL = 0.02, 0.02, 0.02
RESID_PARAM_KEYS = frozenset(["n_estimators", "learning_rate", "num_leaves", "min_child_samples", "n_jobs",
                              "verbosity"])
B_GUARD_KEYS = frozenset(["abs_prb_max", "abs_vei_point_max_pp", "rmse_max_rel_native", "median_ratio_band",
                          "cod_max_increase_abs_points_vs_native"])
MARGIN_KEYS = frozenset(["rmse_relative", "prb_absolute", "vei_pp", "cod_pp"])
RUN_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")


# Cross-node bit reproducibility (finding, 2026-12-15 smoke): numpy's AVX-512 SVML log/exp give different last bits
# from the scalar libm path used on CPUs without AVX-512, and MKL dispatches by CPU. Every CLI requires
# AVX-512 numpy dispatch disabled and MKL conditional numerical reproducibility; the wrappers export both.
NPY_DISABLE = "AVX512F AVX512CD AVX512_SKX AVX512_CLX AVX512_CNL AVX512_ICL AVX512_SPR"
NUMERIC_ENV = dict(NPY_DISABLE_CPU_FEATURES=NPY_DISABLE, MKL_CBWR="COMPATIBLE", MKL_NUM_THREADS="1",
                   OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")


class Refused(Exception):
    """Fail-closed refusal. CLIs exit nonzero and write nothing."""


def _need(cond, msg):
    if not cond:
        raise Refused(msg)


def _is_int(x):
    return type(x) is int


def _is_num(x):
    return type(x) in (int, float) and math.isfinite(x)


def _exact_keys(d, keys, where):
    _need(type(d) is dict, f"{where}: object required")
    got = set(d)
    _need(got == set(keys), f"{where}: key set mismatch (missing {sorted(set(keys) - got)}, extra {sorted(got - set(keys))})")


def _str(x, where, nonempty=True):
    _need(type(x) is str and (len(x) > 0 or not nonempty), f"{where}: non-empty string required")


def _iso(x, where):
    _str(x, where)
    try:
        date.fromisoformat(x)
    except ValueError:
        raise Refused(f"{where}: ISO date required") from None


def _grid(x, n, where):
    _need(type(x) is list and len(x) == n, f"{where}: exactly {n} values required")
    _need(all(_is_num(v) and v > 0 for v in x), f"{where}: finite positive numbers required")
    _need(len(set(float(v) for v in x)) == n, f"{where}: values must be unique")
    _need(all(float(a) < float(b) for a, b in zip(x[:-1], x[1:])), f"{where}: strictly increasing order required")
    return [float(v) for v in x]


def validate_protocol(proto, mode):
    """Exact-schema validation. Returns a dict of parsed numeric parameters used by the stages."""
    _need(mode in MODES, f"unknown mode {mode!r}")
    _exact_keys(proto, TOP_KEYS, "protocol")
    _need(proto["schema_version"] == "track_p_freeze/1", "schema_version must be track_p_freeze/1")
    _str(proto["status"], "status")
    _iso(proto["frozen_on"], "frozen_on")
    _str(proto["decided_by"], "decided_by")
    _exact_keys(proto["derived_from"], ["path", "sha256"], "derived_from")
    _str(proto["derived_from"]["path"], "derived_from.path")
    _need(type(proto["derived_from"]["sha256"]) is str and HEX64.match(proto["derived_from"]["sha256"]),
          "derived_from.sha256 must be 64 lowercase hex")
    _need(proto["block_order"] == ["T", "C", "M", "V", "E"], "block_order must be [T,C,M,V,E]")
    origins = proto["origins"]
    _need(type(origins) is list and len(origins) >= 1 and all(type(o) is str and RUN_ID_RE.match(o) for o in origins)
          and len(set(origins)) == len(origins), "origins: unique safe strings required")
    _need(type(proto["primary_origin"]) is str and proto["primary_origin"] in origins, "primary_origin not in origins")
    _exact_keys(proto["dates_half_open"], origins, "dates_half_open")
    _exact_keys(proto["expected_block_counts"], origins, "expected_block_counts")
    for o in origins:
        ds = proto["dates_half_open"][o]
        _need(type(ds) is list and len(ds) == 6, f"dates_half_open.{o}: six ISO dates required")
        for i, x in enumerate(ds):
            _iso(x, f"dates_half_open.{o}[{i}]")
        _need(all(date.fromisoformat(a) < date.fromisoformat(b) for a, b in zip(ds[:-1], ds[1:])),
              f"dates_half_open.{o}: strictly increasing required")
        bc = proto["expected_block_counts"][o]
        _exact_keys(bc, ["T", "C", "M", "V", "E"], f"expected_block_counts.{o}")
        _need(all(_is_int(v) and v > 0 for v in bc.values()), f"expected_block_counts.{o}: positive ints required")
    _need(type(proto["all_origins_exposed"]) is bool, "all_origins_exposed must be bool")
    # This runner implements only the exposed, retrospective configuration. A fresh origin needs a new freeze.
    _need(proto["all_origins_exposed"] is True, "fresh-origin protocols are not supported by this runner")
    _need(proto["fresh_origin"] is None, "fresh_origin must be null when all origins are exposed")
    _exact_keys(proto["seeds"], ["primary", "sensitivity"], "seeds")
    _need(_is_int(proto["seeds"]["primary"]), "seeds.primary must be int")
    sens = proto["seeds"]["sensitivity"]
    _need(type(sens) is list and all(_is_int(s) for s in sens), "seeds.sensitivity must be a list of ints")
    seeds = [proto["seeds"]["primary"]] + sens
    _need(len(set(seeds)) == len(seeds), "seeds must be unique")
    direct = _grid(proto["direct_rho"], 8, "direct_rho")
    surrogate = _grid(proto["surrogate_rho"], 8, "surrogate_rho")
    strong = _grid(proto["direct_rho_strong_B_only"], 4, "direct_rho_strong_B_only")
    _need(min(strong) > max(direct), "strong Direct strengths must exceed the primary Direct grid")
    _str(proto["strong_direct_label"], "strong_direct_label")
    lam = proto["score_shape_lambdas"]
    _need(type(lam) is list and len(lam) >= 1 and all(_is_num(v) and v >= 0 for v in lam)
          and len(set(float(v) for v in lam)) == len(lam), "score_shape_lambdas: unique finite nonnegative")
    knots = proto["hinge_interior_knots"]
    _need(type(knots) is list and knots == [5, 9] and all(_is_int(k) for k in knots), "hinge_interior_knots must be [5, 9]")
    _need(proto["map_constraint_variants"] == ["monotone", "unconstrained"], "map_constraint_variants must be [monotone, unconstrained]")
    fr = proto["target_fractions"]
    _need(type(fr) is list and len(fr) >= 1 and all(type(v) is float and 0 < v < 1 for v in fr)
          and len(set(fr)) == len(fr), "target_fractions: unique floats in (0,1)")
    _need(type(proto["primary_target_fraction"]) is float and proto["primary_target_fraction"] in fr,
          "primary_target_fraction must be one of target_fractions")
    _str(proto["C_map_target"], "C_map_target")
    _str(proto["M_rematch_target"], "M_rematch_target")
    _need(type(proto["matching_tolerance"]) is float and 0 < proto["matching_tolerance"] <= 1e-6, "matching_tolerance")
    w = proto["weighted_score_calibrator"]
    _exact_keys(w, ["enabled", "form", "weight", "rho_grid", "then", "paired_contrast"], "weighted_score_calibrator")
    _need(w["enabled"] is True and w["rho_grid"] == "surrogate_rho", "weighted_score_calibrator must be enabled on surrogate_rho")
    for k in ("form", "weight", "then", "paired_contrast"):
        _str(w[k], f"weighted_score_calibrator.{k}")
    rl = proto["residual_learners"]
    _exact_keys(rl, ["params", "seed", "target", "inputs", "category_vocabulary", "orig_root_required"], "residual_learners")
    _exact_keys(rl["params"], RESID_PARAM_KEYS, "residual_learners.params")
    rp = rl["params"]
    _need(_is_int(rp["n_estimators"]) and rp["n_estimators"] > 0 and _is_num(rp["learning_rate"]) and rp["learning_rate"] > 0
          and _is_int(rp["num_leaves"]) and rp["num_leaves"] > 1 and _is_int(rp["min_child_samples"]) and rp["min_child_samples"] > 0
          and _is_int(rp["n_jobs"]) and _is_int(rp["verbosity"]), "residual_learners.params types")
    _need(rl["seed"] == "run seed", "residual_learners.seed must be 'run seed'")
    _need(rl["orig_root_required"] is True, "residual_learners.orig_root_required must be true")
    _exact_keys(rl["inputs"], ["resid_score", "resid_features"], "residual_learners.inputs")
    _need(rl["inputs"]["resid_score"] == ["s"] and rl["inputs"]["resid_features"] == ["s", "95 v1 predictors"],
          "residual_learners.inputs")
    _str(rl["target"], "residual_learners.target")
    _str(rl["category_vocabulary"], "residual_learners.category_vocabulary")
    a = proto["analysis_A"]
    _exact_keys(a, ["eligible", "slope_guard", "slope_guard_sensitivity", "rmse_guard", "rank", "empty_family",
                    "target_transfer_flag"], "analysis_A")
    _need(a["slope_guard"] == A_SLOPE_GUARD and a["rmse_guard"] == A_RMSE_GUARD and a["target_transfer_flag"] == A_TRANSFER_FLAG
          and a["rank"] == A_RANK, "analysis_A rule strings differ from the implemented (pinned) rules")
    _need(type(a["slope_guard_sensitivity"]) is float and 0 < a["slope_guard_sensitivity"] < TAU_PRIMARY,
          "analysis_A.slope_guard_sensitivity")
    _str(a["eligible"], "analysis_A.eligible")
    _str(a["empty_family"], "analysis_A.empty_family")
    b = proto["analysis_B"]
    _exact_keys(b, ["guards", "rank", "candidates", "fallback", "descriptive_only"], "analysis_B")
    _exact_keys(b["guards"], B_GUARD_KEYS, "analysis_B.guards")
    g = b["guards"]
    _need(all(_is_num(g[k]) and g[k] > 0 for k in B_GUARD_KEYS - {"median_ratio_band"}), "analysis_B.guards numbers")
    band = g["median_ratio_band"]
    _need(type(band) is list and len(band) == 2 and all(_is_num(v) for v in band) and 0 < band[0] < band[1], "median_ratio_band")
    _need(b["rank"] == B_RANK, "analysis_B.rank differs from the implemented rule")
    _need(float(g["rmse_max_rel_native"]) == RMSE_BUDGET_A,
          "analysis_B rmse budget must equal the Analysis A budget (closure.select_v shares one budget)")
    for k in ("candidates", "fallback"):
        _str(b[k], f"analysis_B.{k}")
    _need(type(b["descriptive_only"]) is list and all(type(x) is str for x in b["descriptive_only"]), "analysis_B.descriptive_only")
    inf = proto["inference"]
    _exact_keys(inf, ["bootstrap", "replicates", "sensitivity_clusters", "interval_levels", "margins", "equivalence_rule",
                      "multiplicity", "fitting_uncertainty"], "inference")
    _need(_is_int(inf["replicates"]) and inf["replicates"] >= 1, "inference.replicates must be a positive int")
    _need(inf["sensitivity_clusters"] == ["township", "sale_month"], "inference.sensitivity_clusters")
    _need(inf["interval_levels"] == [0.9, 0.95], "inference.interval_levels must be [0.9, 0.95]")
    _exact_keys(inf["margins"], MARGIN_KEYS, "inference.margins")
    _need(all(_is_num(v) and v > 0 for v in inf["margins"].values()), "inference.margins")
    for k in ("bootstrap", "equivalence_rule", "multiplicity", "fitting_uncertainty"):
        _str(inf[k], f"inference.{k}")
    _need(type(proto["qc_gate_R9"]) is list and all(type(x) is str for x in proto["qc_gate_R9"]) and proto["qc_gate_R9"], "qc_gate_R9")
    ap = proto["approvals"]
    _exact_keys(ap, ["private_retrospective_execution", "publication", "fresh_cohort_nonexposure"], "approvals")
    _need(type(ap["private_retrospective_execution"]) is bool, "approvals.private_retrospective_execution must be bool")
    _need(type(ap["publication"]) is bool, "approvals.publication must be bool")
    _need(ap["fresh_cohort_nonexposure"] == "not_applicable_all_origins_exposed",
          "approvals.fresh_cohort_nonexposure: only 'not_applicable_all_origins_exposed' is valid with all origins exposed")
    so = proto["signoffs"]
    _exact_keys(so, SIGNOFF_KEYS, "signoffs")
    _need(all(type(v) is bool for v in so.values()), "signoffs must be bools")
    sb = proto["signoff_basis"]
    _need(type(sb) is dict and set(sb) <= SIGNOFF_KEYS and all(type(v) is str and v for v in sb.values()), "signoff_basis")
    if mode == "substantive":
        _need(proto["status"] == "FROZEN", "substantive mode requires status FROZEN")
        _need(ap["private_retrospective_execution"] is True, "substantive mode requires approvals.private_retrospective_execution true")
        _need(all(so[k] is True for k in SIGNOFF_KEYS), "substantive mode requires all six signoffs exactly true")
    return dict(
        origins=list(origins), seeds=seeds, direct=direct, surrogate=surrogate, strong=strong,
        lambdas=[float(v) for v in lam], knots=list(knots), fractions=list(fr), primary_r=proto["primary_target_fraction"],
        match_tol=float(proto["matching_tolerance"]), tau=TAU_PRIMARY, tau_sens=float(a["slope_guard_sensitivity"]),
        budget=RMSE_BUDGET_A, transfer_tol=TRANSFER_FLAG_TOL, prb=float(g["abs_prb_max"]), vei=float(g["abs_vei_point_max_pp"]),
        cod_cap=float(g["cod_max_increase_abs_points_vs_native"]), level=(float(band[0]), float(band[1])),
        resid_params=dict(rp), reps=int(inf["replicates"]), margins={k: float(v) for k, v in inf["margins"].items()},
        publication=ap["publication"])


def load_protocol(path, mode, pin=True):
    raw = open(path, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    if pin:
        _need(sha == FROZEN_PROTOCOL_SHA256, f"protocol sha256 {sha} is not the author-approved freeze {FROZEN_PROTOCOL_SHA256}")
    try:
        proto = json.loads(raw.decode("utf-8"), parse_constant=lambda c: (_ for _ in ()).throw(Refused(f"non-finite constant {c}")))
    except ValueError as exc:
        raise Refused(f"protocol is not valid JSON: {exc}") from None
    return proto, sha, validate_protocol(proto, mode)


def check_run_id(run_id, mode):
    _need(type(run_id) is str and RUN_ID_RE.match(run_id), "run_id must match [A-Za-z0-9][A-Za-z0-9._-]{0,63}")
    if mode == "technical_smoke":
        _need(run_id.startswith("smoke-"), "technical-smoke run_id must start with 'smoke-'")
    else:
        _need(not run_id.startswith("smoke-"), "substantive run_id must not start with 'smoke-'")


def check_identity(params, origin, seed):
    _need(origin in params["origins"], f"origin {origin!r} not in protocol")
    _need(type(seed) is int and seed in params["seeds"], f"seed {seed!r} not in protocol seeds")


def task_table(params):
    """Exact bank: 0 native, 1 custom_zero, 2-9 Direct, 10-17 Surrogate, 18-21 strong Direct (Analysis B only)."""
    t = [("native", 0.0), ("custom_zero", 0.0)] + [("direct", r) for r in params["direct"]] \
        + [("surrogate", r) for r in params["surrogate"]] + [("direct_strong", r) for r in params["strong"]]
    _need(len(t) == N_TASKS, "bank must have 22 tasks")
    return t


# ---------------------------------------------------------------- paths
def _inside(path, root):
    return path == root or path.startswith(root.rstrip(os.sep) + os.sep)


def resolve_private_root(path, allow_tmp=False):
    """realpath FIRST (before any chdir); refuse inside this repository or any Git work tree."""
    _need(isinstance(path, str) and path, "private root required")
    real = os.path.realpath(path)
    _need(not _inside(real, REPO_ROOT), f"private root {real} resolves inside the repository")
    if not allow_tmp:
        _need(not any(_inside(real, t) for t in ("/tmp", "/var/tmp", "/dev/shm")), "private root must not be node-local /tmp")
    probe = real
    while True:                      # stat-only walk up the ancestors; no traversal
        _need(not os.path.exists(os.path.join(probe, ".git")), f"private root {real} is inside a Git work tree ({probe})")
        parent = os.path.dirname(probe)
        if parent == probe:
            break
        probe = parent
    return real


def resolve_existing_dir(path, what):
    _need(isinstance(path, str) and path, f"{what} required")
    real = os.path.realpath(path)
    _need(os.path.isdir(real), f"{what} {real} is not a directory")
    return real


# ---------------------------------------------------------------- hashing
def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(path, chunk=1 << 22):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(chunk), b""):
            h.update(blk)
    return h.hexdigest()


def sanitize(obj):
    """JSON-safe, deterministic: NaN/inf -> None, numpy scalars -> python, tuples -> lists."""
    import numpy as np
    if isinstance(obj, dict):
        return {str(k): sanitize(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [sanitize(v) for v in obj]
    if isinstance(obj, np.ndarray):
        return [sanitize(v) for v in obj.tolist()]
    if isinstance(obj, (bool, np.bool_)):
        return bool(obj)
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (float, np.floating)):
        v = float(obj)
        return v if math.isfinite(v) else None
    return obj


def canonical_json_bytes(obj):
    return (json.dumps(sanitize(obj), sort_keys=True, indent=1, allow_nan=False) + "\n").encode("utf-8")


def canonical_json_hash(obj):
    return sha256_bytes(json.dumps(sanitize(obj), sort_keys=True, separators=(",", ":"), allow_nan=False).encode())


def code_files():
    names = sorted(f for f in os.listdir(HERE) if f.startswith("tp_") and f.endswith(".py"))
    paths = [os.path.join(HERE, f) for f in names]
    paths += [os.path.join(HELPERS, f) for f in sorted(os.listdir(HELPERS)) if f.endswith(".py")]
    return paths


def code_sha256():
    """sha256 over (relative name, length, bytes) of tp_*.py and the copied helpers, sorted."""
    h = hashlib.sha256()
    per = {}
    for p in code_files():
        rel = os.path.relpath(p, HERE)
        b = open(p, "rb").read()
        per[rel] = sha256_bytes(b)
        h.update(rel.encode() + b"\0" + len(b).to_bytes(8, "little") + b)
    return h.hexdigest(), per


def key_order_digest(keys, blocks):
    h = hashlib.sha256()
    for k, b in zip(keys, blocks):
        kb = str(k).encode("utf-8")
        h.update(len(kb).to_bytes(4, "little") + kb + str(b).encode("ascii"))
    return h.hexdigest()


def content_digest(keys, values):
    """Keys (in order) plus little-endian float64 values."""
    import numpy as np
    h = hashlib.sha256()
    for k in keys:
        kb = str(k).encode("utf-8")
        h.update(len(kb).to_bytes(4, "little") + kb)
    h.update(np.ascontiguousarray(np.asarray(values, dtype="<f8")).tobytes())
    return h.hexdigest()


# ---------------------------------------------------------------- no-clobber writes
def write_once_bytes(path, data):
    """Exclusive create; never overwrites."""
    with open(path, "xb") as f:
        f.write(data)


def write_once_json(path, obj):
    write_once_bytes(path, canonical_json_bytes(obj))


def link_once(tmp_path, final_path):
    """Atomic no-clobber publish of a single file (hard link fails if final exists)."""
    os.link(tmp_path, final_path)
    os.unlink(tmp_path)


def make_tmp_dir(parent, stem):
    os.makedirs(parent, exist_ok=True)
    d = os.path.join(parent, f".tmp-{stem}-{os.getpid()}-{uuid.uuid4().hex[:12]}")
    os.mkdir(d)
    return d


def publish_dir(tmp, final):
    """Atomic rename of a complete temp dir. Returns True if published, False if another writer won."""
    if os.path.lexists(final):
        shutil.rmtree(tmp)
        return False
    try:
        os.rename(tmp, final)
    except OSError:
        shutil.rmtree(tmp, ignore_errors=True)
        return False
    return True


def numeric_env():
    from numpy.core._multiarray_umath import __cpu_features__ as feats
    return dict(env={k: os.environ.get(k) for k in NUMERIC_ENV},
                numpy_avx512_dispatch_enabled=sorted(k for k in NPY_DISABLE.split() if feats.get(k)))


def require_numeric_env():
    """CLIs only (tests call the library functions directly)."""
    ne = numeric_env()
    bad = [k for k, v in NUMERIC_ENV.items() if ne["env"][k] != v]
    _need(not bad, f"numeric environment not set for cross-node reproducibility: {bad} (export {NUMERIC_ENV})")
    _need(not ne["numpy_avx512_dispatch_enabled"], f"numpy AVX-512 dispatch still enabled: {ne['numpy_avx512_dispatch_enabled']}")
    return ne
