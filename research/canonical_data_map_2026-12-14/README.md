# Canonical data map and verification run (2026-12-14)

**Status: executed verification (reproduced from frozen arrays) plus descriptive re-derivation.** No model was trained, no hyperparameter or penalty was selected, and no new test data were used. The held-out and 2025-forward samples were inspected during the original research, so nothing here is confirmatory. The controlling summary is [docs/CANONICAL_DATA_MAP.md](../../docs/CANONICAL_DATA_MAP.md).

## Scientific questions

1. Is the published arXiv v1 source available, and is it byte-identical to a local commit?
2. Does the canonical CCAO extract match its recorded hash, and what is it made of?
3. Do the per-sale predictions behind v1 exist, including at positive penalties (PR #16 open question 2)?
4. Do v1 Table 6 and the canonical penalty-path table (feeding Tables 5 and 12–17) reproduce from those arrays under an implementation written only from the v1 formulas?
5. Does CCAO `assessr` 0.6.0 agree with the v1 metric definitions (W01 parity)?
6. What are the actual cohort log-price variances (R03), the unnormalized nonlinear gap G and a common-denominator ΔNL (second-pass point ii)?
7. Does the authors' unpublished exploratory second-order post-hoc result (Oct 2026) re-derive, and how much of it is level?

## Inputs (read-only; restricted data never copied here)

| Input | Location (relative to the original project root unless stated) | Hash / check |
|---|---|---|
| arXiv v1 PDF | `https://arxiv.org/pdf/2611.27009v1` | SHA-256 `55b642a98a94156d5d3f04dc9237056999b0ea1a0a1cbf517cad1effa889552a` (equals the hash in HANDOFF) |
| arXiv v1 source | `https://arxiv.org/e-print/2611.27009v1` | gzip `384fd70d…2a286a828`; 21 files byte-identical to `paper_final_revision/arxiv_upload_v43/v43_arxiv_source.tar.gz` (commit `7f8b3db1`, branch `paper-major-revision-write`); arXiv adds only `00README.json` |
| Canonical CCAO extract | `data/CCAO/2025/training_data.parquet` | SHA-256 `b1fc00b5…2a7b51` (matches PR #16 record); 444,692 rows × 203 columns |
| Frozen config map | `analysis/p0_major_revision_validation/configs/frozen_config_map.csv` | 336 held-out/2025 prediction files, all present |
| Canonical path table | `output/paper_v12_lower_rho_extension_994_v2/analysis/…/combined_path_table_v4_analysis_view.csv` | SHA-256 `d5b0fcfc49eb8e2a209d5f477b4b37312a1d6015f7e0ba7bd7ac54a178b60363`; 168 configs |
| ρ = 0 reference arrays | `output/p0_major_revision_validation/zero_reference_fits/` | all 54 prediction files and 64 tables in `large_local_artifacts.json` match their SHA-256 |
| CV per-sale predictions | `output/{paper_v6_preselection_994,paper_v12_lower_rho_extension_994_v2}/predictions/…` | 728 + 448 files (7 folds × 104 and × 64 runs) |
| ΔNL estimator spec | `output/paper_v6_preselection_994/final_local_results/delta_nl_estimator.json` | spec hash `e8506915…8c5243` |
| `assessr` | GitHub tag `0.6.0`, `ccao-data/assessr` | tarball SHA-256 `4e62f0a04de4618dd2b005ee5871a9888e34e890c69a096353bcdde515b49cee`; no longer installable from CRAN for R 4.5 |

## Environment and commands

Python 3.9.19, numpy 1.26.4, pandas 2.3.1, pyarrow 14.0.1, scikit-learn (fairness_env); R 4.5.2 (container module) with assessr 0.6.0. Run from the original project root (`ROOT`):

```
python3 -I recompute_v1_table6.py ROOT v1_table6_recomputation.csv
# Slurm array, 18 tasks (2 path roots x 9 blocks), 1 CPU / 4 GB each:
python3 -I recompute_path_table.py ROOT $SLURM_ARRAY_TASK_ID OUT
# Slurm array, 19 tasks (18 as above + task 18 = quadratic re-derivation), 2 CPU / 6 GB each:
python3 -I delta_nl_and_quadratic_check.py ROOT $SLURM_ARRAY_TASK_ID OUT
RBIN=<dir with Rscript> ./assessr_parity.sh ROOT WORK_DIR assessr_parity.csv
python3 -I quadratic_level_check.py ROOT quadratic_level_check.csv
python3 -I r03_noise_sd.py r03_noise_sd.csv           # run from this repository's root
```

No seeds are involved (deterministic arithmetic). Slurm array outputs were merged; only the aggregate files below are committed.

## Outputs (aggregate only)

| File | Content |
|---|---|
| `v1_table6_recomputation.csv`, `…_cohort_moments.csv` | 80 Table 6 values, recomputed vs published; cohort Var(log price), MSE, β_log of ρ = 0 |
| `path_table_recomputation_summary.csv` | per-metric max relative/absolute difference over 22,680 compared values |
| `delta_nl_recomputation_with_G.csv` | 1,508 ΔNL evaluations with G = MSE_aff − MSE_spl, own and common (ρ = 0) denominators |
| `assessr_parity.csv` | COD, PRD, PRB, MKI: v1 formulas vs `assessr` for the 10 Table 6 cells |
| `quadratic_posthoc_rederivation.csv`, `quadratic_level_check.csv` | second-order post-hoc maps and Surrogate comparators, test and development folds; level vs spread split |
| `r03_noise_sd.csv` | E15 break-even shares converted to noise SDs with actual variances |

## Results

1. **v1 source located.** The arXiv v1 source equals the authors' local v43 bundle byte for byte. Commit `7f8b3db1` is one of 178 commits on `paper-major-revision-write` that are **not pushed** to the public remote.
2. **Extract.** The hash matches. Composition, from `training_data_2016_append_manifest.json` and Parquet footers: a CCAO-provided 2017–2025 file (396,480 rows) plus 48,212 sales from 2016 appended from `training_data_old.parquet`. That file has the same size (205,524,817 bytes) and identical first and last 256 KiB, including the Parquet footer, as CCAO's public `models/inputs/res/2025/training_data.parquet`. Strong evidence, but no full-file hash comparison was made. For the 2016 rows, `sv_outlier_reason` and `sv_review_json` are null. The filter column `sv_is_outlier` is populated, with a 2016 flag rate of 6.2% against 5.6–6.5% in 2017–2025. v1 §4.1 states that all samples come from the extract "provided directly by CCAO"; the 2016 portion is from the public release.
3. **Predictions exist.** All 336 held-out/2025 arrays (83 ρ values × Direct/Surrogate × 2 samples, plus the 4 baseline arrays) and all CV-fold arrays are present. No refit is needed for W01, W06, W08 or W11 analyses on the existing cohorts.
4. **Reproduction.** Table 6: 80/80 values match at published precision. Path table: 22,680 values (168 configs × 9 blocks × 15 metrics) agree to ≤ 2.8e-12 relative. MAPE and COV are stored as fractions; that is a unit convention, not an error. ΔNL: 1,480 values with a reference agree to ≤ 4.2e-15 absolute. ΔNL is not reported for fold-level ρ = 0 and baselines (28). No raw nonlinear gap is negative on CCAO (minimum ΔNL_raw 0.065).
5. **assessr parity.** COD, PRD and PRB agree to ≤ 5e-14; the PRB slope is unaffected by `assessr`'s un-normalized proxy. MKI is higher in `assessr` by 0.0007–0.0008 because of **tie ordering in sale price**: 93.3% of held-out sales share their price with another sale. v1 breaks ties by decreasing prediction, which gives the lowest MKI (0.92305 at held-out ρ = 0). `assessr` keeps input order (0.92377), and ascending prediction gives 0.92460. No Table 6 within-range marker changes. VEI is not in `assessr`.
6. **R03 corrected.** Actual Var(log price): held-out 0.4936, 2025 0.5026; development pool 0.6270, 2016–2024 block 0.6212. The R03 approximation (0.568 / 0.483) is off because the ρ = 0 fit is not calibrated: its mean residual is −0.058 / −0.034, with β_log −0.147 / −0.161 against −MSE/Var = −0.170 / −0.155. The D1 break-even noise SDs become 0.197 (held-out) and 0.217 (2025) log points under evaluation-cohort variance, not 0.212 / 0.213.
7. **Common denominator.** Var_e(own)/Var_e(ρ = 0) ranges from 0.98 to 1.55, so own-variance normalization understates the nonlinear gap by up to about 36% for high-error fits. Held-out Surrogate ρ = 0.954: ΔNL 0.0991 (own) vs 0.1038 (common); ρ = 0 0.1164.
8. **Second-order post-hoc (exploratory, author-internal, re-derived exactly).** The map is fitted to the ρ = 0 predictions only, with no retraining, and stays monotone (minimum slope 0.68 over the fitting ranges).
   - Held-out at b = 1.13, c = −0.06: RMSE_log 0.2971, PRB −0.028, VEI −5.6%, ΔNL 0.082 (common 0.090). Surrogate ρ = 2.56: 0.3094, −0.020, −4.9%, 0.091 (common 0.101).
   - **Most of the log-error gap is level.** Residual SD is 0.2960 vs 0.2980 held-out and 0.2839 vs 0.2855 in 2025, against mean residuals of −0.025 vs −0.083.
   - **At near-matched development slope** (CV β −0.082 for b = 1.10, c = −0.06 vs −0.078 for Surrogate ρ = 2.56), the map has a lower development ΔNL (0.059 vs 0.089). It realizes far less first-order correction on test, however: held-out PRB −0.049 vs −0.020, β −0.107 vs −0.073; 2025 PRB −0.072 vs −0.038.
   - Neither approach dominates. The points were chosen after viewing test results.

## Limitations

- Verification reproduces the authors' arrays and estimators; it is not an independent refit or a new cohort.
- The ΔNL implementation follows the published spec and uses scikit-learn's `SplineTransformer`, as the original does.
- Extract provenance rests on a manifest and partial byte comparison, not a full public-file hash.
- `assessr` was installed from its GitHub tag, not CRAN.
- The quadratic comparison is descriptive: grid edge (c = −0.06), post-hoc chosen points, inspected test sets.
- The frozen penalty-path fits record `git_dirty: true` (commit `508dc1c2`, branch `testing`, diff hash recorded); P0 later reproduced them bitwise.
