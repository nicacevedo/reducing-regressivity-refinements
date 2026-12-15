# Stage II execution: W01, W02 lineage, prediction-only mechanisms, Track P preparation (2026-12-15)

**Status.** Executed verification on the canonical frozen arrays (aggregates committed), plus Track P code that was **technical-smoke tested only**. No new model results, no selection on test labels, all cohorts previously inspected (exploratory only).

The cluster was in a monthly maintenance reservation (2026-12-15 00:00–21:00). Everything here ran single-threaded on the login node, the heaviest step taking under 2 minutes. No Track P base fits were submitted.

## Inputs and environment

- Approved IAAO *Standard on Ratio Studies* (September 2026), from `https://www.iaao.org/wp-content/uploads/Standard_on_Ratio_Studies.pdf`: SHA-256 `bd1c4b556b19479636129f17e3d5a85bcd7b21909159ef87dfcfdc3ad8f0b0ad`, equal to the hash recorded in PR #16. The file is copyrighted and not stored here.
- Stage II package: zip sha256 `0affdcd8…3f50f1b47`, integrated verbatim in commit `234a1b1`. Stage I package: `f70f09f2…22f2c42`, in `ed76271`.
- Canonical frozen arrays, path table and helpers: as in [canonical_data_map_2026-12-14](../canonical_data_map_2026-12-14/README.md).
- Python 3.9.19, numpy 1.26.4, pandas 2.3.1, scikit-learn 1.6.1, LightGBM 4.6.0.

## 1. Package verification

- **Stage II tests:** `test_stage2.py` passes 549/549 in the original environment.
- **Gaussian benchmark:** `aggregate_gaussian.py` reproduces the package's values to 1.1e-12.
- **Official example.** Table 10.1 of the approved standard was transcribed by parsing its 54 rows from the PDF text (totals $26,127,200 and $29,020,600 match Table 10.2).
  - VEI R6 is 51.43% (30.98, 71.88); R7 is 48.53% (29.52, 67.54). Both equal the printed values.
  - The v1 metric formulas reproduce the printed PRB 0.1871 (t = 3.113), PRD 0.993 and COD 24.65%.
- **Appendix E checked line by line against `vei_approved.py`:**
  - R6/R7 cut formulas reproduce Tables E.5.1/E.5.2.
  - The Step 6 interval and the Table E.6.2 arithmetic agree.
  - The E.7 outcome table matches; an interval that overlaps the band counts as *acceptable*.
  - At least 10 sales per group are required.
  - Tie order is not specified by the standard and is a declared convention.

## 2. W01: approved VEI on all 336 canonical arrays

Command: `run_vei_audit.py manifest_private.csv … --expected-count 336`, with a private manifest of SHA-256-verified paths. Output: `w01_vei_approved_audit.csv`, 2,016 rows (R6/R7 × 3 tie orders).

The runner verified identical row IDs and outcomes across all candidates within each cohort.

- **Point estimates.** Approved R7 equals the historical `array_split` VEI exactly for every array. R6 differs by ≤ 0.14 pp, and only in 2025, where 26,641 is not divisible by 10. Tie order changes nothing: 0 status changes, and the maximum spread is 0.0 pp.
- **Step 6 outcomes:**
  - Every v1 Table 6 configuration, on both cohorts, is **"unacceptable regressivity"** under the approved procedure: the upper 90% limit is below −10%. This includes Surrogate Nash held-out, VEI −12.60% (−14.50, −10.70).
  - The unpenalized linear benchmark on held-out (−11.57%; −13.62, −9.52) is *acceptable* because its interval overlaps the band.
  - Along the paths (R7), acceptable outcomes start at Direct ρ ≥ 7.9 (both cohorts) and Surrogate ρ ≥ 1.10 (held-out) or ≥ 1.68 (2025). No strength reaches unacceptable progressivity.
- **Other approved-standard facts relevant to v1:**
  - VEI is the *preferred* vertical-equity measure, with an adopted ±10% band (§11.2.6).
  - PRB ±0.05 is retained.
  - PRD 0.98–1.03 is retained "for the last version".
  - MKI appears only in Appendix F, **with no reference band**.
  - The residential-improved COD range is 5.0–15.0.

## 3. W02 data-lineage gate (`row_lineage_and_blocks.py`; output `row_lineage_and_blocks.csv`)

