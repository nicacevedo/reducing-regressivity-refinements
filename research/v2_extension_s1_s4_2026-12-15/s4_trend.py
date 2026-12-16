#!/usr/bin/env python3
"""S4: internal valuation-level trend diagnostic (no external index).

fit       (pre-E) per bank: monthly mean native log residual (y - s0) over M and V months; equal-month-weight OLS on
          month index; delta(t) = gamma * (t - tbar_M) with tbar_M the sale-weighted mean M month; full monthly schedule
          over the E calendar months (from protocol dates, not E data); fixed-date increment at the E start month;
          slope SE, leave-one-month-out jackknife, and a pre-E backtest (fit on M, forecast V months vs flat).
          Sale dates are read by stable key from the canonical extract (date column only, never the price).
          Never opens E labels or E predictions. Seals S4_SEALED.json.
evaluate  per bank: verifies the seal, opens sealed E labels, checks extract-derived E sale months equal the sealed
          sale_month, applies the frozen schedule to the mean shift and to the original B (core) policy, recomputes all
          E metrics and the five guards, and a paired PIN bootstrap of adjusted minus unadjusted (descriptive).

Usage: python3 -I s4_trend.py {fit|evaluate} --orig-root R --priv-root D --agg-out OUT
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.realpath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import ext_common as X  # noqa: E402
from ext_common import TC, Refused  # noqa: E402
from tp_select import load_dev, load_metas, verify_sealed  # noqa: E402

MK = ("rmse", "beta", "prb", "vei", "cod", "median_ratio")


def month_index(d):
    d = pd.to_datetime(d)
    return ((d.dt.year - 2016) * 12 + (d.dt.month - 1)).to_numpy(int) if hasattr(d, "dt") else (d.year - 2016) * 12 + d.month - 1


def month_label(t):
    return f"{2016 + t // 12:04d}-{t % 12 + 1:02d}"


def dates_by_key(orig, keys):
    from tp_data import FILTER_COLS, KEY_COL
    P0 = orig.p0()
    cols = [KEY_COL, P0.DATE_COL] + FILTER_COLS
    if "meta_sale_price" in cols or P0.TARGET_COL in cols:
        raise Refused("date read must not include the sale price")
    df = pd.read_parquet(orig.data_path(), engine="pyarrow", columns=cols,
                         filters=[(FILTER_COLS[0], "==", False), (FILTER_COLS[1], "==", False)])
    df = df[(~df[FILTER_COLS[0]].astype("bool").fillna(True)) & (~df[FILTER_COLS[1]].astype("bool").fillna(True))]
    k = df[KEY_COL].astype(str)
    df = df[k.isin(pd.Index(np.asarray(keys).astype(str))).to_numpy()]
    k = df[KEY_COL].astype(str)
    if not k.is_unique:
        raise Refused("sale keys not unique in the extract")
    s = pd.Series(pd.to_datetime(df[P0.DATE_COL]).to_numpy(), index=k.to_numpy())
    want = pd.Index(np.asarray(keys).astype(str))
    if not want.isin(s.index).all():
        raise Refused("some keys missing from the extract")
    return pd.to_datetime(s.loc[want].to_numpy())


def ols(t, e):
    t, e = np.asarray(t, float), np.asarray(e, float)
    tb = t.mean()
    sxx = ((t - tb) ** 2).sum()
    g = ((t - tb) * (e - e.mean())).sum() / sxx
    a = e.mean() - g * tb
    res = e - a - g * t
    se = float(np.sqrt((res ** 2).sum() / (len(t) - 2) / sxx)) if len(t) > 2 else float("nan")
    return float(a), float(g), se, res


def fit_bank(priv, orig, origin, seed, P, proto, S4):
    pp = X.p1_paths(priv, origin, seed)
    verify_sealed(pp["sel"])
    metas, _ = load_metas(pp["bank"])
    metas.sort(key=lambda m: m["task"])
    keys, blk, y, sc = load_dev(pp["bank"], metas)          # E rows dropped
    mv = np.isin(blk, ["M", "V"])
    k, b, yy, s0 = keys[mv], blk[mv], y[mv], sc[0][mv]
    d = dates_by_key(orig, k)
    D = proto["dates_half_open"][origin]
    lo = {"M": D[2], "V": D[3]}
    hi = {"M": D[3], "V": D[4]}
    for bb in ("M", "V"):
        dd = d[b == bb]
        if not ((dd >= pd.Timestamp(lo[bb])).all() and (dd < pd.Timestamp(hi[bb])).all()):
            raise Refused(f"{origin}/{seed}: {bb} sale dates outside the block's half-open interval")
    t = month_index(pd.Series(d))
    e = yy - s0
    df = pd.DataFrame(dict(t=t, e=e, block=b))
    mon = df.groupby("t").agg(n=("e", "size"), mean_resid=("e", "mean"),
                              block=("block", lambda x: "+".join(sorted(set(x))))).reset_index()
    excluded = mon.loc[mon["n"] < S4["min_sales_per_month"], "t"].tolist()
    mon = mon[mon["n"] >= S4["min_sales_per_month"]].reset_index(drop=True)
    if len(mon) < S4["min_months"]:
        raise Refused(f"{origin}/{seed}: too few valid months ({len(mon)})")
    a, g, se, res = ols(mon["t"], mon["mean_resid"])
    tbar_M = float(t[b == "M"].mean())
    c_M = float(e[b == "M"].mean())
    # p1 mean_only shift must equal c_M (same definition)
    mcand = json.load(open(os.path.join(pp["sel"], "maps.json")))["candidates"]
    if not np.isclose(mcand["mean_only"]["post"]["c"], c_M, rtol=0, atol=1e-12):
        raise Refused("mean shift differs from p1 mean_only")
    e0, e1 = pd.Timestamp(D[4]), pd.Timestamp(D[5]) - pd.Timedelta(days=1)
    tE = np.arange((e0.year - 2016) * 12 + e0.month - 1, (e1.year - 2016) * 12 + e1.month)
    t0 = int(tE[0])
    tmid = float(np.median(tE))
    sched = pd.DataFrame(dict(t=tE, month=[month_label(x) for x in tE], delta=g * (tE - tbar_M),
                              horizon_months_from_tbar_M=tE - tbar_M))
    # leave-one-month-out jackknife of delta at the E median calendar month
    jk = []
    for i in range(len(mon)):
        m_ = mon.drop(index=mon.index[i])
        _, gj, _, _ = ols(m_["t"], m_["mean_resid"])
        jk.append(gj * (tmid - tbar_M))
    # pre-E backtest: fit on M months only, forecast V monthly means; flat forecast = c_M (the mean shift)
    mM, mV = mon[mon["block"] == "M"], mon[mon["block"] == "V"]
    bt = dict(status="not_applicable")
    if len(mM) >= 3 and len(mV) >= 1:
        aM, gM, _, _ = ols(mM["t"], mM["mean_resid"])
        trend_err = mV["mean_resid"].to_numpy() - (aM + gM * mV["t"].to_numpy())
        flat_err = mV["mean_resid"].to_numpy() - c_M
        bt = dict(status="ok", gamma_M_only=gM, n_V_months=int(len(mV)), rmse_trend=float(np.sqrt(np.mean(trend_err ** 2))),
                  rmse_flat=float(np.sqrt(np.mean(flat_err ** 2))), mean_err_trend=float(trend_err.mean()),
                  mean_err_flat=float(flat_err.mean()))
    spec = dict(origin=origin, seed=seed, alpha=a, gamma_per_month=g, gamma_se=se, gamma_per_year=12 * g,
                n_months=int(len(mon)), months_excluded_lt_min_sales=[month_label(x) for x in excluded], n_sales=int(len(e)), tbar_M=tbar_M, c_M=c_M, t0_E_start=t0, month_E_start=month_label(t0),
                delta_fixed_date=g * (t0 - tbar_M), t_E_median_calendar=tmid, delta_E_median=g * (tmid - tbar_M),
                delta_E_median_se_from_gamma=se * abs(tmid - tbar_M),
                jackknife_delta_E_median=dict(min=float(min(jk)), max=float(max(jk)), sd=float(np.std(jk, ddof=1))),
                backtest_M_to_V=bt, residual_sd_monthly=float(np.std(res, ddof=2)),
                dev_dates_sha256=hashlib.sha256(np.asarray(t, "<i8").tobytes()).hexdigest())
    mon = mon.assign(origin=origin, seed=seed, month=[month_label(x) for x in mon["t"]], fitted=a + g * mon["t"])
    return spec, mon, sched.assign(origin=origin, seed=seed)


def run_fit(orig_root, priv_root, agg_out, log=print):
    A, asha = X.load_addendum()
    proto, psha, P = X.load_original_protocol()
    S4 = A["S4"]
    from tp_data import OrigRoot
    orig = OrigRoot(orig_root)
    priv = X.resolve_private_root(priv_root)
    pd_ = X.ext_paths(priv, "s4_fit")
    if os.path.lexists(pd_):
        log(json.dumps(dict(status="s4_fit_sealed_not_modified", dir=pd_)))
        return pd_
    specs, mons, scheds = [], [], []
    for o in A["origins"]:
        for s in A["seeds"]:
            sp, mo, sc = fit_bank(priv, orig, o, s, P, proto, S4)
            specs.append(sp)
            mons.append(mo)
            scheds.append(sc)
    ident = dict(schema="s4_fit/1", run_id=X.EXT_RUN, addendum_sha256=asha, protocol_sha256=psha, ext_code_sha256=X.ext_code_sha256(),
                 git_head=X.git_head(), data_sha256=orig.data_sha256(), finished_utc=datetime.now(timezone.utc).isoformat(),
                 E_access="none in this stage", trend=S4["trend"], centering=S4["centering"], conventions=S4["conventions"])
    tmp = X.make_tmp_dir(os.path.dirname(pd_), "s4fit")
    arts = dict()
    arts["S4_trend_spec.json"] = X.write_json_once(os.path.join(tmp, "S4_trend_spec.json"), dict(**ident, banks=specs))
    for name, df in (("S4_monthly_dev_residuals.csv", pd.concat(mons)), ("S4_frozen_schedule.csv", pd.concat(scheds))):
        df.to_csv(os.path.join(tmp, name), index=False)
        arts[name] = X.sha256_file(os.path.join(tmp, name))
    X.write_json_once(os.path.join(tmp, "S4_SEALED.json"), dict(**ident, artifacts=arts))
    X.publish_dir(tmp, pd_)
    ad = os.path.join(os.path.realpath(agg_out), f"run={X.EXT_RUN}", "S4")
    os.makedirs(ad, exist_ok=True)
    import shutil
    for n in list(arts) + ["S4_SEALED.json"]:
        if not os.path.exists(os.path.join(ad, n)):
            shutil.copy2(os.path.join(pd_, n), os.path.join(ad, n))
    log(json.dumps(dict(status="s4_fit_sealed", dir=pd_, gammas_per_year={f"{x['origin']}/{x['seed']}": round(x["gamma_per_year"], 4) for x in specs})))
    return pd_


def run_evaluate(orig_root, priv_root, agg_out, log=print):
    A, asha = X.load_addendum()
    proto, psha, P = X.load_original_protocol()
    from tp_data import OrigRoot
    from s3_frontier import guards, load_bank_E
    orig = OrigRoot(orig_root)
    priv = X.resolve_private_root(priv_root)
    fd = X.ext_paths(priv, "s4_fit")
    sealed = json.load(open(os.path.join(fd, "S4_SEALED.json")))
    for n, h in sealed["artifacts"].items():
        if X.sha256_file(os.path.join(fd, n)) != h:
            raise Refused(f"S4 sealed artifact {n} mismatch")
    if sealed["addendum_sha256"] != asha:
        raise Refused("S4 seal under a different addendum")
    specs = {(s["origin"], s["seed"]): s for s in json.load(open(os.path.join(fd, "S4_trend_spec.json")))["banks"]}
    sched = pd.read_csv(os.path.join(fd, "S4_frozen_schedule.csv"))
    ad = os.path.join(os.path.realpath(agg_out), f"run={X.EXT_RUN}", "S4")
    if os.path.exists(os.path.join(ad, "S4_QC.json")):
        log(json.dumps(dict(status="s4_evaluated_exists")))
        return ad
    R = TC.rid(P["primary_r"])
    rows, boots, qcs = [], [], []
    for o in A["origins"]:
        for s in A["seeds"]:
            sp = specs[(o, s)]
            pp = X.p1_paths(priv, o, s)
            verify_sealed(pp["sel"])
            sel = json.load(open(os.path.join(pp["sel"], "selection.json")))
            maps = json.load(open(os.path.join(pp["sel"], "maps.json")))
            con = {c["contrast"]: c for c in json.load(open(os.path.join(pp["ev"], "final", "contrasts.json")))["contrasts"]}
            Bsel = sel["analysis"]["per_r"][R]["B"]["selected"]
            core = con.get("B1core_operational_excluding_strong_direct_vs_native", {}).get("candidate") \
                if Bsel is not None and "direct_strong" in Bsel else Bsel
            metas, _ = load_metas(pp["bank"])
            metas.sort(key=lambda m: m["task"])
            pol = {"native": None, "mean_shift": "mean_only"}
            if core is not None:
                pol["B_core"] = core
            cands = {cid: dict(id=cid, **maps["candidates"][cid]) for cid in pol.values() if cid is not None}
            need = {0} | {c["source"]["task"] for c in cands.values() if c["source"]["kind"] == "task"}
            labE, sE, _ = load_bank_E(pp, metas, need)
            yE = labE["y_true_log"].to_numpy(float)
            keysE = labE["stable_key"].astype(str).to_numpy()
            dE = dates_by_key(orig, keysE)
            mE = pd.Series(dE).dt.strftime("%Y-%m").to_numpy()
            if not np.array_equal(mE, labE["sale_month"].astype(str).to_numpy()):
                raise Refused(f"{o}/{s}: extract E sale months differ from sealed sale_month")
            tE = month_index(pd.Series(dE))
            sc = sched[(sched["origin"] == o) & (sched["seed"] == s)].set_index("t")["delta"]
            if not np.isin(tE, sc.index).all():
                raise Refused(f"{o}/{s}: E month outside the frozen schedule")
            d_sale = sc.loc[tE].to_numpy()
            d_fixed = np.full(len(yE), sp["delta_fixed_date"])
            rt = TC.Runtime(maps["maps"])
            natE = TC.e_metrics(yE, sE[0], sE[0])
            vals = {"native": sE[0]}
            for name, cid in pol.items():
                if cid is not None:
                    vals[name] = TC.apply_post(cands[cid]["post"], np.asarray(TC.source_values(cands[cid], sE, rt, None, {}), float))
            for name, g in vals.items():
                for conv, dlt in (("unadjusted", 0.0), ("sale_month", d_sale), ("fixed_date", d_fixed)):
                    if name == "native" and conv != "unadjusted":
                        continue
                    gg = g + dlt
                    m = TC.e_metrics(yE, gg, sE[0])
                    gd = guards(m, natE, P)
                    rows.append(dict(origin=o, seed=s, policy=name, id=pol.get(name), convention=conv,
                                     **{f"E_{k}": m[k] for k in MK}, E_mean_error=m["mean_e"],
                                     **{f"E_guard_{k}": bool(v) for k, v in gd.items()}, E_all_guards=bool(all(gd.values())),
                                     mean_delta=float(np.mean(dlt))))
                    if conv != "unadjusted":
                        cl = labE["meta_pin"].astype(str).to_numpy()
                        sd = int(hashlib.sha256(f"S4|{o}/{s}|{name}|{conv}|pin".encode()).hexdigest()[:8], 16)
                        bt = TC.paired_cluster_ext(yE, gg, g, cl, reps=P["reps"], seed=sd)
                        boots.append(dict(origin=o, seed=s, policy=name, convention=conv, clusters=bt["clusters"],
                                          **{f"{k}_{f}": v for k, iv in bt["intervals"].items() for f, v in iv.items()}))
            qcs.append(dict(origin=o, seed=s, B_core=core, E_months_match_sealed=True, n_E=int(len(yE)),
                            E_horizon_months_from_tbar_M=[float(tE.min() - sp["tbar_M"]), float(tE.max() - sp["tbar_M"])]))
    os.makedirs(ad, exist_ok=True)
    pd.DataFrame(rows).to_csv(os.path.join(ad, "S4_E_comparison.csv"), index=False)
    pd.DataFrame(boots).to_csv(os.path.join(ad, "S4_E_paired_bootstrap.csv"), index=False)
    ext = pd.DataFrame([dict(origin=x["origin"], seed=x["seed"], gamma_per_year=x["gamma_per_year"],
                             gamma_se_per_year=12 * x["gamma_se"], delta_fixed_date=x["delta_fixed_date"],
                             delta_E_median=x["delta_E_median"], delta_E_median_se_from_gamma=x["delta_E_median_se_from_gamma"],
                             jk_min=x["jackknife_delta_E_median"]["min"], jk_max=x["jackknife_delta_E_median"]["max"],
                             backtest_rmse_trend=x["backtest_M_to_V"].get("rmse_trend"),
                             backtest_rmse_flat=x["backtest_M_to_V"].get("rmse_flat")) for x in specs.values()])
    ext.to_csv(os.path.join(ad, "S4_extrapolation_sensitivity.csv"), index=False)
    X.write_json_once(os.path.join(ad, "S4_QC.json"), dict(schema="s4_eval/1", run_id=X.EXT_RUN, addendum_sha256=asha,
                                                           ext_code_sha256=X.ext_code_sha256(), git_head=X.git_head(),
                                                           S4_SEALED_sha256=X.sha256_file(os.path.join(fd, "S4_SEALED.json")),
                                                           banks=qcs, finished_utc=datetime.now(timezone.utc).isoformat(),
                                                           note="no E-derived parameter; schedule sealed before E opened"))
    log(json.dumps(dict(status="s4_evaluated", dir=ad, n_rows=len(rows))))
    return ad


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=("fit", "evaluate"))
    ap.add_argument("--orig-root", required=True)
    ap.add_argument("--priv-root", required=True)
    ap.add_argument("--agg-out", required=True)
    a = ap.parse_args(argv)
    from tp_freeze import require_numeric_env
    require_numeric_env()
    (run_fit if a.stage == "fit" else run_evaluate)(a.orig_root, a.priv_root, a.agg_out)


if __name__ == "__main__":
    main()
