# Consolidated findings and evidence ledger

**Basis:** Fair Property Tax, arXiv:2611.27009v1, 20 November 2026. All extensions are working research, not a published v2. Primary package-specific READMEs and saved outputs control if a rounded number below differs. Do not count repeated analyses of the same cohort as independent validation. Evidence labels: A = mathematical derivation (assumptions stated; priority/proof review still needed); N = numerical check; S = synthetic pilot; H = historical public-data pilot; P = proposed/unexecuted; I = institutional evidence not yet available.

## Published baseline and interpretation

- The paper studies covariance-guided regularization in residential mass appraisal, not actual tax incidence. Cook County 382,897 eligible 2016–24 transactions (344,607 development, 38,290 held-out) plus 26,641 forward 2025 sales. 95 predictors, fixed 994-tree workflow. Eight additional commercial-data counties and Cook reference. Overlapping temporal folds and retrospective selection limit prospective inference.
- Table 6 Surrogate Nash: PRB −0.0884 to −0.0454 held-out (48.6% reduction); −0.1028 to −0.0623 forward (39.4%). Direct exponentiation price R² .8928 to .8967 and .9039 to .9083; log-RMSE .2894 to .2982 (+3.1%, exceeding illustrative 2% development budget) and .2791 to .2837 (+1.7%). Price-scale gains shrink/reverse under other calibration conventions; do not claim unqualified accuracy improvement or equivalence from nonsignificance. Forward PRB and VEI remain outside illustrative ranges. Refer to exact published tables rather than reconstructing data.
- Direct uses exact gradient with diagonal Hessian entries, not full Newton curvature; Surrogate is a weighted loss, not guaranteed to reduce Direct. The original CCAO public code integration is not a demonstration of production deployment or tax impact. The original restricted datasets and predictions were not available for these extensions.

## Claim-to-evidence register

