#!/usr/bin/env python3
"""Track P base-model adapter (one origin, one task). Fits on block T only and scores T/C/M/V/E with the
SAME fitted generator, so later post-hoc maps can use same-generator out-of-sample calibration data.

Model factory is the authors' exact one (extra_corrections/.../s1_fit.make_model; run_temporal_cv
native estimator): task 0 = native LightGBM, task 1 = custom-zero (LGBCovPenalty rho=0), tasks 2-9 = Direct
at the protocol's 8 strengths, tasks 10-17 = Surrogate at its 8 strengths. Frozen LightGBM parameters are
loaded from the frozen config and verified by sha256 (8f0f2acd...).

GATE: refuses to run unless PROTOCOL_JSON has status == "FROZEN" and every signoff is true, OR
--technical-smoke is given (n_estimators forced to <= 20, outputs labelled not-for-analysis). Outputs are
PRIVATE (stable sale keys); never write them inside a Git repository.

Usage: python3 -I track_p_fit.py ORIGINAL_PROJECT_ROOT PROTOCOL_JSON ORIGIN TASK PRIVATE_OUT_DIR
       [--seed S] [--technical-smoke]
"""
import argparse
import copy
import hashlib
import json
import os
import platform
import sys
import time

import numpy as np
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("root"); ap.add_argument("protocol"); ap.add_argument("origin"); ap.add_argument("task", type=int)
ap.add_argument("out"); ap.add_argument("--seed", type=int, default=None); ap.add_argument("--technical-smoke", action="store_true")
A = ap.parse_args()

proto = json.load(open(A.protocol))
frozen = proto.get("status") == "FROZEN" and all(proto.get("signoffs", {}).values()) and proto.get("signoffs")
if not frozen and not A.technical_smoke:
    sys.exit("REFUSED: protocol not frozen/signed off; only --technical-smoke runs are allowed")
if os.path.abspath(A.out).startswith(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))):
    sys.exit("REFUSED: private output directory must be outside the Git repository")

os.chdir(A.root)
sys.path[:0] = [A.root, os.path.join(A.root, "analysis/p0_major_revision_validation/code")]
import p0_common as P0                                    # noqa: E402
from run_temporal_cv import _load_and_split_data, _native_lgbm_estimator  # noqa: E402
from canonical_experiment import lgbm_params_hash         # noqa: E402
from soft_constrained_models.boosting_models import LGBCovPenalty, LGBSmoothPenalty  # noqa: E402

FROZEN_HASH = "8f0f2acd83118de782604b5ca7143acfbd2af3fd186ea9376588f9bcf560585b"
cfg = json.load(open("output/paper_v6_preselection_994/lgbm_config.json"))
params = dict(cfg["lgbm_params"])
if lgbm_params_hash(params) != FROZEN_HASH:
    sys.exit("REFUSED: frozen LightGBM parameter hash mismatch")
if A.seed is not None:
    params["random_state"] = int(A.seed)
if A.technical_smoke:
    params["n_estimators"] = min(int(params["n_estimators"]), 20)

tasks = ([("native", 0.0), ("custom_zero", 0.0)] + [("direct", float(r)) for r in proto["direct_rho"]]
         + [("surrogate", float(r)) for r in proto["surrogate_rho"]])
if len(tasks) != 18 or not 0 <= A.task < 18:
    sys.exit("REFUSED: expected 18 tasks (2 + 8 + 8)")
family, rho = tasks[A.task]


def make_model():
    if family == "native":
        return _native_lgbm_estimator(params)
    if family in ("custom_zero", "direct"):
        return LGBCovPenalty(rho=rho, ratio_mode="diff", match_native_init=True, zero_grad_tol=1e-12,
                             early_stopping_rounds=None, lgbm_params=dict(params), verbose=False)
    return LGBSmoothPenalty(rho=rho, ratio_mode="diff", weighting_proxy_mode="identity", match_native_init=True,
                            zero_grad_tol=1e-12, early_stopping_rounds=None, lgbm_params=dict(params), verbose=False)


