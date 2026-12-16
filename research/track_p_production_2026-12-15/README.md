# Track P production pipeline (2026-12-15)

**Status (updated 2026-12-15, lead).**

- Implemented and tested: 8/8 synthetic test groups, 338 checks. The count grew after the lead review added Holm for A2–A5, the exposure-informed label and the B1core companion.
- **Technical smokes:** passed end to end through the real Slurm wrappers. Outputs are labelled **not for analysis** and committed under `out/run=smoke-*`.
- **Lead and independent code review:** no blockers. The fixes are applied.
- **Substantive run `p1-20261215`:**
  - The pilot (heldout_primary, seed 2025) passed the R9 QC gate.
  - All 9 origin × seed banks were then launched, as the freeze authorizes. Round 1 left 8 banks incomplete for technical reasons (see "Production round 2"), and they were resubmitted with fixed wrappers.
  - **Complete (2026-12-15, 20:11).** All 9 banks are fitted, selected, sealed and evaluated.
    - Every bank passed every R9 QC gate, and no selection read E before sealing.
    - All 217 candidates per bank were scored on E, with no failed candidate and no bootstrap conflict file.
    - The 198 verification-replica fits all match their published fits on predictions, data, alignment, config and features (`code_sha256` differs only where noted below).
    - Round 2 had 0 failed jobs: 132 + 132 fits, 8 selects, 8 prepares, 120 bootstrap tasks and 8 gathers.
    - Cross-bank aggregates are in `out/run=p1-20261215/summary/` (git-excluded).
- **Results are unpublished.** Substantive aggregates under `out/run=p*` are git-excluded until a publication decision.
- `tp_summarize.py OUT RUN PROTOCOL` writes cross-bank aggregate tables to `out/run=<id>/summary/`.
- All origins were previously exposed, so this is retrospective, not confirmatory.
- **Queue limits.** Fits use 1 CPU and 6G each.
  - Two replicas are run where the QoS per-user submit limits allow. These limits are ou_sloan_batch 128, mit_preemptable 256 and mit_normal 448 queued jobs, mit_normal at most 96 running CPUs, and 500 queued jobs per association.
  - The bootstrap array bundles 3 plan jobs per task (`BOOT_BUNDLE`).
  - `PART_A`, `PART_B`, `PART_EVAL` and `REPLICAS` route banks to partitions with headroom. `FIT_ARRAY` refits a subset of tasks, `EXCLUDE_NODES` skips degraded nodes, and stage `chain` runs select → gather for a bank whose fits exist.
  - All jobs run on `--constraint=rocky8` nodes only.
- **Do not edit any `tp_*.py` or `helpers/*.py` while fits are running.** `code_sha256` hashes all of them, so a mid-run edit gives one bank mixed code hashes, and `tp_select` correctly refuses such a bank. README, sbatch and submit-script edits do not change the hash.

## Scientific question

Track P is a controlled same-generator comparison, run per origin and seed under the frozen protocol `protocol_frozen.json` (sha256 `48bb27dc…8543`, the author-approved freeze; see `docs/TRACK_P_FREEZE_2026-12-15.md`).

It asks whether retraining with a covariance objective beats post-hoc correction of the native score at a matched target:

- The retraining arms are Direct and Surrogate (custom-zero is the control).
- The post-hoc corrections are affine, score maps, isotonic, weighted isotonic, and residual learners.
- The matched target is the slope target (1−r)·β_native,M. Accuracy, shape and operational metrics are compared on E.

The stages in brief:

1. Every generator is fit on T only and scores every block.
2. Maps are fit on C only, with a C-only target.
3. The exact positive affine rematch is fit on M.
4. Selection happens on V.
5. E is opened only after the selection artifacts are sealed.

## Architecture

