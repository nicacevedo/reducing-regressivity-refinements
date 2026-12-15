#!/usr/bin/env python3
"""Track P stage 1: fit ONE base generator (task 0..21) on block T for one run/origin/seed, and score every
block T/C/M/V/E with that same generator.

Tasks: 0 native, 1 custom_zero, 2-9 Direct (direct_rho), 10-17 Surrogate (surrogate_rho),
18-21 strong Direct (direct_rho_strong_B_only; family 'direct_strong'; Analysis B only).

Private outputs (outside every Git work tree; resolved with realpath before chdir):
  PRIV/run=<id>/origin=<o>/seed=<s>/task=<tt>/{predictions.parquet, meta.json[, labels_dev.parquet]}
  PRIV/run=<id>/sealed_E/origin=<o>/labels_E.parquet          (task 0 only; written once, never overwritten)
predictions.parquet holds stable_key, block, y_pred_log only (no labels). The task directory is built in a temp
directory and published by one atomic rename (first writer wins). A second writer (redundant replica or requeue)
never modifies the published directory: it compares its own hashes with the published meta.json and records
seed=<s>/redundant_checks/task=<tt>_job=<id>.json (no-clobber), then exits 0. An incomplete existing task
directory is refused.

Usage:
  python3 -I tp_fit.py --orig-root R --protocol P --run-id ID --origin O --seed S --task T --priv-root D
                       [--technical-smoke]
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import socket
import sys
import time
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.realpath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from tp_freeze import (N_TASKS, SMOKE_MAX_TREES, Refused, canonical_json_bytes, canonical_json_hash,  # noqa: E402
                       check_identity, check_run_id, code_sha256, content_digest, key_order_digest, link_once,
                       load_protocol, make_tmp_dir, publish_dir, require_numeric_env, resolve_existing_dir,
                       resolve_private_root, sha256_file, task_table)

REQUIRED_META = ("run_id", "origin", "seed", "task", "family", "rho", "technical_smoke", "protocol_sha256", "code_sha256",
                 "data_sha256", "feature_sha256", "config_sha256", "block_counts", "alignment_sha256", "key_order_sha256",
                 "pred_sha256", "pred_dev_content_sha256", "pred_E_content_sha256", "feature_rows_sha256",
                 "orig_sources_sha256", "t_prediction_gate", "n_estimators")


def task_dir_complete(d, task):
    """True only if meta.json parses, has every required key and every file hash verifies."""
    try:
        m = json.load(open(os.path.join(d, "meta.json")))
    except (OSError, ValueError):
        return False
    if any(k not in m for k in REQUIRED_META) or m.get("task") != task:
        return False
    if not os.path.isfile(os.path.join(d, "predictions.parquet")) or sha256_file(os.path.join(d, "predictions.parquet")) != m["pred_sha256"]:
        return False
    if task == 0:
        p = os.path.join(d, "labels_dev.parquet")
        if not os.path.isfile(p) or sha256_file(p) != m.get("labels_dev_sha256"):
            return False
    return True


def redundant_check(seed_dir, final, task, own, own_labels_dev):
    """Second writer: compare own outputs with the published first writer's; record, never overwrite."""
    ex = json.load(open(os.path.join(final, "meta.json")))
    keys = ("pred_sha256", "pred_dev_content_sha256", "pred_E_content_sha256", "alignment_sha256", "key_order_sha256",
            "config_sha256", "code_sha256", "data_sha256", "feature_rows_sha256")
    rec = dict(schema="track_p_redundant_check/1", task=task, match_all=all(own.get(k) == ex.get(k) for k in keys),
               fields={k: dict(match=own.get(k) == ex.get(k), own=own.get(k), published=ex.get(k)) for k in keys},
               labels_dev_match=None if task != 0 else own_labels_dev == ex.get("labels_dev_sha256"),
               own=dict(host=own["host"], slurm_job_id=own["slurm_job_id"], array=own["slurm_array_job_id"],
                        restart=own["slurm_restart_count"], fit_seconds=own["fit_seconds"]),
               published=dict(host=ex.get("host"), slurm_job_id=ex.get("slurm_job_id"), array=ex.get("slurm_array_job_id"),
                              fit_seconds=ex.get("fit_seconds")))
    d = os.path.join(seed_dir, "redundant_checks")
    os.makedirs(d, exist_ok=True)
    tag = f"{own['slurm_job_id'] or 'nojob'}_r{own['slurm_restart_count'] or 0}_p{os.getpid()}"
    try:
        with open(os.path.join(d, f"task={task:02d}_job={tag}.json"), "xb") as fh:
            fh.write(canonical_json_bytes(rec))
    except FileExistsError:
        pass
    if not rec["match_all"]:
        print(json.dumps(dict(determinism_finding="redundant replica differs from the published task", task=task,
                              differing=[k for k in keys if not rec["fields"][k]["match"]])))
    return dict(match_all=rec["match_all"])