**All 54 checks pass:**

- canonical counts 344,607 / 38,290 / 26,641;
- all 7 archived fold-index hashes reproduce;
- the identifier-augmented loader keeps the identical order;
- in the frozen held-out, 2025, development-pool and production-block arrays, `row_id` is the position in loader order, with log price and sale date identical (max difference 0.0);
- sale document numbers are unique in every block.

A private stable map (row position → document number, PIN) exists outside Git, recorded here by digest only. This unblocks the PIN-, township- and feature-dependent analyses (W08, W11, W12, score + features).

## 4. Prediction-only mechanisms (`mechanism_audits.py`)

Outputs: `prb_mechanism_summary.csv`, `prb_mechanism_groups.csv`, `shape_polarization.csv`, `level_slope_transfer.csv`.

- **PRB, in PRB units.**
  - The exponential-ratio remainder contributes −0.029 to −0.039 PRB. In covariance-numerator units it is −0.020 to −0.024.
  - The moment-matched Gaussian reference gives −0.0014 to +0.0020. **So the negative remainder is a property of the CCAO error distribution, not of convexity.**
  - Over fixed price deciles (cut points from fitting-block log prices), the remainder is almost entirely **between-group**: −0.035 to −0.046. The within-decile term is +0.005 to +0.008. The lowest decile contributes −0.024 at ρ = 0 and −0.013 for the strongest corrections.
  - By residual group, sales with ratio > 2× the median contribute −0.011 to −0.022.
  - A diagnostic PRB recomputed without |ℓ| > log 2 (3.1–4.0% of sales) roughly halves |PRB|: held-out ρ = 0 goes from −0.088 to −0.043, Surrogate ρ = 2.56 from −0.020 to −0.009. The official metric is unchanged.
- **Shape polarization.** Both path roots were analysed (332 configurations); the identity error is ≤ 6e-17. The fit is written f = a + b·f₀ + h at evaluation-matched mean and covariance, which is descriptive only, using the affine-preserving estimator.
  - **Direct:** the direction term is about 0. On held-out the cross term is small and *positive* (+0.013 G₀ at ρ = 1.68; +0.115 at ρ = 100), so Direct reinforces the baseline's nonlinearity. In 2025 the cross term is mixed in sign.
  - **Surrogate:** the cross term is strongly negative (−0.24 to −0.74 G₀), so its learned deviation counteracts baseline nonlinear structure. Its own nonlinear term grows with ρ (up to 0.47 held-out and 0.62 in 2025).
  - Minimum G/G₀ is 0.859 (held-out, ρ = 1.456) and 0.759 (2025, ρ = 3.393). G is below baseline for ρ ∈ [0.028, 5.96] held-out and [0.0011, 13.9] in 2025.
- **Level and transfer** (τ = (1 + β_test)/(1 + β_CV-mean), descriptive, not matched):
  - Surrogate τ rises with ρ: 0.997 → 1.018 held-out, 0.978 → 1.004 in 2025. Direct stays below 1: 0.987 → 1.000 held-out, 0.971 → 0.985 in 2025.
  - The Surrogate lowers valuation level with ρ (held-out mean residual −0.058 → −0.120), and level's share of MSE grows to 11%.

## 5. Track P preparation (not executed)

- `track_p_fit.py` is the base-model adapter. It uses the authors' exact model factory and the hash-verified frozen parameters (`8f0f2acd…`), fits on T only, and scores T/C/M/V/E with the same generator. Its output is private and keyed by sale document number.
  - **It refuses to run unless the protocol JSON is `FROZEN` with all sign-offs true.** It also refuses an output directory inside Git.
  - A `--technical-smoke` mode (≤ 20 trees, labelled not for analysis) was run for 3 tasks: native, custom-zero, Surrogate ρ = 0.954. Each fit took about 9 s.
- `track_p_posthoc.py` runs the C maps (monotone quadratic and hinge, from stage II), the exact M rematch, the V selection (stage II rule) and the E evaluation, with fail-closed QC.
  - On the smoke fits it runs end to end: 21 candidates, no map failures, lineage and M-matching gates pass.
  - Isotonic and the score-only vs score+features residual LightGBM pair (identical configuration; features joined by the private stable key with an outcome-equality check) are implemented. The smoke run has 24 candidates.
