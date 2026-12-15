#!/usr/bin/env python3
"""Two exploratory, retrospective, prediction-only analyses on the frozen arrays (no refits).
Both evaluation cohorts were inspected before; nothing here is confirmatory.

mode 'township': per-township (CCAO meta_township_code) COD, PRD, PRB and median ratio for
  the v2 selected configurations, the C-posthoc development-matched affine map, the VEI-acceptance
  minimiser Direct rho=7.906 and the two unpenalized baselines. Question: is the countywide
  COD of ~21% (outside the adopted 5-15 residential range) an artefact of pooling heterogeneous
  markets, i.e. do townships (a stratum the standard would use) meet the COD range?
mode 'boot': paired PIN-cluster bootstrap (resampling PINs with all their sales in the cohort)
  of between-configuration differences that v2 reports without method-to-method uncertainty:
  each selection vs custom-zero; Direct vs Surrogate at the same D1 target (j=2: rho 1.677 vs
  0.409) and at Nash; trained fits vs the deployable development-matched C-posthoc map (b =
  1.027315619576); trained fits vs their evaluation-moment affine oracle (oracle re-fitted inside
  each replicate). Chunked over replicates for a Slurm array.

Private inputs (read-only, never written to Git): frozen arrays, the private stable map
(row position -> document number, PIN) and three columns of the CCAO extract.
Outputs: aggregates only.

Usage:
  township: python3 -I township_and_bootstrap.py township ORIG_ROOT PRIV_MAP_DIR OUTDIR
  boot:     python3 -I township_and_bootstrap.py boot ORIG_ROOT PRIV_MAP_DIR OUTDIR COHORT CHUNK NCHUNK NREP
"""
import os
import sys

import numpy as np
import pandas as pd

MODE, ROOT, PRIV, OUT = sys.argv[1:5]
P0 = os.path.join(ROOT, "analysis/p0_major_revision_validation")
EXTRACT = os.path.join(ROOT, "data/CCAO/2025/training_data.parquet")
CFG = {"custom-zero": "1fb838f7d6bfda88", "Direct 1.677": "66c49831fa352361",
       "Direct 2.223": "242dca1bc7c219d1", "Surrogate 0.409": "40412032702e9593",
       "Surrogate 0.954": "4a39ef84979943f2", "Direct 7.906": "29614c4a33e2a40d",
       "Linear": "fd63507d2456c789", "Ordinary LightGBM": "252a25d9c0ce796b"}
B_C = 1.027315619576
Z95 = 1.6448536269514722
os.makedirs(OUT, exist_ok=True)


def load(cohort):
    cmap = pd.read_csv(os.path.join(P0, "configs/frozen_config_map.csv"))
    sub = cmap[cmap.stage == cohort]
    preds, y, ids = {}, None, None
    for lab, cid in CFG.items():
        row = sub[sub.config_id == cid].iloc[0]
        d = pd.read_parquet(os.path.join(ROOT, row.pred_file),
                            columns=["row_id", "y_true_log", "y_pred_log"]).sort_values("row_id")
        if y is None:
            y, ids = d.y_true_log.to_numpy(float), d.row_id.to_numpy()
        assert np.array_equal(d.row_id.to_numpy(), ids) and np.array_equal(d.y_true_log.to_numpy(float), y)
        preds[lab] = d.y_pred_log.to_numpy(float)
    ybar = float(pd.read_csv(os.path.join(P0, f"tables/centered_spread_path__C__{cohort}.csv")).ybar_T.iloc[0])
    preds["C-posthoc 1.0273"] = ybar + B_C * (preds["custom-zero"] - ybar)
    smap = pd.read_parquet(os.path.join(PRIV, f"stable_map_{cohort}.parquet")).sort_values("row_id")
    assert np.array_equal(smap.row_id.to_numpy(), ids)
    return y, preds, smap


def basic(y, f):
    P, A = np.exp(y), np.exp(f)
    r = A / P
    m = np.median(r)
    V = 0.5 * (P + A / m)
    x = np.log2(V)
    yy = r / m - 1
    xc = x - x.mean()
    e = f - y
    out = dict(rmse=np.sqrt(np.mean(e ** 2)), sd_e=e.std(), median_ratio=m,
               COD=100 * np.mean(np.abs(r - m)) / m, PRD=r.mean() / (A.sum() / P.sum()),
               PRB=np.dot(xc, yy - yy.mean()) / np.dot(xc, xc))
    return out, r, m, V


# R7 RERUN (2026-12-15): the legacy estimator used array_split sizes (lowest ceil(n/10),
# highest floor(n/10)); the approved R7 highest group is n - floor((9n+1)/10), which differs by
# one sale whenever n % 10 in {2..9}. Both cohorts' full samples (38,290 and 26,641) have
# n % 10 in {0, 1}, so full-sample VEI is unchanged; PIN-cluster replicates have variable n.
# Group counts now come from the canonical approved implementation (vei_approved.group_counts).
sys.path.insert(0, os.environ["VEI_APPROVED_DIR"])
from vei_approved import group_counts, vei as vei_reference  # noqa: E402
N_PARITY = 0


def vei_point(r, m, V):
    n = len(r)
    counts = group_counts(int(n), "R7")
    order = np.argsort(V, kind="stable")
    lo = order[: counts[0]]
    hi = order[n - counts[-1]:]
    return 100 * (np.median(r[hi]) - np.median(r[lo])) / m


def check_parity(y, f, got):
    """In-run parity of the fast point estimator against the full approved implementation."""
    global N_PARITY
    if N_PARITY < 3 and len(y) % 10 >= 2:  # only sizes where legacy and R7 differ
        ref = vei_reference(np.exp(y), np.exp(f), method="R7")["point"]
        assert abs(ref - got) < 1e-9, (ref, got)
        N_PARITY += 1