def make_model(family, rho, params, F):
    if family == "native":
        return F["native"](params)
    if family in ("custom_zero", "direct", "direct_strong"):
        return F["cov"](rho=rho, ratio_mode="diff", match_native_init=True, zero_grad_tol=1e-12,
                        early_stopping_rounds=None, lgbm_params=dict(params), verbose=False)
    if family == "surrogate":
        return F["smooth"](rho=rho, ratio_mode="diff", weighting_proxy_mode="identity", match_native_init=True,
                           zero_grad_tol=1e-12, early_stopping_rounds=None, lgbm_params=dict(params), verbose=False)
    raise Refused(f"unknown family {family}")


def write_sealed_E(run_dir, origin, df):
    """labels_E.parquet, written once. If it exists (another seed's task 0), its rows must be identical."""
    from tp_data import feature_rows_digest
    sealed_dir = os.path.join(run_dir, "sealed_E", f"origin={origin}")
    os.makedirs(sealed_dir, exist_ok=True)
    final = os.path.join(sealed_dir, "labels_E.parquet")
    rows_sha = feature_rows_digest(df)
    if not os.path.lexists(final):
        tmp = os.path.join(sealed_dir, f".tmp-labels_E-{os.getpid()}-{time.time_ns()}.parquet")
        df.to_parquet(tmp, index=False)
        try:
            link_once(tmp, final)
        except FileExistsError:
            os.unlink(tmp)
    existing = pd.read_parquet(final)
    if feature_rows_digest(existing) != rows_sha:
        raise Refused("sealed E labels already exist with different content; never overwritten")
    return os.path.relpath(final, run_dir), sha256_file(final), rows_sha


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--orig-root", required=True)
    ap.add_argument("--protocol", required=True)
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--origin", required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--task", type=int, required=True)
    ap.add_argument("--priv-root", required=True)
    ap.add_argument("--technical-smoke", action="store_true")
    A = ap.parse_args(argv)
    mode = "technical_smoke" if A.technical_smoke else "substantive"
    t_start = datetime.now(timezone.utc).isoformat()

    # ---- resolve every path BEFORE any chdir
    priv = resolve_private_root(A.priv_root)
    num_env = require_numeric_env()
    proto_path = os.path.realpath(A.protocol)
    orig_root = resolve_existing_dir(A.orig_root, "ORIG_ROOT")
    proto, psha, P = load_protocol(proto_path, mode)
    check_run_id(A.run_id, mode)
    check_identity(P, A.origin, A.seed)
    tasks = task_table(P)
    if not (type(A.task) is int and 0 <= A.task < N_TASKS):
        raise Refused(f"task must be in 0..{N_TASKS - 1}")
    family, rho = tasks[A.task]
    run_dir = os.path.join(priv, f"run={A.run_id}")
    seed_dir = os.path.join(run_dir, f"origin={A.origin}", f"seed={A.seed}")
    final = os.path.join(seed_dir, f"task={A.task:02d}")
    if os.path.lexists(final) and not task_dir_complete(final, A.task):
        raise Refused(f"{final} exists but is incomplete; never overwritten (use a new run_id)")
    # A complete final dir does not stop the fit: this task then acts as a redundant replica. It never modifies
    # the published dir; it records a determinism check under seed=<s>/redundant_checks/ (first writer wins).
    code_sha, code_per = code_sha256()

    from tp_data import KEY_COL, PIN_COL, TOWN_COL, WRAPPER, OrigRoot, feature_rows_digest
    orig = OrigRoot(orig_root)
    data_sha = orig.data_sha256()
    pred_expected, cat_expected = orig.predictors()
    feature_sha = orig.feature_sha256()
    params = orig.lgbm_params(A.seed, A.technical_smoke)
    if A.technical_smoke and params["n_estimators"] > SMOKE_MAX_TREES:
        raise Refused("technical smoke must use <= 20 trees")
    config_sha = orig.config_sha256(A.seed, A.technical_smoke)
    sources, orig_head = orig.sources()
    os.chdir(orig_root)                                    # authors' code expects its own root
    full, pred_cols, cat_cols, TARGET, DATE = orig.load_canonical()
    if pred_cols != pred_expected or cat_cols != cat_expected:
        raise Refused("loader predictor/categorical lists differ from params.yaml")
    sys.path[:0] = [orig_root]
    from run_temporal_cv import _native_lgbm_estimator  # noqa: E402
    from soft_constrained_models.boosting_models import LGBCovPenalty, LGBSmoothPenalty  # noqa: E402
    factory = dict(native=_native_lgbm_estimator, cov=LGBCovPenalty, smooth=LGBSmoothPenalty)

    # ---- blocks (exact half-open dates), alignment digest over every kept row BEFORE splitting
    dates = pd.to_datetime(full[DATE])
    bounds = [pd.Timestamp(x) for x in proto["dates_half_open"][A.origin]]
    block = pd.Series(pd.NA, index=full.index, dtype="object")
    for name, lo, hi in zip(proto["block_order"], bounds[:-1], bounds[1:]):
        block[(dates >= lo) & (dates < hi)] = name
    keep = block.notna().to_numpy()
    full = full.loc[keep].reset_index(drop=True)
    block = block[keep].reset_index(drop=True).astype(str).to_numpy()
    dates = dates[keep].reset_index(drop=True)
    counts = {b: int((block == b).sum()) for b in "TCMVE"}
    if counts != proto["expected_block_counts"][A.origin]:
        raise Refused(f"block counts {counts} != expected {proto['expected_block_counts'][A.origin]}")
    keys = full[KEY_COL].astype(str).to_numpy()
    y = np.log(full[TARGET].to_numpy(float))
    if not np.isfinite(y).all():
        raise Refused("non-finite log sale price")
    sys.path.insert(0, os.path.join(HERE, "helpers"))
    from track_p import alignment_digest  # noqa: E402
    alignment = alignment_digest(keys, np.asarray(dates.to_numpy(), dtype="datetime64[D]"), y)
    key_order = key_order_digest(keys, block)
    X = full[pred_cols]
    feature_rows = {b: feature_rows_digest(X[block == b]) for b in "TCMVE"}

    # ---- fit on T; category vocabulary observed in T only (unseen -> NaN) for every scored block
    from tp_core import observed_categories
    T = block == "T"
    Xtr = X[T].copy()
    Xall = X.copy()
    vocab_sizes = {}
    for col in cat_cols:
        cats = observed_categories(Xtr[col])
        Xtr[col] = pd.Categorical(Xtr[col], categories=cats)
        Xall[col] = pd.Categorical(Xall[col], categories=cats)
        vocab_sizes[col] = dict(T=len(cats), n_scored_rows_unseen=int(Xall[col].isna().sum() - X[col].isna().sum()))
    t0 = time.perf_counter()
    model = make_model(family, rho, params, factory)
    model.fit(Xtr, y[T])
    fit_secs = time.perf_counter() - t0
    f = np.asarray(model.predict(Xall), dtype=float).reshape(-1)
    fT = np.asarray(model.predict(Xtr), dtype=float).reshape(-1)
    gate_diff = float(np.max(np.abs(f[T] - fT)))
    gate = dict(max_abs_diff=gate_diff, exact_equal=bool(np.array_equal(f[T], fT)), tolerance=1e-12,
                passed=bool(gate_diff <= 1e-12))
    if not gate["passed"]:
        raise Refused(f"T-prediction consistency gate failed (max |diff| {gate_diff})")
    Xn = X.copy()            # diagnostic: predict-time remap of the old adapter's full-vocabulary astype frame
    for col in cat_cols:
        Xn[col] = Xn[col].astype("category")
    naive_diff = float(np.max(np.abs(np.asarray(model.predict(Xn), float).reshape(-1) - f)))
    del Xn
    if not np.isfinite(f).all():
        print(json.dumps(dict(warning="non-finite predictions", n=int((~np.isfinite(f)).sum()))))

    # ---- write (temp dir -> atomic rename)
    dev = block != "E"
    tmp = make_tmp_dir(seed_dir, f"task={A.task:02d}")
    pred_path = os.path.join(tmp, "predictions.parquet")
    pd.DataFrame({"stable_key": keys, "block": block, "y_pred_log": f}).to_parquet(pred_path, index=False)
    meta = dict(
        schema="track_p_fit_meta/1", run_id=A.run_id, origin=A.origin, seed=A.seed, task=A.task, family=family, rho=rho,
        n_estimators=int(params["n_estimators"]), technical_smoke=bool(A.technical_smoke),
        not_for_analysis=bool(A.technical_smoke), mode=mode, protocol_sha256=psha, code_sha256=code_sha,
        code_files=code_per, data_sha256=data_sha, feature_sha256=feature_sha, config_sha256=config_sha,
        lgbm_params=params, wrapper=WRAPPER, orig_sources=sources, orig_sources_sha256=canonical_json_hash(sources),
        orig_git_head=orig_head, block_counts=counts, alignment_sha256=alignment, key_order_sha256=key_order,
        feature_rows_sha256=feature_rows, pred_sha256=sha256_file(pred_path),
        pred_dev_content_sha256=content_digest(keys[dev], f[dev]), pred_E_content_sha256=content_digest(keys[~dev], f[~dev]),
        n_nonfinite_pred={b: int((~np.isfinite(f[block == b])).sum()) for b in "TCMVE"},
        t_prediction_gate=gate, naive_category_max_abs_diff=naive_diff, T_vocabulary=vocab_sizes, fit_seconds=fit_secs,
        labels_dev_sha256=None, labels_dev_rows_sha256=None, labels_E_sha256=None, labels_E_rows_sha256=None,
        sealed_E_relpath=None,
        numeric_env=num_env,
        environment=dict(python=platform.python_version(), numpy=np.__version__, pandas=pd.__version__,
                         **{m: __import__(m).__version__ for m in ("lightgbm", "sklearn", "scipy", "pyarrow")}),
        host=socket.gethostname(), slurm_job_id=os.environ.get("SLURM_JOB_ID"),
        slurm_array_job_id=os.environ.get("SLURM_ARRAY_JOB_ID"), slurm_array_task_id=os.environ.get("SLURM_ARRAY_TASK_ID"),
        slurm_restart_count=os.environ.get("SLURM_RESTART_COUNT"), started_utc=t_start)
    if A.task == 0:
        ld = pd.DataFrame({"stable_key": keys[dev], "block": block[dev], "y_true_log": y[dev]})
        lpath = os.path.join(tmp, "labels_dev.parquet")
        ld.to_parquet(lpath, index=False)
        E = ~dev
        le = pd.DataFrame({"stable_key": keys[E], "y_true_log": y[E], "meta_pin": full.loc[E, PIN_COL].astype(str).to_numpy(),
                           "meta_township_code": full.loc[E, TOWN_COL].astype(str).to_numpy(),
                           "sale_month": dates[E].dt.strftime("%Y-%m").to_numpy()})
        rel, esha, erows = write_sealed_E(run_dir, A.origin, le)
        meta.update(labels_dev_sha256=sha256_file(lpath), labels_dev_rows_sha256=feature_rows_digest(ld),
                    labels_E_sha256=esha, labels_E_rows_sha256=erows, sealed_E_relpath=rel)
    meta["finished_utc"] = datetime.now(timezone.utc).isoformat()
    with open(os.path.join(tmp, "meta.json"), "xb") as fh:
        fh.write(canonical_json_bytes(meta))
    own_labels_dev = meta.get("labels_dev_sha256")
    if publish_dir(tmp, final):
        status, check = "published", None
    elif task_dir_complete(final, A.task):
        status, check = "redundant_replica_checked_not_modified", redundant_check(seed_dir, final, A.task, meta, own_labels_dev)
    else:
        raise Refused(f"{final} appeared incomplete during publish")
    print(json.dumps(dict(status=status, task=A.task, family=family, rho=rho, n_estimators=meta["n_estimators"],
                          technical_smoke=meta["technical_smoke"], fit_seconds=fit_secs, gate=gate,
                          naive_category_max_abs_diff=naive_diff, task_dir=final, redundant_check=check)))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Refused as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        sys.exit(3)
