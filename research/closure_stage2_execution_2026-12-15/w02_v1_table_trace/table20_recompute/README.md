# W02: direct recomputation of v1 Table 20 (`tab:level_cv_selected`)

Status: **executed, reproduced** (2026-12-15, login node, about 3 s, 0.2 GB RSS). This is a descriptive re-derivation of printed v1 values. It is not new evidence and not a confirmation: both evaluation samples were inspected before.

## Question

The W02 trace (`../v1_table_cell_trace.csv`, FINDINGS R27) left 10 cells of v1 Table 20 UNTRACED: rows Direct ρ = 2.223 and Surrogate ρ = 0.409, columns c_med, held-out and 2025 Median, and held-out and 2025 Smeared R²_P. They existed only in a generator's stdout log. Do all 35 printed cells follow from the frozen per-sale predictions under the generator's own level conventions?

## Generator and conventions (original project, read-only)

- Generator: `paper_final_revision/analysis/v37_figures/code/table7_four_picks.py` (sha256 `7be687a1…8d2c`). Stdout log: `paper_final_revision/analysis/v37_figures/table7_four_picks_output.txt` (sha256 `9041bb62…a84a`), block `%%% LEVEL ROWS`. The rows in the log are identical to the rows in v43.tex.
- Inputs to the generator: `selection_study_v1/ccao/data_{fold_1..7,heldout,forward_2025}.npz`, built by `selection_study_v1/code/s2_ccao_build.py` from the original prediction parquet files (lines 35–58).
- Offset convention, from `table7_four_picks.py`:
  - Docstring, lines 8–10.
  - One-sale-one-vote weights w = 1/m_i over the rows of the seven folds, lines 100–103.
  - Weighted median, midpoint rule, lines 106–113.
  - Offsets, lines 122–124: `u` = y − f pooled over `data_fold_1..7`; `cm = wmedian_mid(u, w)`; `cs = log(Σ w eᵘ / Σ w)`.
  - Application to evaluation predictions, lines 126–129: R²_P of exp(f + c) on held-out and 2025, with c ∈ {0, cm, cs}.
  - The same convention appears in `extra_corrections/experiments/final_publication_closure/src/sA_verify_level.py`, lines 8–9 and 39–73.
- **Fit sample:**
  - c_med and c_smear are fitted only on the development out-of-fold residuals of each configuration's chronological-CV fold models.
  - They are not fitted on evaluation outcomes. The held-out and 2025 outcomes are used only to score.
  - None of the 130,165 unique development sales appears in the held-out or 2025 samples (row_id overlap 0 and 0; `table20_summary.json`).
  - v43.tex agrees: the caption of Table 20 and the note under it say the 2025 refit receives the offset from the historical development-fold models.
  - No oracle relabeling is needed for these cells.
  - The evaluation-fitted "least-squares common scale" in the v1 paragraph before the table is a separate infeasible benchmark (`sA2_oracle_scale.py`). It is not in Table 20 and was not recomputed here.
- The Smeared column uses the Duan factor s = e^{c_smear}. The five factors printed in the table note (1.0624, 1.0587, 1.0597, 1.0714, 1.0765) were also reproduced.

## Inputs (sha256 in `table20_inputs_sha256.csv`)

| Route | Files |
|---|---|
| Displayed values | `paper_final_revision/v43.tex` at original commit 7f8b3db1 (`dce6e9e8…7972`). The arXiv `source/main.tex` (`bb3a0d6a…a36e`) has identical Table 20 rows. |
| A: generator matrices | `selection_study_v1/ccao/configs.csv` and 9 `data_*.npz` files (hashes in the CSV). Columns 0, 53, 55, 126 and 132 hold ρ = 0, D1.677, D2.223, S0.409 and S0.954. |
| B: original parquet | 35 fold files, listed in the v4 `qa/cv_prediction_inventory.csv` (`a272e1e7…c6e8`), and 10 held-out/2025 files, listed in the P0 `configs/frozen_config_map.csv` (`b57928a2…5da9`). In total 45 parquet files, each with its own sha256. |

As a check, the inventory's `y_true_hash` matches the y_true_log bytes of all 35 fold files.

## Command

