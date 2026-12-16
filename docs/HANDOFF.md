# Collaboration handoff — initial import

## v2 extension S1–S4 checkpoint (2026-12-15, late evening; branch `research/v2-s1-s4-extension-2026-12-15`)

- **Freeze first.** The owner approved the S1–S4 addendum, with three amendments, before any new E computation.
  - Record: [freeze record](V2_EXTENSION_FREEZE_2026-12-15.md); `research/v2_extension_s1_s4_2026-12-15/addendum_frozen.json`, committed at `0b5067e`.
  - The exposure declaration was broadened after the decision: Oct 2026 author experiments had applied affine and quadratic maps to historical trained predictions on overlapping cohorts.
- **Executed** as run `ext-20261215` on the p1 bank, without new generator fits. Integrity facts are in FINDINGS R43; incidents are in the [run README](../research/v2_extension_s1_s4_2026-12-15/README.md).
  - **S1:** 4,374 candidates; all reproduction gates passed.
  - **S2:** the shared-draw parity gate passed in 9/9 banks.
  - **S3:** frontier over the p1 ledger.
  - **S4:** level trend sealed pre-E, then evaluated.
- **Theory.** The four sufficiency statements are corrected in the private revision (FINDINGS R42; `theory_checks.py`, with counterexamples). Independent human proof review is still required.
- **Private manuscript revision.** `manuscript/CCAO_v2_revision_2026-12-15/` is not committed and leaves the earlier folder untouched. It contains:
  - the theory patch, crosswalk and exact diff;
  - the S1–S4 results with generated tables and figures;
  - the mandatory corrections (A3 asymmetry, spatial fragility, transfer attribution, E-isolation wording);
  - a claim verifier for every new number.
- **Results are unpublished.** Aggregates are git-excluded.
- **Still open:**
  - author review of the S1–S4 text;
  - the ~19-page compression and final abstract (separate pass, by decision);
  - human proof review;
  - the adopted-standard check;
  - coauthor/CCAO release;
  - W05 as-of features;
  - fresh data.

## Track P execution checkpoint (2026-12-15, evening; branch `review/v2-outcomes-assessment-2026-12-15`)

- **Author decisions taken and frozen** before any substantive fit: [freeze record](TRACK_P_FREEZE_2026-12-15.md), `research/track_p_production_2026-12-15/protocol_frozen.json`.
- **P0 and P1 are closed.**
  - The production pipeline passes 8/8 test groups (338 checks), two technical smokes, and lead plus independent code review.
  - The primary bank (held-out origin, seed 2025) passed the R9 QC gate.
- **P2 is executed.** All 9 origin × seed banks are evaluated, and all pass R9 QC; FINDINGS R41 has the integrity facts.
  - Round-1 technical failures and the round-2 rerun are documented in the [pipeline README](../research/track_p_production_2026-12-15/README.md).
- **Results are unpublished.**
  - Substantive aggregates are git-excluded under `research/track_p_production_2026-12-15/out/run=p*` until the authors approve publication.
  - The private manuscript (`manuscript/CCAO_v2_final_2026-12-15/`, not committed) integrates them through generated tables and a claim verifier.
- **Still open:**
  - author review of the Track P text;
  - publication approval for the aggregates;
  - independent human proof review (H3);
  - the adopted-standard check for range attributions;
  - coauthor and CCAO release (R);
  - W05 as-of features;
  - fresh data (F).

## Outcomes assessment checkpoint (2026-12-15, branch `review/v2-outcomes-assessment-2026-12-15`)

- [Assessment of Outcome 1 / Outcome 2](reviews/2026-12-15_outcomes_1_2_assessment.md) lists, claim by claim, what was verified.
- **H1 is closed.** The corrected-R7 bootstrap was rerun ([run folder](../research/v2_r7_bootstrap_rerun_2026-12-15/README.md), FINDINGS R38); the change is immaterial, ≤ 0.042 pp. R36 and R37 were independently reproduced.
- **P0 is still the critical path.** Of the 15 Track P runner defects, 13 are confirmed and 2 partly confirmed, and further defects were found. The 7409393 helpers are not yet wired into the runner.
- **Author decisions are pending** before any freeze: the strong-Direct strengths (exposure-selected), a weighted score-only calibrator, the COD reference, and the Analysis B ordering. See contract §8.
- **Manuscript.** The 32-page private draft remains the base. The 26-page delivery is a supplementary input with a `\rho` rendering defect. Private port notes are in `manuscript/v2_port_notes_2026-12-15.md` (not committed).

