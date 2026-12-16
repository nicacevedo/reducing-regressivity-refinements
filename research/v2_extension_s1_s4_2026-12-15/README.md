# v2 extension S1–S4 (W11/W12), run `ext-20261215`

**Status.** Post-outcome-motivated retrospective extension of Track P run `p1-20261215`. It was frozen before any new E computation: [freeze record](../../docs/V2_EXTENSION_FREEZE_2026-12-15.md), `addendum_frozen.json` (sha256 `90898419…b992`).

- The original protocol (`48bb27dc…8543`) and the A1 primary analysis are unchanged.
- All cohorts were previously exposed; this is not fresh confirmation.
- **Results are unpublished.** Aggregates live under `out/run=ext*`, which is git-excluded via `.git/info/exclude`. Private artifacts are under `$PRIV_ROOT/run=ext-20261215/`.

## Scientific questions

| Part | Question |
|---|---|
| S1a | Do the originally selected corrective scores retain an advantage when they receive the same flexible calibration as the native score? Cells: native, custom-zero, selected Direct, selected Surrogate × affine/flexible. |
| S1b | Does any archived training strength give a better accuracy–equity tradeoff after symmetric calibration? Covers all 18 core scores; descriptive frontier. |
| S2 | Objective controls against custom-zero, calibration gains G_j and interactions G_S − G_Z, G_D − G_Z, with one shared resample per replicate for all eight cells. |
| S3 | Operational frontier relative to native and to the M mean shift: guard scorecard, map diagnostics, and a pre-declared V-only reselection with an RMSE cap at 1.02 × the mean shift. |
| S4 | Does a level trend fitted on M+V native residuals (no external index) explain the stale level on E? Two conventions: sale-month forecast and fixed date. |

**Focal estimand** (not a replacement for A1): in the held-out origin, seed 2025, the E log-MSE of the V-selected flexible Surrogate (ρ = 0.1) minus that of the V-selected flexible custom-zero. Inference uses a paired PIN 95% interval, plus the relative-RMSE 90% interval against ±0.5%.

## Stages and commands

All stages run on Slurm through `ext_job.sbatch`:

- rocky8 nodes only;
- slow nodes excluded;
- numeric environment pinned as in Track P;
- two replicas for the bank stages, where the first writer publishes atomically.

```bash
PRIV=$HOME/orcd/scratch/track_p_2026-12-15; AGG=$PWD/out; ORIG=$HOME/RA/soft-vertical-equity-constrained-mass-appraissal
# tests (login node, synthetic, seconds)
OMP_NUM_THREADS=1 ~/.conda/envs/fairness_env/bin/python3 -I tests/test_ext.py
~/.conda/envs/fairness_env/bin/python3 -I theory_checks.py
# S1 selection (C/M/V only) and evaluation, per bank
sbatch --export=ALL,STAGE=s1_select,ORIGIN=heldout_primary,SEED=2025,PRIV_ROOT=$PRIV,AGG_OUT=$AGG ext_job.sbatch
sbatch --export=ALL,STAGE=s1_evaluate,ORIGIN=heldout_primary,SEED=2025,PRIV_ROOT=$PRIV,AGG_OUT=$AGG ext_job.sbatch
# S3 (all banks), S4 fit (pre-E, sealed) and evaluate
sbatch --export=ALL,STAGE=s3,PRIV_ROOT=$PRIV,AGG_OUT=$AGG ext_job.sbatch
sbatch --mem=16G --export=ALL,STAGE=s4_fit,ORIG_ROOT=$ORIG,PRIV_ROOT=$PRIV,AGG_OUT=$AGG ext_job.sbatch
sbatch --mem=16G --export=ALL,STAGE=s4_evaluate,ORIG_ROOT=$ORIG,PRIV_ROOT=$PRIV,AGG_OUT=$AGG ext_job.sbatch
# cross-bank S1/S2 aggregates and figures (reads JSON only)
~/.conda/envs/fairness_env/bin/python3 -I s1_summarize.py --priv-root $PRIV --agg-out $AGG
```

## Gates (stop conditions)

