#!/usr/bin/env python3
"""Independent recomputation of the numbers in the v2 historical-core manuscript
(package of 2026-12-15) and of the VEI-acceptance claims in the remote review branch
(commit eee74b2), directly from the 336 frozen per-sale prediction arrays.

Written from the formulas stated in the v2 manuscript (Sec. 2, App. C, D, E) and the
approved IAAO Standard on Ratio Studies Step 6 as summarised there. It does NOT import the
original project's metric code, the stage II scripts, or the reviewer's .mjs scripts, and it
does not read any previously computed aggregate other than (i) the frozen config map and
(ii) ybar_T for the C-posthoc map (a training-sample mean, not an evaluation quantity).

Read-only on the original project; writes aggregates only (no per-sale values).

Usage:
  python3 -I recompute_v2_numbers.py ORIG_ROOT OUTDIR
ORIG_ROOT = checkout of soft-vertical-equity-constrained-mass-appraissal (holds
analysis/p0_major_revision_validation/configs/frozen_config_map.csv and output/).
"""
import hashlib
import json
import os
import sys

import numpy as np
import pandas as pd

ROOT, OUT = sys.argv[1], sys.argv[2]
P0 = os.path.join(ROOT, "analysis/p0_major_revision_validation")
MAP = os.path.join(P0, "configs/frozen_config_map.csv")
Z95 = 1.6448536269514722
FAM = {"LGBCovPenalty": "Direct", "LGBSmoothPenalty": "Surrogate",
       "LinearRegression": "Linear", "LGBMRegressor": "OrdinaryLGBM"}
if os.path.exists(os.path.join(OUT, "per_config.csv")):
    sys.exit("refusing to overwrite existing outputs in " + OUT)
os.makedirs(OUT, exist_ok=True)


def group_sizes(n, method):
    """R7: remainder to the first groups (== np.array_split). R6: remainder per standard
    Table E.5.1 as observed in the W01 audit (single extra obs -> 5th group); only n % 10 == 1
    occurs here (26,641), so implement that case and fail otherwise."""
    base, rem = divmod(n, 10)
    s = [base] * 10
    if method == "R7":
        for i in range(rem):
            s[i] += 1
    else:
        if rem == 0:
            pass
        elif rem == 1:
            s[4] += 1
        else:
            raise NotImplementedError(rem)
    return s


def vei(P, A, m, method):
    r = A / P
    V = 0.5 * (P + A / m)
    order = np.argsort(V, kind="stable")
    sizes = group_sizes(len(P), method)
    edges = np.cumsum([0] + sizes)
    lo_idx, hi_idx = order[edges[0]:edges[1]], order[edges[-2]:edges[-1]]
    mL, mH = np.median(r[lo_idx]), np.median(r[hi_idx])
    point = 100 * (mH - mL) / m
    se = lambda idx, mj: mj * np.sqrt(np.pi / 2) * np.std(np.log(r[idx]), ddof=1) / np.sqrt(len(idx))
    half = 100 * Z95 * np.sqrt(se(lo_idx, mL) ** 2 + se(hi_idx, mH) ** 2) / m
    lo, hi = point - half, point + half
    if abs(point) <= 10:
        status = "within_band"
    elif hi >= -10 and lo <= 10:
        status = "outside_point_interval_overlaps_band"
    elif hi < -10:
        status = "unacceptable_regressive"
    else:
        status = "unacceptable_progressive"
    return point, lo, hi, status


def metrics(y, f):
    P, A = np.exp(y), np.exp(f)
    e = f - y
    r = A / P
    m = np.median(r)
    V = 0.5 * (P + A / m)
    x = np.log2(V)
    yy = (r - m) / m
    out = dict(n=len(y), mean_e=e.mean(), sd_e=e.std(), rmse=np.sqrt(np.mean(e ** 2)),
               median_ratio=m, log_median_ratio=np.log(m),
               COD=100 * np.mean(np.abs(r - m)) / m,
               PRD=r.mean() / (A.sum() / P.sum()),
               PRB=np.cov(x, yy, ddof=1)[0, 1] / np.var(x, ddof=1),
               R2_P=1 - np.sum((A - P) ** 2) / np.sum((P - P.mean()) ** 2),
               var_y=y.var(), k=np.mean((f - f.mean()) * (y - y.mean())), W=f.var(),
               cov_e_f=np.mean((e - e.mean()) * (f - f.mean())))
    out["beta"] = (out["k"] - out["var_y"]) / out["var_y"]
    for meth in ("R7", "R6"):
        p, lo, hi, st = vei(P, A, m, meth)
        out.update({f"VEI_{meth}": p, f"VEI_{meth}_lo": lo, f"VEI_{meth}_hi": hi,
                    f"VEI_{meth}_status": st})
    # PRB exact decomposition (v2 eq. v2-prb), evaluation sample, ddof=1 throughout
    ell = e - np.log(m)
    L = np.log(V)
    R1 = np.exp(ell) - 1 - ell
    R2 = np.log(np.cosh(ell / 2))
    vL = np.var(L, ddof=1)
    c = lambda a, b: np.cov(a, b, ddof=1)[0, 1]
    out["PRB_linear"] = np.log(2) * (c(e, y) + 0.5 * np.var(e, ddof=1)) / vL
    out["PRB_proxy"] = np.log(2) * c(ell, R2) / vL
    out["PRB_ratio"] = np.log(2) * c(R1, L) / vL
    out["PRB_decomp_sum"] = out["PRB_linear"] + out["PRB_proxy"] + out["PRB_ratio"]
    return out


