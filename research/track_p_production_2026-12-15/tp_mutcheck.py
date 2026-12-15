#!/usr/bin/env python3
"""Track P QC: E-isolation check on a real bank. Copies the bank (22 task dirs + sealed E) of one run/origin/seed
into two private work roots: 'control' (unchanged) and 'mutated' (E labels shifted by noise, E prediction rows of
every task replaced by noise with some NaN; meta.json untouched). Runs tp_select on both and compares every
selection artifact byte-for-byte with the original sealed selection. Then confirms that evaluation refuses the
mutated copy (its E artifacts no longer match the bank hashes).

Writes a small aggregate report (no row-level data) to WORK/mutcheck_report.json and, if --agg-out is given,
AGG_OUT/run=<id>/origin=<o>/seed=<s>/qc/mutcheck_report.json (no-clobber).

Usage: python3 -I tp_mutcheck.py --orig-root R --protocol P --run-id ID --origin O --seed S --priv-root SRC
                                 --work-root WORK [--agg-out OUT] [--technical-smoke]
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import socket
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import tp_evaluate as EV  # noqa: E402
import tp_select as S  # noqa: E402
from tp_freeze import Refused, canonical_json_bytes, resolve_existing_dir, resolve_private_root  # noqa: E402


def copy_bank(src_run, dst_run, origin, seed):
    os.makedirs(dst_run)
    shutil.copytree(os.path.join(src_run, f"origin={origin}", f"seed={seed}"), os.path.join(dst_run, f"origin={origin}", f"seed={seed}"),
                    ignore=shutil.ignore_patterns(".tmp-*", "redundant_checks"))
    shutil.copytree(os.path.join(src_run, "sealed_E", f"origin={origin}"), os.path.join(dst_run, "sealed_E", f"origin={origin}"))


def mutate(dst_run, origin, seed, rng):
    ep = os.path.join(dst_run, "sealed_E", f"origin={origin}", "labels_E.parquet")
    le = pd.read_parquet(ep)
    le["y_true_log"] = le["y_true_log"] + rng.normal(0, 1, len(le))
    le.to_parquet(ep, index=False)
    bank = os.path.join(dst_run, f"origin={origin}", f"seed={seed}")
    n_nan = 0
    for t in range(22):
        pp = os.path.join(bank, f"task={t:02d}", "predictions.parquet")
        df = pd.read_parquet(pp)
        e = (df["block"] == "E").to_numpy()
        v = df["y_pred_log"].to_numpy().copy()
        v[e] = rng.normal(12, 2, e.sum())
        v[np.flatnonzero(e)[:25]] = np.nan
        n_nan += 25
        df["y_pred_log"] = v
        df.to_parquet(pp, index=False)
    return dict(n_E_labels_mutated=int(len(le)), n_E_pred_nan=n_nan)


def files(d):
    return {n: open(os.path.join(d, n), "rb").read() for n in sorted(os.listdir(d))}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    for a in ("--orig-root", "--protocol", "--run-id", "--origin", "--priv-root", "--work-root"):
        ap.add_argument(a, required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--agg-out", default=None)
    ap.add_argument("--technical-smoke", action="store_true")
    A = ap.parse_args(argv)
    mode = "technical_smoke" if A.technical_smoke else "substantive"
    src = resolve_private_root(A.priv_root)
    from tp_freeze import require_numeric_env
    print(json.dumps(dict(numeric_env=require_numeric_env())))
    work = resolve_private_root(A.work_root)
    if os.path.lexists(work):
        raise Refused(f"work root {work} exists; use a new one")
    from tp_data import OrigRoot
    orig = OrigRoot(resolve_existing_dir(A.orig_root, "ORIG_ROOT"))
    proto = os.path.realpath(A.protocol)
    src_run = os.path.join(src, f"run={A.run_id}")
    orig_sel = S.paths(src, A.run_id, A.origin, A.seed)["sel"]
    S.verify_sealed(orig_sel)
    ref = files(orig_sel)
    rep = dict(schema="track_p_mutcheck/1", run_id=A.run_id, origin=A.origin, seed=A.seed, mode=mode, host=socket.gethostname(),
               slurm_job_id=os.environ.get("SLURM_JOB_ID"), variants={})
    rng = np.random.default_rng(20261215)
    for variant in ("control", "mutated"):
        root = os.path.join(work, variant)
        copy_bank(src_run, os.path.join(root, f"run={A.run_id}"), A.origin, A.seed)
        info = mutate(os.path.join(root, f"run={A.run_id}"), A.origin, A.seed, rng) if variant == "mutated" else {}
        agg = os.path.join(root, "agg")
        sel = S.run_select(protocol=proto, run_id=A.run_id, origin=A.origin, seed=A.seed, priv_root=root, orig=orig, mode=mode,
                           agg_out=agg)
        got = files(sel)
        rep["variants"][variant] = dict(info, files_identical_to_original={n: got.get(n) == b for n, b in ref.items()},
                                        all_identical=got == ref)
        if variant == "mutated":
            try:
                EV.run_prepare(protocol=proto, run_id=A.run_id, origin=A.origin, seed=A.seed, priv_root=root, orig=orig, mode=mode,
                               agg_out=agg)
                rep["variants"][variant]["evaluate_on_mutated_copy"] = "NOT REFUSED (unexpected)"
            except Refused as exc:
                rep["variants"][variant]["evaluate_on_mutated_copy"] = f"refused: {exc}"
    rep["passed"] = rep["variants"]["mutated"]["all_identical"] and \
        rep["variants"]["mutated"]["evaluate_on_mutated_copy"].startswith("refused")
    b = canonical_json_bytes(rep)
    with open(os.path.join(work, "mutcheck_report.json"), "xb") as fh:
        fh.write(b)
    if A.agg_out:
        d = os.path.join(os.path.realpath(A.agg_out), f"run={A.run_id}", f"origin={A.origin}", f"seed={A.seed}", "qc")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, f"mutcheck_report_job={os.environ.get('SLURM_JOB_ID', 'local')}.json"), "xb") as fh:
            fh.write(b)
    print(b.decode())
    return 0 if rep["passed"] else 4


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Refused as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        sys.exit(3)
