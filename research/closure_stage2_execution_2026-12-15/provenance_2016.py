#!/usr/bin/env python3
"""W02 narrow provenance check of the canonical CCAO extract (aggregates only).

1. Full-file identity: the original project's training_data_old.parquet vs CCAO's PUBLIC
   models/inputs/res/2025/training_data.parquet (downloaded separately; path given as argument).
2. Append integrity: the 2016 rows of the canonical extract vs the 2016 rows of the public file, keyed by
   (sale document number, PIN, card number), compared on every shared column.
3. Vintage consistency: for overlapping non-multicard 2017-2024 rows, the share of rows whose value differs
   between the public file and the canonical extract, for every model predictor (params.yaml) and for the
   target and the eligibility flags.

Usage: python3 -I provenance_2016.py ORIGINAL_PROJECT_ROOT PUBLIC_FILE OUT_CSV
"""
import hashlib
import sys

import pandas as pd
import pyarrow.dataset as ds
import yaml

ROOT, PUBLIC, OUT = sys.argv[1:4]
D = f"{ROOT}/data/CCAO/2025/"
K = ["meta_sale_document_num", "meta_pin", "meta_card_num"]
rows = []


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


h_old, h_pub, h_can = sha(D + "training_data_old.parquet"), sha(PUBLIC), sha(D + "training_data.parquet")
rows += [dict(check="sha256_public_2025_file", value=h_pub), dict(check="sha256_training_data_old", value=h_old),
         dict(check="old_equals_public_full_file", value=h_old == h_pub), dict(check="sha256_canonical_extract", value=h_can)]

can, pub = ds.dataset(D + "training_data.parquet"), ds.dataset(PUBLIC)
shared = [c for c in pub.schema.names if c in can.schema.names]


def frame(d, years):
    t = d.to_table(columns=shared).to_pandas()
    y = pd.to_datetime(t.meta_sale_date).dt.year
    return t[y.isin(years)]


def neq_share(a, b, col):
    x, y = a[col], b[col]
    if str(x.dtype) != str(y.dtype):
        try:
            x, y = x.astype("float64"), y.astype("float64")
        except (TypeError, ValueError):
            x, y = x.astype(str), y.astype(str)
    return float((~((x == y) | (x.isna() & y.isna()))).mean())


a, b = frame(can, [2016]), frame(pub, [2016])
rows += [dict(check="rows_2016_canonical", value=len(a)), dict(check="rows_2016_public", value=len(b)),
         dict(check="key_unique_2016", value=not a.duplicated(K).any() and not b.duplicated(K).any())]
a, b = a.set_index(K).sort_index(), b.set_index(K).sort_index()
rows.append(dict(check="same_key_set_2016", value=a.index.equals(b.index)))
nd = [c for c in a.columns if neq_share(a, b, c) > 0]
rows.append(dict(check="columns_differing_2016", value=len(nd)))
rows.append(dict(check="eligible_2016_rows", value=int(((~a.ind_pin_is_multicard.astype(bool)) & (~a.sv_is_outlier.astype(bool))).sum())))

P = yaml.safe_load(open(f"{ROOT}/params.yaml"))["model"]["predictor"]["all"]
yrs = list(range(2017, 2025))
a, b = frame(can, yrs), frame(pub, yrs)
a = a[~a.ind_pin_is_multicard.astype(bool)].drop_duplicates(K).set_index(K)
b = b[~b.ind_pin_is_multicard.astype(bool)].drop_duplicates(K).set_index(K)
c = a.index.intersection(b.index); a, b = a.loc[c], b.loc[c]
rows.append(dict(check="overlap_rows_2017_2024_nonmulticard", value=len(c)))
for col in ["meta_sale_price", "sv_is_outlier", "ind_pin_is_multicard"] + [x for x in P if x in a.columns]:
    s = neq_share(a, b, col)
    rows.append(dict(check=f"revised_share::{col}", value=round(s, 6), predictor=col in P))
pd.DataFrame(rows).to_csv(OUT, index=False)
print(pd.DataFrame(rows).head(12).to_string(index=False))
print("predictors revised:", sum(1 for r in rows if r["check"].startswith("revised_share::") and r.get("predictor") and r["value"] > 0))