def profile(y, f, nb=30):
    P, A = np.exp(y), np.exp(f)
    r = A / P
    order = np.argsort(P, kind="stable")
    rows = []
    for b, idx in enumerate(np.array_split(order, nb), start=1):
        rows.append(dict(bin=b, n=len(idx), price_min=P[idx].min(), price_max=P[idx].max(),
                         price_median=np.median(P[idx]), median_ratio=np.median(r[idx])))
    return rows


def main():
    cmap = pd.read_csv(MAP)
    rows, profs, hashes = [], [], []
    ref = {}
    ybar = {}
    for ev in ("heldout", "forward_2025"):
        t = pd.read_csv(os.path.join(P0, f"tables/centered_spread_path__C__{ev}.csv"))
        ybar[ev] = float(t.ybar_T.iloc[0])
    for ev in ("heldout", "forward_2025"):
        sub = cmap[cmap.stage == ev].copy()
        ids_ref = None
        cache = {}
        for _, c in sub.iterrows():
            path = os.path.join(ROOT, c.pred_file)
            raw = open(path, "rb").read()
            sha = hashlib.sha256(raw).hexdigest()
            d = pd.read_parquet(path, columns=["row_id", "y_true_log", "y_pred_log"]).sort_values("row_id")
            ids = d.row_id.to_numpy()
            if ids_ref is None:
                ids_ref, y_ref = ids, d.y_true_log.to_numpy(float)
            assert np.array_equal(ids, ids_ref), (ev, c.config_id)
            assert np.array_equal(d.y_true_log.to_numpy(float), y_ref), (ev, c.config_id)
            y, f = y_ref, d.y_pred_log.to_numpy(float)
            fam = FAM[c.model_name]
            rho = float(c.rho) if pd.notna(c.rho) else np.nan
            m = metrics(y, f)
            m.update(evaluation=ev, root=c.root, family=fam, rho=rho, config_id=c.config_id, sha256=sha)
            rows.append(m)
            hashes.append(dict(evaluation=ev, config_id=c.config_id, root=c.root, sha256=sha))
            key = (fam, round(rho, 6) if rho == rho else None)
            cache[c.config_id] = f
        # reference custom-zero (shared by both families; config 1fb838f7d6bfda88)
        z = [r_ for r_ in rows if r_["evaluation"] == ev and r_["rho"] == 0.0]
        zid = {r_["config_id"] for r_ in z}
        # Direct and Surrogate rho=0 are stored under two config ids; v1/v2 treat them as one
        # shared custom-zero reference. Use the Direct one and record the difference.
        assert "1fb838f7d6bfda88" in zid, zid
        f0 = cache["1fb838f7d6bfda88"]
        for other in zid - {"1fb838f7d6bfda88"}:
            print(ev, "rho=0 max|diff| Direct vs", other, float(np.max(np.abs(cache[other] - f0))))
        k0 = np.mean((f0 - f0.mean()) * (y_ref - y_ref.mean()))
        W0 = f0.var()
        for r_ in rows:
            if r_["evaluation"] != ev or r_["family"] not in ("Direct", "Surrogate"):
                continue
            f = cache[r_["config_id"]]
            k = r_["k"]
            g = f.mean() + (k / k0) * (f0 - f0.mean())
            eg = g - y_ref
            r_["oracle_sd_e"] = eg.std()
            r_["oracle_rel_centered_rmse_pct"] = 100 * (r_["sd_e"] / eg.std() - 1)
            r_["oracle_risk_diff_identity"] = r_["W"] - (k / k0) ** 2 * W0
            r_["oracle_risk_diff_direct"] = r_["sd_e"] ** 2 - eg.var()
            r_["h_rms"] = np.sqrt(np.mean((f - g) ** 2))
            r_["oracle_mean_match"] = abs(g.mean() - f.mean())
            r_["oracle_cov_match"] = abs(np.mean((g - g.mean()) * (y_ref - y_ref.mean())) - k)
        # profiles for the D1 j=2 matched quadruple
        quad = {"custom-zero": f0,
                "Direct rho=1.677": cache["66c49831fa352361"],
                "Surrogate rho=0.409": cache["40412032702e9593"],
                "C-posthoc b=1.027315619576": ybar[ev] + 1.027315619576 * (f0 - ybar[ev])}
        for lab, f in quad.items():
            for p in profile(y_ref, f):
                p.update(evaluation=ev, config=lab)
                profs.append(p)
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(OUT, "per_config.csv"), index=False)
    pd.DataFrame(profs).to_csv(os.path.join(OUT, "profiles_recomputed.csv"), index=False)
    pd.DataFrame(hashes).to_csv(os.path.join(OUT, "input_sha256.csv"), index=False)
    print(df.groupby(["evaluation", "family"]).size())


if __name__ == "__main__":
    main()
