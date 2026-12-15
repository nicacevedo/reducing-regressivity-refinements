#!/usr/bin/env python3
"""W02 gate: rebuild the canonical loader order, prove positional row_id alignment with the frozen
prediction arrays, build a PRIVATE stable sale mapping, and count eligible sales in the proposed
Track P blocks (stage II track_p_proposal.json). Aggregates only on stdout/public CSV.

Steps
1. p0_common.load_canonical_splits() unchanged (asserts 344,607 / 38,290 / 26,641) and
   p0_common.rebuild_folds() (verifies the archived fold index hashes).
2. Same loader with sale identifiers appended to the requested columns; verify the row order is identical
   (target and date sequences equal to step 1, element by element).
3. Compare log(target) and sale date, in positional order, with the frozen held-out and 2025 arrays and
   with the in-sample development-pool and production-block arrays of the rho = 0 reference fits.
4. Private mapping (row position -> document number, PIN) written ONLY to PRIVATE_DIR, with uniqueness checks.
5. Eligible-sale counts by calendar year and for the proposed T/C/M/V/E blocks.

Usage: python3 -I row_lineage_and_blocks.py ORIGINAL_PROJECT_ROOT PROPOSAL_JSON PRIVATE_DIR PUBLIC_OUT_CSV
"""
import copy
import hashlib
import json
import os
import sys

import numpy as np
import pandas as pd

ROOT, PROPOSAL, PRIV, PUB = sys.argv[1:5]
os.chdir(ROOT)
sys.path[:0] = [ROOT, os.path.join(ROOT, "analysis/p0_major_revision_validation/code")]
import p0_common as P0                      # noqa: E402
from run_temporal_cv import _load_and_split_data  # noqa: E402

out = []
def rec(check, value, ok=None):
    out.append(dict(check=check, value=value, ok=ok)); print(check, value, ok, flush=True)

tv, te, asmt, pred, cat = P0.load_canonical_splits(verbose=True)
rec("canonical_counts", f"{len(tv)}/{len(te)}/{len(asmt)}", (len(tv), len(te), len(asmt)) == (344607, 38290, 26641))
folds, _ = P0.rebuild_folds(tv, verify=True)
rec("archived_fold_hashes_verified", len(folds), True)

ID_COLS = ["meta_pin", "meta_sale_document_num"]
params = copy.deepcopy(P0.load_params())
params["model"]["predictor"]["all"] = list(params["model"]["predictor"]["all"]) + ID_COLS
tv2, te2, as2, _, _ = _load_and_split_data(data_path=str(P0.DATA_PATH), params=params, target_column=P0.TARGET_COL,
                                           date_column=P0.DATE_COL, assessment_year=2025,
                                           heldout_test_mode="pre_assessment_tail", sample_frac=None, sample_seed=2025,
                                           universe_start="2016-01-01", pre_assessment_end="2024-12-31")
for name, a, b in (("development", tv, tv2), ("heldout", te, te2), ("forward_2025", asmt, as2)):
    same = (len(a) == len(b) and np.array_equal(a[P0.TARGET_COL].to_numpy(), b[P0.TARGET_COL].to_numpy())
            and np.array_equal(pd.to_datetime(a[P0.DATE_COL]).to_numpy(), pd.to_datetime(b[P0.DATE_COL]).to_numpy()))
    rec(f"id_augmented_load_same_order_{name}", len(b), bool(same))

cm = pd.read_csv("analysis/p0_major_revision_validation/configs/frozen_config_map.csv")
zr = "output/p0_major_revision_validation/zero_reference_fits/cell=C"
targets = {"heldout": (te2, cm[cm.stage == "heldout"].pred_file.iloc[0], True),
           "forward_2025": (as2, cm[cm.stage == "forward_2025"].pred_file.iloc[0], True),
           "development_pool_in_sample": (tv2, f"{zr}/block=development_pool/train_predictions.parquet", False),
           "production_2016_2024_in_sample": (pd.concat([tv2, te2], ignore_index=True), f"{zr}/block=production_2016_2024/train_predictions.parquet", False)}
os.makedirs(PRIV, exist_ok=True)
for name, (frame, path, has_date) in targets.items():
    cols = ["row_id", "y_true_log"] + (["sale_date"] if has_date else [])
    d = pd.read_parquet(path, columns=cols).sort_values("row_id")
    pos_ok = np.array_equal(d.row_id.to_numpy(), np.arange(len(frame)))
    ylog = np.log(frame[P0.TARGET_COL].to_numpy(float))
    y_max = float(np.max(np.abs(d.y_true_log.to_numpy() - ylog))) if len(d) == len(frame) else np.inf
    rec(f"{name}_row_id_is_position", len(d), bool(pos_ok))
    rec(f"{name}_max_abs_logprice_diff", y_max, y_max < 1e-9)
    if has_date:
        dd = bool(np.array_equal(pd.to_datetime(d.sale_date).dt.normalize().to_numpy(),
                                 pd.to_datetime(frame[P0.DATE_COL]).dt.normalize().to_numpy()))
        rec(f"{name}_sale_date_sequence_equal", len(d), dd)
    key = frame["meta_sale_document_num"].astype(str) + "|" + frame["meta_pin"].astype(str)
    rec(f"{name}_doc_pin_key_unique", int(key.nunique()), bool(key.is_unique))
    rec(f"{name}_document_num_unique", int(frame["meta_sale_document_num"].nunique()), bool(frame["meta_sale_document_num"].is_unique))
    if name in ("heldout", "forward_2025", "development_pool_in_sample"):
        priv = pd.DataFrame({"row_id": np.arange(len(frame)), "meta_pin": frame["meta_pin"].to_numpy(),
                             "meta_sale_document_num": frame["meta_sale_document_num"].to_numpy(),
                             "sale_date": pd.to_datetime(frame[P0.DATE_COL]).to_numpy()})
        priv.to_parquet(os.path.join(PRIV, f"stable_map_{name}.parquet"), index=False)
        h = hashlib.sha256(pd.util.hash_pandas_object(priv, index=False).to_numpy().tobytes()).hexdigest()
        rec(f"{name}_private_map_digest", h, None)

# eligible counts by year and proposed Track P blocks
allx = pd.concat([tv2.assign(src="development"), te2.assign(src="heldout"), as2.assign(src="forward_2025")], ignore_index=True)
dts = pd.to_datetime(allx[P0.DATE_COL])
for yr, n in dts.dt.year.value_counts().sort_index().items():
    rec(f"eligible_sales_{yr}", int(n), None)
prop = json.load(open(PROPOSAL))
for origin, bounds in prop["dates_half_open_proposed"].items():
    b = [pd.Timestamp(x) for x in bounds]
    for name, lo, hi in zip(prop["block_order"], b[:-1], b[1:]):
        n = int(((dts >= lo) & (dts < hi)).sum())
        rec(f"block_count {origin} {name} [{lo.date()},{hi.date()})", n, n > 0)
    same_day = int(((dts >= b[-2]) & (dts < b[-2] + pd.Timedelta(days=1))).sum())
    rec(f"sales_on_E_start_date {origin} {b[-2].date()}", same_day, None)
pd.DataFrame(out).to_csv(PUB, index=False)
