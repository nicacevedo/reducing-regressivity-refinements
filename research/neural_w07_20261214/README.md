# W07 — Neural covariance objectives, 2026-12-14

**Status:** executed synthetic pilot, not CCAO or independent prospective validation. Builds on the prior minibatch arithmetic diagnostic. Issue #5 remains open for retuned, compute-matched, real-data and CCAO studies.

## Reproduction
Use Python 3.13.5, numpy 2.3.5, torch 2.10.0+cpu and pandas 2.2.3 (CPU). From this directory:
```bash
python benchmark.py --out run_new
python gradient_diagnostic.py gradient_diagnostic.csv
python mixed_checks.py > mixed_verification.json
python summarize.py run_new
```
The benchmark uses three data-generating regimes and three seeds; independent 2048/1536/4096 splits. A 6-32-tanh-32-tanh-1 MLP, Adam .005, 400 updates, identical initializations and paired batch draws within seed. Standardize X and Y with training statistics; freeze centered training outcome. Strengths 4 and 32 are dimensionless (original rho=standardized rho/Var(log Y)). Batch 32/128/512 draws are independent simple random samples without replacement at each update. Full-data ordinary, exact Direct, explicit Surrogate, deterministic expected minibatch mixture and ordinary minibatch controls. The mixture is evaluated on the full sample using gamma=(n-b)/(b(n-1)); it is NOT itself minibatch training. U-statistic targets exact finite-sample C². No dropout or batch-dependent layers. Synthetic generator follows stage1 functional form with new seeds.

## Results
234 main fits, 468 matched evaluation rows, 54 diagnostic rows; 6 additional full-data Direct refits for the 36 gradient diagnostic rows (3 regimes × 2 strengths × 3 batches × 2 estimators, 256 paired draws per configuration = 4,608 batch draws). Full-batch baseline and all candidate predictions matched to common development mean and 25/50% reduction of the full-batch ordinary development residual slope. The secondary analysis selects ordinary directions among four configurations and corrected directions within each family on development matched RMSE only; no test outcomes used for selection. This secondary comparison is exploratory and search counts differ by family. Max target matching error 4.996e-16.

At rho=32 the deterministic mixture for b=32 has mean test slope -0.05688 vs -0.04252 for full Direct, with slightly lower log-RMSE (.43190 vs .43340). Raw minibatch b=32 is less stable: naive RMSE .53143, unbiased .54615; average signed slope for unbiased -0.00035 but mean absolute slope .02855, 4/9 progressive. See results/signed_absolute_summary.csv. Comparisons at fixed rho are not matched-correction results. Fixed updates do not equalize observations processed or wall-clock compute across b. No claim of global optimality.

Development-selected family comparisons versus best ordinary + affine (18 target/run pairs, only nine runs): Direct -0.174%, deterministic mixture -0.241%, naive -0.322%, unbiased -0.330%, Surrogate +11.134% test log-RMSE; wins 12,12,14,14,0. The ordinary control chooses b=128 in 6 and b=512 in 12 target/run pairs. The 5–6% apparent advantage of Direct over the full-batch baseline almost vanishes against this stronger ordinary reference. Only two relatively strong penalty values were considered; especially Surrogate requires a broader development-tuned grid. No broad superiority claim. Mean signed slope, mean absolute slope and progressive count must be separate.

At full Direct reference fits, exact naive-gradient bias norm divided by MC RMS around its expectation ranges .00278–.14040 across 18 configurations (mean .03498). The extra objective value can dominate near neutrality while gradient variability dominates gradient bias at the sampled fitted parameters. This is conditional on six refitted networks, not a statement about every training step. U-statistic gradient is unbiased at fixed parameters but does not guarantee a better finite-budget Adam trajectory. Full-data mixed-objective effects are separable from stochastic optimizer effects.

## Verification
Exhaustive subset enumeration checked expected loss and gradient against exact expressions (max error 8.882e-16). 200 randomized finite-support normal-equation comparisons max error 1.776e-15. Ten limiting examples verified at rho=1e8. Two-pass exact-gradient test (unequal final chunk) max absolute error 8.882e-16. See THEORY.md and mixed_checks.py. No independent proof review or reproduction by another researcher. The estimator identity assumes the fixed global mean and pointwise predictor, not batch-normalization or a batch-recentered target.

## Provenance
All four Python sources were executed locally and transferred as exact text (verify benchmark SHA-256 against results/manifest.json). Aggregate CSVs are rounded to nine significant digits by the summary script, not raw prediction records. Full raw per-run results, 468 matched rows, 54 diagnostic rows, 36 gradient rows, and seed-level selection table are available in the downloadable research archive from this turn, not all transferred to GitHub. Regenerate them with the commands above; timing is environment-dependent. No restricted data. Do not overwrite this historical run; choose a new directory.

## Next gate
Separate optimizer seed from dataset seed; broader development tuning, matched sample/compute budgets, evaluate full/chunked gradient or variance-reduced estimator, include low/mid penalty strengths and real chronological valuation cohorts. Compare with closest correlation-loss literature, including B2P-Corr. Add one implementation warning and optional mixed-objective characterization to E17 after coauthor/priority review; do not claim new institutional results. Keep neural research in appendix or separate work unless the actual CCAO workflow establishes incremental value.