```
PW=~/RA/soft-vertical-equity-paper-write
V4=$PW/output/paper_v12_lower_rho_extension_994_v2/analysis/data_id=d4929d43ec19badf/split_id=3d464d4a611b131b/penalty_path_analysis/transition_regions_paper_assets_v4_delta_nl_bends
~/.conda/envs/fairness_env/bin/python3 -I recompute_table20.py \
  --v1-tex $PW/paper_final_revision/v43.tex \
  --ccao-npz-dir $PW/paper_final_revision/selection_study_v1/ccao \
  --pred-root $PW --inventory $V4/qa/cv_prediction_inventory.csv \
  --frozen-map ~/RA/soft-vertical-equity-constrained-mass-appraissal/analysis/p0_major_revision_validation/configs/frozen_config_map.csv \
  --extra-hash $PW/paper_final_revision/analysis/v37_figures/code/table7_four_picks.py \
               $PW/paper_final_revision/analysis/v37_figures/table7_four_picks_output.txt \
               $PW/extra_corrections/experiments/final_publication_closure/src/sA_verify_level.py \
               $PW/paper_final_revision/arxiv_upload_v43/source/main.tex \
  --outdir .
```

Environment: python 3 from fairness_env, numpy 1.26.4, pandas 2.3.1, pyarrow 14.0.1. The computation is deterministic; there are no seeds. The script refuses to overwrite existing outputs.

## Result

- **35/35 cells reproduce at displayed rounding** under both routes (`TRACED_RECOMPUTED`). Route A and route B agree exactly: the maximum absolute difference is 0.0.
- The 10 previously untraced cells are now traced by direct recomputation. None disagrees.

| Row | c_med | HO Median | HO Smeared | 2025 Median | 2025 Smeared |
|---|---|---|---|---|---|
| Direct ρ=2.223, printed | 0.0273 | 0.9019 | 0.9001 | 0.9110 | 0.9075 |
| Direct ρ=2.223, recomputed | 0.027269 | 0.901935 | 0.900070 | 0.910974 | 0.907510 |
| Surrogate ρ=0.409, printed | 0.0375 | 0.9020 | 0.9037 | 0.9130 | 0.9134 |
| Surrogate ρ=0.409, recomputed | 0.037466 | 0.901970 | 0.903655 | 0.913010 | 0.913418 |

- **Distance from rounding boundaries.** Among these 10 cells, the value closest to a rounding boundary is Surrogate ρ = 0.409 held-out Smeared, 5.3e-6 away. Over all 35 cells, the closest is ρ = 0 2025 Direct exp., 5.6e-7 away; that cell was already traced to an unrounded artifact.
- **Cross-check against an independent loader.** The c_med values for ρ = 0, D1.677 and S0.954 equal the values in `final_publication_closure/output/metrics/level_offsets.csv` to full precision. That file was produced through the separate `fmc_common` loader.

## Outputs

- `recompute_table20.py`: the script. It reads private paths given as arguments and writes aggregates only.
- `table20_cells.csv`: the 35 cells. Columns:
  - `displayed_v1`;
  - full-precision values from route A and route B;
  - `rounded_*`;
  - `status`;
  - `previously_untraced`;
  - `convention` and `offset_fit_sample`;
  - `margin_to_rounding_boundary`;
  - the route-A input hashes, plus a pointer to the route-B hashes.
- `table20_inputs_sha256.csv`: the manifest of every file read, with sha256.
- `table20_summary.json`:
  - development and evaluation offsets per configuration (c_med, c_smear, s);
  - row counts per block;
  - the counts of development and evaluation overlap;
  - the Duan-factor check.

## Limitations

- **Evaluation samples.** The held-out and 2025 samples were examined before, so these R²_P values are descriptive. This run verifies arithmetic and provenance, not out-of-sample performance.
- **Model mismatch.** The offsets come from the fold models. They are applied to the held-out refit and to the 2025 production refit, which are different models; v1 states this.
- **Overlapping folds.** The folds overlap: 20,988 development sales appear in more than one fold. The 1/m_i weights handle this by the original convention. Other conventions were not explored.
- **Earlier pipeline steps not re-run.** This run does not re-verify upstream training, the as-of feature vintages (W05) or the restricted-data provenance. It starts from the frozen prediction files.
- **Hashes.** The original prediction files are git-ignored in the original project. Their sha256 hashes are recorded here so that the inputs can be identified.