| Stage | Code / wrapper | Reads | Writes (private, `$PRIV=$HOME/orcd/scratch/track_p_2026-12-15`) |
|---|---|---|---|
| 1 fit (22-task array, 2 replicas) | `tp_fit.py`, `tp_fit.sbatch` | canonical loader (ORIG_ROOT) | `run=<id>/origin=<o>/seed=<s>/task=<tt>/{predictions.parquet (stable_key, block, y_pred_log), meta.json[, labels_dev.parquet]}`; task 0 also writes `run=<id>/sealed_E/origin=<o>/labels_E.parquet` (stable_key, y_true_log, meta_pin, meta_township_code, sale_month) once |
| 2 select | `tp_select.py`, `tp_select.sbatch` | 22 metas, predictions (E rows dropped right after the lineage check), `labels_dev.parquet`, predictors by key (no price column) | `run=<id>/selection/origin=<o>/seed=<s>/{candidate_ledger,maps,qc_R9,selection,SEALED}.json` |
| 3a evaluate prepare | `tp_evaluate.py prepare` | sealed selection + aggregate SEALED anchor, then sealed E | `evaluation/.../prepared/{e_metrics.json, boot_plan.json, boot_inputs.npz, PREPARED.json}` |
| 3b bootstrap (array 0–41) | `tp_evaluate.py boot` | prepared/ | `evaluation/.../boot/job=NNN.json` |
| 3c gather | `tp_evaluate.py gather` | prepared/, boot/ | `evaluation/.../final/{contrasts,eval_summary,EVAL_DONE}.json` |

The fit and select stages, in more detail:

- **Gate.** `tp_freeze.py` holds the shared gates:
  - exact protocol schema, plus a sha256 pin of the frozen file;
  - mode (substantive or technical_smoke) and run_id rules;
  - private-path guard (realpath before any chdir; refuses paths inside any Git work tree or `/tmp`);
  - hashing, plus no-clobber atomic writes.
- **Core.** `tp_core.py` builds candidates, rematches, computes V and E metrics, runs selection through `closure.select_v`, and runs the bootstrap.
- **ORIG_ROOT access.** `tp_data.py` is the only code that reads ORIG_ROOT.
- **Copied helpers.** `helpers/` holds byte-identical copies of the reviewed helpers (sha256 in the table below): `score_maps.py`, `track_p.py`, `vei_approved.py`, `mechanism.py` (from `closure_stage2_2026-12-15`), `closure.py` (from `v2_finish_2026-12-15`), and `delta_nl_and_quadratic_check.py` (from `canonical_data_map_2026-12-14`). The originals are untouched.
- **Candidates (217 per run/origin/seed):**
  - native, mean_only;
  - for each of tasks 1–21: native, level (M mean) and rematched forms;
  - C maps, each in raw (C-target) and M-rematched form: quadratic and hinge (λ ∈ {0,1,10,100}, knots {5,9}, monotone and unconstrained), isotonic, weighted isotonic at every Surrogate ρ, `resid_score` and `resid_features`;
  - affine;
  - both target fractions, r ∈ {0.25, 0.5}.
- **Candidate IDs** are exact (task index and `repr(ρ)`). Any fit or rematch failure becomes a failed ledger row; it never aborts the run.
- **Analysis A**, per r × τ ∈ {0.02, 0.01}:
  - Only M-rematched forms are eligible. Strong Direct is excluded.
  - The slope guard is measured against the affine candidate's realized V slope.
  - `target_transfer_failed` is recorded.
  - An empty family is recorded as infeasible, with affine reported separately as a reference.
- **Analysis B**, per r and pooled over both fractions:
  - Guards: |PRB| ≤ 0.05, |VEI| ≤ 10, RMSE ≤ 1.02 × native, median ratio in [0.9, 1.1], COD ≤ native + 1.
  - Ranking: V RMSE, then displacement, then complexity, then id.
  - If nothing is feasible, the native fallback is reported as V-infeasible.
- Contrasts at r = 0.25, τ = 0.02:

