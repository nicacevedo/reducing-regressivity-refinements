# CCAO v2 principal comparison protocol, v0.1 (DRAFT, NOT FROZEN)

**Controls:** W06, W08, W11 and W12, i.e. the paper-facing CCAO comparison. Where this file differs from the broader [PROTOCOL.md](PROTOCOL.md) (E2–E5), this file prevails for that comparison. PROTOCOL.md remains the research backlog.

**Status.** v0.1 is a freeze-ready draft. It must not be used to touch a test cohort until every freeze condition in §9 holds. Values marked **[SIGN-OFF]** are proposals that need author/assessor agreement; until then they are not final.

**Sources:**

- [second-pass review](reviews/2026-12-14_second_pass_review.md) §5–§6;
- [clarifications](reviews/2026-12-14_clarifications.md) C1–C6;
- [evidence status](CANONICAL_EVIDENCE_STATUS.md).

| Version | Date | Change |
|---|---|---|
| v0.1 | 2026-12-14 | First consolidated draft |
| v0.1 (amended) | 2026-12-14 | Implementation note on reusing the original project's matched-beta, parity and exposure infrastructure (§4, §9); qualifications from clarifications C3/C5/C6 |

## 1. Questions

- **A. Matched direction / mechanism.** At the same development mean and slope, which learned prediction gives the best held-out accuracy, equity and shape? Does the Surrogate differ from post-hoc calibration?
- **B. Operational policy.** Which policy best meets assessor-facing equity targets within accuracy and level safeguards, including the option of no correction?

A and B reuse **the same fits and predictions**. They differ only in the matching, selection and endpoints applied.

## 2. Data, splits and exposure

- **Source.** The final CCAO residential-modeling extract used in v1 (2016–2024 sales, plus 2025-forward), and the v1 eligibility rules. Access is held by the authors. Nothing restricted enters this repository (§10).
- **Exposure.** Both v1 evaluation sets have been inspected in published work and reviews:
  - the held-out set, 2023-11-09 to 2024-12-31 (38,290 sales);
  - the 2025-forward set (26,641 sales).

  They are **exploratory/development cohorts only** and may not be described as confirmation.
- **Fresh / confirmatory cohort.** A cohort no analysis has touched.
  - **2026 qualified sales are the leading candidate for fresh CCAO validation.** Their suitability depends on access, verified prior non-exposure, as-of feature availability relative to the assessment cutoff, and the qualification rules.
  - Later unseen periods, or independently obtained and appropriately qualified external cohorts, are alternatives.
  - A cohort is confirmatory only if designated and hashed after this protocol is frozen and before any outcome inspection. If none qualifies, all results are reported as non-confirmatory.
- **Chronological splits within the development period** (2016-01-01 to 2023-11-09):
  - training T: oldest 80%;
  - calibration C: next 10%;
  - selection V: newest 10%.

  Exact boundaries are recorded in the manifest. Models are fitted on T, post-hoc maps on C, and selection uses V. Test evaluation uses T-fitted models without refit (primary). A refit on T ∪ C ∪ V is a sensitivity.
- **Same PIN.** The primary analysis keeps v1's sale-level split. Report the share of test sales whose PIN appears in T. A PIN-disjoint split is a sensitivity.
- **As-of features.** Verify feature timestamps against the sale date. Any feature failing the check is dropped or lagged, and this is reported.

## 3. Candidate bank (fixed before access; same budget per family)

1. **Ordinary LightGBM:** the canonical CCAO configuration, with the native objective. Custom-zero objective parity is checked (W04).
2. **Mean-only:** ordinary shifted to the V mean.
3. **Affine:** ordinary matched to the V mean and target slope.
4. **Monotone score-only map:** piecewise-linear in the ordinary score, knots {5, 9} at C-quantiles, shape penalty λ ∈ {0, 1, 10, 100}, with mean/covariance equality on C. Report constraint slack and multipliers (C2).
5. **Flexible score-only map:** as 4, without the order constraint.
6. **Score + linear features:** the piecewise score basis plus standardized as-of features, with a fixed ridge (1e-4 on feature coefficients), under the same constraints and penalty.
7. **Capacity-controlled nonlinear score + features residual correction:**
   - LightGBM on residuals Y − p, with inputs [p, features], 5-fold cross-fitted within C;
   - fixed budget: 7 leaves, 100 rounds, learning rate 0.05, at least 200 rows per leaf (**one** configuration plus one half-budget variant);
   - then matched as in 3.

   Note: on CCAO this partly duplicates extra boosting capacity. That is why it is needed: it asks whether Surrogate retraining beats an alternative that can also use property characteristics. Interpret it as a comparison between competing implementations with controlled information and capacity, not as an isolated test of the value of information (C6).
