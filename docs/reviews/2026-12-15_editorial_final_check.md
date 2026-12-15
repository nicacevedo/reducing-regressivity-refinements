# Final targeted check of editorial-closure review — 2026-12-15 (W21/W22)

**Status:** additive review note, not manuscript text or a protocol amendment. Parent c5c6e7b; accept the independent review and amendments A1–A5 except for the source-status refinement below. No private draft, new models, restricted records, approvals or fresh validation. The independent Node and Python reruns and Tectonic checks are recorded by the reviewer; not repeated in this check.

## A1: level conventions and threshold sensitivity

The selected Direct 2025 raw log-RMSE changes are -0.3893% and -0.3586%; mean-oracle changes +0.0538% and +0.1002%; median-oracle changes -0.0468% and -0.0164%. These are small descriptive changes, not equivalence or significance. Mean and median offsets differ; their signs need not agree. Lead with the retrospective minimum relative RMSE among VEI-point-band strengths (all compared with the same convention-specific custom-zero reference), not a binary count at one budget.

| Cohort/method | Raw | Mean oracle | Median oracle |
|---|---:|---:|---:|
| Held-out Direct | 1.724% | 2.850% | 2.691% |
| Held-out Surrogate | 3.807% | 2.749% | 2.562% |
| 2025 Direct | 1.642% | 2.376% | 2.126% |
| 2025 Surrogate | 3.774% | 3.053% | 2.750% |

The five native Direct cohort-strength passes become zero under either oracle at the specified 2% budget, but this conclusion is threshold-dependent. At 3%, Direct has at least one mean-oracle and median-oracle pass in both cohorts (best-point median ratios are in the guard). No claim of full operational feasibility, since PRB, COD/local guards and uncertainty are not applied. Oracles use evaluation labels; no protocol change or selection of new thresholds from E.

## A2: exact finite expansion range (additional aggregate diagnostic)

Let k=Cov(f,Y), W=Var(f)>0, B=Var(Y), e=f-Y. For the mean-centered affine diagnostic, R_c(b)=B+b²W-2bk. The difference from b=1 equals (b-1)[2(W-k)+(b-1)W]. Its optimum is b*=k/W, and for b>1 the centered risk decreases strictly iff W<k and 1<b<2k/W-1. The slope changes by (b-1)k/B. Thus a negative Cov(e,f)=W-k permits small expansion to reduce centered risk but does NOT imply arbitrary expansion does so.

Using the Direct rho=0 rows of research/closure_stage2_execution_2026-12-15/level_slope_transfer.csv and B from research/canonical_data_map_2026-12-14/v1_table6_recomputation_cohort_moments.csv at c5c6e7b, calculate k=B(1+beta_test), W=k+B*cov_e_f_over_B. The two B values also agree with SD(e)^2/(cov_e_f_over_B-beta_test).

| Cohort | W | k | Cov(e,f) | b* | Other equal-risk root | Maximum centered RMSE improvement at b* |
|---|---:|---:|---:|---:|---:|---:|
| Held-out | .428519137 | .420879880 | +.007639256 | .982172893 | .964345786 | 0.08474% (contraction) |
| 2025 | .417331019 | .421602471 | -.004271452 | 1.010235166 | 1.020470332 | 0.02848% (expansion) |

In 2025 the largest strictly risk-improving expansion is just below 2.047%; even the optimal gain is only 0.0285% centered RMSE. At b=1.04 centered RMSE rises 0.2122%. Held-out expansion always raises centered risk. This is exact evaluation-moment geometry for a fixed score; the actual Direct fits change direction and level, so it is not a causal or fitted-path proof. Use a concise qualification in the text, optional numbers in the appendix; do not elevate the elementary identity as a separate novelty claim. No E-based calibration policy proposed.

## A3/A4: Table 16 and shape scope

Published v1 Appendix E.6 Table 16: D1 root b=1.160458 estimated on development predictions; held-out log-RMSE .2894 to .3071 (+6.12% using rounded cells), slope -.1474 to -.0106, VEI -26.17 to +14.77%; 2025 .2791 to .2939 (+5.30%), slope -.1612 to -.0266, VEI -28.41 to +11.37%. These are published point estimates under the historical convention, not audited Step 6 classifications for post-hoc arrays. Near neutrality in beta is not neutrality in VEI, and the correction carries a substantial observed accuracy cost.

Positive Surrogate interactions are at weak strengths; exact largest inspected positive strengths are 0.0494171336132383 and 0.0079060432109077 in held-out and 2025 respectively. Use approximately 0.0494 and 0.00791 (not literal <=0.049 or <=0.0079). Counts 23/82 and 7/82 positive remain correct. These are grid observations, not continuous sign bounds.

## A5: published source vs artifact verification

The published v1 [Section 4.2](https://arxiv.org/html/2611.27009v1#S4.SS2) explicitly states that LightGBM hyperparameters (994 trees) were tuned on the seven folds using price-scale RMSE before holding them fixed during penalty sweeps. It also explicitly states that 20,988 sales appear in both of the last two validation sets. The earlier review correctly reports absence of an independent tuning-artifact trace in the inspected companion evidence, but the tuning sentence IS a published historical-method claim. Preserve as attributed to v1 if needed; do not represent its tuning history as independently verified. Check exact v43, tuning logs, candidate space, objective and dates before asserting more. No rerun or new experimental decision warranted. The statement that settings were held fixed across penalty sweeps is independently distinct from verification of the tuning history.

## Remaining gates and disposition

Keep the existing H/P architecture, title decision, main-text hierarchy, external-county appendix, claim ledger and stop rule. Rev1's exact source/PDF and local Table 20 recovery 7409393 are not accessible here; trace categories remain 1,835 value-traced, 35 text/count, 10 unmatched and 1 disagreement, conditional on recovery. Author sign-offs, v43 integration, complete proof-priority audit and Track P remain open. No need for another full editorial redesign. The next authoring pass should apply these narrow qualifications to rev1 and integrate exact v43, not produce a new standalone rewrite. The public companion contains review/evidence only, not private draft material.