| Contrast | Candidate | Reference |
|---|---|---|
| A1 | Surrogate | affine |
| A2 | Direct | affine |
| A3 | Surrogate | best V-RMSE among selected quad/hinge/isotonic/resid_score |
| A4 | Surrogate | resid_features |
| A5 | resid_features | resid_score |
| A6 | rematched Surrogate, each ρ | weighted isotonic at the same ρ (Holm across ρ) |
| B1 | operational B selection | native |

- Bootstrap settings: 999 paired cluster replicates; clusters are PIN (primary), township and sale month; approved R7 VEI in every replicate; 90% and 95% intervals; equivalence classification at the ±0.5% relative-RMSE margin.

## Resource settings (lead guidance applied)

| Job | CPUs | Mem | Walltime | Partitions | Measured in smoke |
|---|---|---|---|---|---|
| fit replica A, 22 tasks | 1 | 6G | 2:00:00 (round 2) | ou_sloan_batch, mit_normal (rocky8; was sched_mit_sloan_batch in round 1) | 20–53 s per task, MaxRSS ≈ 2.8 GB (20 trees) |
| fit replica B, 22 tasks | 1 | 6G | 2:00:00 (round 2) | mit_preemptable (`--requeue`; rocky8) | same |
| select | 1 | 6G | 1:00:00 | `PART_EVAL` per bank (mit_normal or mit_preemptable) | 38 s, 1.3 GB |
| evaluate prepare | 1 | 6G | 1:00:00 | `PART_EVAL` | 56 s, 1.6 GB |
| bootstrap array 0–14 (3 plan jobs per task) | 1 | 2G | 1:00:00 | `PART_EVAL` | 20–44 s per task, ≈ 130 MB |
| gather | 1 | 2G | 1:00:00 | `PART_EVAL` | seconds |

How the jobs are chained:

- Select has an OR dependency: it starts when either fit replica array fully succeeds (`afterok:A?afterok:B`), and `tp_select` itself refuses an incomplete bank.
- The slower replica keeps running as a hash-verification replica:
  - The first writer publishes, by atomic rename.
  - The second writer never modifies the published task. It writes `seed=<s>/redundant_checks/task=<tt>_job=<id>.json` with the hash comparison.
- Bootstrap tasks take under 1 minute each, so no replicate chunking was needed. The lead's threshold was 10 minutes.
- Full-tree fit time is extrapolated at about 6–12 minutes per task: 994 instead of 20 trees, plus three predictions. Check `sacct -j <id> --format=JobID,Elapsed,MaxRSS` after the pilot and right-size `--mem` for later banks.

## Exact commands

```bash
cd research/track_p_production_2026-12-15
# tests (login node, synthetic, ~6 s)
OMP_NUM_THREADS=1 ~/.conda/envs/fairness_env/bin/python3 -I tests/test_tp.py
# technical smoke, full chain (fits A+B -> select -> prepare -> boot array -> gather)
TECHNICAL_SMOKE=1 ./submit_bank.sh heldout_primary 2025 smoke-$(date +%Y%m%d%H%M) all
# substantive pilot, fits only (what was launched)
./submit_bank.sh heldout_primary 2025 p1-20261215 fit
# later, after lead review: select/evaluate of an existing bank, or full chains for other banks
TP_ALLOW_SUBSTANTIVE_EVAL=1 ./submit_bank.sh <origin> <seed> <run_id> all
```

For an already-complete fit bank, submit `tp_select.sbatch` without a dependency (same `--export` list as in `submit_bank.sh`). Then submit `tp_evaluate.sbatch` with `EVAL_STEP=prepare`, then `EVAL_STEP=boot` (`--array=0-41`), then `EVAL_STEP=gather`.

Supporting scripts:

- `tp_mutcheck.py` is the E-isolation check on a real bank.
- `tp_failclosed_demo.sbatch` runs the fail-closed demonstrations on copies of a smoke run.

## Hashes (smoke-202612151751; the pilot uses the same code)

