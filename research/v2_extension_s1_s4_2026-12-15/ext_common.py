"""Shared plumbing for the v2 extension (S1-S4). Reuses the vetted Track P modules read-only.

- The frozen addendum is pinned by sha256 (ADDENDUM_SHA256); the original protocol by its own pin.
- Private outputs go under PRIV_ROOT/run=<ext run>/... (outside Git; tp_freeze path guard).
- Shared-draw bootstrap: one whole-cluster index vector per replicate, used for every cell
  (adapted from the synthetic-tested reference shared_draw_reference.py; the draw algorithm is
  identical to tp_core.paired_cluster_ext so that the parity gate can reproduce p1 intervals).
"""
from __future__ import annotations

import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
TP = os.path.realpath(os.path.join(HERE, "..", "track_p_production_2026-12-15"))
if TP not in sys.path:
    sys.path.insert(0, TP)

import numpy as np  # noqa: E402

import tp_core as TC  # noqa: E402,F401
from tp_freeze import (Refused, canonical_json_bytes, load_protocol, make_tmp_dir, publish_dir,  # noqa: E402,F401
                       resolve_private_root, sha256_bytes, sha256_file, task_table)

ADDENDUM = os.path.join(HERE, "addendum_frozen.json")
ADDENDUM_SHA256 = "908984191ed7aef92e91fc542401ab17e5d4980c021344dc7664a0c9552ab992"
PROTOCOL = os.path.join(TP, "protocol_frozen.json")
SOURCE_RUN = "p1-20261215"
EXT_RUN = "ext-20261215"
CLUSTERS = ("pin", "township", "sale_month")
EXT_FILES = ("ext_common.py", "s1_core.py", "s1_select.py", "s1_evaluate.py", "s3_frontier.py", "s4_trend.py")


def load_addendum(path=ADDENDUM, pin=True):
    raw = open(path, "rb").read()
    if pin and sha256_bytes(raw) != ADDENDUM_SHA256:
        raise Refused("addendum sha256 differs from the frozen pin")
    A = json.loads(raw)
    if A.get("status") != "FROZEN" or A.get("run_id") != EXT_RUN or A["source_run"]["run_id"] != SOURCE_RUN:
        raise Refused("addendum is not the frozen ext-20261215 addendum")
    return A, sha256_bytes(raw)


def load_original_protocol():
    proto, psha, P = load_protocol(PROTOCOL, "substantive", pin=True)
    return proto, psha, P


def ext_code_sha256():
    """Per-file sha256 of the extension code present at run time (stages are added over time, so per file)."""
    return {f: sha256_file(os.path.join(HERE, f)) for f in EXT_FILES if os.path.exists(os.path.join(HERE, f))}


