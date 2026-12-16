#!/usr/bin/env python3
"""Cross-bank S1/S2 aggregates from the sealed private S1 selection and evaluation records (no recomputation of
metrics; reads JSON only). Writes git-excluded aggregates to OUT/run=ext-20261215/S1/summary/.

Usage: python3 -I s1_summarize.py --priv-root D --agg-out OUT
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import ext_common as X  # noqa: E402

MK = ("rmse", "mse", "beta", "prb", "vei", "cod", "median_ratio")
CELLS = ("N_a", "N_f", "Z_a", "Z_f", "D_a", "D_f", "S_a", "S_f")
ORIGINS = ("heldout_primary", "forward_2025", "earlier_2022")
SEEDS = (2025, 2026, 2027)


def load(priv, o, s):
    sd, ed = X.ext_paths(priv, "s1_selection", o, s), X.ext_paths(priv, "s1_evaluation", o, s)
    done = json.load(open(os.path.join(ed, "EVAL_DONE.json")))
    for n, h in done["artifacts"].items():
        if X.sha256_file(os.path.join(ed, n)) != h:
            raise X.Refused(f"{o}/{s}: evaluation artifact {n} hash mismatch")
    sel = json.load(open(os.path.join(sd, "selection.json")))
    sqc = json.load(open(os.path.join(sd, "qc.json")))
    em = json.load(open(os.path.join(ed, "e_metrics.json")))["candidates"]
    boot = json.load(open(os.path.join(ed, "shared_boot.json")))
    eqc = json.load(open(os.path.join(ed, "qc.json")))
    if eqc["S1_SEALED_sha256"] != X.sha256_file(os.path.join(sd, "SEALED.json")):
        raise X.Refused(f"{o}/{s}: evaluation not anchored to the sealed selection")
    return sel, sqc, em, boot, eqc


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--priv-root", required=True)
    ap.add_argument("--agg-out", required=True)
    a = ap.parse_args(argv)
    A, asha = X.load_addendum()
    priv = X.resolve_private_root(a.priv_root)
    od = os.path.join(os.path.realpath(a.agg_out), f"run={X.EXT_RUN}", "S1", "summary")
    os.makedirs(od, exist_ok=True)
    cand, front, cross, ctrl, qc_rows, selj, focal = [], [], [], [], [], {}, {}
    for o in ORIGINS:
        for s in SEEDS:
            sel, sqc, em, boot, eqc = load(priv, o, s)
            bank = f"{o}/{s}"
            by = {r["id"]: r for r in em}
            naE = by[eqc["cells"]["N_a"]]["E"]
            naV = sel["native_affine_V"]
            for r in em:
                row = dict(origin=o, seed=s, id=r["id"], task=r["task"], source_family=r["source_family"], rho=r["rho"],
                           setting=r["setting"], family=r["family"], status=r["selection_status"], V_eligible=r["V_eligible"],
                           selected=r["selected"], E_status=r["E_status"], E_source_outside_C=r.get("E_source_outside_C_range"))
                if r.get("V"):
                    row.update({f"V_{k}": r["V"][k] for k in MK if k in r["V"]})
                    row["V_rmse_rel_native_affine_pct"] = 100 * (r["V"]["rmse"] / naV["rmse"] - 1)
                if r.get("E"):
                    row.update({f"E_{k}": r["E"][k] for k in MK})
                    row["E_rmse_rel_native_affine_pct"] = 100 * (r["E"]["rmse"] / naE["rmse"] - 1)
                cand.append(row)
            selj[bank] = dict(fixed_cross_tasks=sel["fixed_cross_tasks"], per_source=sel["per_source"])
            for t, d in sel["per_source"].items():
                t = int(t)
                aff = next(r for r in em if r["task"] == t and r["setting"] == "affine")
                fl = by.get(d["selected"]) if d["selected"] else None
                f = dict(origin=o, seed=s, task=t, source_family=aff["source_family"], rho=aff["rho"],
                         n_eligible_flexible=d["n_eligible"], flexible_status=d["status"],
                         flexible_selected=None if fl is None else fl["setting"])
                for tag, r in (("affine", aff), ("flex", fl)):
                    if r is None or not r.get("E"):
                        continue
                    f.update({f"{tag}_V_{k}": r["V"][k] for k in ("rmse", "beta", "prb", "vei", "cod", "median_ratio")})
                    f.update({f"{tag}_E_{k}": r["E"][k] for k in MK})
                    f[f"{tag}_E_rmse_rel_native_affine_pct"] = 100 * (r["E"]["rmse"] / naE["rmse"] - 1)
                front.append(f)
            for c in CELLS:
                cid = eqc["cells"].get(c)
                r = by.get(cid) if cid else None
                cross.append(dict(origin=o, seed=s, cell=c, id=cid, status=eqc["cell_status"][c],
                                  setting=None if r is None else r["setting"], rho=None if r is None else r["rho"],
                                  **({f"E_{k}": r["E"][k] for k in MK} if r else {}),
                                  E_rmse_rel_native_affine_pct=None if r is None else 100 * (r["E"]["rmse"] / naE["rmse"] - 1)))
            for cl, res in boot["results"].items():
                for k, iv in res["intervals"].items():
                    ctrl.append(dict(origin=o, seed=s, cluster=cl, quantity=k, clusters=res["clusters"], **iv))
            qc_rows.append(dict(bank=bank, selection_gates=sqc["all_gates_passed"], n_candidates=sqc["n_candidates"],
                                n_failed=sqc["n_failed"], unavailable_sources=[int(t) for t, d in sel["per_source"].items() if d["selected"] is None],
                                parity=eqc["parity_gate"]["status"], E_status=eqc["E_status_counts"],
                                consistency_with_p1_E=eqc["consistency_with_p1_E"], unavailable_contrasts=eqc["unavailable_contrasts"],
                                boot=eqc["boot_summary"]))
    C = pd.DataFrame(cand)
    C[[c for c in C.columns if not c.startswith("E_")]].to_csv(os.path.join(od, "S1_V_metrics.csv"), index=False)
    C.to_csv(os.path.join(od, "S1_E_metrics.csv"), index=False)
    C[["origin", "seed", "id", "task", "source_family", "rho", "setting", "family", "status", "V_eligible", "selected",
       "E_status"]].to_csv(os.path.join(od, "S1_candidate_roster.csv"), index=False)
    F = pd.DataFrame(front)
    F.to_csv(os.path.join(od, "S1_strength_frontier.csv"), index=False)
    pd.DataFrame(cross).to_csv(os.path.join(od, "S1_fixed_cross.csv"), index=False)
    K = pd.DataFrame(ctrl)
    K.to_csv(os.path.join(od, "S2_controls.csv"), index=False)
    json.dump(selj, open(os.path.join(od, "S1_selection.json"), "w"), indent=1, sort_keys=True)
    foc = A["S1"]["focal"]["bank"]
    fb = K[(K.origin == foc["origin"]) & (K.seed == foc["seed"])]
    focal = dict(status="focal estimand of the exploratory extension; A1 remains the frozen primary",
                 bank=foc, quantity="E mean (y-S_f)^2 - (y-Z_f)^2 (log-MSE difference)",
                 by_cluster={cl: {q: fb[(fb.cluster == cl) & (fb.quantity == q)].drop(columns=["origin", "seed", "cluster", "quantity"]).to_dict("records")[0]
                                  for q in ("S_f - Z_f::mse_diff", "S_f - Z_f::relative_rmse", "S_f - Z_f::beta_diff", "S_f - Z_f::abs_prb_diff",
                                            "S_f - Z_f::abs_vei_diff_pp", "S_f - Z_f::cod_diff_pp")
                                  if len(fb[(fb.cluster == cl) & (fb.quantity == q)])}
                             for cl in ("pin", "township", "sale_month")},
                 other_banks_pin_descriptive=K[(K.cluster == "pin") & (K.quantity.isin(["S_f - Z_f::mse_diff", "S_f - Z_f::relative_rmse"]))
                                               & ~((K.origin == foc["origin"]) & (K.seed == foc["seed"]))].to_dict("records"))
    json.dump(focal, open(os.path.join(od, "S1_focal_inference.json"), "w"), indent=1)
    inter = K[K.quantity.str.startswith("G_")]
    json.dump(inter.to_dict("records"), open(os.path.join(od, "S1_interactions.json"), "w"), indent=1)
    n = len(C)
    qc = dict(schema="s1_summary/1", addendum_sha256=asha, n_banks=len(qc_rows), n_candidate_rows=n,
              expected_rows=A["S1"]["expected_counts"]["total"], count_ok=n == A["S1"]["expected_counts"]["total"],
              n_affine=int((C.setting == "affine").sum()), n_flexible=int((C.setting != "affine").sum()),
              n_failed_selection=int((C.status != "ok").sum()), n_E_ok=int((C.E_status == "ok").sum()), banks=qc_rows)
    json.dump(qc, open(os.path.join(od, "S1_QC.json"), "w"), indent=1, default=str)
    plot(C, F, cross, od)
    print(json.dumps(dict(dir=od, rows=n, count_ok=qc["count_ok"], parity=[b["parity"] for b in qc_rows])))


def plot(C, F, cross, od):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    BLUE, ORANGE, INK, INK2, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
    X_ = pd.DataFrame(cross)
    for ycol, ylab, fname in (("prb", "E |PRB|", "S1_frontiers.pdf"), ("vei", "E |VEI| (pp)", "S1_frontiers_vei.pdf")):
        fig, axes = plt.subplots(3, 3, figsize=(10, 9.2), sharey=False)
        for i, o in enumerate(ORIGINS):
            for j, s in enumerate(SEEDS):
                ax = axes[i, j]
                c = C[(C.origin == o) & (C.seed == s) & (C.E_status == "ok")]
                ax.scatter(c.E_rmse_rel_native_affine_pct, c[f"E_{ycol}"].abs(), s=6, color="#c8c8c8", lw=0, zorder=1)
                f = F[(F.origin == o) & (F.seed == s)]
                for fam, col in (("direct", ORANGE), ("surrogate", BLUE)):
                    g = f[f.source_family == fam].sort_values("rho")
                    ax.plot(g.affine_E_rmse_rel_native_affine_pct, g[f"affine_E_{ycol}"].abs(), ls="--", lw=1.4, color=col,
                            marker="o", ms=4, mfc="white", mec=col, zorder=3)
                    h = g.dropna(subset=["flex_E_rmse"])
                    ax.plot(h.flex_E_rmse_rel_native_affine_pct, h[f"flex_E_{ycol}"].abs(), ls="-", lw=1.6, color=col,
                            marker="o", ms=4, mec="white", mew=0.6, zorder=4)
                xx = X_[(X_.origin == o) & (X_.seed == s)].set_index("cell")
                for cell, mk, lab in (("N_a", "s", "native"), ("N_f", "s", None), ("Z_a", "D", "custom-zero"), ("Z_f", "D", None)):
                    if cell in xx.index and pd.notna(xx.loc[cell, "E_rmse"]):
                        filled = cell.endswith("_f")
                        ax.plot(xx.loc[cell, "E_rmse_rel_native_affine_pct"], abs(xx.loc[cell, f"E_{ycol}"]), marker=mk, ms=6,
                                color=INK, mfc=INK if filled else "white", ls="none", zorder=5)
                xs = pd.concat([f.affine_E_rmse_rel_native_affine_pct, f.flex_E_rmse_rel_native_affine_pct]).dropna()
                ax.set_xlim(xs.min() - 0.5, xs.max() + 0.5)
                ax.set_title(f"{o.replace('_', ' ')}, seed {s}", fontsize=8.5, color=INK)
                ax.grid(color=GRID, lw=0.6)
                ax.tick_params(labelsize=7, colors=INK2)
                for sp in ax.spines.values():
                    sp.set_color("#bdbdbd")
                if i == 2:
                    ax.set_xlabel("E log-RMSE vs native affine (%)", fontsize=8, color=INK2)
                if j == 0:
                    ax.set_ylabel(ylab, fontsize=8, color=INK2)
        from matplotlib.lines import Line2D
        hd = [Line2D([], [], color=BLUE, ls="--", marker="o", mfc="white", label="Surrogate, affine"),
              Line2D([], [], color=BLUE, ls="-", marker="o", label="Surrogate, flexible (V-selected)"),
              Line2D([], [], color=ORANGE, ls="--", marker="o", mfc="white", label="Direct, affine"),
              Line2D([], [], color=ORANGE, ls="-", marker="o", label="Direct, flexible (V-selected)"),
              Line2D([], [], color=INK, ls="none", marker="s", mfc="white", label="native (open affine, filled flexible)"),
              Line2D([], [], color=INK, ls="none", marker="D", mfc="white", label="custom-zero (open affine, filled flexible)"),
              Line2D([], [], color="#c8c8c8", ls="none", marker="o", label="all S1 candidates (x-axis clipped to the path range)")]
        fig.legend(handles=hd, loc="lower center", ncol=4, fontsize=7.5, frameon=False)
        fig.tight_layout(rect=(0, 0.06, 1, 1))
        fig.savefig(os.path.join(od, fname))
        if os.environ.get("EXT_PNG_DIR"):
            fig.savefig(os.path.join(os.environ["EXT_PNG_DIR"], fname.replace(".pdf", ".png")), dpi=70)
        plt.close(fig)


if __name__ == "__main__":
    main()
