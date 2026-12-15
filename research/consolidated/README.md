# Fair Property Tax — consolidated revision research
Published basis: arXiv:2611.27009v1 (20 November 2026), exact PDF inspected. No modification to the original paper. `candidate_additions.tex` contains insertions for review, not the final paper source. `edit_register.md` is a location-specific P0/P1/P2 checklist.

## Evidence files
- `spatial_baseline.csv`, `spatial_matched.csv`: transcription of executed two-cohort King County connected-computation experiment. Direct matched results equal ordinary affine ridge by construction, so only one row is retained. All selected ridge lambdas .0001, normalized Surrogate strengths .5. These are different from an earlier smaller single-cohort pilot.
- Source CSV Git blob `2abd61d2f7a5c8cbb5f793fa30d52cb8f7a8ecd1`, `https://github.com/xiaojie-qian/House_Sales_in_King_Count_USA`, file `kc_house_data.csv`. No raw records bundled.
- `spatial_ridge.py` reconstructs both cohorts from this exact file. Local synthetic smoke passed; full local rerun not performed (network access unavailable). Computation was performed in connected JS using the CSV. Small floating-point/tie differences possible. The companion uses a KD-tree rather than grid lookup. Compare against the saved CSVs before claiming reproduction.
- `minibatch_diagnostic.csv`: arithmetic from an executed training-only ridge diagnostic on 14,633 King County records before 2015. Ten training-standardized predictors: log living area, log1p lot, grade, lat, lon, year built, condition, bathrooms, view, waterfront. Ridge lambda .0001, fixed intercept, affine correction fractions 0,.25,.5,.9,.99,1. Not neural training.
- `published_ccao_sensitivity.csv`: thresholds calculated from signed slopes in v1 Table 16, panels A/B. Not estimates of transaction noise.
- `research_checks.py`, `verification.json`: 100 independent numerical checks, all passed.

## Reproduction
Python 3, numpy, pandas, scipy. Run `python research_checks.py`; `python spatial_ridge.py --smoke`; then `python spatial_ridge.py /path/to/kc_house_data.csv --out reproduced.json`. Verify source hash. The two-cohort results use 4,151/10,685 training sales (July 2014 onward); no subsampling, two-month development and two-month test periods. Historical comparable features use 30-day assumed lag and age <=210 days (180-day window prior to lag), exclusion of same parcel, 5km approximate distance and fixed kernel. Frozen dev and test comparable history at development origin. Static attributes' historical vintage not verified. No actual reporting lag known. VEI descriptive floor-tail group construction; exact IAAO tie/quantile rules still need audit. All test periods previously inspected; exploratory. No independent refit or spatial inference. All original CCAO/ATTOM data and fitted predictions unavailable locally.

## Literature and public data
See `sources_and_data.md`. Targeted rather than exhaustive literature review. Do not treat uninspected full-text sources as priority certifications. The 2026 IAAO PDF endpoint returned inconsistent cached versions; archive exact approved final file before implementation.

## Continuation verification
- `vei_2026.py` implements candidate R6/R7 grouping and Appendix E approximate confidence intervals. Boundary and scale-invariance tests pass. `vei_2026_example_check.json` compares both methods to published Table 10.1 / E.6 results (maximum discrepancy <0.005 percentage points). Source text is verified as the 2026 revision; screenshot service still returns stale 2013 pages or errors. This verifies numerical example, not original CCAO predictions, tie policy, or full compliance.
- `information_identity.csv` decomposes the signed-slope gain into the gain in log-scale R² and the change in the fitted-predictor remainder.
- Minibatch column `variance_excess_share` is variance term divided by the entire expected squared batch moment; `minimum_batch_for_10pct_excess` means share <= 10%, not variance term <= 10% of C². No NN training was performed.