- `track_p_one_origin.sbatch` (18-task array) and `track_p_posthoc.sbatch` are not submitted.
- **Design defect surfaced by the smoke run.** With the 0.02 V transfer tolerance, every family *including affine* failed on V (M→V slope drift 0.028), and `select_mechanism` then "falls back" to an affine candidate that itself failed. The rule needs a defined outcome when the reference fails, and the tolerance must be checked against real pilot drift.
- **Verified block sizes** (eligible sales, half-open dates):
  - held-out origin: T 223,226 / C 46,658 / M 43,531 / V 31,150 / E 38,332;
  - 2025 origin: 269,884 / 43,531 / 35,491 / 33,991 / 26,641;
  - 2022 origin: 134,261 / 43,621 / 45,344 / 46,658 / 43,531.
  - The held-out-origin E block includes all 148 sales of 2023-11-09, so it is not v1's 38,290-sale held-out set.

## 6. W02 narrow provenance of the 2016 rows (`provenance_2016.py`; output `provenance_2016.csv`)

- **Full-file identity established.** The original project's `training_data_old.parquet` is byte-identical to CCAO's public `models/inputs/res/2025/training_data.parquet` (sha256 `3c29e955…7006`, downloaded 2026-12-15).
- **Append integrity.** The 48,212 rows from 2016 in the canonical extract are identical to the public file's 2016 rows on all 201 shared columns, keyed by (document, PIN, card); 44,299 of them are eligible. No 2016 document appears in another year.
- **Mixed feature vintage (new).** The 358,790 overlapping non-multicard 2017–2024 rows were compared between the public file (February 2025) and the CCAO-provided extract. Sale price is unchanged, but:
  - `sv_is_outlier`, the eligibility flag, differs for 1.0% of rows;
  - **30 of the 95 predictors** differ: foreclosure proximity in 40% of rows; 16 ACS variables in ~5–9.5%; school/municipality fields in ~1%; time features in ~0.1%.

  v1's 2016 rows (11.6% of the eligible 2016–2024 sample) therefore carry the older public vintage, while 2017–2025 rows carry the later CCAO revision. This is a disclosure item for v1 §4.1 and a candidate Track P sensitivity (T without 2016), not evidence of an error.

## 7. W02 v1 table trace (`w02_v1_table_trace/`)

Every numeric cell of the 24 v1 tables (the 24th is the long external table brought in via `\input`) was parsed from the LaTeX and matched, semantically, to aggregate artifacts:

| Outcome | Cells |
|---|---|
| Traced | 1,835 |
| Counts verified | 35 |
| Untraced | 10 |
| Ambiguous | 0 |
| **Disagreement** | **1** |

Table 1's 27 reference constants are normative, not artifact-derived.

- **Disagreement.** Table 5, 2025 panel, Surrogate ρ ≈ 10 (10.48), MKI: v1 prints **0.948**, while the frozen array and path table give **0.9665**. I independently recomputed this from the array. The rest of that row traces. The error dates from the v29 draft.
- **Untraced.** 10 Table 20 cells (Direct ρ = 2.223, Surrogate ρ = 0.409: c_med, median-calibrated and smeared R²) exist only in a generator's stdout log, computed from row-level files.
- **Caveats.**
  - Tables 8 and 23 trace only with the corrected Maricopa Direct anchor file (`maricopa_direct_change.csv`), because `p0_changes.csv` still holds the superseded value.
  - Most source CSVs are git-ignored in the original project; their sha256 hashes are recorded.
  - The local `params.yaml` hash differs from the one in the linear-baseline reproducibility record, although both list 95 predictors.
- **Reproduction:** set `V1_SOURCE_DIR` and `ORIG_ROOT`, then run `python3 -I trace_v1_tables.py`. This trace was run by a delegated agent and spot-verified here: the disagreement and the Table 6 provenance.

## Limitations

- Shape polarization and transfer use evaluation-cohort quantities, so they are descriptive.
- Price-decile and tail cut points were declared in code before the run, but the cohorts were inspected earlier.
- The frozen arrays carry only the v1 information set, a 2025 snapshot of features, so as-of vintages remain unverified (W05).
- The W02 claim-by-claim trace of the v1 tables is in a separate output (§ in the HANDOFF checkpoint).
