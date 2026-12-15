# Historical level-convention sensitivity (W02/W21; 2026-12-15)

**Status:** executed aggregate arithmetic on already exposed cohorts. No CCAO row-level data, refits, new evaluation cohorts, or operational policy selection. This is an editorial diagnostic, not a change to the frozen/ proposed Track P design. Prior review: [manuscript assessment](../../docs/reviews/2026-12-15_manuscript_assessment.md).

Source commit: `e2e8442ab83baee629ba57b1264e1b2cccdd4551`; four inputs:
- `research/closure_stage2_execution_2026-12-15/level_slope_transfer.csv` (blob `521e4c9b4a26a6e1e2cff0fe3e5495b5fd85fa51`)
- `research/closure_stage2_execution_2026-12-15/w01_vei_approved_audit.csv` (blob `b48993d36a9e566586c6c089112b2ab730d2e4f1`)
- `research/closure_stage2_execution_2026-12-15/shape_polarization.csv` (blob `4b120de4c4ebbf8e5a16949bb11a9a92632d922b`)
- `research/canonical_data_map_2026-12-14/v1_table6_recomputation.csv` (blob `cf19a0d82aab483bf44932fb685c3269398a016a`)

Run `node research/v2_editorial_closure_2026-12-15/audit.mjs . > /tmp/v2_editorial_audit.json` from the repository root. The same CSV parser and arithmetic function were executed over the source files retrieved from GitHub in an ECMAScript isolate; the Node CLI itself has not been rerun. Outputs saved in `results.json`. The audit asserts coverage (332 level rows, 336 R7/stable VEI rows, 82 positive distinct strengths per family/cohort), unique joins by evaluation/root/family/config, rho equality, zero-control parity, MSE identity, and selected RMSE agreement with Table 6. No claim of independent recomputation from raw predictions.

## Calculation
For e = f-Y, d=mean(e), s=SD(e) (population denominator), m=median(exp(e)), log-RMSE is sqrt(s²+d²). Mean-oracle log shift -d gives RMSE s and median ratio m exp(-d). Median-oracle shift -log(m) gives RMSE sqrt(s²+(d-log(m))²) and median ratio 1. Positive uniform price scaling preserves VEI/PRB and the normalized value proxy. Compare each model to the custom-zero reference under the SAME convention. Both oracles use evaluation labels and cannot be selected or deployed as such. For each family/cohort/convention, count positive strengths satisfying |VEI|<=10 pp, relative RMSE change <=2%, and median ratio in [0.9,1.1]. Best RMSE is the retrospective minimum among point-band strengths, not a selected policy. The three guards are necessary conditions only; PRB, COD, local constraints and uncertainty are not tested. Do not conflate point band with Step 6 interval decision.

## Results
| Cohort | Method | Native count | Mean-oracle count | Median-oracle count | Best point-band RMSE increase (%): native / mean / median |
|---|---|---:|---:|---:|---|
| heldout | Direct | 2 | 0 | 0 | 1.724 / 2.850 / 2.691 |
| heldout | Surrogate | 0 | 0 | 0 | 3.807 / 2.749 / 2.562 |
| forward_2025 | Direct | 3 | 0 | 0 | 1.642 / 2.376 / 2.126 |
| forward_2025 | Surrogate | 0 | 0 | 0 | 3.774 / 3.053 / 2.750 |

All five native Direct successes disappear under either common oracle convention. The selected Direct 2025 raw log-RMSE reductions (-0.389%, -0.359%) become +0.054%, +0.100% under mean removal; median normalization gives -0.047%, -0.016%. The Surrogate's costs also shrink under level normalization; no positive strength in this historical bank satisfies these three guards relative to the corresponding oracle-normalized custom-zero reference. These are descriptive differences, not statistical noninferiority, a claim that no calibrated future policy is feasible, or proof of Direct/Surrogate dominance. A baseline that is already calibrated by future-label oracles has a different accuracy denominator. The stronger Direct coverage sensitivity remains relevant, but the native-prediction rationale is narrower than a claim of common-level feasibility.

## Editorial use
Lead with both families and signed log-error effects. Add this diagnostic to the historical calibration subsection (compact table or appendix, not another standalone contribution). Keep published raw results intact. Distinguish development-fitted Table 20 calibration from these E-fitted oracle diagnostics. Report interaction signs by cohort: all-strength Surrogate interactions are not always negative (see results.json). No new experiment or protocol amendment is authorized here.

## Independent rerun (2026-12-15)

The Node CLI was rerun from a clean worktree of `90eef91` with Node 22.23.5. Its output matches `results.json` exactly (maximum difference 0). An independent Python reimplementation reproduces every count and minimum. Two qualifications for editorial use:

- Under median-oracle normalization the selected Direct 2025 changes stay negative (−0.047 %, −0.016 %).
- The disappearance of the guard counts depends on the 2 % budget: the best normalized Direct increases are 2.13–2.85 %.

See [the review](../../docs/reviews/2026-12-15_editorial_closure_review.md).
