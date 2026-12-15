# W21/W01: independent verification of the v2 historical-core manuscript, plus three prediction-only extensions (2026-12-15)

**Status.** Executed. These are prediction-only computations on the 336 frozen per-sale arrays. Nothing was refit, and no hyperparameter, rule or threshold was chosen. Both evaluation cohorts (held-out and 2025-forward) were inspected before, so everything here is **retrospective and exploratory**, not confirmation. The assessment that uses these results is [docs/reviews/2026-12-15_v2_manuscript_assessment.md](../../docs/reviews/2026-12-15_v2_manuscript_assessment.md).

## Questions

1. **Recompute (`recompute_v2_numbers.py`, `check_claims.py`).** Do the v2 manuscript's numbers, and the VEI-acceptance claims in remote commit `eee74b2`, reproduce from the per-sale arrays?
   - The implementation is written from the formulas stated in v2. It does not use the stage II CSVs or the reviewer's `.mjs` scripts.
   - Claims covered: Tables 1–7 and 10–11, the in-text minima and counts, and the Figure 2 bins.
2. **Adopted-standard scorecard (`check_claims.py`).** v2 discusses only VEI. Along the tested paths, which other adopted reference ranges are attainable at all?
   - |PRB| ≤ 0.05;
   - PRD 0.98–1.03;
   - COD 5–15 for residential improved;
   - median ratio 0.90–1.10.
3. **Township strata (`township_and_bootstrap.py township`).** Does the countywide COD of about 21% only reflect pooling across markets? And how large is within-township PRB?
4. **Paired PIN-cluster bootstrap (`township_and_bootstrap.py boot`, `summarize_boot.py`).** v2 reports no method-to-method uncertainty. Pairs compared:
   - each selection vs custom-zero;
   - Direct vs Surrogate;
   - trained fits vs the deployable development-matched affine map (C-posthoc, b = 1.027315619576);
   - trained fits vs their evaluation-moment affine oracle, refitted inside each replicate.
5. **Binning sensitivity of Figure 2 (`profile_binning_sensitivity.py`).** v2 bins by observed sale price. Sale-price noise mechanically inflates low-price-bin ratios, so the bins are also recomputed by the IAAO proxy V and by the prediction.

## Inputs (private, read-only; never copied into Git)

- `frozen_config_map.csv`, sha256 `b57928a2…5da9` (full hash in the next section). It lists 336 arrays, whose per-file sha256 are in `out/input_sha256.csv`.
- Private stable map from the W02 lineage gate (row position → document number, PIN):
  - `stable_map_heldout.parquet`, `e7cd2029…2d2f`;
  - `stable_map_forward_2025.parquet`, `bcea1e02…58ee`.
- Canonical CCAO extract (sha256 `b1fc00b5…2a7b51`). Only `meta_sale_document_num`, `meta_pin` and `meta_township_code` are read. The join is by document number, and PIN equality is asserted.
- `ybar_T` for the C-posthoc map: training-sample means from `p0_major_revision_validation/tables/centered_spread_path__C__{heldout,forward_2025}.csv`.

## Commands and environment

Python 3.9.19, numpy 1.26.4, pandas 2.3.1, pyarrow 14.0.1 (fairness_env). Slurm on ORCD Engaging, 1 CPU per task, all on `sched_mit_sloan_batch`.

```
OR=~/RA/soft-vertical-equity-constrained-mass-appraissal
PM=~/orcd/scratch/regressivity_checks_20261214/private_lineage
S=~/orcd/scratch/v2_assess_2026-12-15

python3 -I recompute_v2_numbers.py $OR out                  # job 33143785, ~1 min
python3 -I check_claims.py out                              # login node, seconds
python3 -I township_and_bootstrap.py township $OR $PM out   # job 33143958
# 40-task array, job 33143959: cohort = task / 20, chunk = task % 20, 999 replicates
python3 -I township_and_bootstrap.py boot $OR $PM $S/boot COHORT CHUNK 20 999
python3 -I summarize_boot.py $S/boot out/pin_cluster_bootstrap.csv
python3 -I profile_binning_sensitivity.py $OR out/profile_binning_sensitivity.csv
```

Bootstrap seeds are `np.random.default_rng([20261215, rep, cohort_index])`. Clusters are PINs: 36,994 PINs for 38,290 held-out sales and 26,048 PINs for 26,641 2025 sales. Each bootstrap task took 6–26 s. At this scale queue wait dominates, so the choice of partition does not matter.

Script sha256:

