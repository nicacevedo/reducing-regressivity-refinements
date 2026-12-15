# Fair Property Tax — research extension pilot (December 2026)

Research prototypes, not results from Cook County, ATTOM, or official assessments. The v1 reference is arXiv:2611.27009v1 (November 20, 2026), particularly Sections 3 and 5 and Appendices B/C. No restricted data are included. Public Ames data retrieval failed; all benchmark results here use synthetic data. The initial larger attempt timed out and was replaced by the completed smaller pilot. This is exploratory work, not a preregistered test.

## Reproduce

```bash
python -m pip install -r requirements.txt
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python benchmark.py --out results --seeds 71 93 117 --ntrain 2000 --ndev 1500 --ntest 4000
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python matched.py
OPENBLAS_NUM_THREADS=1 python theory_checks.py
```

`matched.py` and `theory_checks.py` expect the `results/` directory next to the scripts. `manifest.json` records the exact command settings and the main benchmark script hash. `benchmark.py` defaults to a larger pilot than the command above; use the explicit arguments for the supplied results. It checkpoints after each run. The public package contains no original research-model parameters or CCAO implementation. The pilot uses a common custom objective path, centered log labels, 35 trees, 15 leaves, learning rate .08, minimum leaf size 40, lambda_l2 4 in the objective scaled by n, and one thread. Direct rho = strength / training variance; weighted alternatives use standardized prices. Native parity check uses native half-scaled curvature and lambda_l2 2, with boost_from_average=False. The native/custom check is for a single training set/configuration only. All fits and calibrations use only training/development labels; test metrics are computed for evaluation, not used by the selection logic. The exact-matched sensitivity was designed after inspecting the initial pilot and uses the same test samples, not a new confirmatory test.

## Outputs

- `paths.csv`: all 387 candidates (including 9 baselines; 216 positive penalty fits and 162 calibrations); dev/test metrics.
- `selected.csv`: 243 method/target decisions; attained marks feasible selected methods, otherwise baseline fallback. The baseline row is not a correction policy and therefore has attained=false. Targets are minimum 10%, 25%, 50% reductions in absolute development beta with nonpositive beta. Among feasible candidates, select minimum development log RMSE. No accuracy ceiling is imposed. Means include fallbacks. Targets are thresholds, not exact matches.
- `summary.csv`: means by regime, target, method; no inferential claim.
- `latent.csv`, `latent_summary.csv`: identical observed Y with alternative known latent V; q=0 and 1 in all regimes, q=.5 in Gaussian regimes only. Conditional Gaussian decomposition is observationally equivalent by construction. Latent labels are never used to fit/select models. Latent covariance is one diagnostic, not proof of genuine equity.
- `exact_matched_affine.csv`, `exact_matched_summary.csv`: 36 comparisons at selected 25% minimum target, affine map recalibrated to precisely match achieved development beta of each training method; same test data, exploratory sensitivity. Both preserve the baseline validation mean for the affine map; training methods need not have equal valuation levels. Dollar-scale metrics use direct exponentiation without common-scale calibration. Hence price loss ordering is convention-dependent. No joint hyperparameter retuning; grid is coarse and DGPs intentionally simplified.
- `theory_checks.json`: deterministic finite-support checks, Monte Carlo corroboration of observational equivalence/risk formulas and numerical minimax checks. Algebra/proofs are in `research_notes.md`.

## Limitations

The three regimes (homoskedastic Gaussian, heteroskedastic Gaussian, conditional skewness) and three independent seeds per regime are illustrative and not representative of CCAO. Baseline log slope around -0.43 to -0.47 and price R² around 0.45–0.47 are substantially more challenging than the published CCAO baseline. No temporal drift, sold/unsold selection, assessor covariates, licensed records, official IAAO compliance testing, or spatial dependence are modeled. PRB/VEI follow v1's proxy definitions and 10-bin VEI for these sample sizes. A limited set of weighting methods and a monotone piecewise-linear postprocessor are included; Candogan–Han–Lu and population OCR are not implemented here. Additional data/feature/tuning comparisons and sensitivity are required before claims about real valuation or method superiority.
