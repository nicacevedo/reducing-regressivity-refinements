# W21 — historical VEI point-band versus Step 6 acceptance

2026-12-15. Additive response to the independent scientific review of the 22-page historical-core package. No new fits, no E-based policy, no unpublished manuscript, no protocol change. Input commit a2575bfdaa729cce1ecbf2e03a9fe3f76068b8d8. The reviewer reproduced native minima from rounded display data; this audit extends to full-precision committed aggregates, both R6/R7 and both level-oracle conventions.

Sources: `research/closure_stage2_execution_2026-12-15/level_slope_transfer.csv` (Git blob 521e4c9b4a26a6e1e2cff0fe3e5495b5fd85fa51); `research/closure_stage2_execution_2026-12-15/w01_vei_approved_audit.csv` (Git blob b48993d36a9e566586c6c089112b2ab730d2e4f1). Execute `node research/v2_historical_core_delivery_2026-12-15/vei_acceptance.mjs . > /tmp/acceptance.json`. The exact parser/audit functions were executed on GitHub-retrieved files, Node CLI not separately run. Checks: 332 unique level records, 336 R6/R7 stable audit records per method, exact ID/rho joins, zero parity, finite ordered intervals, recomputation of decision vs stored status, 82 positive strengths per family/cohort. No transaction-level reconstruction.

## Full-precision results (R7, R6 gives identical counts and minima)

| Cohort/family | Point-band count | Accepted count | Native point minimum (%) | Native acceptance minimum (%) | Mean-oracle acceptance minimum (%) | Median-oracle acceptance minimum (%) |
|---|---:|---:|---:|---:|---:|---:|
| heldout Direct | 16 | 19 | 1.724 | 1.256 | 2.220 | 2.073 |
| heldout Surrogate | 32 | 33 | 3.807 | 3.455 | 2.485 | 2.304 |
| forward_2025 Direct | 13 | 18 | 1.642 | 0.411 | 1.089 | 0.886 |
| forward_2025 Surrogate | 28 | 30 | 3.774 | 3.221 | 2.618 | 2.344 |

Acceptance follows the previously verified approved procedure: point inside band or outside-point interval overlapping band. Every acceptance-cost minimizer is outside the point band and accepted via overlap. Counts include regressive/progressive points as applicable; do not imply equivalence or full compliance. Oracle level shifts preserve VEI under positive common price scaling; compare to convention-matched custom-zero. No PRB, COD, level or local constraints are applied here; minima are not feasibility or selection results. Keep R7 primary, R6 sensitivity. Point-band safeguards in proposed Analysis B remain unchanged; do not use E to weaken them.

## Editorial implications
Add the four native acceptance minima alongside the existing point-band minima, noting e.g. Direct rho=7.906 achieves 2025 VEI -11.889% (90% interval -14.129 to -9.649), log-RMSE +0.411%; the point is outside band. Mean- and median-oracle acceptance minima also differ from point-band minima. This is not a contradiction to previous 2% point-band analyses and does not prove operational compliance or practical equivalence. Do not add a new standalone figure.

Independent review's weighted projection proposal is already documented in `docs/research/SHAPE_TRANSFER_THEORY.md` N3/T12 and earlier weighted-risk notes. Promote a concise statement and proof only to link existing theory to the W08 comparison. Positive weights and finite weighted loss; equality iff full weighted conditional mean is score-measurable. Distinguish weighted-risk gap from ordinary risk, PRB, VEI and actual finite model results. For PRB population decomposition, explicitly require finite relevant moments and positive proxy variance; e.g. E[Y^2+e^2+exp(2e)] finite with positive finite median ratio suffices. Empirical finite positive price arrays do not require a population exponential-tail assumption.

Literature: correct the 2023 citation to Wang, Treder, Marshall, Jones and Li, *A Skewed Loss Function for Correcting Predictive Bias in Brain Age Prediction*, IEEE TMI 42(6):1577–1589, DOI 10.1109/TMI.2022.3231730. Their asymmetric sign-dependent loss and validation-based comparison with post-hoc adjustment is related but different from label-only quadratic Surrogate weights. Cite as close training-vs-posthoc precedent; do not claim firstness. The paper's authors compare repeated fits and shift, so no assertion that our question is unprecedented. No need to recreate their method unless faithful comparison becomes necessary. Retain existing Track P, W05, W08, W13 scope; fresh vs retrospective distinctions unchanged. The review's platform score estimates are not a scientific target and not recorded as measured v2 scores.

No additional standalone rewrite. Integrate with exact v43, original figures/full bibliography, remaining Table 20 audit and actual author approval. Track P execution remains the principal research blocker.