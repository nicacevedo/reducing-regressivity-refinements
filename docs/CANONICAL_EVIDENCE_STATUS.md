# Canonical evidence status for W01, W02, W04 (plus W06/W11 reuse), 2026-12-14

**Purpose.** This file records what canonical evidence exists, where it lives, whether it corresponds to the published v1, and what is genuinely missing. The controlling analysis plan is [CCAO_V2_PROTOCOL.md](CCAO_V2_PROTOCOL.md).

**Method.** Everything here is a **read-only** inventory, done on 2026-12-14. It covers:

- this repository;
- the v1 PDF;
- public pages and repositories;
- the **original research project**, [`nicacevedo/soft-vertical-equity-constrained-mass-appraisal`](https://github.com/nicacevedo/soft-vertical-equity-constrained-mass-appraisal) (public). Mainly branch `paper-major-revision-integration` at `904976451bdd01aa3e6c8b59d4eee77d6f10ba74` (2026-09-07), plus the heads of its other branches.

Two kinds of network access were used:

- Only two files were downloaded, both public: the IAAO standard (hashed, not committed) and aggregate CSVs/JSON/docs from the original repository (read locally, not copied here).
- One public CCAO data file was checked by HTTP `HEAD` only, for its size, without downloading it.

No restricted data, per-sale predictions, private paths or credentials were accessed or are reproduced here. No experiments or model fits were run.

Status codes:

- **REUSABLE**: exists, and its correspondence to v1 is established;
- **VERIFY**: exists, but it must be checked or extended before reuse;
- **PUBLIC**: publicly verifiable, not yet used;
- **MISSING**: not found anywhere inspected;
- **BLOCKED**: needs the authors, CCAO or the original research storage.

**Important distinction.** Unavailable *in this repository* is not the same as unavailable *in the original project*. Several items listed as missing in the first version of this file exist in the original project (§A).

---

## A. Original research project: inventory by work package

**Lineage.**

- P0 (`p0-major-revision-validation`, tag `p0-major-revision-final-20260907` = `805c426e…`) and P1 (`p1-inferential-reporting`, head `c84c84c7`) were integrated, with a Tier-B0 claim/evidence bridge, on `paper-major-revision-integration` (`9049764`, 2026-09-07).
- The latest manuscript draft on any branch is `paper/paper_v20.tex` (`paper-major-revision-write`, 2026-09-24).
- `main` (`5089a2f4`, 2026-11-27) is a slimmed public code branch: 458 files, no `analysis/`, no `paper/`.
- P0/P1 ran on a remote research cluster, according to P0 provenance. Its environment was Python 3.9.19, LightGBM 4.6.0, numpy 1.26.4, pandas 2.3.1 and scikit-learn 1.6.1.

### A1. Correspondence to the published v1 (established, partial)

- **Table 17 = P0 Stage 3A matched-beta.** `analysis/p0_major_revision_validation/tables/matched_beta_comparison.csv`, at `evaluation = heldout`, reproduces **all 30** published Table 17 values (RMSE_log and ΔNL for Direct, Surrogate and post-hoc at five targets) to 4 decimals (**verified** here).
  - The archive also holds the `CV_mean`, `CV_SD` and `forward_2025` rows, plus a secondary A-posthoc comparator.
  - The targets and the frozen config `configs/matched_beta_frozen.json` (sha256 `ace12b09…`) were frozen 2026-09-06, before held-out metrics were read (per the report).
- **The v1 samples match P0's canonical splits:** 344,607 / 38,290 / 26,641 and 382,897.
- **The v1 manuscript source is MISSING.** `paper_v20.tex` predates v1: its title differs, and the v1 abstract sentences ("essentially unchanged", "0.893 to 0.897") are absent. The Tier-B0 maps target `paper/paper_v17_option1.tex`, which is earlier still.

### A2. W01: metrics and the 2026 standard

- **REUSABLE (point estimates).** The original code computes COD, PRD, PRB, MKI, VEI, β_log, ΔNL and dCor.
  - The VEI proxy is (0.50·SP + 0.50·AV/median ratio), which matches the **final** 2026 text (Step 2).
  - Grouping uses `numpy.array_split`: contiguous near-equal groups, a documented deviation that is neither R6 nor R7. For n divisible by 10 (held-out n = 38,290) all three give the same deciles. For 2025-forward (n = 26,641), and for fold/subgroup samples, they can differ slightly.
- **VERIFY (inference): the P1 VEI inference follows the May 2026 Exposure Draft (ED2), not the final standard.** `configs/ed2_vei_procedure.json` and `tables/vei_significance.csv` implement ED2: Appendix D.2 order-statistic median CIs, first/last-group CI non-overlap, and a "VEI significance" > 10% rule.
  - The **approved September 2026 text** (verified locally) replaces that test. It uses a log-ratio standard error of each group median (factor ≈ 1.2533), converts it to the raw scale, combines the two groups, and builds a **VEI confidence interval** compared with the ±10% band (Appendix E.3, Step 6).
  - Its ranking methods (R6/R7) are in E.5, with an R6 final-group adjustment. Its D.2 median CI states an even-n rule ("count from the nearer of the two middle ranks") for the gap ED2 left open, according to the original project's own ED2 interpretation note I-1.
  - **Consequence:** P1 VEI significance results must be recomputed under the final procedure before any compliance wording. Point estimates are unaffected except for grouping.
- **PUBLIC / not done:** parity against `ccao-data/assessr` 0.6.0.
  - Its functions are COD, PRD, PRB, KI and MKI, with **no VEI**.
  - Its PRB regresses on log2 of the un-normalized proxy. That changes only the intercept, which should be confirmed numerically.
  - R is not installed in this environment.
- **Approved standard:** `https://www.iaao.org/wp-content/uploads/Standard_on_Ratio_Studies.pdf` serves SHA-256 `bd1c4b556b19479636129f17e3d5a85bcd7b21909159ef87dfcfdc3ad8f0b0ad` ("Approved September 2026", ISBN 978-0-88329-208-2). It is copyrighted; record only the URL, date and hash. The original project's ED2 PDF is likewise recorded by provenance only (`provenance/ed2_source_manifest.json`).

### A3. W02: evidence freeze and claim tracing

- **REUSABLE for the pre-v1 draft:**
  - Tier B0 (`analysis/final_manuscript_evidence/`): a hash-pinned manifest, a numeric map (291 rows, 235 values), a claim map, selector grammar and tests.
  - Certification records P0 at **153/153** and P1 at **72/72**, from the tag records.
  - P1 `p1_9_freeze_evidence.py` and `p1_9_headline_numbers.py`, with `provenance/p1_artifact_hashes.json` and `p1_headline_numbers.json`.
- **VERIFY:** these maps anchor to `paper_v17_option1.tex`. Re-anchoring them to the **published v1 text** is the remaining W02 step. The selectors and artifacts should mostly carry over; Table 17 already matches (A1).
- **Exposure history: REUSABLE.**
  - `tables/repeat_pin_exposure.csv`: rows whose PIN was seen in training make up 29.2% of held-out and 33.4% of 2025-forward.
  - `tables/boundary_exposure_audit.csv`: a same-date crossing at the held-out boundary affects 106 rows.
  - `configs/unseen_subset_definition.json`: hashed unseen-PIN masks per block.
  - The fold-overlap audits.

### A4. W04: baseline and objective parity

- **REUSABLE (historical reproduction):** `reports/RHO_ZERO_PARITY_REPORT.md`.
  - Fourteen frozen configurations reproduce **bitwise (R1)** on held-out and 2025-forward.
  - The same-host refit difference is exactly 0.
- **REUSABLE (parity finding):** at the frozen capacity (994 trees / 573 leaves / depth 11), native L2 (cell A) and the custom ρ = 0 origin (cell C) are **not** equivalent.
  - Held-out max |Δ| = 0.309 log points, mean 0.032 (tier T4).
  - The causes are feature-subsampling RNG streams and float32 label representation amplified by capacity.
  - Direct and Surrogate at ρ = 0 are bitwise identical.
  - Under pinned determinism, A↔B reaches about 1e-8 at small capacity.
  - The canonical reference for penalty effects is therefore the **custom ρ = 0 origin**, which v1 uses. This was the main open W04 question; it is answered.
- **Frozen configuration:** `config_id 407d47775760c14d`, with `lgbm_params_sha256 8f0f2acd…` and `frozen_config_map.csv`. Related: `p0_2_source_equivalence.py` and the objective scaling audit.
- **VERIFY:** whether the native weighted-Surrogate scaling audit (`tables/objective_scaling_audit.csv`) covers the weighted-objective parity the CCAO protocol needs.

### A5. W06 and W11: existing comparison and inference infrastructure

- **REUSABLE / extend: matched-beta (W06).**
  - Primary triple: Direct, Surrogate, C-posthoc.
  - Development coordinate D1 is primary, with a D3 sensitivity.
  - Six frozen targets; no interpolation; ratio profiles; pairwise deltas; origin-identity QC (≤4.4e-12).
  - This is the existing core of protocol analysis A. **Not present:** mean-only, monotone or flexible score-only maps, score-plus-features calibration, residual correction, or level-only and rematched Surrogate forms.
- **REUSABLE: centered-spread comparator** (`p0_4_*`, `CENTERED_SPREAD_COMPARATOR_REPORT.md`), with temporal robustness under D-SNAP/D-PURGE split designs (`TEMPORAL_ROBUSTNESS_REPORT.md`).
- **REUSABLE / VERIFY (W11).**
  - PRB inference: P1 Task 2, 480 rows, 12/12 assertions, no fold-as-IID aggregation.
  - Duan smearing sensitivity, frozen estimator: 19/19 assertions.
  - dCor estimator documentation.
  - The *VEI* inference must be redone under the final standard (A2).

### A6. Stored per-sale predictions

- **EXIST (location BLOCKED):** for the **ρ = 0 cells A/B/C** at 9 blocks (7 CV folds, held-out, 2025-forward), `train_predictions.parquet` and `eval_predictions.parquet`.
  - They are recorded with SHA-256 in `provenance/large_local_artifacts.json` (118 files, about 118 MB) and intentionally untracked.
  - Matched-beta post-hoc rows are recomputed from these.
- **UNKNOWN:** per-sale predictions for **positive-ρ** Direct and Surrogate fits.
  - Matched-beta reads their metrics from the frozen path table (aggregates).
  - The pipeline's `run_temporal_cv.py` writes `test_predictions.parquet` per run, so they may exist in the original `output/` directories (`paper_v6_preselection_994`, `paper_v12_lower_rho_extension_994_v2`), which are untracked. No hashes for them were found in the inspected manifests.
- The public original repository tracks **no** per-sale prediction parquet at `9049764`; the only tracked parquet is a schema inventory.

### A7. CCAO data extract

- **Recorded:** canonical file `data/CCAO/2025/training_data.parquet`, 215,400,916 bytes, SHA-256 `b1fc00b514041af5aa7135d85ed59a028afe40569bba1014c4dcf3ad2f3a7b51`. It is loaded only via `run_temporal_cv._load_and_split_data`, which is public on `main`. v1 describes it as the extract "provided directly by CCAO" (v1 §4.1).
- **Not the public file:**
  - the public `ccao-data-public-us-east-1/models/inputs/res/2025/training_data.parquet` is 205,524,817 bytes (last modified 2025-02-20; checked by `HEAD` only);
  - the 2026 path returns 403.

  The canonical extract is therefore not publicly downloadable as-is. It is **BLOCKED** and must stay outside this repository.

---

## B. Other canonical items

1. **CCAO public code (context, not the v1 code).** `ccao-data/model-res-avm`: AGPL-3.0, year branches, LightGBM pins 4.3.0 (2024), 4.5.0 (2025) and 4.7.0 (master `e58a361`, 2026-12-09). The Direct objective `mse_cov` was merged (PR #475). Its predictions are not published.
2. **This repository.**
   - The pilot scripts carry original Git blob hashes.
   - The exact restoration ZIP hash is `359f7869…` (HANDOFF).
   - The v1 PDF SHA-256 is `55b642a9…`.
   - Pilot-only parity: E01, about 9.97e-9.
3. **Fresh cohort.** To this repo's knowledge, no analysis has touched 2026 sales.
   - They are the **leading candidate** for fresh CCAO validation. That is subject to access and to verified prior non-exposure, feature availability, assessment cutoff and qualification.
   - Later unseen periods and qualified external cohorts are alternatives.
   - Any cohort must be designated and frozen before outcome inspection.

## C. Analysis feasibility by input

| Analysis (CCAO_V2_PROTOCOL) | With ρ=0 per-sale predictions (A6) + Y | Also needs | New fits? |
|---|---|---|---|
| W01 metric recomputation, final-standard VEI inference | yes for ρ = 0; others need predictions | positive-ρ predictions | no |
| A: mean-only, affine (C-posthoc), monotone and flexible score-only maps (2–5) | yes | — | no |
| Score + features maps (6), W08 moments | — | as-of features for the blocks (in the extract) | no |
| Residual correction (7) | — | features | small fits on C |
| Direct/Surrogate native, level and rematched (8–9) | — | positive-ρ predictions at the frozen strengths | only if those are missing |
| B operational selection, paired/PIN/spatial bootstrap | yes, once 8–9 are available | township/geo keys for spatial blocks | no |
| Refit/seed uncertainty, PIN-disjoint sensitivity | — | extract + code | yes |
| New T/C/V split of the protocol | — | extract | yes (the existing folds may substitute; see questions) |

## D. Remaining blockers and minimum residual questions

For the authors (one message):

1. Is the original research storage holding `output/p0_major_revision_validation/`, `output/paper_v6_preselection_994/`, `output/paper_v12_lower_rho_extension_994_v2/` and `data/CCAO/2025/training_data.parquet` still available? Do the recorded SHA-256 values match?
2. Do per-sale **positive-ρ** Direct/Surrogate predictions exist for the frozen path, and at which strengths? If not, may the frozen configurations be refit, with refits disclosed as such?
3. Where is the **published v1 source**: the final `.tex` after `paper_v20`, and the commit that generated v1's numbers?
4. Who signs off the `[SIGN-OFF]` margins and endpoint hierarchy? May the protocol reuse the existing seven-fold D1 coordinates instead of a new T/C/V split?
5. Is a 2026 (or later) qualified-sales cohort obtainable from CCAO, and with what exposure history?

For CCAO, only if question 5 is answered positively: access terms for the fresh cohort.

## E. Highest-confidence next steps (no new experiments)

1. **W02:** re-anchor the Tier-B0 numeric and claim maps from `paper_v17_option1` to the published v1 text, in the original project. Table 17 already traces.
2. **W01:** in the original project, re-implement the VEI *inference* to the approved 2026 E.3 Step 6 procedure and add R6/R7 grouping. Then recompute from stored ρ = 0 predictions and aggregates. In this repository, run `assessr` 0.6.0 parity on synthetic and public ratios (aggregate outputs only).
3. **W04:** cite `RHO_ZERO_PARITY_REPORT` as the canonical parity result; no new work is needed beyond weighted-objective scaling (A4, VERIFY).
4. **Once questions 1–2 are answered:** freeze CCAO_V2_PROTOCOL v1.0, adapting analysis A to the existing matched-beta infrastructure, and add the missing comparators (A5).

## F. Note on the original repository: exposed environment details (2026-12-14)

**What was found.** The original project is public. At `9049764` (`paper-major-revision-integration`) some committed provenance and report files record absolute paths on the research cluster, the cluster login hostname and conda-environment paths.

**Files confirmed so far** (a sample, not a full scan):

- `analysis/p0_major_revision_validation/provenance/PREFLIGHT.json`
- `analysis/p1_inferential_reporting/P1_CHECKPOINT.md`
- `analysis/final_manuscript_evidence/README.md`

Other provenance files on the P0/P1/integration branches likely contain the same. GitHub code search does not index these non-default branches, so they are easy to miss. `main` was not found to contain them.

**What is not exposed.** No credentials, restricted data or per-sale predictions were seen. The only tracked parquet at `9049764` is a schema inventory.

**Recommendation for the repository owner** (no action taken here):

- Decide whether these details are acceptable in a public repository.
- If not, scrub them on the affected branches. Removing them from history requires a history rewrite, which is the owner's decision.
- Keep these values out of this repository. Refer to the files by path only, as this note does.

## G. Addendum 2026-12-14: research-cluster access (supersedes availability in §A1, §A6, §D; earlier text kept)

A later pass ran on the research cluster, read-only. Details and evidence: [CANONICAL_DATA_MAP.md](CANONICAL_DATA_MAP.md) and [research/canonical_data_map_2026-12-14](../research/canonical_data_map_2026-12-14/README.md).

- **§A1, v1 source: MISSING → VERIFIED.** The arXiv v1 e-print equals `paper_final_revision/arxiv_upload_v43/` at commit `7f8b3db1`, byte for byte (21/21 files). That commit is one of 178 on `paper-major-revision-write` that were never pushed to the public remote.
- **§A6, positive-ρ predictions: UNKNOWN → VERIFIED present.** All 83 ρ × Direct/Surrogate have per-sale predictions on 7 CV folds, held-out and 2025 forward; all 336 test arrays exist. The 118 P0 large-artifact hashes all match. v1 Table 6 (80/80) and the canonical path table (22,680 values; ΔNL 1,480 values) reproduce from these arrays with independent code.
- **§A7, extract.** The hash `b1fc00b5…` matches. The extract is a CCAO-provided 2017–2025 file plus 48,212 sales from 2016 appended from a file matching CCAO's public 2025 release (append manifest; size and partial-byte match).
- **§A2, `assessr` parity: done.** COD/PRD/PRB agree to ≤ 5e-14. MKI differs by +0.0007 from sale-price tie ordering. The VEI inference recomputation is still open.
- **§D.** Q1–Q3 are answered. Q4–Q5 remain, plus three new questions; see CANONICAL_DATA_MAP §5.
