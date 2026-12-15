# Review evidence for the CCAO v2 research closure package (2026-12-14)

**Status: executed verification of external proposals.** Prediction-only, on the canonical frozen CCAO arrays; no model fits; all cohorts previously inspected (exploratory only). The package itself (zip sha256 `f70f09f29d7e647d7a928c6cef83e2f98ba31285059c3d3f5c611e17d22f2c42`) is **not** committed here. Review text: [docs/reviews/2026-12-14_review_of_closure_proposals.md](../../docs/reviews/2026-12-14_review_of_closure_proposals.md).

## Questions

1. Do the package's test suites pass in the original project's environment?
2. Does its independent O(n log n) distance correlation reproduce the canonical path table (closing the dCor gap left by `canonical_data_map_2026-12-14`)?
3. Does its exact PRB proxy decomposition (N8) close on real data, and what drives PRB beyond the linear term?
4. How should the failure of β = −MSE/Var(Y) (R03) be attributed?
5. Does the affine amplification law (N1) hold for the b = 1.07 map under the canonical ΔNL folds, and does constant spline extrapolation explain the residual?
6. How much of the Direct (and Surrogate) change in the nonlinear gap G along the frozen paths does the affine law explain?

## Inputs

- Package code: `shape_transfer.py` and `distance_audit.py` from the zip, used unmodified (internal SHA256SUMS verified).
- Canonical arrays, path table and helpers: as in [canonical_data_map_2026-12-14](../canonical_data_map_2026-12-14/README.md) (path table sha256 `d5b0fcfc…`).
- Environment: Python 3.9.19, numpy 1.26.4, scipy 1.13.1, scikit-learn 1.6.1, numba 0.60.0.

## Commands

```
# package tests, run from a copy of the package directory
python3 test_shape_transfer.py package_test_shape_transfer_rerun.json
python3 test_distance_audit.py package_test_distance_audit_rerun.json
# Slurm array 0-18 (tasks 0-17: dCor per path root x block; 18: mechanism audits)
python3 -I audit_closure_claims.py ORIGINAL_PROJECT_ROOT PACKAGE_CODE_DIR \
        research/canonical_data_map_2026-12-14 $SLURM_ARRAY_TASK_ID OUT
```

A redundant copy (one 20-CPU job running all 19 tasks) reproduced every output to ≤ 1.6e-13. Deterministic; no seeds.

## Outputs (aggregate only)

`dcor_recomputation.csv` (1,508 rows), `prb_decomposition.csv`, `beta_decomposition.csv`, `affine_law_estimator.csv`, `path_vs_affine_law.csv`, `package_test_*_rerun.json`.

## Results

1. **Tests pass.** `test_shape_transfer.py` passes 413/413 and `test_distance_audit.py` passes 72/72 (max error 1.1e-14) in the original project's environment.
2. **dCor:** 1,508/1,508 path-table values (168 configs × 9 blocks, held-out/2025 baselines excluded) reproduce to ≤ 1.1e-11 absolute. With this, every metric in the canonical path table has now been recomputed independently except ΔNL's estimator choice, which follows the published spec.
3. **PRB decomposition.** The exact decomposition reproduces PRB in 12/12 cases, and the first-order approximation misses by 0.031–0.037. The exponential-ratio remainder Cov(R₁, log V) is −0.020 to −0.024 in the numerator, almost constant across methods. At the quadratic map (held-out) and Surrogate ρ = 2.56 (held-out), the linear term is positive; the residual negative PRB there comes entirely from ratio convexity and tails.
4. **β decomposition** (β = −MSE/B + mean(e)²/B + Cov(e,f)/B):
   - Held-out ρ = 0: −0.1697 + 0.0068 + 0.0155 = −0.1474.
   - 2025 ρ = 0: −0.1550 + 0.0022 − 0.0085 = −0.1612.
   - **The orthogonality term dominates the mean term in both cohorts, and has opposite signs in the two.** This corrects the attribution in canonical_data_map R13.
5. **Affine law.** On canonical folds, the historical estimator gives G(1.07 map) − 1.07²·G(ρ0) = 2.95e-7 (held-out) and 3.65e-7 (2025). These equal the package's exact finite-operator prediction. With linear extrapolation or an explicit affine term, the discrepancy is ~1e-18.
6. **Path vs. affine law.** b_eff = (1 + β_test)/(1 + β₀,test) is a realized-slope proxy, not a development match.
   - **Direct, held-out:** G grows more than b_eff² predicts: 1.070 vs 1.058 at ρ = 1.677, and 1.286 vs 1.166 at ρ = 100.
   - **Direct, 2025:** mixed (1.036 vs 1.061 at ρ = 1.677; 1.201 vs 1.169 at ρ = 100).
   - **Surrogate:** G falls below baseline for ρ ≈ 0.1–9 (minimum 0.87× held-out, 0.77× 2025). It exceeds baseline from ρ ≈ 28 upward.

## Limitations

- b_eff uses test-cohort slopes, so (6) is descriptive, not a matched comparison.
- All cohorts were inspected.
- The package's mathematics was checked by hand, not formally proof-reviewed.
- Literature checks covered existence and v1 bibliography only, not full texts.