| ID | Finding | Evidence | Artifact / gate |
|---|---|---|---|
| T01 | Population Direct is an affine expansion of conditional mean; risk cost r²S²/A | A/N | stage1/research_notes.md; proof and priority review |
| T02 | Global affine-closed nonlinear/nonconvex classes share the squared-error/covariance frontier; extends to homogeneous quadratic complexity penalty | A/N | stage2/research_notes.md; global optima, A>0, positive covariance, intercept closure |
| T03 | Matched covariance and mean: risk difference is prediction variance difference; learned-direction selection by positive correlation | A | docs/THEORY.md; distinguish development from future test |
| T04 | Surrogate optimum depends on conditional variance and skewness; symmetric errors may overshoot; skewness may worsen signed covariance | A/N | stage1/research_notes.md, theory_checks.json; conditional moment crossfit on real data outstanding |
| T05 | Observed sale distribution cannot identify latent-value noise split; break-even noise threshold depends on baseline and corrected slopes | A/N | stage1 and consolidated sensitivity; no actual noise estimate |
| T06 | Exact low-rank fixed-partition leaf solution and constant additional arithmetic split score | A/N/S | stage2/exact_split.py; production complexity and matched target outstanding |
| T07 | Diagonal Newton can ascend; exact line search safeguards data-fit descent | A/N/S | stage2/theory_verify.py and curvature.py |
| T08 | Tangential additive majorization and minimum-trace diagonal bound | A/N | majorizer/; conditional descent, not yet trained; known MM technique |
| T09 | Naive minibatch squared moment interpolates Direct and Surrogate-type loss in expectation; corrected U-statistic | A/N/H diagnostic | consolidated/minibatch_diagnostic.csv; see E17–E18 for synthetic NN training |
| T10 | Accuracy–slope identity and nested information link | A/N/H | consolidated/information_identity.csv; elementary identity, not a new theorem |
| E01 | Native weighted Surrogate parity, one controlled configuration max abs prediction difference ~9.97e-9 | S | stage1 manifest; exact CCAO scaling parity outstanding |
| E02 | Nine synthetic runs: 387 candidates, 243 selection decisions, 36 matched comparisons. Direct 3.75% vs affine 6.41% log-RMSE cost at achieved development target; Surrogate 7.04–7.32% vs affine 2.34–2.37%. Coarse grid, same tested data, limited learner. | S | stage1/results/; not superiority in general |
| E03 | Twelve fresh synthetic runs, 432 fits: small Direct ~2.73/3.01% lower matched RMSE; bounded retuning ~0.01% lower at 25/50% targets. Normalized Surrogate retuned ~0.76/0.80% higher. | S | stage2/results/paired_exact_target.csv; unequal search counts, not exhaustive |
| E04 | 135 curvature fits: exact leaf updates and line search alone did not lower final training objective with fixed iteration/rate; no ascent in tested strengths | S | stage2/curvature_results/summary.csv |
| E05 | 24 split prototype fits: exact split scoring improved training objective in 8/9 positive-strength comparisons; mean objective improvement 0.45/5.51/13.49% at strengths 2/8/32. Slopes not exactly matched. | S | stage2/split_results/summary.csv |
| E06 | Ames 2,930 records, 2,413 eligible, three chronological test years (1,395 sales). Richer static information improved log-RMSE ~32–34%; small Direct advantage diminished after tuning. | H | real_data/results/; 301-sale 2010 VEI used deciles, must recompute quartiles |
| E07 | King 21,613 sales; training pool 14,633, sampled 2,500; development 2,183, test 4,024. Richer features lowered log-RMSE 41.3% and slope magnitude 63.5%; at equal development slope retuned ordinary affine beats Direct by .86/.90% and Surrogate by 2.23/2.39% in log-RMSE. | H | real_data/results/; fixed-prediction cluster bootstrap only, static feature vintages unverified |
| E08 | Standalone Surrogate at stronger King target had absolute VEI .45% vs affine 7.50% but +7.45% log-RMSE; covariance correction and other equity measures diverge. Ames 2009/10 VEI overshoots after correction. | H | real_data/results/; descriptive pilot VEI |
| E09 | King band policy: 1.04× log-spread, test PRB −.0443, VEI −9.68%, log-RMSE −.19% vs mean-only; COD worsened slightly. Ames 2008 abstention failed bands in future. | H | real_data/results/band_policy.csv; selected after seeing pilot; not a compliance test |
| E10 | Repeat-sale audit: 175 two-sale positive-gap pairs, same recorded structural attributes, median market-adjusted price rise ~56%; naive variance shares ~7.8–14.2% are confounded, not estimates/bounds of transaction noise. | H | real_data/results/repeat_audit.csv |
| E11 | Smaller spatial ridge 3,500 training: 30.1% lower log-RMSE, 50.2% lower slope magnitude; richer baseline already included geography and quality. | H | spatial_pilot/; reused King test |
| E12 | Expanded two-cohort spatial ridge: 4,151/10,685 training, 2,858/4,024 test. Log-RMSE improved 32.0/28.4%, slope magnitude 49.9/49.0%, descriptive VEI 45.4/52.4%. | H | consolidated/spatial_baseline.csv; same market, assumed reporting lag, retrospective records |
| E13 | Exact Direct ridge equals matched affine; weighted ridge Surrogate ~0.30–0.36% extra RMSE in four enhanced two-cohort comparisons; VEI mixed. Independent normal-equation check confirms identity, not a new method. | A/N/H | consolidated/spatial_matched.csv, verification.json |
| E14 | 2026 VEI R6/R7 reference example reproduced within .005 percentage points; adopted grouping and inference need canonical prediction audit. | N | consolidated/vei_2026.py and example_check.json; final PDF archive and tie policy pending |
| E15 | Signed CCAO Table 16 thresholds ~5.83–9.39% under classical noise assumptions; external Table 22–23 signs ambiguous, report both cases. | A / published aggregates | consolidated/published_ccao_sensitivity.csv; stage2/published_latent_sensitivity.csv |
| E16 | Real-data minibatch diagnostic: extra stochastic variance dominates near neutrality; at 90% correction, b=2048 share ~23.37%; at 99%, ~96.94%. | H arithmetic | consolidated/minibatch_diagnostic.csv; no NN training |

| T11 | Mixed Direct–Surrogate weighted population solution; fixed naive minibatch size can leave nonzero limiting covariance as penalty grows; two-pass exact gradient | A/N | [W07 theory](../research/neural_w07_20261214/THEORY.md); 200 quadratic checks, 10 limit cases; independent proof/priority review pending |
| E17 | 234 synthetic MLP fits; deterministic expected mixture changes slope, actual stochastic optimizer behavior can dominate. Corrected U-statistic is not uniformly better than naive; selected ordinary affine closes most apparent Direct advantage (selected Direct −0.17%, naive −0.32%, unbiased −0.33% matched RMSE). | S | [W07 pilot](../research/neural_w07_20261214/README.md); fixed update budget, unequal candidate counts, no real-data NN study |
| E18 | At six frozen full Direct reference MLPs, exact minibatch gradient bias norm is much smaller than RMS stochastic gradient fluctuation for 18 tested configurations; 4,608 paired sampled batches. | S/N | [Gradient summary](../research/neural_w07_20261214/results/gradient_summary.csv); not an all-training-path result |

## Scientific direction

The most defensible story is that measured equity depends on information, fitted predictive direction, correction target, optimization and the value benchmark. Improving information and stronger ordinary learners can reduce the need for explicit correction; regularization may still improve nonlinear/local equity. Do not frame unfavorable matched results as failures to hide. Global slope, PRB, VEI, group disparity, latent equity and tax bills are different endpoints.

## Assessment caveat

Earlier independent paper scores (~77–79/100 using different subjective rubrics) were not calibrated peer-review grades. The reported ArXivSignals research signal was 70; exact scoring prompt, interest score and validated reproduction were not obtained. No future score forecast is an experimental endpoint. Improve evidence and clarity rather than a score.
