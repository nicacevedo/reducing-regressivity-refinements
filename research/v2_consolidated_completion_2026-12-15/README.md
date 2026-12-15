# Historical cross-cohort and paired township audit (R36/R37 proposed)

Date 2026-12-15, source branch 07059f9e2c2419b022a0f002da3db0c89da22cbf, after two-parent merge 3f05c6a83df3c26cf5dbf766a5fbde2000efc43c. Executed ECMAScript arithmetic on committed full-precision aggregates; standalone Node CLI not separately run; not a private prediction rerun. Both cohorts exposed. No new fits, selection, data, authorization or protocol amendment.

Inputs: `research/v2_manuscript_assessment_2026-12-15/out/per_config.csv` (4010585968a81e548d2d6627b538478bbfb63f41); `research/v2_manuscript_assessment_2026-12-15/out/township_metrics.csv` (8e430413ae49ea221e34187cdb883ea7bbd195d0). Reproduce: `node audit.mjs /path/to/refinements > /tmp/joint.json`. Match by exact root/family/config_id across cohorts; same strength, different chronological fitted generators. For each level convention require |PRB|<=0.05, median ratio .90–1.10, COD <= respective custom-zero COD +1 pp, and either absolute VEI point<=10 or Step 6 acceptance via interval overlap in both cohorts. Minimize maximum relative log-RMSE increase against the convention-specific custom-zero. No PRD/COD absolute range or local guard imposed; not the Track P policy (native ordinary reference, V selection and E evaluation). No score or threshold changes based on E.

| Family / criterion | Native | Mean oracle | Median oracle |
|---|---:|---:|---:|
| Direct, point | 2.214% (0) | 3.366% (0) | 3.199% (0) |
| Direct, accept | 1.493% (3) | 2.615% (0) | 2.462% (0) |
| Surrogate, point | 6.020% (0) | 4.613% (0) | 4.429% (0) |
| Surrogate, accept | 5.048% (0) | 3.680% (0) | 3.489% (0) |

Parentheses: number of strengths meeting also 2% in BOTH cohorts. Direct native point minimax at 18.4207 (2.214% heldout, 1.642% forward); native acceptance joint minimum at 10.4811 (1.493%, 0.770%). Three native Direct strengths meet the acceptance-based guards under 2%; none for the point criterion, nor under either normalization for acceptance. None meets full absolute COD range. Native/mean/median separate references. Useful as a compact appendix sensitivity; avoid selecting or endorsing these exposed grid points.

## Paired township changes
Compare exactly the same n>=100 townships (37 heldout, 36 forward) by ID and sample count. Median of paired absolute PRB differences, not difference of medians; no uncertainty or independence claim.
| Model | Lower | Median change heldout | Lower | Median change forward |
|---|---:|---:|---:|---:|
| Direct 1.677 | 37/37 | -0.0234 | 36/36 | -0.0198 |
| Direct 2.223 | 36/37 | -0.0301 | 36/36 | -0.0283 |
| Surrogate 0.409 | 35/37 | -0.0140 | 27/36 | -0.0127 |
| Surrogate 0.954 | 32/37 | -0.0213 | 31/36 | -0.0167 |
| Direct 7.906 | 37/37 | -0.0484 | 35/36 | -0.0506 |
| C-posthoc 1.0273 | 37/37 | -0.0213 | 36/36 | -0.0207 |

Direct constrained and historical D1 affine both improve absolute PRB in EVERY included township in both cohorts. Stronger Direct improves 37/37 and 35/36, but increases COD in many townships. The previously claimed local PRB stagnation is too broad. Surrogate Nash has larger sales-weighted mean absolute PRB improvements than Direct constrained (-.04290/-.04194 vs -.02606/-.02568), but less uniformly distributed changes; not a controlled matched-strength comparison. This motivates reporting paired local changes and tails rather than only medians or unweighted shares. These descriptive counts do not establish future local equity or independence across strata.