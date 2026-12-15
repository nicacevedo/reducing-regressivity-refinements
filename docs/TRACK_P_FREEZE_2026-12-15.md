# Track P protocol freeze record (2026-12-15)

**Status: FROZEN.** Machine-readable record: `research/track_p_production_2026-12-15/protocol_frozen.json`. It is derived from `research/closure_stage2_2026-12-15/track_p_proposal.json` (sha256 `0b911d40…3b80`).

**Decided by:** the repository owner (git user `nicacevedo`), in an interactive session on 2026-12-15. Each question was posed with options and a recommendation, and the answers are recorded verbatim below. This record does not authorize publication, does not certify regulatory compliance, and does not create a fresh cohort.

## Author decisions

| Question | Decision |
|---|---|
| Substantive execution | **Full, gated by QC.** Run the held-out origin with seed 2025 and apply the R9 QC gate. Only if it passes, run the 2025-forward and 2022 origins and the 3-seed refit/reselect sensitivity. Stop and report if any gate fails. Execution is private and retrospective; results stay unpublished until a separate publication decision. |
| Other proposal values | Frozen as proposed: V slope tolerance 0.02 (0.01 sensitivity), 2% RMSE budgets, margins ±0.5% relative RMSE / 0.01 PRB / 1 pp VEI / 0.5 COD, and 999 paired PIN-cluster draws. |
| Stronger Direct strengths | **Contiguous segment:** 15.998587196060573, 18.420699693267164, 21.209508879201906, 24.420530945486497. These are labelled *exposure-informed*: they were chosen after inspecting forward-2025 outcomes. They enter Analysis B only, never Analysis A or a primary conclusion. Using the full contiguous segment means no archived grid point between them was dropped for failing. |
| Weighted score-only calibrator | **Added.** For each Surrogate strength, a weighted isotonic regression of y on the native score is fitted on C with weight 1 + ρ(y − mean_C y)² (the Surrogate training weight), then rematched on M. A paired E contrast compares Surrogate ρ (rematched) with the weighted calibrator at the same ρ, with Holm adjustment across ρ. This directly tests the weighted score-sufficiency proposition. |
| Analysis B rule | **Contract rule.** Guards: \|PRB\| ≤ 0.05; \|VEI point\| ≤ 10; log-RMSE ≤ 1.02 × native ordinary; median ratio 0.90–1.10; COD ≤ native COD + 1.0 absolute COD point. Rank: V log-RMSE, then RMS displacement from native, then complexity, then stable ID. If no candidate is feasible, the native fallback is reported as infeasible. This supersedes protocol §5's "smallest correction" wording. |

## Choices fixed by this record, not separately asked

These are recorded so that they cannot be adjusted after outcomes are seen.

- **Seeds:** 2025 (frozen) is primary; 2026 and 2027 are sensitivity.
- **Weighted-calibrator centring:** the C mean, i.e. the fitting-sample mean, as in the Surrogate's own objective.
- **Residual learners:** use the run seed, and learn their category vocabulary from C only.
- **Analysis A:** only M-rematched forms are eligible, and strong Direct is excluded. An empty family is recorded as infeasible, with affine reported separately as the reference.
- **Sign-off basis:** `as_of_scope` is accepted as a stated limitation (canonical mixed-vintage snapshot; W05 is separate).
- **Approval fields:**
  - private retrospective execution: true;
  - publication: false;
  - fresh-cohort non-exposure: not applicable, because all origins are exposed.

## Exposure statement

Every origin's V and E periods have been used before:

- **Held-out origin.** E (2023-11-09 to 2024) is the inspected v1 held-out cohort plus 42 sales. V (2023-01-01 to 2023-11-09) is v1 development data.
- **2025-forward origin.** E is the inspected v1 2025 cohort. V (2024) spans v1 development data and the v1 held-out cohort.
- **2022 origin.** V (2021) and E (2022) lie inside v1's development folds, which were used for tuning. Track P improves comparative validity: one generator per candidate, independent C/M/V/E blocks, and selection frozen before E is opened. It is **not** fresh confirmation.

## Pre-outcome implementation clarifications (lead, 2026-12-15, before any substantive E evaluation)

The production implementation surfaced five points that the frozen record leaves open. They are resolved here, **before any substantive E metric has been computed**. They change reporting only, never selection.

1. **Holm families.**
   - **Primary:** A1 (selected Surrogate vs affine, r = 0.25, τ = 0.02, PIN clusters). Reported unadjusted.
   - **Secondary family 1:** A2–A5, Holm-adjusted together on the paired relative log-RMSE bootstrap p-value.
   - **Secondary family 2:** A6 across the 8 Surrogate strengths, Holm-adjusted.
   - **Separate:** B1 is reported on its own.
   - **Descriptive only, unadjusted:** all sensitivities (r = 0.50, τ = 0.01, township and sale-month clusters, seeds 2026/2027, other origins).
2. **Analysis B primary.** The per-fraction result at r = 0.25 is primary. The result pooled across fractions is a sensitivity.
3. **Complexity rank of trained native forms.** The implementation uses 0. Complexity is only the third tie-breaker, after V log-RMSE and RMS displacement, so this is reported as is and not changed.
4. **Target-transfer flag.** It uses 0.02 at both slope tolerances, as the frozen string specifies.
5. **C maps before rematching** are included as Analysis B candidates; they are operational C-fitted maps. They are excluded from Analysis A.

Implementation facts recorded at the pilot:

- **Category vocabulary.** It is learned from T only for base fits and from C only for residual learners, with unseen values treated as missing. On all 22 pilot fits this changes no prediction relative to the whole-extract vocabulary (maximum difference 0.0).
- **Cross-node bit reproducibility.** It requires disabling numpy AVX-512 dispatch and setting `MKL_CBWR=COMPATIBLE`. Every wrapper enforces this.
