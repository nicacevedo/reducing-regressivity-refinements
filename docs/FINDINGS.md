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
| E06 | Ames 2,930 records, 2,413 eligible, three chronological test years (1,395 sales). Richer static information improved log-RMSE ~32–34%; small Direct advantage diminished after tuning. | H | real_data/results/; 301-sale 2010 VEI originally deciles; quartiles recomputed in R06 |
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

## Independent review annotations (2026-12-14)

Source: [critical review](reviews/2026-12-14_critical_review.md) and [review checks](../research/review_checks_2026-12-14/). These annotations add caveats; they do not replace any earlier result. R-rows are new review evidence.

| ID | Annotation | Evidence |
|---|---|---|
| T01–T11 | All formal claims re-derived by hand and correct under their stated assumptions. T11 was independently checked with brute-force BFGS (300 cases) and the two limit examples (~1e-9). Novelty is not certified; prior-art reading is still required (Lee & Chen, Treder, Kuo, Hou, B2P-Corr). | A/N |
| T03 | Implication: at matched development mean and covariance, the selected direction does not depend on the target k. In stage 2, 100% of selected configurations are identical across the 25% and 50% targets, so the targets are one comparison, not two. The same applies to the real-data and W07 matched tables (expected, not checked for W07). Use out-of-sample corr(f, Y) as the direction metric. | N |
| E03, E17 | "Wins at each target" double-count the same direction (see T03). | N |
| E04/E05 | E04 found exact leaves give a worse final objective than diagonal leaves at fixed η. E05 compares split scores with exact leaves in *both* arms, so its gains are over a handicapped comparator, not over the paper's diagonal Direct. | S |
| E08 | The VEI figures (0.45% vs 7.50%) are not in any artifact (only in `real_data/research_notes.md`). This was a valid provenance gap at review time; R05 now reproduces both figures from the hash-matched data and code. | H |
| E12/E13 | Corrected rows use the development mean as intercept; uncorrected rows are not level-matched. In the rising 2015 market this alone improves test RMSE by up to 3.7%. Add mean-only rows before comparing costs. In E13, Direct is constructed as the affine rescaling, so equality carries no empirical information. | H |
| R01 | Same-code re-run of `stage1/benchmark.py` (archived arguments) and `stage2/retuned.py` reproduced all 387/243/648 and 432/144/81 rows, with identical selections and max abs numeric difference ≤1.3e-9 (Python 3.13.5, LightGBM 4.6.0). Not an independent reimplementation. | S (reproduced) |
| R02 | Price-of-correction arithmetic: for a calibrated baseline, removing a fraction r of slope β₀ along its direction raises log-MSE by r²\|β₀\|/(1−\|β₀\|). From published Table 16 aggregates this predicts +7.2% / +11.9% RMSE (D1 root / b_max); the paper reports +6.1% / +10.6%. King static ridge: predicted +0.87% / +3.42%, observed +0.66% / +2.97%. | A / published-aggregate arithmetic |
| R03 | Table 16 latent break-even thresholds (E15) correspond to transaction-noise SD ≈ 0.21 log points, if Var(Y) ≈ MSE/\|β₀\| (≈0.57 held-out, 0.48 for 2025). Replace with the actual variance of log sale prices in each relevant evaluation cohort before use. Not a noise estimate. | Arithmetic |
| R04 | Price-scale caution: in 58% of attained stage-1 corrections, direct-exponentiation price RMSE improved while log-RMSE worsened. King slope-50: log-RMSE +1.3%, price RMSE −6.5%. Report price metrics under a common price-scale calibration. | S/H |

## Review-response evidence (2026-12-14)

See [response](reviews/2026-12-14_response.md) and [new artifacts](../research/review_response_2026-12-14/README.md).

| ID | Finding | Evidence / caveat |
|---|---|---|
| R05 | Actual archived JS benchmark reexecution on hash-matched King and Ames data reproduces key reported comparisons and King bootstrap intervals. King strong Surrogate VEI +0.45483% vs affine +7.49698%, log-RMSE +7.44546%; R7 VEI +0.45960% vs +7.52784%. | H, same-code reproduction in V8; not new cohort or independent local Node run. E08 output gap closed. |
| R06 | Ames 2010 rich baseline legacy floor-decile VEI −0.51953% becomes −1.37704% R6 or −1.45504% R7 using quartiles; static −16.78972% becomes −9.11346%/−9.10827%. | H; preserve legacy policy selection; no compliance claim. |
| R07 | Independent JS ridge port reproduces four raw and eight affine-matched spatial RMSE values. March 2015 comparables raw .18987414, mean-only .18297848, 25% slope correction .18291991, 50% .18477047. | H; level adjustment accounts for almost all 25% correction gain; 50% costs +0.979% vs mean-only. Spatial information gain remains. |
| R08 | New synthetic shape-aware test: 12 scenarios, 120 LightGBM fits, 96 maps. At common development target, selected monotone vs affine +1.094% test log-RMSE, signed nonlinear gap −.000574; Surrogate +.312%, gap −.000119. Monotone lower gap than Surrogate 10/12, Surrogate lower RMSE 8/12. | S; shared draws across scales, two seeds, fixed finite grids, one Surrogate fallback. Neither dominates. Canonical CCAO diagnostic and predictions required. |
| R09 | Published Table 17 verified across all five nonzero targets: affine lower held-out RMSE 4/5, Surrogate lower ΔNL 5/5. Sufficient condition for lower absolute nonlinear gap derived from reported RMSE/ΔNL and unknown affine mean residual. Appendix G labels and sensitivity inputs verified; corrected signs unavailable. | A/published aggregates; no reconstructed raw predictions. |
| T12 | Weighted score-only vs full-feature optimum: excess weighted risk equals E[w(h_w−f_w)^2], zero iff full optimum measurable in ordinary score. | A; standard projection identity, not metric dominance or priority claim. |

## Scientific direction

The most defensible story is that measured equity depends on information, fitted predictive direction, correction target, optimization and the value benchmark. Improving information and stronger ordinary learners can reduce the need for explicit correction; regularization may still improve nonlinear/local equity. Do not frame unfavorable matched results as failures to hide. Global slope, PRB, VEI, group disparity, latent equity and tax bills are different endpoints. Review 2026-12-14 adds two points. First, at an ideal optimum Direct equals post-hoc affine rescaling (T02); published Table 17 and tuned pilots provide empirical comparisons consistent with this limitation, not universal equality. Post-hoc rescaling should therefore be the primary comparator, and any Surrogate advantage must be shown on nonlinear shape (ΔNL) against monotone post-hoc calibration. Second, for calibrated predictors β_log = −MSE/Var(Y), so zero β conflicts with calibration and can overshoot VEI, as observed in Table 16.

## Assessment caveat

Earlier independent paper scores (~77–79/100 using different subjective rubrics) were not calibrated peer-review grades. The reported ArXivSignals research signal was 70; exact scoring prompt, interest score and validated reproduction were not obtained. No future score forecast is an experimental endpoint. Improve evidence and clarity rather than a score.
