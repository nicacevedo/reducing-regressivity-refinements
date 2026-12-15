#!/usr/bin/env python3
"""Replicate-level comparison of the corrected-R7 rerun with the legacy (array_split) bootstrap.
Checks: identical replicate coverage; every non-VEI column unchanged; VEI columns unchanged on the
full sample (rep -1); replicate-wise VEI changes; optional second replica (determinism).
Usage: python3 -I compare_legacy.py LEGACY_BOOT_DIR NEW_BOOT_DIR [SECOND_REPLICA_BOOT_DIR] > compare.json
"""
import glob
import hashlib
import json
import os
import sys

import numpy as np
import pandas as pd


def load(d, cohort):
    fs = sorted(glob.glob(os.path.join(d, f"boot_{cohort}_*.csv")))
    assert len(fs) == 20, (d, cohort, len(fs))
    return pd.concat([pd.read_csv(f) for f in fs]).set_index("rep").sort_index()


old_dir, new_dir = sys.argv[1:3]
rep_b = sys.argv[3] if len(sys.argv) > 3 else None
out = {}
for cohort in ("heldout", "forward_2025"):
    o, n = load(old_dir, cohort), load(new_dir, cohort)
    assert list(o.index) == list(n.index) == list(range(-1, 999)), "replicate coverage"
    assert list(o.columns) == list(n.columns)
    num = [c for c in o.columns if c != "cohort"]
    vei = [c for c in num if c.endswith("|VEI") or c.endswith("|absVEI_diff")]
    other = [c for c in num if c not in vei]
    diff_other = (o[other] - n[other]).abs().to_numpy()
    dv = (n[vei] - o[vei])
    res = dict(n_rep=int((n.index >= 0).sum()), n_vei_cols=len(vei), n_other_cols=len(other),
               max_abs_change_non_vei=float(np.nanmax(diff_other)),
               n_non_vei_cells_not_bit_identical=int((diff_other != 0).sum()),
               max_abs_change_vei_full_sample=float(dv.loc[-1].abs().max()),
               share_reps_any_vei_change=float((dv.loc[0:].abs() > 0).any(axis=1).mean()),
               max_abs_change_vei_replicate=float(dv.loc[0:].abs().to_numpy().max()),
               median_abs_change_vei_replicate=float(np.median(dv.loc[0:].abs().to_numpy())))
    if rep_b:
        b = load(rep_b, cohort)
        res["second_replica_max_abs_diff_all_columns"] = float((b[num] - n[num]).abs().to_numpy().max())
    out[cohort] = res
if rep_b:
    h = lambda d: [hashlib.sha256(open(f, "rb").read()).hexdigest()
                   for f in sorted(glob.glob(os.path.join(d, "boot_*.csv")))]
    out["second_replica_files_byte_identical"] = h(new_dir) == h(rep_b)
print(json.dumps(out, indent=1))