# canonical eligible universe in canonical loader order, with sale identifiers appended (order verified
# identical to the canonical loader by row_lineage_and_blocks.py)
p = copy.deepcopy(P0.load_params())
ID_COLS = ["meta_pin", "meta_sale_document_num"]
p["model"]["predictor"]["all"] = list(p["model"]["predictor"]["all"]) + ID_COLS
tv, te, asmt, pred_cols, cat_cols = _load_and_split_data(
    data_path=str(P0.DATA_PATH), params=p, target_column=P0.TARGET_COL, date_column=P0.DATE_COL,
    assessment_year=2025, heldout_test_mode="pre_assessment_tail", sample_frac=None, sample_seed=2025,
    universe_start="2016-01-01", pre_assessment_end="2024-12-31")
if (len(tv), len(te), len(asmt)) != (344607, 38290, 26641):
    sys.exit("REFUSED: canonical counts mismatch")
pred_cols = [c for c in pred_cols if c not in ID_COLS]
full = pd.concat([tv, te, asmt], ignore_index=True)
if not full["meta_sale_document_num"].is_unique:
    sys.exit("REFUSED: sale document numbers not unique")
dates = pd.to_datetime(full[P0.DATE_COL])
bounds = [pd.Timestamp(x) for x in proto["dates_half_open_proposed"][A.origin]]
block = pd.Series(pd.NA, index=full.index, dtype="object")
for name, lo, hi in zip(proto["block_order"], bounds[:-1], bounds[1:]):
    block[(dates >= lo) & (dates < hi)] = name
keep = block.notna()
full, block = full[keep].reset_index(drop=True), block[keep].reset_index(drop=True)
counts = block.value_counts().to_dict()
if any(counts.get(b, 0) == 0 for b in proto["block_order"]):
    sys.exit("REFUSED: empty block")

T = block == "T"
X = full[pred_cols].copy(); y = np.log(full[P0.TARGET_COL].to_numpy(float))
Xtr = X[T].copy(); Xall = X.copy()
for col in [c for c in cat_cols if c in X.columns]:          # same preparation as the frozen refits
    Xtr[col] = Xtr[col].astype("category"); Xall[col] = Xall[col].astype("category")
t0 = time.perf_counter()
model = make_model(); model.fit(Xtr, y[T.to_numpy()])
f = np.asarray(model.predict(Xall), dtype=float).reshape(-1)
secs = time.perf_counter() - t0

od = os.path.join(A.out, f"origin={A.origin}", f"task={A.task:02d}")
os.makedirs(od, exist_ok=True)
res = pd.DataFrame({"stable_key": full["meta_sale_document_num"].astype(str).to_numpy(), "block": block.to_numpy(),
                    "sale_date": pd.to_datetime(full[P0.DATE_COL]).to_numpy(),
                    "y_true_log": y, "y_pred_log": f})
res.to_parquet(os.path.join(od, "predictions.parquet"), index=False)
key_digest = hashlib.sha256("\n".join(res.stable_key).encode()).hexdigest()
meta = dict(origin=A.origin, task=A.task, family=family, rho=rho, seed=int(params["random_state"]),
            n_estimators=int(params["n_estimators"]), lgbm_params_sha256=lgbm_params_hash(cfg["lgbm_params"]),
            technical_smoke=bool(A.technical_smoke), not_for_analysis=bool(A.technical_smoke),
            protocol_status=proto.get("status"), block_counts={k: int(v) for k, v in counts.items()},
            stable_key_order_sha256=key_digest, y_sha256=hashlib.sha256(y.tobytes()).hexdigest(),
            pred_sha256=hashlib.sha256(f.tobytes()).hexdigest(), fit_seconds=secs,
            python=platform.python_version(), numpy=np.__version__, pandas=pd.__version__)
json.dump(meta, open(os.path.join(od, "meta.json"), "w"), indent=1)
print(json.dumps({k: meta[k] for k in ("origin", "task", "family", "rho", "n_estimators", "technical_smoke", "fit_seconds")}))