## Targeted completion checkpoint (2026-12-15)

- [Targeted completion addendum](V2_TARGETED_COMPLETION_ADDENDUM.md): nested-information ordinary-risk frontier, frozen rematch transfer identity, source-level Track P runner defects, and closure requirements. No protocol amendment or production authorization.
- [Joint local diagnostic](../research/v2_completion_delta_2026-12-15/township_joint_results.json): exact paired township aggregate audit, 37 held-out / 36 forward; simultaneous PRB, COD and accuracy comparison. Code and results committed at `f724a25` and `935a4a5`. This is retrospective, not local compliance or new fits.
- Author-review working manuscript reconstruction and local numerical verification delivered privately, not committed. Authoritative source, corrected private paired R7 bootstrap, Track P implementation and execution, fresh data and approval remain open. Continue from existing source and production workflow, not a new rewrite.

## Controlling completion checkpoint (2026-12-15)

- [V2_COMPLETION_CONTRACT.md](V2_COMPLETION_CONTRACT.md) is the consolidated **proposed authoring and execution acceptance contract**; it does not authorize runs or supersede signed protocol decisions. Read it before undertaking further work. Prior review records retained.
- [New cross-cohort and paired township audit](../research/v2_consolidated_completion_2026-12-15/README.md) at a06e764, with reproducible aggregate arithmetic and proposed R7 bootstrap repair. No new fit or private bootstrap rerun. Suppress legacy paired VEI intervals until exact R7 rerun. Historical Table 20 trace is closed. Both evidence histories are reconciled at 3f05c6a.
- Private authoring delivery incorporates the latest historical evidence from the accessible earlier draft. Exact 32-page cluster manuscript and author-approved source require local integration. No manuscript files committed. P0 production and approval gates remain open; no substantive Track P launch.


## Consolidation checkpoint (2026-12-15)

Two-parent reconciliation of cluster assessment 07059f9e2c2419b022a0f002da3db0c89da22cbf and editorial evidence eee74b227feef6194209336eb5294ca83ff926da (shared ancestor e222bb8396ed1612bb472620d8f1f1ebadc9349d). All nonconflicting editorial/evidence blobs copied byte-exactly; the sole divergent path is HANDOFF.md. Both parent ledgers preserved verbatim in [cluster snapshot](reviews/handoff_cluster_07059f9.md) and [editorial snapshot](reviews/handoff_editorial_eee74b2.md). Active historical handoff below remains the cluster version; consult the new completion contract for current gates. The remote Stage II ref was still e222bb8 at check time; 7409393 is reachable through cluster ancestry. No claims of new fits or permissions. Neither main nor the original research repository is modified. Table 20 trace closed; actual private manuscript and final integration pending. Track P runner not production-ready; no substantive launch.


## Current checkpoint

The repository is a public research companion to arXiv:2611.27009v1, not an official revision or production repository. All original experiment source scripts are available with matching original Git blob hashes. Of 77 archived research artifacts, 50 were imported byte-exactly, 19 were imported as text-extracted copies, and eight detailed/derived result tables remain archive-only. See [IMPORT_MANIFEST.tsv](IMPORT_MANIFEST.tsv) and [IMPORT.md](IMPORT.md). The separately delivered exact restoration ZIP (refinements_exact_artifacts.zip) contains all 77 original files; SHA-256:
```
359f786983becfca056b4f81c83c51d5c2f6df78ea52993269ffd183d1ead054
```
This is not a remote repository file. Download it from the original research handoff, then use the verified-manifest restoration script. Do not overwrite collaborative edits.

## Active work packages

