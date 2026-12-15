# Canonical data and evidence map (2026-12-14, research-cluster access)

**Purpose.** For each claim and work package in this extension: the data or artifact needed to corroborate it, where that exists in the original research project, what was verified on 2026-12-14, and what is still missing. It supersedes the *availability* statements in [CANONICAL_EVIDENCE_STATUS.md](CANONICAL_EVIDENCE_STATUS.md) §A1, §A6 and §D (see its §G), without changing any earlier result. Run record, scripts and aggregate outputs: [research/canonical_data_map_2026-12-14](../research/canonical_data_map_2026-12-14/README.md).

**Scope of access.** The earlier inventory (PR #16) could not reach the research cluster. This pass ran on it, read-only, against the authors' local clones of the original project:

- `paper-major-revision-write` at `7f8b3db1`, with an uncommitted `extra_corrections/` tree;
- `p1-inferential-reporting` at `c84c84c7`.

Paths below are relative to the original project root. No restricted data, per-sale value, PIN, address or cluster path is reproduced in this repository.

**Status codes.** VERIFIED = reproduced or hash-checked in this pass; AVAILABLE = exists with hash or provenance, not yet used for the claim; PARTIAL = some inputs exist; BLOCKED = needs authors, CCAO or new data; N/A = does not depend on CCAO data.

## 1. Canonical sources

| Item | Where | Status |
|---|---|---|
| Published v1 source | `paper_final_revision/arxiv_upload_v43/` (commit `7f8b3db1`) | **VERIFIED**: all 21 source files byte-identical to arXiv e-print v1; PDF hash `55b642a9…` |
| v1 git history | branch `paper-major-revision-write`, 178 commits ahead of the public remote | AVAILABLE locally only, not pushed |
| CCAO extract | `data/CCAO/2025/training_data.parquet` (sha256 `b1fc00b5…`) | **VERIFIED** hash; 444,692 rows. Composition: CCAO-provided 2017–2025 file (396,480) + 48,212 sales from 2016 taken from a file matching CCAO's **public** 2025 release (size and the first and last 256 KiB identical) |
| Penalty-path fits (frozen) | `output/paper_v6_preselection_994`, `output/paper_v12_lower_rho_extension_994_v2` | **VERIFIED**: 83 ρ × Direct/Surrogate; per-sale predictions for 7 CV folds, held-out and 2025 forward (336 test arrays + 1,176 fold arrays) |
| ρ = 0 reference cells A/B/C | `output/p0_major_revision_validation/zero_reference_fits` | **VERIFIED**: 118/118 recorded SHA-256 match |
| Canonical path table | `…/combined_path_table_v4_analysis_view.csv` (sha256 `d5b0fcfc…`) | **VERIFIED**: 22,680 values recomputed to ≤ 2.8e-12 relative; ΔNL 1,480 values to ≤ 4.2e-15 |
| Author exploratory CCAO experiments, 2026-10-23/24 (not in v1, untracked) | `extra_corrections/experiments/{cook_county_correction_frontiers, cook_county_prediction_blends, cook_county_ratio_drivers, final_method_comparison, final_publication_closure}` | AVAILABLE; key second-order post-hoc numbers **VERIFIED** (re-derived exactly) |
| External counties (ATTOM-licensed) | `data/ATTOM/`, `analysis/external_jurisdiction_benchmark_v1/` | AVAILABLE to authors only (licence). Signed baseline PRB/β and signed change intervals exist |
| IAAO approved standard (Sept 2026) | URL and hash in CANONICAL_EVIDENCE_STATUS §A2 | AVAILABLE (copyrighted; not stored) |
| `assessr` 0.6.0 | GitHub tag (sha256 `4e62f0a0…`) | **VERIFIED** parity, §2 |
| 2026 or later CCAO sales | not present locally; public 2026 path returned 403 (PR #16) | BLOCKED |

## 2. Claim → data → status

| Extension item | Data needed | Status after this pass | Remaining action |
|---|---|---|---|
| Published baseline numbers (FINDINGS "Published baseline"; Table 6) | test arrays at selected ρ | **VERIFIED**: Table 6 80/80 | — |
| T02/T03, E21, R09 (post-hoc ≈ Direct; Table 17) | matched-β archive; arrays | VERIFIED (Table 17 by PR #16; path table here) | Report out-of-sample corr(f, Y) per method (T03), now computable |
| W01 metrics and 2026 standard | arrays; approved standard; `assessr` | PARTIAL. COD/PRD/PRB: `assessr` parity ≤ 5e-14. MKI: `assessr` +0.0007 from sale-price tie order (93% of sales tied). VEI grouping = `array_split` | Implement the approved VEI CI (E.3 Step 6) and R6/R7 on the 336 arrays. Correct v1 wording: v1 cites the May 2026 exposure draft and calls VEI/MKI guidance "proposed, not adopted" |
| W02 claim map | v1 source + path table + P0/P1 artifacts | PARTIAL. v1 source located; Table 6 and the path table traced; Tier-B0 map still anchored to v17 | Re-anchor B0 selectors to `arxiv_upload_v43/source/main.tex`; trace Tables 2, 7, 9–10, 12–16, 18–23 |
| W04 parity | P0 reports | VERIFIED (PR #16 + 118/118 hashes) | Note: frozen path fits were run from a dirty tree (`508dc1c2`, diff hash recorded); P0 reproduced them bitwise |
| W06 decisive comparison (Surrogate vs flexible post-hoc, ΔNL at matched dev β) | arrays; fitting-block predictions; development folds | PARTIAL, **largely pre-executed by authors** (Oct 2026, not in v1): first/second-order post-hoc, Surrogate+linear, blends, level calibration, joint objective, PIN-cluster bootstrap. Re-derived: §3 | Missing comparators: isotonic/spline score-only, score-plus-features, residual correction. Freeze a protocol before any new cohort; the existing cohorts are exploratory only |
| W08 Surrogate conditional moments | features + arrays + row mapping | AVAILABLE: extract features; row-level mapping verified by the authors in `cook_county_ratio_drivers` | Crossfit m, v, k₃ on development folds only |
| W11 inference | PIN, township, dates; arrays | AVAILABLE: `meta_pin` and dates in extract; P1 PRB inference; 500-rep PIN-cluster bootstrap in `final_publication_closure` | v1 Table 6 CIs are IID sale bootstraps (200 reps); add PIN/time-block intervals and the refit component |
| E12 / second-pass (ii): ΔNL normalization | arrays | **VERIFIED**: G and common-denominator ΔNL for all 1,508 evaluations; own-variance normalization understates by up to ~36% | Report G and the common denominator in v2 |
| C3 (negative gaps) | arrays | VERIFIED for CCAO: 0 / 1,508 raw gaps negative (min 0.065); truncation never binds | C3 stays relevant for small or synthetic samples |
| T05, E15, R03 latent sensitivity | cohort variances | **VERIFIED**: Var(log P) 0.494 held-out, 0.503 2025 (0.627/0.621 fitting blocks). R03 approximation off; D1 noise SD 0.197/0.217 | Use `r03_noise_sd.csv`; state which variance is used |
| E15 external signs (Tables 22–23) | external benchmark outputs | AVAILABLE: signed baseline and change tables | Resolve signs from `baseline/all_jurisdiction_baseline_summary.csv` and `inference/*` (authors; licensed source) |
| T10 calibration identity | arrays | VERIFIED as a caveat: ρ = 0 is not calibrated (mean residual −0.058/−0.034), so β ≠ −MSE/Var(Y) (−0.147 vs −0.170 held-out) | Frame T10 with the level term, or on mean-calibrated predictions |
| W05 spatial–temporal information | coordinates, tracts, dates; as-of characteristic vintages | PARTIAL: coordinates/tract/sale dates present; extract is one 2025 snapshot, so **historical characteristic vintages are not verifiable from it** | Use the dated `char_data.parquet`/`assessment_data.parquet` only after a vintage audit |
| W10/W18 CCAO repeat sales | PIN, dates, prices | AVAILABLE (extract) | Protocol first; naive variance shares are not noise estimates |
| W13 fresh cohort | 2026+ qualified sales | BLOCKED | CCAO access; verify non-exposure |
| W14 CCAO shadow | R workflow; R | PARTIAL: R 4.5.2 and `assessr` now usable on the cluster | Authors/CCAO coordination |
| Synthetic, King, Ames items (E01–E14, E16–E18, R05–R08, T06–T09, T11) | this repository | N/A (already reproducible here) | — |

## 3. Re-derived author result that bears on W06 (exploratory)

These numbers come from the authors' untracked October 2026 experiments; this pass re-derived them from the frozen ρ = 0 arrays. A monotone second-order map of the unpenalized fit, T2 = ȳ_T + b z + c q(z), with no retraining:

| Held-out | RMSE_log | residual SD | PRB | VEI % | ΔNL | ΔNL (common den.) |
|---|---|---|---|---|---|---|
| ρ = 0 | 0.2894 | 0.2835 | −0.088 | −26.2 | 0.116 | 0.116 |
| T2, b = 1.13, c = −0.06 | 0.2971 | 0.2960 | −0.028 | −5.6 | 0.082 | 0.090 |
| Surrogate ρ = 2.56 | 0.3094 | 0.2980 | −0.020 | −4.9 | 0.091 | 0.101 |
| Surrogate ρ = 0.954 | 0.2982 | 0.2901 | −0.045 | −12.6 | 0.099 | 0.104 |

Reading:

- A simple post-hoc map **matches the Surrogate's nonlinear-gap reduction**, so v1's Surrogate ΔNL advantage over *first-order* post-hoc is not evidence that retraining is needed.
- The "4–5% lower log error" in the authors' report is **mostly level**: residual SD differs by 0.7% held-out and 0.6% in 2025.
- At near-matched development slope, the map realizes **less first-order correction** on both test sets: held-out PRB −0.049 vs −0.020; 2025 −0.072 vs −0.038.
- Neither approach dominates. The points were post-hoc chosen on inspected cohorts.
- v1 does not report the second-order result.

## 4. Data-governance risks found

1. **Single location.** The v1 source history (178 unpushed commits), the `extra_corrections/` experiments and all prediction arrays exist, as far as this pass found, only in one user home directory on the cluster. A private, hashed archive is advisable (authors' decision).
2. **Personal data.** The extract contains buyer and seller names, addresses, PINs and coordinates. Nothing derived at row level may enter this public repository.
3. **Original public repository.** The environment-detail exposure noted in CANONICAL_EVIDENCE_STATUS §F is unchanged.

## 5. Residual questions (replacing CANONICAL_EVIDENCE_STATUS §D)

Answered by this pass:

- **Q1 (storage):** yes, and the recorded hashes match.
- **Q2 (positive-ρ predictions):** yes, for all 83 ρ and both methods.
- **Q3 (v1 source):** `7f8b3db1`.

Still open:

1. Margin and endpoint sign-off, and whether the protocol may reuse the seven D1 folds.
2. Access to a 2026 cohort.
3. Whether the October 2026 `extra_corrections` results should enter v2, given §3.
4. Whether the 2016 public-release rows should be disclosed as such in v1 §4.1. This is wording only. The loader filters on `sv_is_outlier`, which is populated for every 2016 row, and its 2016 flag rate (6.2%) is in line with 2017–2025 (5.6–6.5%). Only the free-text `sv_outlier_reason` and `sv_review_json` are null.
5. Archival of the unpushed history.

## 6. Corrections after external review (2026-12-14; earlier text kept)

Source: [review of closure proposals](reviews/2026-12-14_review_of_closure_proposals.md) and [its evidence](../research/review_closure_package_2026-12-14/README.md).

- **§2, T10/R13 row.** The failure of β = −MSE/Var(Y) is mainly **residual–prediction non-orthogonality**, not the mean residual:
  - held-out: Cov(e,f)/B = +0.0155 vs mean²/B = +0.0068;
  - 2025: −0.0085 vs +0.0022.

  The corrected noise thresholds are unchanged, and they remain hypothetical sensitivity values, not noise estimates.
- **§2, C3 row.** "min 0.065" is the minimum *normalized* ΔNL_raw; the minimum unnormalized G is 0.00592.
- **§5 item 4.** The 2016 provenance is *not yet* wording-only. Full-file identity, duplicate/append integrity, schema, eligibility and feature-vintage consistency remain to be checked.
- **R12 wording.** v1's tie rule gives the *lowest* MKI among tie orders. "More conservative" depends on the reference band and should not be used.
- **W02 status.** The dCor gap is closed: 1,508/1,508 values reproduce to ≤ 1.1e-11.

## 7. Update (2026-12-15)

- The 2016 provenance in §1 is now **established**, not just probable: full-file sha256 identity with CCAO's public 2025 training file, and identical 2016 rows on all shared columns.
- New qualification: the feature vintage is mixed (30/95 predictors revised between vintages for overlapping rows; FINDINGS R26).
- The row-lineage gate passed (FINDINGS R21). A private stable sale map exists outside Git.
- W01 has been executed under the approved standard (R20).
