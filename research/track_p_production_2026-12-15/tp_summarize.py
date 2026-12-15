#!/usr/bin/env python3
"""Summarize all evaluated Track P banks of one run into aggregate tables (no row-level data).

Reads out/run=<id>/origin=*/seed=*/{selection,evaluation}/ and writes out/run=<id>/summary/:
  contrasts_long.csv   one row per bank x contrast x cluster (point, 90/95% CI, classification, Holm p)
  selections.csv       per bank: Analysis A selections per family (primary r, tau), B selection, transfer flags
  b_policy_E.csv       per bank: selected B policy and native on E, with each B guard re-checked on E
  key_E_metrics.csv    per bank: E metrics of native, affine, and every primary A selection
  summary.md           compact human-readable overview
Usage: python3 -I tp_summarize.py OUT_ROOT RUN_ID PROTOCOL_JSON
"""
import glob
import json
import os
import sys

import pandas as pd

OUT, RUN, PROTO = sys.argv[1:4]
proto = json.load(open(PROTO))
G = proto["analysis_B"]["guards"]
base = os.path.join(OUT, f"run={RUN}")
rows_c, rows_s, rows_b, rows_k, missing = [], [], [], [], []
for sd in sorted(glob.glob(os.path.join(base, "origin=*", "seed=*"))):
    origin = sd.split("origin=")[1].split(os.sep)[0]
    seed = int(sd.split("seed=")[1])
    try:
        sel = json.load(open(os.path.join(sd, "selection", "selection.json")))
        ct = json.load(open(os.path.join(sd, "evaluation", "contrasts.json")))
        em = json.load(open(os.path.join(sd, "evaluation", "e_metrics.json")))
    except FileNotFoundError as exc:
        missing.append(dict(origin=origin, seed=seed, missing=os.path.basename(exc.filename)))
        continue
    if sel.get("technical_smoke") or em.get("technical_smoke"):
        raise SystemExit(f"refusing smoke artifacts in substantive summary: {sd}")
    bank = dict(origin=origin, seed=seed)
    for c in ct["contrasts"]:
        if c["status"] != "estimated":
            rows_c.append(dict(**bank, contrast=c["contrast"], role=c["role"], status=c["status"], reason=c.get("reason"),
                               candidate=c["candidate"], reference=c["reference"]))
            continue
        for cl, res in c["results"].items():
            iv = res["intervals"]
            row = dict(**bank, contrast=c["contrast"], role=c["role"], status="estimated", cluster=cl,
                       candidate=c["candidate"], reference=c["reference"],
                       exposure_informed=c.get("exposure_informed", False),
                       candidate_A_eligible=c.get("candidate_A_eligible"), reference_A_eligible=c.get("reference_A_eligible"),
                       holm_p_A2_A5=res.get("holm_p_relative_rmse_A2_A5"), holm_p_A6=res.get("holm_p_relative_rmse_A6"),
                       class_relative_rmse=res["classification"]["relative_rmse"])
            for k, v in iv.items():
                for q in ("point", "lo90", "hi90", "lo95", "hi95", "p_two_sided"):
                    if q in v:
                        row[f"{k}_{q}"] = v[q]
            rows_c.append(row)
    per_r = sel["analysis"]["per_r"]
    Rk = next(k for k in per_r if abs(float(k.split("=")[1]) - float(sel["primary"]["r"])) < 1e-12)
    rec = per_r[Rk]
    tau = repr(float(sel["primary"]["tau"]))
    fams = rec["A"][tau]["families"]
    srow = dict(**bank, affine_V_beta=rec["affine_V_beta"], beta_star_M=rec["beta_star_M"],
                affine_target_drift=rec["affine_target_drift"], target_transfer_failed=rec["target_transfer_failed"],
                B_status=rec["B"]["status"], B_selected=rec["B"]["selected"], B_n_eligible=rec["B"]["n_eligible"])
    for f, d in fams.items():
        srow[f"A_{f}"] = d["selected"] if d["status"] == "selected" else f"INFEASIBLE({d['n_eligible']}/{d['n_candidates']})"
    rows_s.append(srow)
    by = {c["id"]: c for c in em["candidates"]}
    nat = by["native"]["E"]
    bid = rec["B"]["selected"] or "native"
    bE = by[bid]["E"] if by[bid]["E_status"] == "ok" else None
    brow = dict(**bank, B_selected=bid, B_status=rec["B"]["status"], native_rmse=nat["rmse"], native_cod=nat["cod"],
                native_prb=nat["prb"], native_vei=nat["vei"], native_median_ratio=nat["median_ratio"])
    if bE:
        brow.update(E_rmse=bE["rmse"], E_prb=bE["prb"], E_vei=bE["vei"], E_vei_status=bE["vei_status"], E_cod=bE["cod"],
                    E_median_ratio=bE["median_ratio"],
                    E_guard_prb=abs(bE["prb"]) <= G["abs_prb_max"], E_guard_vei=abs(bE["vei"]) <= G["abs_vei_point_max_pp"],
                    E_guard_rmse=bE["rmse"] <= nat["rmse"] * (1 + G["rmse_max_rel_native"]),
                    E_guard_level=G["median_ratio_band"][0] <= bE["median_ratio"] <= G["median_ratio_band"][1],
                    E_guard_cod=bE["cod"] <= nat["cod"] + G["cod_max_increase_abs_points_vs_native"])
        brow["E_all_guards"] = all(brow[k] for k in brow if k.startswith("E_guard_"))
    rows_b.append(brow)
    keys = {"native": "native", "affine": rec["affine_id"]}
    for f, d in fams.items():
        if d["status"] == "selected":
            keys[f"A:{f}"] = d["selected"]
    keys["B"] = bid
    for lab, cid in keys.items():
        c = by.get(cid)
        if c is None or c["E_status"] != "ok":
            rows_k.append(dict(**bank, label=lab, id=cid, E_status=None if c is None else c["E_status"]))
            continue
        e = c["E"]
        rows_k.append(dict(**bank, label=lab, id=cid, E_status="ok", rmse=e["rmse"], mean_e=e["mean_e"], beta=e["beta"],
                           prb=e["prb"], vei=e["vei"], vei_lo=e["vei_lo"], vei_hi=e["vei_hi"], vei_status=e["vei_status"],
                           cod=e["cod"], prd=e["prd"], median_ratio=e["median_ratio"], G=e.get("G"),
                           corr2=e["direction"]["corr2"] if e.get("direction") else None))