def all_metrics(y, preds):
    res = {}
    f0 = preds["custom-zero"]
    yc = y - y.mean()
    k0 = np.mean((f0 - f0.mean()) * yc)
    for lab, f in preds.items():
        b, r, m, V = basic(y, f)
        b["VEI"] = vei_point(r, m, V)
        check_parity(y, f, b["VEI"])
        res[lab] = b
        if lab in ("Direct 1.677", "Direct 2.223", "Surrogate 0.409", "Surrogate 0.954"):
            k = np.mean((f - f.mean()) * yc)
            g = f.mean() + (k / k0) * (f0 - f0.mean())
            bg, rg, mg, Vg = basic(y, g)
            bg["VEI"] = vei_point(rg, mg, Vg)
            res[lab + " oracle"] = bg
    return res


PAIRS = [("Direct 1.677", "custom-zero"), ("Direct 2.223", "custom-zero"),
         ("Surrogate 0.409", "custom-zero"), ("Surrogate 0.954", "custom-zero"),
         ("Direct 1.677", "Surrogate 0.409"), ("Direct 2.223", "Surrogate 0.954"),
         ("Direct 1.677", "C-posthoc 1.0273"), ("Surrogate 0.409", "C-posthoc 1.0273"),
         ("Direct 1.677", "Direct 1.677 oracle"), ("Direct 2.223", "Direct 2.223 oracle"),
         ("Surrogate 0.409", "Surrogate 0.409 oracle"), ("Surrogate 0.954", "Surrogate 0.954 oracle"),
         ("Direct 7.906", "custom-zero"), ("Direct 7.906", "Surrogate 0.954")]
METRICS = ["rmse", "sd_e", "median_ratio", "COD", "PRD", "PRB", "VEI"]


def diffs(res):
    out = {}
    for a, b in PAIRS:
        for mt in METRICS:
            out[f"{a} - {b}|{mt}"] = res[a][mt] - res[b][mt]
            if mt in ("rmse", "sd_e"):
                out[f"{a} / {b}|{mt}_rel_pct"] = 100 * (res[a][mt] / res[b][mt] - 1)
            if mt == "PRB":
                out[f"{a} vs {b}|absPRB_diff"] = abs(res[a][mt]) - abs(res[b][mt])
            if mt == "VEI":
                out[f"{a} vs {b}|absVEI_diff"] = abs(res[a][mt]) - abs(res[b][mt])
    return out


if MODE == "township":
    ex = pd.read_parquet(EXTRACT, columns=["meta_sale_document_num", "meta_pin", "meta_township_code"])
    ex = ex.drop_duplicates("meta_sale_document_num")
    rows = []
    for cohort in ("heldout", "forward_2025"):
        y, preds, smap = load(cohort)
        j = smap.merge(ex, on="meta_sale_document_num", how="left", suffixes=("", "_x"))
        assert len(j) == len(y) and j.meta_township_code.notna().all()
        assert (j.meta_pin == j.meta_pin_x).all()
        tw = j.meta_township_code.to_numpy()
        for lab, f in preds.items():
            for t in np.unique(tw):
                mk = tw == t
                b, r, m, V = basic(y[mk], f[mk])
                rows.append(dict(evaluation=cohort, config=lab, township=str(t), n=int(mk.sum()), **b))
    T = pd.DataFrame(rows)
    T.to_csv(os.path.join(OUT, "township_metrics.csv"), index=False)
    s = (T[T.n >= 100].assign(cod_ok=lambda d: d.COD.between(5, 15), prd_ok=lambda d: d.PRD.between(0.98, 1.03),
                               prb_ok=lambda d: d.PRB.abs() <= 0.05, lvl_ok=lambda d: d.median_ratio.between(0.9, 1.1))
         .groupby(["evaluation", "config"])
         .agg(n_townships=("township", "size"), COD_median=("COD", "median"), COD_min=("COD", "min"),
              COD_max=("COD", "max"), share_COD_5_15=("cod_ok", "mean"), share_PRD_ok=("prd_ok", "mean"),
              share_absPRB_le_005=("prb_ok", "mean"), share_level_ok=("lvl_ok", "mean"),
              PRB_median=("PRB", "median"), sales_weighted_COD=("COD", lambda c: np.average(c, weights=T.loc[c.index, "n"]))))
    s.to_csv(os.path.join(OUT, "township_summary.csv"))
    print(s.round(3).to_string())
else:
    cohort, chunk, nchunk, nrep = sys.argv[5], int(sys.argv[6]), int(sys.argv[7]), int(sys.argv[8])
    y, preds, smap = load(cohort)
    pins = smap.meta_pin.to_numpy()
    upins, inv = np.unique(pins, return_inverse=True)
    members = pd.Series(np.arange(len(pins))).groupby(inv).apply(np.array).to_list()
    out = []
    if chunk == 0:
        full = diffs(all_metrics(y, preds))
        full.update(rep=-1, cohort=cohort)
        out.append(full)
    reps = [r for r in range(nrep) if r % nchunk == chunk]
    for rep in reps:
        rng = np.random.default_rng([20261215, rep, 0 if cohort == "heldout" else 1])
        draw = rng.integers(0, len(upins), len(upins))
        idx = np.concatenate([members[i] for i in draw])
        res = all_metrics(y[idx], {k: v[idx] for k, v in preds.items()})
        dd = diffs(res)
        dd.update(rep=rep, cohort=cohort)
        out.append(dd)
    pd.DataFrame(out).to_csv(os.path.join(OUT, f"boot_{cohort}_{chunk:03d}.csv"), index=False)
    assert N_PARITY == 3
    print(cohort, chunk, len(reps), "n_pins", len(upins), "n_sales", len(pins))