| Script | sha256 |
|---|---|
| `recompute_v2_numbers.py` | `ca918b93…0279` |
| `check_claims.py` | `90c3a519…d899` |
| `township_and_bootstrap.py` | `a0ad5c73…7d93105` |
| `summarize_boot.py` | `be0172de…f3ec` |
| `profile_binning_sensitivity.py` | `490840dc…ea2` |

Full input hash for the config map: `b57928a20b8ee8b496a3615b594dbbe279e2b9d69b0929c31f21fdf190365da9`.

## Outputs (`out/`, aggregates only)

| File | Content |
|---|---|
| `per_config.csv` | For all 336 arrays: level, spread, COD, PRD, PRB, R²_P, the exact PRB components, VEI R7/R6 with the Step 6 interval and status, moments, and the matched-oracle quantities |
| `claims_check.json` | Point-band and acceptance minima for every convention and for R7 and R6; 2% and 3% guard counts; weak-penalty `h_rms`; baselines; VEI monotonicity; identity checks |
| `selected_configs.csv` | The v2 Table 2 configurations with costs under all conventions and the oracle comparison |
| `standards_scorecard_paths.csv`, `path_metric_ranges.csv` | Exploratory scorecard against the adopted ranges (minima on the evaluation cohorts, not selections) |
| `direct_rho7906.csv` | Full metrics at the VEI-acceptance minimiser |
| `township_metrics.csv`, `township_summary.csv` | Per-township (38) metrics; township n ranges from 82 to 4,902 |
| `pin_cluster_bootstrap.csv` | Estimates with 90% and 95% percentile intervals over 999 paired PIN-cluster replicates |
| `profiles_recomputed.csv`, `profile_binning_sensitivity.csv` | Figure 2 bins, and the bins under alternative binning variables |

## Results

### 1. Reproduction

Every checked number reproduces at displayed precision.

- **Tables and figures:**
  - Table 2, all 50 cells;
  - Table 1, the baseline VEI and intervals;
  - matched-oracle RMSE and G;
  - the dispersion-scale table and its weak-penalty references;
  - the PRB-components table;
  - the shape table;
  - Figure 2, all 240 bins, maximum difference 5e-13.
- **VEI claims:**
  - point-band minima (1.72/1.64 Direct, 3.81/3.77 Surrogate) and the normalised minima;
  - the 2% and 3% guard counts;
  - the remote review's acceptance counts (19/33/18/30) and minima (1.256/3.455/0.411/3.221 native; 2.220/2.485/1.089/2.618 mean; 2.073/2.304/0.886/2.344 median);
  - ρ = 7.906 with its intervals;
  - R6 gives identical counts and minimisers.
- **Identities:**
  - The PRB decomposition holds to 3e-16 on all 336 arrays.
  - The matched-oracle risk identity holds to 4e-16.
- **Shared reference:** The Direct and Surrogate ρ = 0 arrays are bit-identical (two config ids).

### 2. Scorecard (exploratory; evaluation-cohort minima)

- **COD:** No tested configuration of either family, in either cohort, reaches the countywide COD range. The countywide COD is 20.8–24.5, and the two baselines are also outside it (linear 24.3–24.7; ordinary LightGBM 21.3–21.6).
- **PRB:** |PRB| ≤ 0.05 is reached cheaply by Direct: +0.64% native log-RMSE on held-out (ρ = 4.5) and +0.77% in 2025 (ρ = 10.5). Surrogate needs +2.84% and +3.22%.
- **PRD:** In 2025 no Direct configuration reaches PRD 0.98–1.03. Otherwise it costs ≥ 3.7% for Direct and ≥ 8.7% for Surrogate.
- **All five ranges together:** 0 configurations.
- **VEI point band:** Every configuration in the VEI point band also satisfies |PRB| ≤ 0.05.

### 3. Townships

- **COD:** The median township COD is 15.4–16.7 for every model. 32–35% (held-out) and 47–50% (2025) of townships with n ≥ 100 are within 5–15. Correction leaves this essentially unchanged.
- **PRB:** The median within-township PRB is more negative than countywide (custom-zero −0.143 held-out and −0.113 2025, against −0.088 and −0.103 countywide). Correction moves it only modestly (Surrogate Nash −0.120; Direct ρ = 7.906 −0.092).
- **Caveat:** Within-stratum PRB is more exposed to sale-price noise because the price range within a township is narrower.

### 4. Bootstrap

Paired comparisons at fixed fits, 90% percentile intervals. They do not include refit uncertainty.

- **Direct vs its evaluation-moment oracle.** Every interval for log-RMSE, |PRB| and |VEI| contains 0.
- **Direct ρ = 1.677 vs the deployable C-posthoc map:**
  - log-RMSE +0.19% [+0.01, +0.40] on held-out and −0.12% [−0.35, +0.10] in 2025;
  - |PRB| lower by 0.0009 and 0.0022, both intervals excluding 0;
  - |VEI| lower by 0.5 pp (interval contains 0) and 1.5 pp (excludes 0).