| Item | sha256 |
|---|---|
| protocol_frozen.json | `48bb27dcca0f7e25406f899fe2b100a3c514c623dfc01df1838e15aa9d4c8543` |
| code (tp_*.py + helpers) | `86fa7f82e3efb501d85843b293233429f46e4605ab99e798036e9eb197fca79f` |
| training_data.parquet | `b1fc00b514041af5aa7135d85ed59a028afe40569bba1014c4dcf3ad2f3a7b51` |
| feature list (95 predictors + 23 categorical) | `59956eca06baa83b4f3f6cebe5ea7fe5b9caedd891d2e8b2405298693d7e3224` |
| config (smoke, 20 trees, seed 2025) | `492d25a978e44d94c18d5009bf73965ed3bffe4d7a78238af995eead0389a4af` |
| alignment (heldout_primary; keys, dates, y) | `ed037d400e12c0cfbee8f76f87d26ad1c004f9d50637ad9b32fe35a77bfbe34e` |
| ORIG_ROOT git HEAD | `c84c84c73bcd7ffc7dc67f7de16547fa78578a1d` (frozen LightGBM params hash `8f0f2acd…`) |
| helpers | closure `ce905294…`, delta_nl `d6c20737…`, mechanism `bc6935fd…`, score_maps `bed56b8d…`, track_p `5c595aa9…`, vei_approved `e1226a3a…` (identical to originals) |

Environment: Python 3.9.19, numpy 1.26.4 (MKL 2022.1), pandas 2.3.1, lightgbm 4.6.0, sklearn 1.6.1, scipy 1.13.1, pyarrow 14.0.1. Repository HEAD at implementation: `6a43a06`.

## Test results (`tests/test_tp.py`)

**8/8 groups pass, 327 checks, synthetic data only.**

- **Approval schema.**
  - Rejected: every missing top-level key, extra keys, mistyped values (truthy `1` or `"true"` for signoffs), non-bool publication, misuse of the fresh-cohort fields, wrong grid sizes or duplicate or negative or bool rho values, and edited rule strings.
  - The smoke and substantive run_id rules are enforced.
  - The protocol pin is enforced.
- **Private paths.** The guard refuses paths inside the repo, symlinks into the repo, any Git work tree, and `/tmp`.
- **Bank.** Rejected: a missing task, a duplicate task, an extra task, wrong family or rho (exact), a mislabelled strong Direct task, a mixed seed, run, code, config, data or protocol, a smoke task inside a substantive bank, a failed T gate, and block-count mismatches.
- **C-only target.** Mutating the M and V labels leaves every C map byte-identical, while the rematch coefficients change. The C-only category vocabulary excludes categories seen only in E.
- **Rematch.**
  - Negative covariance on M produces a failed candidate, and the run continues.
  - A non-finite V value produces a failed candidate.
  - A tolerance breach raises `CandidateFailure`.
- **Selection.**
  - Affine drift sets `target_transfer_failed` while the relative guard still selects.
  - An infeasible family is recorded with the affine reference labelled.
  - Ties break deterministically by id, and input order does not matter.
  - Native, level and strong forms are excluded from Analysis A.
  - Each B guard alone excludes a candidate, COD vs native included.
  - Native fallback works, and a failed affine reference is handled.
- **E isolation and outputs.**
  - Mutating the E labels, the E predictions (including NaN) and the E features leaves every selection artifact byte-identical, and evaluation refuses the mutated copy.
  - A rerun is a no-op, bytes and mtimes included. Differing aggregates are refused.
  - The evaluation refuses when SEALED.json is missing, when an artifact is tampered, when SEALED.json is tampered consistently (caught by the anchor), and when the anchor is missing.
  - The gather step refuses a missing bootstrap job or a recorded conflict.
- **R7 parity.** `closure.metrics` and the E metrics equal `vei_approved.vei(R7)` point/lo/hi/status. `paired_cluster_ext` reproduces `closure.paired_cluster` exactly.

## Technical smoke results (NOT FOR ANALYSIS: 20 trees)

