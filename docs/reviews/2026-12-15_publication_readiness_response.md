# Targeted response to publication-readiness review (W21/W22)

2026-12-15. Parent 64a99d3. Accept the editorial review and its figure, balance, uncertainty, and compression recommendations, subject to the qualifications below. No private manuscript inspected, new fits, protocol changes or publication approval. All calculations here are descriptive arithmetic on previously exposed cohorts. Reviewer's standalone Node and Python reproduction is recorded at 64a99d3; not a human independent validation.

## 1. Raw tradeoff and normalization

Use all four historically selected configurations (PRB reductions **22.0–48.6%** across both cohorts, not 24–49%; the lower endpoint is Surrogate constrained in 2025). Larger Surrogate Nash reductions do not prove a better tradeoff. Penalty strengths are not numerically comparable across objectives; say greater achieved correction rather than implying comparable rho scales.

Join level_slope_transfer.csv to w01_vei_approved_audit.csv (R7/stable) by evaluation/cohort, root, family and config_id. Among positive strengths within the other family's range of RMSE under the stated convention, count points for which at least one point of the other family has no greater RMSE and no greater absolute VEI, with at least one strict improvement. This targets neutrality rather than rewarding progression. Raw: Direct dominates 63/63 Surrogate held-out and 60/64 forward; centered: 54/69 and 57/67. The review's 53/69 uses signed VEI instead (reproduced), which rewards larger positive VEI. Reverse domination also occurs (25/82 and 32/82 Direct raw points over the whole positive grid). These are finite-grid descriptive comparisons, not independent trials, confidence statements or continuous frontiers. No ranking across all assessment metrics. Lead with raw and common-level point-band minima already established; keep counts optional. In particular held-out normalized minima slightly favor Surrogate. Do not claim universal Direct dominance.

At 3% relative RMSE, |VEI|<=10 and median ratio in [0.9,1.1], using the corresponding custom-zero reference, counts (native / mean oracle / median oracle) are:
| Cohort | Direct | Surrogate |
|---|---|---|
| Held-out | 7 / 1 / 1 | 0 / 1 / 1 |
| Forward 2025 | 5 / 4 / 4 | 0 / 0 / 2 |

The review's Direct counts are correct but the Surrogate normalized successes also matter. This is not complete operational feasibility and no threshold is revised. Use continuous minima before optional counts. Reproduce using s=sd_e, d=mean_e, m=median_ratio, mean-oracle RMSE=s, median-oracle RMSE=hypot(s,d-log(m)), corresponding medians m*exp(-d) and 1. The exact same convention is applied to baseline.

## 2. Near-affine performance is not pointwise equivalence

In results.json at research/v2_publication_readiness_2026-12-15/ and shape_polarization.csv, match selected rows by the same composite IDs. The correlation differences relative to custom-zero are small for Direct (held-out 0.9149066 vs 0.9151061 at rho=1.677; other selected points similarly close), and raw gap relative to the matched affine oracle differs by at most 2.41%. This is consistent with ideal affine geometry, not proof of affine optimality or prediction equivalence.

The actual prediction deviation h=f-E[f]-(k/k0)(f0-E[f0]) is available as h_rms in the existing shape audit (mechanism_audits.py part_b). For the two selected Direct settings it is 0.047600/0.047624 held-out and 0.044164/0.045191 forward (log-price units); Surrogate constrained/Nash 0.056023/0.065867 and 0.053856/0.063559. Even exact equal matched risk can hide material property-level changes: Cov(h,Y)=0, E[h]=0, and R(f)-R(g)=Var(h)+2 Cov(g,h). Terms can cancel. State "close to the matched affine benchmark in error and measured shape", not "predictions are almost identical" or "retraining unnecessary". Optional supporting h_rms column, no new theorem or plot required.

## 3. PRB mechanism, not a universal floor

The first-order term in the exact PRB decomposition is ln(2)*(C+v/2)/Var(L), not beta=C/B. The held-out affine b=1.07 example has linear PRB contribution about -0.00227, ratio contribution -0.03184 and proxy contribution +0.00097, total -0.03314. Its beta is about -0.0877, not zero. A negative ratio remainder in these 12 predictions does not imply a universal lower bound or impossibility of neutral PRB after slope adjustment. Stronger corrections can offset or reverse it. Keep this example distinct from Table 16's development-neutral slope with progressive VEI.

## 4. Restore essential figures and uncertainty

Relax the no-new-figure guideline: the reviewer is correct that a full-grid log-RMSE vs signed VEI path plot is not redundant with the selected table. Show native results in the body, zero and +/-10 lines, actual points, method/strength markers, custom-zero and (if available) ordinary/linear anchors with correct pipelines. Avoid implying continuous interpolation or uncertainty of paired differences from individual VEI intervals. Common-level sensitivity in appendix or inset. Restore v1 Figure 7 ratio profiles (30 fixed equal-count sale-price bins on each cohort, common across models; aggregate ratio reference lines not formal per-bin criteria). Preserve original figure/data source; don't reconstruct from unrelated aggregates.

Published v1 §5.4 explicitly gives 90% paired sale-bootstrap PRB reduction intervals for Direct rho=1.677: 26.0% [24.8,27.6] and 23.6% [22.4,24.9]; Surrogate rho=.954: 48.6% [46.8,50.8] and 39.4% [37.7,41.4]. 200 within-cohort paired resamples of stored predictions; conditional on fixed fits, not refit/selection/temporal uncertainty. It states intervals exclude zero for both Surrogate log-RMSE increases, but §5.4 does not print exact limits for all selected models. Retrieve exact output if available; do not substitute development CV Table 15 intervals or manufacture endpoints. The adopted VEI Step 6 intervals are different. No new matched-oracle paired CIs established.

## 5. Disposition

Accept rev1's layout/bibliography, bounded signed effects and compression. "At most +0.22% raw increase" is correct for Direct, not maximum absolute change (0.39%). Restore v1 bibliography at integration; no author placeholder in final. Use the revised abstract to report both families and qualify the raw VEI path comparison; don't imply one family wins all metrics or equal correction. Keep 2% threshold diagnostic secondary. Condense finite expansion and path sign counts. One common scope paragraph plus local oracle labels. R1/R3/R9 remain blockers alongside final claim/figure trace, actual compiled authoritative source, and Track P for expanded P. No further standalone rewrite. Public note only; no modification of previous reviews, manuscript, protocol or main.