#!/usr/bin/env python3
"""W02: direct recomputation of all 35 cells of v1 Table 20 (`tab:level_cv_selected`) from per-sale predictions.

Question. Do the 35 printed cells of v1 Table 20 (5 configurations x [c_med, held-out {Direct exp., Median, Smeared},
2025 {Direct exp., Median, Smeared}]) follow from the frozen per-sale predictions under the generator's own level
conventions? Ten of them (rows Direct rho=2.223 and Surrogate rho=0.409, columns c_med, Median, Smeared) had no
aggregate artifact and were UNTRACED in v1_table_cell_trace.csv.

Conventions (copied from the original generator, paper_final_revision/analysis/v37_figures/code/table7_four_picks.py
lines 8-10 and 100-130, which follow extra_corrections/experiments/final_publication_closure/src/sA_verify_level.py
lines 8-9 and 39-73):
  * u = y - f, the log-scale residuals of each configuration's own chronological-CV fold models, pooled over the
    seven (overlapping) development folds fold_1..fold_7;
  * weights w_i = 1/m_i, m_i = number of folds in which row_id i appears (one sale, one vote);
  * c_med   = weighted median of u, midpoint rule at an exact half;
  * c_smear = log( sum w e^u / sum w )  (Duan smearing; printed factor s = e^{c_smear});
  * the offsets are fitted on development out-of-fold residuals only and applied unchanged to the held-out and 2025
    evaluation predictions: R2_P = 1 - sum (P - exp(f + c))^2 / sum (P - mean P)^2 with P = exp(y).

Two independent input routes are computed and both compared with the printed values:
  A. the generator's own dense matrices selection_study_v1/ccao/data_{fold_1..7,heldout,forward_2025}.npz;
  B. the original per-config prediction parquet files: fold files from the v4 cv_prediction_inventory.csv,
     held-out/2025 files from the P0 frozen_config_map.csv.

Reads private row-level files given by argument; writes aggregates only (no row ids, no per-sale values).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

LABEL = "tab:level_cv_selected"
ROWS = [  # (key, tex row label, family, rho exact as in configs.csv / inventory)
    ("0", r"$\rho=0$", "Direct", 0.0),
    ("D1.677", r"Direct $\rho=1.677$", "Direct", 1.6768329368110082),
    ("D2.223", r"Direct $\rho=2.223$", "Direct", 2.2229964825261943),
    ("S0.409", r"Surrogate $\rho=0.409$", "Surrogate", 0.4094915062380425),
    ("S0.954", r"Surrogate $\rho=0.954$", "Surrogate", 0.954095476349994),
]
COLS = [  # (column name, evaluation sample, convention)
    ("c_med", None, "c_med"),
    ("heldout Direct exp.", "heldout", "none"),
    ("heldout Median", "heldout", "median"),
    ("heldout Smeared", "heldout", "smear"),
    ("forward_2025 Direct exp.", "forward_2025", "none"),
    ("forward_2025 Median", "forward_2025", "median"),
    ("forward_2025 Smeared", "forward_2025", "smear"),
]
PREV_UNTRACED = {("D2.223", c) for c in ("c_med", "heldout Median", "heldout Smeared", "forward_2025 Median",
                                         "forward_2025 Smeared")} | \
                {("S0.409", c) for c in ("c_med", "heldout Median", "heldout Smeared", "forward_2025 Median",
                                         "forward_2025 Smeared")}
FOLDS = [f"fold_{k}" for k in range(1, 8)]
EVALS = ["heldout", "forward_2025"]


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def wmedian_mid(x, w):
    o = np.argsort(x, kind="stable")
    xs, cw = x[o], np.cumsum(w[o])
    half = cw[-1] / 2
    i = int(np.searchsorted(cw, half))
    if abs(cw[i] - half) <= 1e-12 * cw[-1]:
        return 0.5 * (xs[i] + xs[i + 1])
    return float(xs[i])


def r2_price(y, f):
    P, A = np.exp(y), np.exp(f)
    return float(1 - np.sum((P - A) ** 2) / np.sum((P - P.mean()) ** 2))


def offsets(u, w):
    return {"none": 0.0, "median": wmedian_mid(u, w), "smear": float(np.log(np.sum(w * np.exp(u)) / w.sum()))}


def parse_v1(tex: Path):
    t = tex.read_text()
    i = t.index(r"\label{" + LABEL + "}")
    body = t[i:t.index(r"\bottomrule", i)]
    shown = {}
    for key, lab, _, _ in ROWS:
        line = next(ln for ln in body.splitlines() if ln.strip().startswith(lab + " &"))
        vals = [v.strip() for v in line.split("\\\\")[0].split("&")[1:]]
        assert len(vals) == 7, line
        for (col, _, _), v in zip(COLS, vals):
            shown[(key, col)] = v
    m = re.search(r"Duan factor \(\$s=([^)]*)\)", t[i:i + 6000])
    duan = [x.strip(" $") for x in m.group(1).split(",")] if m else []
    return shown, duan


def route_a(ccao: Path, man):
    cfg = pd.read_csv(ccao / "configs.csv")
    man.append(("A", "selection_study_v1/ccao/configs.csv", sha256(ccao / "configs.csv")))
    col = {}
    for key, _, fam, rho in ROWS:
        m = cfg[(cfg.family == fam) & np.isclose(cfg.rho, rho, rtol=0, atol=1e-12)]
        if rho == 0.0:
            m = cfg[cfg.col == 0]
        assert len(m) == 1, key
        col[key] = int(m.col.iloc[0])
    blocks = {}
    for b in FOLDS + EVALS:
        p = ccao / f"data_{b}.npz"
        man.append(("A", f"selection_study_v1/ccao/data_{b}.npz", sha256(p)))
        d = np.load(p)
        blocks[b] = (d["rid"], d["y"], d["P"][:, list(col.values())])
    allr = np.concatenate([blocks[b][0] for b in FOLDS])
    _, inv, cnt = np.unique(allr, return_inverse=True, return_counts=True)
    w = 1.0 / cnt[inv]
    out, diag = {}, {}
    for j, (key, *_r) in enumerate(ROWS):
        u = np.concatenate([blocks[b][1] - blocks[b][2][:, j] for b in FOLDS])
        offs = offsets(u, w)
        out[(key, "c_med")] = offs["median"]
        diag[key] = {"c_med": offs["median"], "c_smear": offs["smear"], "duan_s": float(np.exp(offs["smear"]))}
        for col_name, ev, conv in COLS[1:]:
            _, y, P = blocks[ev]
            out[(key, col_name)] = r2_price(y, P[:, j] + offs[conv])
    dev_ids = np.unique(allr)
    agg = {"n_rows": {b: int(len(blocks[b][0])) for b in FOLDS + EVALS},
           "n_fold_rows_pooled": int(len(allr)), "n_unique_dev_sales": int(len(dev_ids)),
           "n_dev_sales_in_more_than_one_fold": int((cnt > 1).sum()),
           "dev_row_ids_also_in_heldout": int(np.isin(blocks["heldout"][0], dev_ids).sum()),
           "dev_row_ids_also_in_forward_2025": int(np.isin(blocks["forward_2025"][0], dev_ids).sum()),
           "configs_csv_columns": col}
    return out, diag, agg


def read_pred(path: Path):
    d = pd.read_parquet(path, columns=["row_id", "y_true_log", "y_pred_log"])
    d = d.sort_values("row_id", kind="mergesort")
    return d.row_id.to_numpy(), d.y_true_log.to_numpy(float), d.y_pred_log.to_numpy(float)


def route_b(root: Path, inventory: Path, fmap: Path, man):
    inv = pd.read_csv(inventory)
    fm = pd.read_csv(fmap)
    man.append(("B", "v4 qa/cv_prediction_inventory.csv", sha256(inventory)))
    man.append(("B", "p0 configs/frozen_config_map.csv", sha256(fmap)))
    out, diag, checks = {}, {}, []
    w_ref = None
    for key, _, fam, rho in ROWS:
        sub = inv[(inv.family == fam) & np.isclose(inv.rho, rho, rtol=0, atol=1e-12)].sort_values("fold_id")
        assert list(sub.fold_id) == list(range(1, 8)), key
        cid = sub.config_id.iloc[0]
        fold = []
        for _, r in sub.iterrows():
            p = root / r.prediction_path
            h = sha256(p)
            man.append(("B", r.prediction_path, h))
            raw = pd.read_parquet(p, columns=["y_true_log"]).y_true_log.to_numpy(float)
            yh = hashlib.sha256(np.ascontiguousarray(raw).tobytes()).hexdigest()
            rid, y, f = read_pred(p)
            assert len(rid) == int(r.n_rows)
            checks.append({"config": key, "file": f"fold_{r.fold_id}", "inventory_y_true_hash_matches": yh == r.y_true_hash})
            fold.append((rid, y, f))
        allr = np.concatenate([t[0] for t in fold])
        _, invx, cnt = np.unique(allr, return_inverse=True, return_counts=True)
        w = 1.0 / cnt[invx]
        if w_ref is None:
            w_ref = (allr, w)
        else:
            assert np.array_equal(w_ref[0], allr), "fold row sets differ across configurations"
        u = np.concatenate([t[1] - t[2] for t in fold])
        offs = offsets(u, w)
        out[(key, "c_med")] = offs["median"]
        diag[key] = {"config_id": cid, "c_med": offs["median"], "c_smear": offs["smear"],
                     "duan_s": float(np.exp(offs["smear"]))}
        for ev in EVALS:
            r = fm[(fm.stage == ev) & (fm.config_id == cid)]
            assert len(r) >= 1, (key, ev)
            rel = r.pred_file.iloc[0]
            p = root / rel
            man.append(("B", rel, sha256(p)))
            _, y, f = read_pred(p)
            for col_name, e2, conv in COLS[1:]:
                if e2 == ev:
                    out[(key, col_name)] = r2_price(y, f + offs[conv])
    return out, diag, checks


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--v1-tex", required=True, type=Path, help="original-project paper_final_revision/v43.tex")
    ap.add_argument("--ccao-npz-dir", required=True, type=Path, help="selection_study_v1/ccao (route A)")
    ap.add_argument("--pred-root", required=True, type=Path, help="original-project root for parquet paths (route B)")
    ap.add_argument("--inventory", required=True, type=Path, help="v4 qa/cv_prediction_inventory.csv")
    ap.add_argument("--frozen-map", required=True, type=Path, help="p0 configs/frozen_config_map.csv")
    ap.add_argument("--extra-hash", nargs="*", type=Path, default=[], help="other files to hash (generator, log)")
    ap.add_argument("--outdir", required=True, type=Path)
    a = ap.parse_args()
    a.outdir.mkdir(parents=True, exist_ok=True)
    for fn in ("table20_cells.csv", "table20_inputs_sha256.csv", "table20_summary.json"):
        if (a.outdir / fn).exists():
            sys.exit(f"refusing to overwrite {a.outdir / fn}")

    man = [("display", "paper_final_revision/v43.tex", sha256(a.v1_tex))]
    for p in a.extra_hash:
        man.append(("context", str(p).split("/RA/", 1)[-1], sha256(p)))
    shown, duan_shown = parse_v1(a.v1_tex)
    A, dA, agg = route_a(a.ccao_npz_dir, man)
    B, dB, checks = route_b(a.pred_root, a.inventory, a.frozen_map, man)

    shaA = ";".join(f"{n}={h}" for r, n, h in man if r == "A")
    rows = []
    for key, lab, fam, rho in ROWS:
        for col, ev, conv in COLS:
            disp = shown[(key, col)]
            dec = len(disp.split(".")[1])
            ra, rb = A[(key, col)], B[(key, col)]
            ok_a = f"{ra:.{dec}f}" == disp
            ok_b = f"{rb:.{dec}f}" == disp
            if ok_a and ok_b:
                status = "TRACED_RECOMPUTED"
            elif ok_a or ok_b:
                status = "ROUTE_SPLIT"
            else:
                status = "DISAGREES"
            if conv == "c_med":
                convention = ("c_med = one-sale-one-vote weighted median (midpoint rule) of pooled dev OOF residuals "
                              "u=y-f over fold_1..fold_7; fitted on development folds only")
                ins_b = f"7 fold parquet files of {fam} rho={rho:g} (see table20_inputs_sha256.csv)"
            else:
                convention = {"none": "R2_P with A=exp(f) (no offset)",
                              "median": "R2_P with A=exp(f+c_med); c_med fitted on dev OOF residuals, not on evaluation",
                              "smear": "R2_P with A=exp(f+c_smear), c_smear=log(sum w e^u/sum w) fitted on dev OOF "
                                       "residuals, not on evaluation"}[conv]
                ins_b = (f"{ev} parquet of {fam} rho={rho:g}" +
                         ("" if conv == "none" else " + 7 fold parquet files") + " (see table20_inputs_sha256.csv)")
            rows.append({"table": "20", "label": LABEL, "row": lab, "row_key": key, "column": col,
                         "evaluation": ev or "development_folds", "convention": convention,
                         "offset_fit_sample": "none" if conv == "none" else "development OOF folds 1-7 (pooled, 1/m_i)",
                         "displayed_v1": disp, "recomputed_route_A_npz": repr(ra), "recomputed_route_B_parquet": repr(rb),
                         "abs_diff_A_minus_B": abs(ra - rb),
                         "margin_to_rounding_boundary": abs(abs(ra) * 10 ** dec - np.floor(abs(ra) * 10 ** dec) - 0.5)
                         / 10 ** dec, "rounded_A": f"{ra:.{dec}f}", "rounded_B": f"{rb:.{dec}f}",
                         "status": status, "previously_untraced": (key, col) in PREV_UNTRACED,
                         "inputs_route_A_sha256": shaA, "inputs_route_B": ins_b})
    df = pd.DataFrame(rows)
    df.to_csv(a.outdir / "table20_cells.csv", index=False)
    pd.DataFrame(man, columns=["route", "file", "sha256"]).to_csv(a.outdir / "table20_inputs_sha256.csv", index=False)

    duan_A = [f"{dA[k]['duan_s']:.4f}" for k, *_ in ROWS]
    duan_B = [f"{dB[k]['duan_s']:.4f}" for k, *_ in ROWS]
    summ = {"status_counts": df.status.value_counts().to_dict(),
            "previously_untraced_status": df[df.previously_untraced].status.value_counts().to_dict(),
            "max_abs_diff_route_A_vs_B": float(df.abs_diff_A_minus_B.max()),
            "duan_s_displayed_in_notes": duan_shown, "duan_s_route_A": duan_A, "duan_s_route_B": duan_B,
            "duan_s_match": duan_shown == duan_A == duan_B,
            "offsets_route_A": dA, "offsets_route_B": dB,
            "route_B_fold_y_true_hash_matches_inventory_all": all(c["inventory_y_true_hash_matches"] for c in checks),
            "route_B_n_fold_files": len(checks), "aggregate_counts_route_A": agg}
    (a.outdir / "table20_summary.json").write_text(json.dumps(summ, indent=2, default=str) + "\n")
    print(json.dumps({k: summ[k] for k in ("status_counts", "previously_untraced_status", "max_abs_diff_route_A_vs_B",
                                           "duan_s_match", "route_B_fold_y_true_hash_matches_inventory_all")}, indent=1))
    return 0 if (df.status == "TRACED_RECOMPUTED").all() else 1


if __name__ == "__main__":
    raise SystemExit(main())
