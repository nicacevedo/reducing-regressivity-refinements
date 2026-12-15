"""Access to the authors' original project (ORIG_ROOT): canonical loader (fit stage only), frozen LightGBM
parameters, feature list, source hashes, and a label-free predictor read by sale key (select/evaluate).

The select and evaluate stages never call the canonical loader, because it reads meta_sale_price for every row,
E included. They read only predictor columns plus the sale key and the two eligibility filters, then verify the
per-block feature-row hashes that the fit stage computed from the canonical loader's own frame.
"""
from __future__ import annotations

import copy
import json
import os
import subprocess
import sys

import numpy as np
import pandas as pd

from tp_freeze import Refused, canonical_json_hash, sha256_bytes, sha256_file

FROZEN_LGBM_HASH = "8f0f2acd83118de782604b5ca7143acfbd2af3fd186ea9376588f9bcf560585b"
CANONICAL_COUNTS = (344607, 38290, 26641)
KEY_COL, PIN_COL, TOWN_COL = "meta_sale_document_num", "meta_pin", "meta_township_code"
FILTER_COLS = ["ind_pin_is_multicard", "sv_is_outlier"]
SOURCE_FILES = ["params.yaml", "run_temporal_cv.py", "canonical_experiment.py",
                "analysis/p0_major_revision_validation/code/p0_common.py",
                "soft_constrained_models/boosting_models.py", "output/paper_v6_preselection_994/lgbm_config.json"]
WRAPPER = dict(ratio_mode="diff", match_native_init=True, zero_grad_tol=1e-12, early_stopping_rounds=None,
               surrogate_weighting_proxy_mode="identity")


def feature_rows_digest(X):
    """Order-sensitive digest of raw predictor rows (column names, dtypes and pandas row hashes)."""
    h = pd.util.hash_pandas_object(X, index=False).to_numpy()
    head = json.dumps([[c, str(X[c].dtype)] for c in X.columns]).encode()
    return sha256_bytes(head + np.ascontiguousarray(h, dtype="<u8").tobytes())


class OrigRoot:
    """Real provider. Paths resolved by the caller before any chdir."""

    def __init__(self, root):
        self.root = os.path.realpath(root)
        for rel in SOURCE_FILES + ["data/CCAO/2025/training_data.parquet"]:
            if not os.path.isfile(os.path.join(self.root, rel)):
                raise Refused(f"ORIG_ROOT missing {rel}")
        self._p0 = None

    # -- imports from the original project (chdir needed by its relative paths)
    def p0(self):
        if self._p0 is None:
            cwd = os.getcwd()
            sys.path[:0] = [self.root, os.path.join(self.root, "analysis/p0_major_revision_validation/code")]
            os.chdir(self.root)
            try:
                import p0_common as P0  # noqa: E402
            finally:
                os.chdir(cwd)
            self._p0 = P0
        return self._p0

    def data_path(self):
        p = os.path.realpath(str(self.p0().DATA_PATH))
        if p != os.path.realpath(os.path.join(self.root, "data/CCAO/2025/training_data.parquet")):
            raise Refused("P0.DATA_PATH is not ORIG_ROOT/data/CCAO/2025/training_data.parquet")
        return p

    def data_sha256(self):
        return sha256_file(self.data_path())

    def predictors(self):
        p = self.p0().load_params()
        pred = list(p["model"]["predictor"]["all"])
        cat = [c for c in p["model"]["predictor"]["categorical"] if c in pred]
        if len(pred) != 95 or len(set(pred)) != 95:
            raise Refused("expected the 95 v1 predictors")
        return pred, cat

    def feature_sha256(self):
        pred, cat = self.predictors()
        return canonical_json_hash(dict(predictors=pred, categorical=cat))

    def sources(self):
        out = {rel: sha256_file(os.path.join(self.root, rel)) for rel in SOURCE_FILES}
        try:
            head = subprocess.run(["git", "-C", self.root, "rev-parse", "HEAD"], capture_output=True, text=True,
                                  timeout=30).stdout.strip()
        except Exception:  # noqa: BLE001 - provenance only
            head = ""
        return out, head

    def lgbm_params(self, seed, smoke):
        cfg = json.load(open(os.path.join(self.root, "output/paper_v6_preselection_994/lgbm_config.json")))
        params = dict(cfg["lgbm_params"])
        if sha256_bytes(json.dumps(params, sort_keys=True, default=str).encode()) != FROZEN_LGBM_HASH:
            raise Refused("frozen LightGBM parameter hash mismatch")
        params["random_state"] = int(seed)
        if smoke:
            params["n_estimators"] = min(int(params["n_estimators"]), 20)
        return params

    def config_sha256(self, seed, smoke):
        return canonical_json_hash(dict(lgbm_params=self.lgbm_params(seed, smoke), wrapper=WRAPPER))

    # -- fit stage only: canonical loader (reads labels for every row)
    def load_canonical(self):
        P0 = self.p0()
        cwd = os.getcwd()
        os.chdir(self.root)
        try:
            from run_temporal_cv import _load_and_split_data  # noqa: E402
            p = copy.deepcopy(P0.load_params())
            ids = [PIN_COL, KEY_COL]
            p["model"]["predictor"]["all"] = list(p["model"]["predictor"]["all"]) + ids
            tv, te, asmt, pred_cols, cat_cols = _load_and_split_data(
                data_path=str(P0.DATA_PATH), params=p, target_column=P0.TARGET_COL, date_column=P0.DATE_COL,
                assessment_year=2025, heldout_test_mode="pre_assessment_tail", sample_frac=None, sample_seed=2025,
                universe_start="2016-01-01", pre_assessment_end="2024-12-31")
        finally:
            os.chdir(cwd)
        if (len(tv), len(te), len(asmt)) != CANONICAL_COUNTS:
            raise Refused("canonical counts mismatch")
        pred_cols = [c for c in pred_cols if c not in ids]
        cat_cols = [c for c in cat_cols if c in pred_cols]
        full = pd.concat([tv, te, asmt], ignore_index=True)
        if not full[KEY_COL].is_unique:
            raise Refused("sale document numbers not unique")
        return full, pred_cols, cat_cols, P0.TARGET_COL, P0.DATE_COL

    # -- select/evaluate: predictors only, by key; never reads the price column
    def load_predictors_by_key(self, keys):
        pred, _ = self.predictors()
        cols = list(dict.fromkeys(pred + [KEY_COL] + FILTER_COLS))
        if "meta_sale_price" in cols:
            raise Refused("predictor read must not include the sale price")
        # same reader call as the canonical loader (pyarrow engine, boolean pushdown), price column excluded
        df = pd.read_parquet(self.data_path(), engine="pyarrow", columns=cols,
                             filters=[(FILTER_COLS[0], "==", False), (FILTER_COLS[1], "==", False)])
        df = df[(~df[FILTER_COLS[0]].astype("bool").fillna(True)) & (~df[FILTER_COLS[1]].astype("bool").fillna(True))]
        want = pd.Index(np.asarray(keys).astype(str))
        k = df[KEY_COL].astype(str)
        df = df[k.isin(want).to_numpy()]
        k = df[KEY_COL].astype(str)
        if not k.is_unique:
            raise Refused("requested sale keys are not unique in the extract")
        df = df.set_index(k.to_numpy())
        if len(df) != len(want) or not want.isin(df.index).all():
            raise Refused("some requested sale keys are missing from the extract")
        return df.loc[want, pred].reset_index(drop=True)