### Smoke 1, `smoke-202612151739` (stopped by a fail-closed gate)

Fit replica A ran as array `33163853`. A redundant replica C ran as `33164618`, added because replica B (`33163875`) sat in the queue and was later cancelled.

Select (`33163876`) **refused**: `task 5: alignment_sha256 differs from the bank manifest`.

- **Cause.** Tasks 5 and 6 ran on node4413 (AMD EPYC 9474F, AVX-512). There numpy 1.26 dispatches `np.log` and `np.exp` to AVX-512 SVML kernels, which give different last bits from the scalar libm path used on CPUs without AVX-512. The labels y = log(price), and the predictions that depend on them, therefore differed by ulps across nodes.
- **Diagnostic.** `$PRIV/qc/simd_diag/` compared node4413 against node2605 (EPYC 7513). With AVX-512 dispatch disabled, the two match bit-for-bit.
- **Fix.** Every wrapper now exports `NPY_DISABLE_CPU_FEATURES` (AVX-512 families) and `MKL_CBWR=COMPATIBLE`, and every CLI refuses to run without them (`tp_freeze.require_numeric_env`). The settings are recorded in `meta.json`.

### Smoke 2, `smoke-202612151751` (passed)

| Step | Job | Result |
|---|---|---|
| fit A | 33165150 | 22/22 published |
| fit B | 33165151 | 22/22 redundant checks, **all hashes match** across 14 node pairs |
| select | 33165154 | sealed |
| prepare | 33165156 | done |
| bootstrap array | 33165158 | 42/42 |
| gather | 33165160 | 14/14 contrasts estimated |

- **Candidates.** 217, with 0 failed, 114 rematched forms, and maximum M matching error 8.9e-15 (mean) and 4.4e-16 (slope).
- **Target transfer.** It failed at both fractions. The affine V drift was −0.028 at r = 0.25 and −0.034 at r = 0.5, consistent with the earlier R6 observation.
- **Analysis A.** Every family was feasible at both τ.
- **Analysis B.** Feasible, with 5 eligible candidates. The selected candidate was `task=09|direct|rho=13.89…|level`.
- **E statuses.** ok for 217/217. No E native score fell outside the C range.
- These numbers come from 20-tree models and carry no scientific meaning.

**E-mutation check on real smoke artifacts** (`tp_mutcheck.py`, job 33165889): **passed**.

- The check mutated 38,332 E labels and 550 E predictions (set to NaN), and redrew the remaining E predictions at random.
- All 5 selection artifacts were byte-identical to the original.
- Evaluation of the mutated copy was refused (`predictions.parquet sha256 mismatch`).
- The control rerun ran on node4413, while the original select ran on node2614. The control was byte-identical, so selection is reproducible across nodes.

**Fail-closed demonstrations** (`tp_failclosed_demo.sbatch`, job 33165871, run on copies): all 11 cases exited 3 (REFUSED).

- missing task
- duplicate task meta
- mismatched meta seed
- tampered selection artifact
- consistently tampered SEALED.json (caught by the anchor)
- missing SEALED.json
- missing ORIG_ROOT directory
- smoke flag with a non-smoke run_id
- substantive run with a smoke- run_id
- edited protocol (sha pin)
- private root inside the repo

Separately, `tp_fit.sbatch` submitted without ORIG_ROOT (job 33165223) stopped at the wrapper's `${ORIG_ROOT:?}` guard with exit code 1.

## Substantive pilot

`run_id=p1-20261215`, origin heldout_primary, seed 2025, 22 tasks, full trees (994).

- Replica A: array `33166306` (ou_sloan_batch, sched_mit_sloan_batch).
- Replica B: array `33166309` (mit_preemptable, mit_normal).
- Select and evaluate have **not** been submitted. When they are, they need `TP_ALLOW_SUBSTANTIVE_EVAL=1` after the lead's review.

Replica A results:

- **22/22 published.** The tasks ran on 6 nodes.
- **Consistency.** Every lineage, code, config, data and protocol hash is identical across the 22 metas. Block counts equal the frozen counts.
- **Model checks.** T-prediction gates pass exactly. There are 0 non-finite predictions.
- **Time.** The model fit itself took 110–130 s per task, and the whole task 5.6–10.3 min (load, three predictions, hashing).
- **Memory.** MaxRSS was 1.9 GB, so `--mem=4G` is enough for later banks.

Replica B results:

- 22/22 completed as redundant replicas.
- **All 22 checks match bit-for-bit**: predictions file, development and E content, alignment, config and code, across 17 distinct node pairs.
- The records are in `$PRIV/run=p1-20261215/origin=heldout_primary/seed=2025/redundant_checks/`.

## Production round 2 (2026-12-15, evening)

Round 1 incidents (all technical; no QC gate, selection or E outcome was involved):

- **CentOS 7 nodes.** All jobs that landed on sched_mit_sloan_batch failed at the wrapper before Python started. Every node in that partition runs CentOS 7, whose bash 4.2 aborts on an empty `"${SMOKE[@]}"` under `set -u`. That killed 110 fit tasks (five banks), 2 selects and 9 gathers.
  - Fix: the wrappers use `${SMOKE[@]+"${SMOKE[@]}"}`, and every job carries `--constraint=rocky8`. That also keeps CentOS 7's glibc 2.17 libm out of bit-reproducible work.
  - sched_mit_sloan_batch was removed from all partition lists.
  - A probe then confirmed that the partition cannot run this pipeline at all: on node964, `fairness_env` fails to load LightGBM (`/lib64/libm.so.6: version GLIBC_2.27 not found`, glibc 2.17). The probe is in `$PRIV/probe_centos7/`, run as 2 jobs on sched_mit_sloan_batch plus a rocky8 control.
  - The usable Sloan partition is ou_sloan_batch (rocky8). A capped router (`$PRIV/route_to_ou.sh`, log `route_to_ou.log`) adds ou_sloan_batch to pending critical-path jobs (select, prepare, gather, bootstrap, then fit A) as fits free room under its 128-job cap. mit_normal and mit_preemptable kept jobs pending on Priority because other users have hundreds of queued jobs there.
- **Degraded nodes.** In heldout_primary seed 2026, fit tasks 11–13 timed out at 1 h in both replicas. Replica A ran on node2621 and replica B on node2435.
  - On those nodes the CPU-bound data split took 19 s and 178 s, against about 0.5–2 s elsewhere, at normal memory use and CPU time ≈ elapsed time.
  - Fix: those nodes are excluded (`EXCLUDE_NODES`), and the fit walltime is now 2 h.
- **Mixed code hash.** The incomplete heldout_primary seed 2026 bank had two code hashes: tasks 0–10 and 19–21 had `cb7545b84a48`, tasks 14–18 had `50523f4d112a`.
  - The only per-file difference is `tp_summarize.py`, added during the run. It is not used by fitting.
  - The bank never reached selection, and its E labels were never opened.
  - It was moved, not deleted, to `$PRIV/superseded/run=p1-20261215/origin=heldout_primary/seed=2026`, with a `NOTE.json`. The bank was refitted in full under one hash.
- **Code hashes across banks.** heldout_primary 2025 (pilot) has `86fa7f82e3ef`. heldout_primary 2027 and forward_2025 2025 have `cb7545b84a48`. Banks fitted in round 2 have `50523f4d112a`.
  - These differ only in `tp_evaluate.py` (pilot fits predate the review fixes) and `tp_summarize.py`, neither of which is used by fitting.
  - Redundant checks in the banks that span two hashes match on predictions, development and E content, alignment, data, config and features; only `code_sha256` differs.
  - All evaluations, the pilot's included, ran with the same `tp_evaluate.py` (pilot `evaluate_code_sha256` = `cb7545b84a48`).

Round 2 submissions (`$PRIV/logs/run=p1-20261215/submit_round2_*.txt`):