- **S1 selection.** Seals only if all of the following hold. A failing bank is quarantined as `*.GATE_FAILED`.
  - The p1 bank verifies against its sealed selection: identity, code, and per-task development content.
  - The native C/M slopes equal p1 bitwise.
  - All 26 native map specs are byte-identical to p1 `maps.json`, and every native-map V metric matches p1.
  - Every affine reference (the rematch of each raw source) reproduces the p1 V metrics and post-map exactly.
  - The native S1 selection equals the p1 A3 reference.
- **S1 evaluation.**
  - The S1 seal and all hashes verify, and the frozen maps reproduce the M rematch and V metrics.
  - The E metrics of N_a, N_f, Z_a, D_a and S_a equal the p1 E metrics.
  - **Mandatory parity:** given A1's original seed, the shared-draw routine must reproduce the p1 A1 PIN interval exactly (point, 90%/95% endpoints, p-value, six metrics).
- **S4.**
  - Fit stage: development sale dates must lie in their blocks' half-open intervals; the mean shift equals p1 `mean_only`; the schedule is sealed before E.
  - Evaluate stage: the extract-derived E sale months must equal the sealed `sale_month`.
- **E isolation.** The S1 and S4 fit stages never reference the sealed E artifacts (static test).
  - `tp_select.load_dev` reads each full `predictions.parquet` but drops the E rows before any value is used. Only the key/block order digest touches E keys.
  - The frozen E-mutation gate was run post hoc with `tests/e_mutation_check.py` (see Independent audit).

## Deviations and incidents (recorded, not hidden)

- **Pilot S1 selection.**
  - The first submission landed on known-slow node2621; it was cancelled and resubmitted with `--exclude`.
  - The second failed on a key-lookup bug (`post` lives in `maps.json`) before writing anything.
  - Both happened pre-E.
- **Pilot S1 evaluation (held-out, 2025).** It ran with the parity gate silently skipped: p1 records A1 as `estimated`, while the gate accepted only `planned`. The output was quarantined unread, under `quarantine/s1_evaluation_heldout_primary_2025_parity_gate_not_run` and `out/.../quarantine/`. The gate was made mandatory and all banks were evaluated again.
- **S4 fit.** The first submission failed on the same `post` lookup bug, before sealing and pre-E.
- **Redundant replicas.** Pending replica-B selection jobs were cancelled once all nine selections had sealed.

## Reused code

- **Track P modules, imported read-only and unmodified:** `tp_core`, `tp_select`, `tp_evaluate.contrast_seed`, `tp_freeze`, `tp_data` and the helpers.
- **Shared-draw routine:** adapted from the private reference scaffold `shared_draw_reference.py` (sha256 `e55c0b23…`). It uses the draw algorithm of `tp_core.paired_cluster_ext`.

## Independent audit (2026-12-15)

A separate agent reviewed the code against the addendum, without being given the lead's conclusions.

**Independently recomputed, exact match:** for held-out 2025, from the sealed artifacts using its own map-application code:
- all 18 per-source selections;
- the focal point estimates and their PIN, township and month intervals;
- the shared-draw seeds and all 999 draw hashes per cluster.

**Findings:**
1. **E-mutation gate.** The frozen gate (`S1.reproduction_gates.e_isolation`) had been implemented only as a static scan. It was then run post hoc as `tests/e_mutation_check.py` on all 9 banks, mutating every E prediction value and permuting and shifting the E labels; the result is recorded below. It is a deviation in timing: the test ran after evaluation, not before sealing.
   - **Result:** 9/9 banks gave candidate ledger, maps, selection and QC byte-identical to the sealed selection (run-identity fields excluded), after mutating every E prediction value (843,304 values in the held-out 2025 bank) and permuting and shifting the E labels.
2. **S3 map-diagnostic grid.** The grid spans the C∪E native score range, not C∪V∪E as frozen. The same check found 0–5 V sales per bank outside that grid, by at most a few thousandths of a log unit. This is immaterial to the descriptive diagnostic, and it is not recomputed, so the frozen S3 output is not overwritten.
3. **Note.** In held-out 2025 the selected `hinge|free|k=5|lam=0` maps for custom-zero and Surrogate are identical to their monotone variants. The constraint does not bind, and the tie is broken by id.

Not independently checked: other banks beyond QC flags, VEI/PRB/COD intervals, isotonic/LightGBM maps, and the S4 trend.
