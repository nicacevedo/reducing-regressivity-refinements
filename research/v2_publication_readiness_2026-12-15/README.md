# Historical exact-evaluation-covariance direction diagnostic (W21/W22)

**Status:** executed aggregate arithmetic on already exposed CCAO cohorts; no new fit, prediction array, operational selection, official metric recomputation, or fresh confirmation. Parent 994c47b997de8f438953ad664b6efec360c5c4d8. This diagnostic is a supplement to, not replacement for, the published development-matched comparison or the future same-generator Track P comparison. No protocol change. Use in manuscript only after independent review.

## Inputs
- `research/closure_stage2_execution_2026-12-15/level_slope_transfer.csv`, blob `521e4c9b4a26a6e1e2cff0fe3e5495b5fd85fa51`
- `research/closure_stage2_execution_2026-12-15/shape_polarization.csv`, blob `4b120de4c4ebbf8e5a16949bb11a9a92632d922b`
- `research/canonical_data_map_2026-12-14/v1_table6_recomputation_cohort_moments.csv`, blob `b7707ddaef97db84081b4adf3a035f09f7df93dd`

The calculation uses every 82 positive historical strengths per family/cohort (328 rows) and 4 zero rows. Rerun `node research/v2_publication_readiness_2026-12-15/audit.mjs . > /tmp/matched_direction.json` on a checkout containing these pinned inputs. Same function executed in the tool's ECMAScript environment against retrieved CSV contents; standalone Node CLI not separately run. `results.json` includes every positive configuration and summary. CSV format checked, exact row ID join on evaluation/root/family/config, strength alignment, zero parity, cohort pairing and numerical identities tested; max errors {"maxRiskError":9.71445146547012e-17,"maxShapeError":5.397971566262205e-17,"maxBError":4.440892098500626e-16,"maxMatchError":4.440892098500626e-16}. Not a raw-array reanalysis.

## Mathematical definition

For a fitted direction f and reference f0 on one evaluation cohort, write B=Var(Y), k=Cov(f,Y)>0, W=Var(f), k0=Cov(f0,Y)>0, W0=Var(f0). The positive affine **evaluation oracle** g=E[f]+(k/k0)(f0-E[f0]) has exactly the same evaluation mean and covariance as f. Its centered risk is B-2k+(k/k0)^2 W0; the fitted score's is B-2k+W. The difference is W-(k/k0)^2 W0 = k²(1/A_f-1/A_0), A_f=k²/W. Thus lower matched risk means higher squared positive correlation with Y on that cohort, not necessarily more information than the score or future risk superiority. No new E-fitted policy is proposed. The signed affine-preserving cross-fitted shape gap obeys G(g)=(k/k0)^2 G(f0) because fixed residual operators annihilate 1 and Y. The ratio G(f)/G(g) is the ratio of G(f)/k² to G(f0)/k0²; this is a diagnostic of shape at equal achieved covariance, not the published own-residual-variance normalization or a replacement for it. All audited G values positive; signed cross-fit gaps need not be nonnegative generally. No causal attribution, no guarantee about PRB, VEI, other equity metrics, or operational standards. Same-mean raw MSE difference equals centered MSE difference, but relative RMSE percentages depend on denominator; centered percentage primary here.

## Complete observed grid (descriptive signs, tolerance 1e-12 in absolute risk/gap units)
| Cohort | Family | Lower centered risk | Lower G | Both |
|---|---|---:|---:|---:|
| heldout | Direct | 21/82 | 2/82 | 1/82 |
| heldout | Surrogate | 8/82 | 50/82 | 0/82 |
| forward_2025 | Direct | 47/82 | 42/82 | 30/82 |
| forward_2025 | Surrogate | 24/82 | 75/82 | 18/82 |

These are correlated path points from the same two cohorts; counts are not independent replicates, significance tests or selection rules. Cross-cohort comparisons pair exact historical configuration IDs:
- Direct: lower risk in both cohorts 18/82, lower G in both 1/82, lower both endpoints in both 1/82 (rho 0.1325711365590109).
- Surrogate: lower risk in both cohorts 6/82, lower G in both 50/82, lower both endpoints in both 0/82 (rho none).

## Historically selected settings and one existing strong Surrogate diagnostic
| Cohort | Family | rho | Matched centered RMSE change (%) | Matched raw G change (%) |
|---|---|---:|---:|---:|
| heldout | Direct | 1.677 | 0.122 | 1.20 |
| heldout | Direct | 2.223 | -0.036 | 1.55 |
| heldout | Surrogate | 0.954 | 1.057 | -19.65 |
| heldout | Surrogate | 2.560 | 2.241 | -26.63 |
| heldout | Surrogate | 0.409 | 0.455 | -15.04 |
| forward_2025 | Direct | 1.677 | -0.025 | -2.40 |
| forward_2025 | Direct | 2.223 | -0.029 | -2.38 |
| forward_2025 | Surrogate | 2.560 | 1.733 | -34.67 |
| forward_2025 | Surrogate | 0.409 | 0.424 | -16.25 |
| forward_2025 | Surrogate | 0.954 | 1.015 | -25.80 |

Direct selected settings: tiny changes in matched centered risk (range about -0.04 to +0.12%) and small changes in G, with both endpoints lower than the affine oracle in forward 2025 for both selected settings. Surrogate selected settings: consistent substantial reductions in G at their own achieved covariance, at higher matched centered risk. The stronger historical Surrogate diagnostic rho=2.560 exhibits still larger shape reductions and error costs. Unlike simply comparing raw G to G0, this isolates the relative shape improvement beyond mechanical affine scaling. Differences in relative risk are small and untested for statistical significance; no equivalence or superiority claim. The ordinary score may also be transformed nonlinearly; this audit cannot establish training-time necessity.

**Editorial disposition:** compact matched-oracle columns for four selected settings in a supporting table; one sentence in main text after published Table 17. Optional full-path display in appendix, avoid adding another duplicative main figure. Keep the historical level-convention analysis, finite expansion qualification, PRB mechanism and adopted VEI results as separate evidence. Do not count this as new prospective evidence. Retain exact historical original metrics and the controlling Track P protocol. 