def git_head():
    try:
        import subprocess
        return subprocess.run(["git", "-C", HERE, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    except Exception:  # noqa: BLE001
        return None


def p1_paths(priv, origin, seed):
    run = os.path.join(priv, f"run={SOURCE_RUN}")
    return dict(run=run, bank=os.path.join(run, f"origin={origin}", f"seed={seed}"),
                sel=os.path.join(run, "selection", f"origin={origin}", f"seed={seed}"),
                ev=os.path.join(run, "evaluation", f"origin={origin}", f"seed={seed}"))


def ext_paths(priv, stage, origin=None, seed=None):
    run = os.path.join(priv, f"run={EXT_RUN}", stage)
    if origin is None:
        return run
    return os.path.join(run, f"origin={origin}", f"seed={seed}")


def write_json_once(path, obj):
    with open(path, "xb") as fh:
        fh.write(canonical_json_bytes(obj))
    return sha256_file(path)


# ------------------------------------------------------------------ shared draws
def bank_seed(master_seed, bank, cluster_kind):
    payload = f"S1-shared-v1|{master_seed}|{bank}|{cluster_kind}".encode()
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "little")


def cluster_groups(cluster):
    cluster = np.asarray(cluster)
    if cluster.ndim != 1 or len(cluster) == 0:
        raise ValueError("bad cluster input")
    if cluster.dtype.kind not in "US" or np.any(cluster == ""):
        raise ValueError("cluster labels must be nonempty canonical strings")
    _, inv = np.unique(cluster, return_inverse=True)
    k = int(inv.max()) + 1
    if k < 2:
        raise ValueError("need >=2 clusters")
    order = np.argsort(inv, kind="stable")
    groups = np.split(order, np.cumsum(np.bincount(inv))[:-1])
    return groups


def draw_indices(cluster, reps, seed):
    """Identical algorithm to tp_core.paired_cluster_ext: same seed -> same index vectors."""
    if reps < 1:
        raise ValueError("reps must be >= 1")
    groups = cluster_groups(cluster)
    k = len(groups)
    rng = np.random.default_rng(seed)
    for rep in range(reps):
        idx = np.concatenate([groups[j] for j in rng.integers(k, size=k)])
        idx.setflags(write=False)
        yield rep, idx


def idx_hash(idx):
    return hashlib.sha256(np.asarray(idx, dtype="<i8").tobytes()).hexdigest()


def evaluate_shared(y, predictions, cluster, metrics, contrasts, reps, seed, keep_samples=True):
    """metrics(y, f) -> dict of finite scalars; contrasts(cell_metrics) -> dict of finite scalars.
    One shared resample per replicate for all cells; an invalid replicate raises (never dropped).
    Returns point cells/contrasts, percentile intervals (np.quantile default method, as paired_cluster_ext),
    two-sided percentile p-values, draw fingerprints."""
    y = np.asarray(y, dtype=float)
    if y.ndim != 1 or len(y) != len(cluster) or not np.isfinite(y).all():
        raise ValueError("invalid outcomes or cluster alignment")
    if not predictions:
        raise ValueError("empty candidate roster")
    pred = {k: np.asarray(v, dtype=float) for k, v in sorted(predictions.items())}
    if any(f.shape != y.shape or not np.isfinite(f).all() for f in pred.values()):
        raise ValueError("nonfinite/misaligned predictions")

    def checked(d):
        if not d or not all(np.ndim(v) == 0 and np.isfinite(v) for v in d.values()):
            raise ValueError("invalid metric/contrast; no draw deletion")
        return {k: float(v) for k, v in sorted(d.items())}

    def at(idx):
        cell = {k: checked(metrics(y[idx], f[idx])) for k, f in pred.items()}
        if len({tuple(m) for m in cell.values()}) != 1:
            raise ValueError("inconsistent metric keys")
        return cell, checked(contrasts(cell))

    point_cells, point = at(np.arange(len(y)))
    sample, fps = [], []
    for rep, idx in draw_indices(cluster, reps, seed):
        _, d = at(idx)
        if tuple(d) != tuple(point):
            raise ValueError("contrast schema changed")
        sample.append(list(d.values()))
        fps.append(idx_hash(idx))
    S = np.asarray(sample)
    lo95, lo90, hi90, hi95 = np.quantile(S, [.025, .05, .95, .975], axis=0)
    p = np.minimum(1.0, 2 * np.minimum((1 + (S <= 0).sum(0)) / (reps + 1), (1 + (S >= 0).sum(0)) / (reps + 1)))
    groups = cluster_groups(cluster)
    sizes = np.array([len(g) for g in groups])
    out = dict(cells=point_cells, point=point, reps=reps, seed=int(seed), clusters=int(len(groups)),
               largest_cluster=int(sizes.max()), cluster_size_cv=float(sizes.std() / sizes.mean()),
               n_unique_draws=len(set(fps)), draws_fingerprint=hashlib.sha256("".join(fps).encode()).hexdigest(),
               intervals={k: dict(point=float(point[k]), lo90=float(lo90[i]), hi90=float(hi90[i]), lo95=float(lo95[i]),
                                  hi95=float(hi95[i]), p_two_sided=float(p[i])) for i, k in enumerate(point)})
    if keep_samples:
        out["samples"] = S
        out["draw_hashes"] = fps
    return out