sd = os.path.join(base, "summary")
os.makedirs(sd, exist_ok=True)
C, S, B, K = map(pd.DataFrame, (rows_c, rows_s, rows_b, rows_k))
C.to_csv(os.path.join(sd, "contrasts_long.csv"), index=False)
S.to_csv(os.path.join(sd, "selections.csv"), index=False)
B.to_csv(os.path.join(sd, "b_policy_E.csv"), index=False)
K.to_csv(os.path.join(sd, "key_E_metrics.csv"), index=False)
lines = [f"# Track P summary, run {RUN} (aggregate; unpublished)", "",
         f"Banks evaluated: {len(S)}; missing/incomplete: {len(missing)} {missing}", ""]
if len(C):
    pin = C[(C.get("cluster") == "pin") & (C.status == "estimated")]
    piv = pin.pivot_table(index="contrast", columns=["origin", "seed"], values="relative_rmse_point", aggfunc="first") * 100
    lines += ["## Relative log-RMSE, % (PIN-cluster point), contrast x bank", "", piv.round(3).to_markdown(), ""]
    cls = pin.pivot_table(index="contrast", columns=["origin", "seed"], values="class_relative_rmse", aggfunc="first")
    lines += ["## Classification (90% CI vs ±0.5% margin)", "", cls.to_markdown(), ""]
lines += ["## Analysis B on E (frozen V selection)", "", B.to_markdown(index=False), ""]
open(os.path.join(sd, "summary.md"), "w").write("\n".join(lines))
print(f"banks={len(S)} missing={len(missing)} contrasts_rows={len(C)} -> {sd}")