- **Fits:** heldout_primary 2026, forward_2025 2026/2027 and earlier_2022 2025/2026/2027, each with two replicas.
  - Replica A runs on ou_sloan_batch,mit_normal (the sixth bank on mit_normal only, because of the ou_sloan_batch 128 cap).
  - Replica B runs on mit_preemptable.
  - Each bank's select → gather chain is routed alternately to mit_preemptable and mit_normal.
- **Chain only:** heldout_primary 2027 and forward_2025 2025 (sealed and prepared in round 1).
- **Queue counts:** 408 of 500. ou_sloan_batch 110/128, mit_normal 204/448, mit_preemptable 204/256.

## Deviations and implementation decisions (for review)

1. **Code-hash scope.** `code_sha256` must be identical across all 22 tasks. Select and evaluate record their own code hash and do not require it to equal the fit's code hash.
2. **Predictor reads.** Select and evaluate read predictors by key with the same `pd.read_parquet` call as the canonical loader, but without the price column, so E labels are never read there. Exact parity with the loader is enforced through per-block feature-row hashes computed at fit time.
3. **Category vocabularies.** 15 predictors are parquet dictionary columns, which pandas loads with the whole-extract category set. `astype("category")` therefore did *not* restrict the vocabulary to T; the old adapter learned E-only levels. The vocabulary is now observed-only: T for base fits and C for residual learners, with unseen categories set to NaN. The T-prediction gate passes exactly.
4. **Numeric determinism.** Enforced as described under Smoke 1. This is new; the frozen protocol does not cover it.
5. **Evaluation steps and replicas.** Evaluation is split into prepare, a bootstrap array, and gather. Fits run as redundant replicas with first-writer-wins. Both follow the lead's resource guidance.
6. **Analysis B pooled.** The contract says B includes "both fractions", while the specification says "per r". Both are computed. B1 uses per-r B at r = 0.25.
7. **Raw C maps in Analysis B.** Raw maps (before rematch) are included in B as complexity 3, per contract §5.2. Trained native forms get complexity 0; the specification leaves this unspecified.
8. **Transfer flag.** `target_transfer_failed` uses 0.02 at both τ, per the protocol string. The τ-dependent flag is also stored.
9. **A5 and A6 contrasts.** These contrast the rematched forms whatever their A eligibility; the eligibility is reported alongside.
10. **A3 reference set.** A3's "best score-only" set excludes weighted isotonic, as the specification says.
11. **Bootstrap extension.** `paired_cluster_ext` reproduces `closure.paired_cluster` exactly (tested) and adds 95% intervals and percentile-bootstrap p-values. Holm is applied across ρ in A6 and, after the lead review, across A2–A5 as one family (A1 is the unadjusted primary; B1 is separate). Failed replicates still raise.
12. **Fresh-origin protocols.** These are refused outright (`all_origins_exposed` must be true).
13. **Smoke aggregates.** The smoke aggregates are written to `out/run=smoke-*/` with `NOT_FOR_ANALYSIS.txt` markers.
14. **Township source.** The township comes from the loader's `meta_township_code`, which comes from the same parquet; there is no separate join with the extract.

## Protocol ambiguities noted (not changed)

- The A guard values (0.02, 1.02) and the transfer flag exist only inside free-text rule strings. The code pins these strings exactly, and any edit refuses.
- "Holm within secondary families" does not define the families. A2–A5 are currently reported unadjusted.
- B per r or pooled is open (see item 6 above).
- Complexity for trained native forms is unspecified.
- The equivalence margins for PRB, VEI and COD are applied as descriptive classifications only.

## Known limitations

- The tests run on synthetic data only, and the smoke used 20 trees.
- Full-tree runtime and memory are measured only by the pilot.
- Smoke 1's bank is internally inconsistent by design of the finding, and was never selected.
- The mixed-vintage feature snapshot and the exposure of all origins remain stated limitations; see the protocol `signoff_basis`.