8. **Direct:** at most 8 strengths, taken from the v1 published grid (Table 5 strengths) and listed in the manifest at freeze.
9. **Surrogate:** ≤ 8 strengths × the canonical configuration. Report all three forms from the **same fits**:
   - (a) native;
   - (b) level-only, shifted to the V mean;
   - (c) mean-and-slope-rematched.

   Only (c) enters A's ranking. (a) and (b) are reported with their realized slopes.

Candidate budget: at most 8 settings per family. No grid extension after any test access.

## 4. Analysis A (matched direction)

*Implementation note.* The original project's P0 matched-beta infrastructure already implements the core of this analysis: Direct, Surrogate and C-posthoc at frozen D1 targets, with no interpolation and origin-identity QC, and it is the source of v1 Table 17. Analysis A should extend it with the missing comparators rather than re-implement it. Whether its seven-fold D1 coordinate may replace the T/C/V split below is an author decision. See [CANONICAL_EVIDENCE_STATUS.md](CANONICAL_EVIDENCE_STATUS.md) §A5 and §D.

- **Target:** β\* = (1 − r) β_ord,V, with r = 0.25 as primary and 0.50 as a magnitude check. By T03 both select the same direction, so 0.50 is not a second test.
- **Matching:** exact on V by construction. Tolerance is |mean diff| ≤ 1e-6 and |β_V − β\*| ≤ 1e-6, and failures are reported. Candidates not matched to the target (1, 2, 9a, 9b) are reported but not ranked.
- **Selection within each family** (primary): minimum V log-RMSE among candidates whose V log-RMSE is ≤ (1 + b) × the affine V log-RMSE, with b = 2% **[SIGN-OFF]**. If no candidate qualifies, fall back to affine and report it.
- **Sensitivities:**
  - shape-aware selection: minimum max(0, G_V), then V log-RMSE;
  - G averaged over 5 repeated fold assignments.
- **Report:**
  - realized **test** slope and mean, and their deviation from target (never re-matched on test);
  - the full accuracy–shape frontier of all candidates;
  - correlation of each candidate with Y on test (the direction metric).

## 5. Analysis B (operational policy)

- **Targets on V:**
  - |PRB| ≤ 0.05;
  - VEI within the IAAO 2026 ±10% band (§8.2.1 preference for VEI; band in §11.2.6), using the 2026 grouping (Table E.3.1).

  The policy is the smallest correction meeting both targets.
- **Safeguards on V:**
  - log-RMSE increase ≤ m_acc relative to **ordinary LightGBM**, m_acc = 2% **[SIGN-OFF]**;
  - median ratio within 0.90–1.10;
  - COD increase ≤ 1.0 point **[SIGN-OFF]**.
- **Fallback:** if no candidate meets targets within safeguards, use no correction (ordinary). The failure is reported and its cost is included in all summaries.
- **Report:**
  - costs relative to both ordinary LightGBM and affine;
  - target attainment and overshoot on test;
  - all failures.

## 6. Endpoints, margins and uncertainty

**Hierarchy** (fixed-sequence for the primary contrast; others descriptive):

1. A: deviation of realized test slope from target. B: |PRB|.
2. |VEI|, using 2026 grouping, with R6 and R7 variants.
3. COD.
4. Log-RMSE, and price RMSE under direct exponentiation and under V-fitted smearing.
5. Shape: signed G, |G|, ΔNL, common-reference ΔNL (reference = affine). These are mechanism diagnostics, not endpoints.

