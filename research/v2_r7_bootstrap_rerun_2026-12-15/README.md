# Corrected-R7 rerun of the paired PIN-cluster bootstrap (W01/W21, 2026-12-15)

**Status: executed. Retrospective and exploratory, on inspected cohorts. No refits, no new selection.**

## Question

The legacy bootstrap (`../v2_manuscript_assessment_2026-12-15/township_and_bootstrap.py`, sha256 `a0ad5c73…7d93105`, job 33143959) set VEI extreme-group sizes with `array_split` sizes: lowest ⌈n/10⌉, highest ⌊n/10⌋. The approved R7 rule (`research/closure_stage2_2026-12-15/vei_approved.py::group_counts`) gives a highest group of n − ⌊(9n+1)/10⌋. The lowest groups always agree. The highest group is one sale larger under R7 whenever n mod 10 ∈ {2,…,9}.

Both full cohorts have n mod 10 ∈ {0, 1} (38,290 and 26,641 sales), so the full-sample VEI estimates were already exact. PIN-cluster replicates have variable n, so about 80% of replicate VEI values used the wrong estimator. This rerun measures whether that changes any reported interval.

## What changed

`township_and_bootstrap_r7.py` is a versioned copy of the legacy script; the original file is untouched. Only the VEI point estimator changed:

- group counts come from the canonical `vei_approved.group_counts(n, "R7")`;
- every chunk runs three in-run parity checks against the full `vei_approved.vei(...)["point"]`, at replicate sizes with n mod 10 ≥ 2, i.e. the sizes where the two rules differ. The run fails if a check fails.

Everything else is identical: seeds `np.random.default_rng([20261215, rep, cohort_index])`, the paired PIN draws, the pairs, the metrics, and the per-replicate refit of the evaluation-moment oracle. `summarize_boot.py` is a byte-identical copy (sha256 `be0172de…f3ec`).

## Execution

```
OR=~/RA/soft-vertical-equity-constrained-mass-appraissal
PM=~/orcd/scratch/regressivity_checks_20261214/private_lineage
# replicas A (ou_sloan_batch, job 33157208), B (mit_normal/mit_preemptable, 33157209), C (sched_mit_sloan_batch, 33157574)
sbatch --array=0-39 --partition=... boot_r7.sbatch {A|B|C}
python3 -I summarize_boot.py ~/orcd/scratch/v2_r7_rerun_2026-12-15/A/boot out/pin_cluster_bootstrap_r7.csv
python3 -I compare_legacy.py ~/orcd/scratch/v2_assess_2026-12-15/boot ~/orcd/scratch/v2_r7_rerun_2026-12-15/A/boot [REPLICA_DIR]
```

- Environment: `~/.conda/envs/fairness_env` (numpy 1.26.4, pandas 2.3.1), single thread.
- Inputs: frozen arrays and the private stable map, read-only. No row-level data is written to Git.
- Repo HEAD at launch: `ed87f0a`.

## Results (`out/compare_legacy_*.json`, `out/pin_cluster_bootstrap_r7.csv`)

| Check | Held-out | 2025 |
|---|---|---|
| Replicates, unique IDs 0..998 | 999 | 999 |
| Full-sample VEI change | 0 exactly | 0 exactly |
| Replicates with any VEI change | 84.1% | 85.3% |
| Max / median replicate VEI change (pp) | 0.106 / 0.0033 | 0.109 / 0.0057 |
| Max non-VEI cell change | 2.1e-14 (floating point, not bit-identical) | 2.1e-14 |
| Replica A vs B (mit_preemptable) / A vs C (sched_mit_sloan_batch), all columns | 1.3e-13 / 1.1e-13 | 1.0e-13 / 1.0e-13 |

Summary level, all 56 VEI rows:

- max change in a 90% bound: 0.029 pp;
- max change in a 95% bound: 0.042 pp;
- point estimates unchanged;
- 0 interval-excludes-zero flips at 90% and 0 at 95%;
- non-VEI summaries change by at most 1e-14, with 0 flips;
- three replicas on different partitions and CPU types agree to about 1e-13. They are not byte-identical, because floating-point summation order differs across hardware.

**Conclusion.** The estimator defect was real: about 84% of replicates used non-R7 extreme groups. Its effect on every reported VEI interval is at most 0.04 pp, and no inferential statement changes. `out/pin_cluster_bootstrap_r7.csv` supersedes `../v2_manuscript_assessment_2026-12-15/out/pin_cluster_bootstrap.csv` for VEI rows. The legacy file is retained unchanged as a historical artifact with legacy grouping. The paired VEI intervals that the 2026-12-15 consolidated delivery withheld can now be reported from the R7 file.

These intervals still condition on the fitted models, the fixed development map and the retrospectively chosen configurations (Direct 7.906 is ex post). They do not include fitting or selection uncertainty.