| Issue | Research work | Dependency |
|---|---|---|
| [#1](https://github.com/nicacevedo/reducing-regressivity-refinements/issues/1) | W01: Final IAAO and metric audit | Exact approved standard and canonical predictions |
| [#2](https://github.com/nicacevedo/reducing-regressivity-refinements/issues/2) | W02–04: Freeze v1, restore artifacts, reproduce baseline | Exact original source and authorized data |
| [#3](https://github.com/nicacevedo/reducing-regressivity-refinements/issues/3) | W05/W13: Spatial features and public administrative benchmark | Historical record availability |
| [#4](https://github.com/nicacevedo/reducing-regressivity-refinements/issues/4) | W06/W11/W12: Matched and retuned comparison | #2 and common cohorts, #3 for feature interaction |
| [#5](https://github.com/nicacevedo/reducing-regressivity-refinements/issues/5) | W07: Ridge/GAM/MLP and stochastic objectives | Can begin on synthetic/public data; #2 for CCAO |
| [#6](https://github.com/nicacevedo/reducing-regressivity-refinements/issues/6) | W08–10: Theory, prior art, Surrogate and latent value | Independent review; predictions for empirical mechanism |
| [#7](https://github.com/nicacevedo/reducing-regressivity-refinements/issues/7) | W13–15: Prospective and CCAO shadow validation | Institutional access and unseen data |
| [#8](https://github.com/nicacevedo/reducing-regressivity-refinements/issues/8) | W16–20: Conditional follow-on research | Evidence-based go/no-go |
| [#9](https://github.com/nicacevedo/reducing-regressivity-refinements/issues/9) | W21–22: Manuscript revision and independent review | Actual published source and review-ready results |

Prioritize #1 and #2; #3, #5 and #6 can advance independently in isolated branches. #4 is the main paper-facing empirical test. Begin #7 coordination early, but do not claim institutional access until confirmed. Avoid competing agents editing the same historical package. Follow AGENTS.md.

## Verification performed during repository import

The exact 77-file ZIP was built from the four prior research archives and the two supplemental folders. All entries were checked against their original SHA-256 hashes; ZIP integrity passed. Lightweight checks rerun on temporary copies (not on the archived outputs):
- consolidated/research_checks.py: 100 randomized cases passed, largest numerical errors within the specified tolerance.
- consolidated/vei_2026.py: boundary and scale-invariance tests passed.
- consolidated/spatial_ridge.py --smoke: synthetic smoke test passed.
- majorizer/majorizer_check.py: 500 cases passed, max pseudolabel error about 9.09e-13.
- stage2/theory_verify.py: 250 randomized checks and exact stress example passed.
- stage2/summarize.py: verified expected 144 selected exact-target rows, 432 fit configurations, 135 curvature fits and 24 split prototype fits; summary generation completed using original tables.
- real_data/benchmark.mjs: Node syntax check passed; create_reported_results.py regenerated seven transcription tables.

No full synthetic model refit, independent complete public-data rerun, or restricted CCAO replication was performed as part of this import. Checks were on local exact archive copies. They are not GitHub Actions CI results, independent peer review, or new empirical validation.

## Review checkpoint (2026-12-14)

A [critical review](reviews/2026-12-14_critical_review.md) covers all directions, including W07.
- **Formal claims:** T01–T11 were re-derived by hand.
- **Re-runs:** stage 1 and stage 2 LightGBM experiments reproduced (same code, ≤1.3e-9). The full commands and outputs are in [research/review_checks_2026-12-14](../research/review_checks_2026-12-14/).
- **Annotations:** in the [FINDINGS review section](FINDINGS.md#independent-review-annotations-2026-12-14).
- **Paper-facing priorities:** post-hoc rescaling as the main comparator (T02 and published Table 17); calibration/β framing; the price-of-correction corollary; and the Surrogate-vs-monotone-post-hoc ΔNL experiment.

## Second-pass checkpoint (2026-12-14)

A [review response](reviews/2026-12-14_response.md) (PR #13) answered the critical review. A [second-pass review](reviews/2026-12-14_second_pass_review.md) (PR #14) verified it and re-analysed its synthetic shape benchmark.

- **Reproduced:** all PR #13 artifacts (public King/Ames reruns, spatial level audit, shape benchmark). The E08 VEI provenance gap is closed (R05).
- **Corrections to the first review** (commit `2a41242`), noted in FINDINGS and THEORY:
  - Table 17 favours Surrogate on COD and dCor as well as ΔNL.
  - ΔNL is normalised by each method's own error variance; report G, |G| and a common-baseline denominator.
  - The cost rule is a minimum only at the Bayes predictor, not a universal lower bound.
  - The price-scale point is not P0.
- **Corrections to PR #13** (commit `7c029cd`):
  - R08's "monotone" map never binds its order constraint in a selected map, so it is a shape-penalised score-only map.
  - Signed-gap selection picks noise (15/36 negative development gaps).
  - Shape gains do not reliably improve |VEI|/COD.
  - E21: post-hoc beats Direct at 4/5 targets, not all.
  - The IAAO ±10% band is §11.2.6.
- **Still open for authors:** T12 text should state that monotonicity did not bind in R08, so the observed contrast concerns information and fitting target.
- **Agreed next step:** no further synthetic sweeps, which are too weakly nonlinear to resolve shape. After W01/W04 (canonical 2026 metrics, baseline parity), run one pre-registered CCAO comparison as specified in second-pass §6. Use:
  - no-correction, mean-only, affine, flexible score-only, score-plus-features and Direct;
  - native, level-matched and mean-and-slope-matched Surrogate;
  - noise-aware development selection with the full frontier reported;
  - endpoints in this order: realised slope/PRB, |VEI|, COD, price errors, then shape.

## Consolidation checkpoint (2026-12-14)

- [Dated clarifications C1–C6](reviews/2026-12-14_clarifications.md) close the remaining review issues:
  - T12 scope;
  - the output-level "binds" check;
  - signed G;
  - the ΔNL numerator bounds;
  - cost-rule scope;
  - the interpretation rules, which replace second-pass §6.7.
- The still-open T12 item above is addressed by C1.
- [CCAO_V2_PROTOCOL.md](CCAO_V2_PROTOCOL.md) v0.1 is the controlling draft for the principal comparison. It is not frozen; [SIGN-OFF] values need the authors.
- [CANONICAL_EVIDENCE_STATUS.md](CANONICAL_EVIDENCE_STATUS.md) inventories canonical evidence, including the **original research project** (`soft-vertical-equity-constrained-mass-appraisal`, P0/P1 at `9049764`). That project contains:
  - v1 Table 17's source (all 30 values reproduced from its matched-beta table);
  - ρ = 0 parity and reproduction reports (W04 largely answered);
  - exposure audits and a Tier-B0 claim map for a pre-v1 draft (W02);
  - ED2-based VEI inference, which must be redone under the approved standard (W01);
  - hashed but untracked ρ = 0 per-sale predictions.

  The v1 source, positive-ρ predictions and the CCAO extract remain blocked.

## Next research action

Restore exact historical artifacts, audit the 2026 standard and canonical baseline. Then freeze an information × correction comparison on development-only CCAO data while implementing the objective-consistent NN pilot independently. Preserve failed and null results. Revisit the scope only after evidence.

**Superseded 2026-12-14 (consolidation pass).** The parallel NN pilot (W07) is deferred: no new neural or exact-boosting experiments.

The next actions are in [CANONICAL_EVIDENCE_STATUS.md](CANONICAL_EVIDENCE_STATUS.md) §D–§E:

1. Recover the original project's untracked artifacts and the v1 source (questions to authors, §D).
2. W02: re-anchor the existing Tier-B0 claim/numeric maps to the v1 text.
3. W01: final-standard VEI inference and `assessr` parity.
4. W04: cite the existing parity report; check weighted scaling.
5. Freeze [CCAO_V2_PROTOCOL.md](CCAO_V2_PROTOCOL.md) on the existing matched-beta infrastructure.

The text above is kept for the record.

## Canonical-data checkpoint (2026-12-14, research cluster)

PR #16's blockers on storage, positive-ρ predictions and the v1 source are resolved; see [CANONICAL_DATA_MAP.md](CANONICAL_DATA_MAP.md) and FINDINGS R10–R16. Verification ran as Slurm arrays on the frozen arrays; nothing was refit. Next, in order:

1. Authors decide on archiving the unpushed history and `extra_corrections/`, and on whether R15 enters v2.
2. W01 approved-standard VEI inference on the existing arrays.
3. W02 v1-anchored claim map.
4. W06 missing comparators under a frozen protocol, reported as exploratory on these cohorts.

## Stage II checkpoint (2026-12-15)

Branch `research/closure-stage2-2026-12-15` (local; push pending author decision). Stage I and II packages are integrated verbatim, with corrections in a separate commit and status labels in [docs/research/README.md](research/README.md).

**Executed** (record: [closure_stage2_execution_2026-12-15](../research/closure_stage2_execution_2026-12-15/README.md); FINDINGS R20–R26):

- **W01.** Approved VEI on all 336 arrays. Point estimates are unchanged (R7 exact), but Step 6 classifies every v1 Table 6 configuration as *unacceptable regressivity*. MKI has no approved band.
- **W02.** Lineage gate passed: positional `row_id` proven, private stable map built. The 2016 rows are proven to come from CCAO's public file, and the feature vintage is mixed (30/95 predictors).
- **Mechanisms.** The PRB ratio remainder (−0.03 to −0.04 PRB) is between price deciles and non-Gaussian, not convexity. Direct vs Surrogate shape polarization separates cleanly. Transfer factors are summarized.
- **W02 table trace.** 1,835 of 1,881 v1 table cells trace to aggregate artifacts. There is 1 transcription error (Table 5, 2025, Surrogate ρ ≈ 10, MKI 0.948 should be 0.967) and 10 cells untraceable (Table 20). See FINDINGS R27.
- **Track P.** Adapter, post-hoc runner and Slurm wrappers exist, gated on a frozen protocol. A technical smoke run found a selection-rule defect (protocol v0.3 R6).

**Next executable sequence** (after 21:00 maintenance end and author sign-off of protocol v0.3 R10):

1. (Done: isotonic and the residual-learner pair are implemented.) Review the post-hoc bank.
2. Write a FROZEN protocol JSON with all sign-offs true.
3. `sbatch --export=ALL,ORIG_ROOT=…,PROTOCOL=…,ORIGIN=heldout_primary,PRIV_OUT=…,REPO=… research/closure_stage2_execution_2026-12-15/track_p_one_origin.sbatch`
4. `sbatch --dependency=afterok:<jobid> --export=ALL,…,STAGE2_CODE=…,AGG_OUT=… …/track_p_posthoc.sbatch`
5. Apply the R9 QC gate; only then run more origins and seeds.

## Branch and push ledger (updated 2026-12-15)

Each branch stacks on the previous one. The remote `review/v2-historical-core-delivery-2026-12-15` chain (external reviewer, `eee74b2`) branches from `e222bb8` and is not merged here. None is merged into `main` (`d8bac28`). "Pushed" means the head was confirmed on GitHub with `git ls-remote`.

| Branch | Head | Base | Content | Remote |
|---|---|---|---|---|
| `review/consolidation-2026-12-14` | `abee3c4` | `main` | PR #16 (draft): clarifications, protocol v0.1, evidence status | pushed (PR #16 open) |
| `research/canonical-data-map-2026-12-14` | `ada1fab` | `abee3c4` | Canonical data map; v1 Table 6/path recomputation | pushed by the owner (authorized 2026-12-14) |
| `review/closure-package-2026-12-14` | `dae0bc3` | `ada1fab` | Review of assessments and the stage I package; dCor/N1/N8 checks | pushed by the owner |
| `research/closure-stage2-2026-12-15` | `7409393` | `dae0bc3` | Stage I + II packages (verbatim), corrections, W01/W02/mechanism execution, Track P code (gated), protocol v0.3 | pushed by the owner (authorized 2026-12-15) |
| `review/v2-manuscript-assessment-2026-12-15` | see `git log` | `7409393` | W02 Table 20 recompute; independent recompute of the v2 manuscript; standards/township/bootstrap/binning extensions; assessment; manuscript table generators; FINDINGS R28–R35 | pushed by the owner (authorized 2026-12-15) |

Not in Git by design:

- **Private, under the owner's scratch area:** prediction manifests, the stable sale map and Track P smoke outputs.
- **Untracked `reviews/`:** the two package zips (sha256 recorded in commits `ed76271` and `234a1b1`).

No pull request has been opened for the last three branches; `gh` is not installed. Open a PR by comparing each branch with its base on GitHub.

## v2 manuscript assessment checkpoint (2026-12-15, research cluster)

Branch `review/v2-manuscript-assessment-2026-12-15` (local; stacks on `research/closure-stage2-2026-12-15` at `7409393`). Review: [reviews/2026-12-15_v2_manuscript_assessment.md](reviews/2026-12-15_v2_manuscript_assessment.md); run record: [v2_manuscript_assessment_2026-12-15](../research/v2_manuscript_assessment_2026-12-15/README.md); FINDINGS R28–R34.

- The remote v2 historical-core package (`review/v2-historical-core-delivery-2026-12-15`, `eee74b2`) is numerically accurate except three external-table cells; Table 20 gate closed (R28).
- The private manuscript drafts live under `manuscript/` (excluded locally via `.git/info/exclude`; unpublished author drafts must never be committed).
- Track P remains gated on protocol v0.3 R10 sign-off (items 8–9 need coauthors/assessor). No base fits submitted.