Fixed price-bin and township medians (W12) are descriptive only, never optimized.

**Primary contrast:** Surrogate (9c) vs affine (3) in A. Secondary contrasts:

- 9c vs 5;
- 9c vs 6;
- 9c vs 7;
- Direct vs affine.

Secondary contrasts are Holm-adjusted within each endpoint.

**Practical margins [SIGN-OFF]:**

| Endpoint | Proposed margin |
|---|---|
| log-RMSE | 0.5% relative (noninferiority) |
| \|PRB\| | 0.01 |
| \|VEI\| | 1 percentage point |
| COD | 0.5 point |
| Shape | none (diagnostic) |

Margins are required for claims of practical noninferiority, equivalence or operational preference. They are not required for descriptive reporting of the full accuracy–correction frontier or for the mechanism analysis (A). Pending sign-off must not block those.

**Uncertainty** (separate components, reported separately):

- **Variation across evaluated sales:** 999 paired bootstrap replicates on fixed predictions.
- **Repeated sales of the same property:** the same bootstrap, clustered by PIN.
- **Spatial dependence:** sensitivity with spatial-block resampling (township blocks primary, fixed grid cells secondary).
- **Temporal generalization:** month-block resampling within the test cohort, and results reported separately for each evaluation origin or period (held-out, 2025-forward and any fresh cohort). These are not pooled.
- **Model-fitting and selection uncertainty:** refit and reselect for the principal operating points only (candidates 1, 3, 8, 9c at the selected settings), with 3 seeds.

Fixed-prediction intervals, even PIN- or block-clustered, exclude fitting and selection uncertainty, and the report must say so.

## 7. Interpretation rules (from clarification C6)

- **Outperforming** a comparator shows comparative performance against that implementation under this protocol. It does not show an information advantage.
- **An information claim** requires a design that varies only information:
  - the same model class and capacity, with or without non-score features;
  - or the W08 test of feature dependence after conditioning on the score and cross-fitted conditional moments.
- **Equivalence** only when the paired interval lies within ±margin. Primary procedure: TOST at α = 0.05, i.e. the 90% interval inside ±margin. Equivalent confidence-interval procedures are acceptable if fixed at freeze. Otherwise the result is inconclusive.
- **Prior hypothesis (exploratory, synthetic origin):** rematched Surrogate has lower test log-RMSE than affine at the matched target. In the synthetic data this held at scale .5 (−1.02%, 6/6) and not at scale 1. It is **not** CCAO evidence and must not be reported as confirmed by the synthetic run.

## 8. Mechanism (W08), within the same bank

Cross-fit conditional variance and skewness of Y given the ordinary score on C. Compare the realized Surrogate adjustment (9c − 3) with the T04 profile ρ(2av + k₃)/(1 + ρ(a² + v)). Test whether the adjustment depends on features beyond the score using candidate 6/7 structure.

## 9. Freeze conditions (all required before test access)

1. W01: 2026 metric implementation passes tie and grouping tests, with PRB/COD parity against `assessr` (VEI has no `assessr` function; parity is against the IAAO text). VEI inference must follow the **approved** E.3 Step 6 procedure, not the Exposure Draft test used in the original P1 (evidence status §A2).
2. W04: native vs custom-zero objective parity on the canonical configuration.
3. [SIGN-OFF] values agreed and recorded.
4. A manifest is committed containing:
   - code commit;
   - data-extract hash;
   - split boundaries;
   - feature list and as-of audit;
   - candidate grids;
   - seeds;
   - environment.
5. The confirmatory cohort is designated, or its absence is declared.
6. A test-exposure log is opened recording who accessed which cohort and when. Deviations after freeze are logged as amendments with dates.

## 10. Outputs and data boundaries

The public repository receives only aggregate tables (per candidate × cohort × endpoint), manifests, hashes and code. It receives no parcel-level predictions, raw sales or restricted extracts.

Which analyses need stored predictions and which need new fits is listed in [CANONICAL_EVIDENCE_STATUS.md](CANONICAL_EVIDENCE_STATUS.md).
