# v2 extension (S1–S4) freeze record (2026-12-15)

**Status: FROZEN before any new E computation.** Machine-readable addendum: `research/v2_extension_s1_s4_2026-12-15/addendum_frozen.json` (sha256 `908984191ed7aef92e91fc542401ab17e5d4980c021344dc7664a0c9552ab992`).

This is a dated addendum to the frozen Track P protocol (`protocol_frozen.json`, sha256 `48bb27dc…8543`), which is unchanged. The A1 primary analysis of run `p1-20261215` remains the frozen primary comparison. S1–S4 are **post-outcome-motivated retrospective extensions**: they were proposed after the p1 aggregate results were seen, on cohorts that were all previously exposed. Freezing them before computing the new cells adds discipline, but it does not make them prospective or confirmatory.

## Decisions (repository owner, interactive session, 2026-12-15)

Each question was posed with options and a recommendation; all four answers took the recommended option.

| Question | Decision |
|---|---|
| S1/S2 freeze | **Approve the proposed template with three amendments.** (i) Gate: the native maps must reproduce the p1 native maps and V metrics exactly. (ii) Gate: the shared-draw routine must reproduce the p1 A1 PIN interval exactly when given A1's original seed. (iii) Exposure declaration (corrected below). |
| S4 target convention | **Both.** Primary: sale-month time-indexed forecast, labelled a forecasting diagnostic. Companion: one fixed increment at the E start date (the valuation cutoff). |
| S3 V-only reselection against mean shift | **Include** as a pre-declared sensitivity. The original B selection remains the reported operational selection. |
| Manuscript scope | Theory repairs, mandatory corrections and S1–S4 results in the private manuscript. The full ~19-page compression and the final abstract are a separate pass after author review of the results. |

## Exposure declaration (correction to amendment iii)

The question put to the owner stated that flexible maps of trained scores "were never computed". That holds for the Track P p1 run, but a check of the original project after the decision found related prior work. The declaration in the addendum is therefore broader:

- In **p1**, all 217 candidates per bank were scored on E. That includes the affine-rematched trained scores and the 26 flexible maps of the native score. The aggregate results were inspected.
- **Surrogate (affine) vs custom-zero (affine)** on E was already known: +0.29% log-RMSE in the primary bank.
- **New cells.** C-fitted flexible maps of the custom-zero, Direct and Surrogate scores from p1 were never fitted or scored before this addendum.
- **Related author experiments (Oct 2026, not in Git).** These evaluated outcome-free affine and quadratic maps of the historical v29 Direct/Surrogate predictions (families S+L, D+L, S+Q, D+Q) on the v1 held-out and 2025 cohorts, which overlap two E blocks here. The fits and map constructions differ, but the scientific question is not blind.
- **S3 reselection.** It picks among p1 candidates whose E metrics already exist on disk.
- **S4.** The native E level drift was seen before the trend specification was fixed.

## What is frozen

The full specification is in the JSON. In summary:

- **S1.**
  - **Sources:** 18 core scores per bank. The four exposure-informed strong Direct fits are excluded.
  - **Maps:** 26 flexible settings per source, the exact A3 score-only pool: quadratic and hinge maps, monotone and unconstrained, with λ ∈ {0, 1, 10, 100} and 5 or 9 knots; ordinary isotonic; and the score-only residual LightGBM. Each is refit on that source's C predictions with the native-anchored C target.
  - **Rematch and reference:** a common native-anchored M rematch. The affine reference is the rematched raw source.
  - **Count:** 4,374 candidate rows (162 affine + 4,212 flexible).
  - **V-only selection per source:**
    - Guard: slope within 0.02 of the native-affine V slope, and RMSE ≤ 1.02 × native-affine V RMSE.
    - Rank: V RMSE, then slope deviation, then id.
    - No E-based selection of strength or map.
  - **Focal estimand:** E log-MSE of the flexible Surrogate (ρ = 0.1, task 10) minus that of the flexible custom-zero, in the primary bank (held-out origin, seed 2025).
    - Inference: a paired PIN 95% interval, plus the relative-RMSE 90% interval against the ±0.5% margin.
    - Sensitivity: township and month clustering.
- **S2.**
  - **Shared draws:** 999 shared-draw replicates per bank and cluster type, with one index vector for all eight cells (N/Z/D/S × affine/flexible).
  - **Quantities:** objective-control contrasts against custom-zero and native, calibration gains G_j, and interactions G_S − G_Z and G_D − G_Z.
  - **Parity gate:** the routine must reproduce the p1 A1 interval exactly when given A1's original seed.
- **S3.**
  - **Frontiers:** V and E frontiers of all 217 p1 candidates, relative to native and to the mean shift.
  - **Scorecard and diagnostics:** a guard scorecard and map diagnostics for the selected operational maps.
  - **Reselection:** a V-only sensitivity, with the RMSE cap set to 1.02 × the mean-shift V RMSE.
- **S4.**
  - **Trend:** equal-month-weight OLS of monthly mean native residuals on calendar month over M and V, centred on M.
  - **Application:** the schedule is applied to the mean shift and to the original B selection, in two conventions (sale month and fixed date).
  - **Uncertainty:** the slope standard error, a leave-one-month-out jackknife, and a pre-E backtest (fit on M, forecast V).

## Stop conditions and acceptable outcomes

**Stop and investigate** on any of the following:

- a lineage or hash mismatch;
- a native-map or affine-reference reproduction failure;
- a parity-gate failure;
- E access before the seal;
- S4 date problems.

**Not failures:** infeasible policies, unavailable arms and unfavorable comparisons are results, not QC failures. No rerun because a result is unfavorable.

## Not authorized

None of the following is authorized by this record:

- publication of results;
- new base-model fits or new strengths;
- changes to the original protocol or to `main`;
- an official ratio-study or compliance claim.