- **Surrogate vs its oracle:**
  - log-RMSE +0.42% to +1.06%, all intervals excluding 0;
  - COD −0.06 to −0.19, excluding 0 except Surrogate 0.409 in 2025;
  - |PRB| −0.0005 to −0.0011, excluding 0 except Surrogate 0.409 in 2025;
  - |VEI| excludes 0 only for Surrogate 0.409 in 2025.
- **Direct ρ = 7.906 vs Surrogate Nash.** Direct has lower log-RMSE (held-out −1.74%, 2025 −1.23%), lower |PRB| and lower |VEI| in both cohorts, all excluding 0. Its COD is +0.54 (held-out) and +0.29 (2025) points higher. [Cohort labels added 2026-12-15; the values are unchanged. They had been listed 2025-first without labels.] This is an ex-post comparison on inspected cohorts, not a selection.
- **v1 sale-bootstrap comparison.** The PIN-cluster interval for the Direct constrained held-out log-RMSE increase excludes 0: +0.22% [+0.03, +0.42]. In v1's 200-replicate sale bootstrap, only the Surrogate intervals excluded 0.

### 5. Binning

The lowest-bin median ratio depends on the binning variable:

| Binning variable | Held-out custom-zero | 2025 custom-zero |
|---|---|---|
| Sale price (v2 Figure 2) | 1.71 | 1.78 |
| Proxy V (IAAO) | 1.39 | 1.46 |
| Prediction | 0.84 | 0.94 |

The ordering Surrogate < affine ≈ Direct < custom-zero in the lowest bin persists under proxy binning.

## Limitations

- Fixed-fit inference only: no refit, seed or selection uncertainty.
- Minima over 82-point grids on inspected cohorts are optimistic.
- The township is used as an approximate ratio-study stratum. The standard's stratification is not reproduced, and the COD range applies to final values, not research model values.
- ΔNL and the historical normalised gap are not recomputed here; they need the original spline estimator.

## Addendum: tables and figure for the revised manuscript (2026-12-15)

Status: executed, deterministic, aggregates only.

- `profiles_export.py` writes `out/profiles_proxy_and_price.csv`: 30-bin median ratios and quartiles, binned by proxy V and by sale price. It covers the five v1 Table 6 configurations and the C-posthoc map.
  - The export ran redundantly as Slurm jobs on several partitions. Each copy's sha256 is compared in `out/redundancy_check.txt`.
  - The sale-price bins for the j = 2 quadruple equal `profiles_recomputed.csv` and the archived P0 bins.
- `make_profile_figure.py` writes `out/tex/profiles_proxy_and_price.pdf`, the revised Figure 2.
- `make_manuscript_tables.py` writes `out/tex/*.tex`. Every number is read from committed aggregates.
  - It asserts agreement with the v1 cells in the W02 trace for COD, PRB, PRD, VEI and R²_P.
  - The one corrected cell is v1 Table 5, 2025, Surrogate ρ ≈ 10.48, MKI 0.948 → 0.967 (R27).

The manuscript text that uses these files is a private author draft and is not in Git.

## Addendum: tuning-provenance check (release gate 3)

Read-only inspection of the original project's archived search outputs. These are git-ignored local files, identified here by sha256:

| File | sha256 |
|---|---|
| `output/robust_rolling_origin_cv_v2/frozen_baseline.json` | `2c7eaca5…5e1b` |
| `baseline_lgbm_search_metadata.json` | `fd3fb5d7…b8d5` |
| `baseline_lgbm_search_summary.csv` | `0c42f006…e9ee` |

Findings:
- **Search.** The protocol is `paper_v6_seven_fold_expanding_15mo` (split `3d464d4a611b131b`, the paper's split). It scored 24 candidates (20 random trials plus defaults) by `mean_validation_RMSE_price`, with 7/7 folds completed for the winner.
- **Winner.** `407d47775760c14d`: 994 trees, learning rate 0.0443, 573 leaves, `colsample_bytree` 0.5410. The summary has no held-out or 2025 columns.
- **Consistency with v1.** The v1 claim (tuned on the seven development folds by price-scale RMSE) is consistent with these records.
- **Caveat.** `best_lgbm_baseline_configs.yaml` in the original project also records earlier baselines (500/1472/1025 trees) chosen with rules that include test-sample RMSE (`test_best_r2`). They were not used for the 994-tree paths. The search *space* of the later search cannot be certified as unaffected by that earlier exposure.
