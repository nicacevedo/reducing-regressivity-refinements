# Collaboration handoff — initial import

## Historical-core delivery (2026-12-15)

- [Display reconstruction and integration evidence](../research/v2_historical_core_delivery_2026-12-15/README.md): joined 332 historical level/VEI rows and recovered 60 observed-price bin summaries from the original matched-development archive (custom-zero, constrained Direct/Surrogate and affine). New full paths and partial ratio profiles were rendered in the private authoring package. Exact v43 and private rev2 not accessible, no claim of authoritative integration. Retain final-pass 57ef936 with weak-penalty deviation interpreted as reference scale, not identified noise. No model fits or protocol amendments. Table 20 local recovery, original full assets/bibliography, author approval and Track P remain gated.


## Publication-readiness checkpoint (2026-12-15)

- [Publication-readiness contract](V2_PUBLICATION_READINESS.md) consolidates final authoring/release gates and clarifies the existing editorial spec. [Final targeted check](reviews/2026-12-15_editorial_final_check.md) qualifies the finite expansion range and published 994-tree tuning claim.
- [Publication-readiness review](reviews/2026-12-15_publication_readiness_review.md): a reviewer-agent standalone rerun of the matched-oracle audit matched exactly (Node 22 and Python). All draft numbers checked against committed aggregates and v1 reproduce. The main gaps are presentation: there are no figures, and the full paths show Direct reaching a given VEI at lower raw log-RMSE than Surrogate. The Direct matched result has not yet been read as near-affine (corr differs only at the 4th decimal). The closure review is corrected on the tuning claim and 20,988 (both published in v1).
- [Final evaluation pass](reviews/2026-12-15_publication_readiness_final_pass.md) on the response at dd87e5c: every checked claim reproduces, and its qualifications are accepted. Most of Direct's property-level deviation from the matched oracle (h_rms ≈ 0.037–0.043) is already present at the weakest strengths, which gives the deviation a reference scale. v1 already has path and ratio-profile figures (1, 3, 4, 6, 7): restore Figures 1 and 7, and replace Figures 3 and 6 with the log-RMSE/R7 path figure. The 64a99d3 review is corrected (22–49%, no PRB floor, Surrogate 3% passes, |VEI| dominance).
- [Exact evaluation-matched direction audit](../research/v2_publication_readiness_2026-12-15/README.md) at 1120b94: 328 positive historical cohort/config rows, matching each candidate's achieved evaluation mean and covariance with an affine custom-zero oracle. Selected Direct risk differences small, selected Surrogate shape gap 15–26% lower at higher matched log error. Arithmetic only, no new fits, E-label oracle not a policy, no equivalence or dominance claim. Independent local rerun requested.
- Authoritative v43, private rev1 and reported Table 20 recovery still uninspected. Track P unexecuted, protocol unchanged. Integrate the historical core privately; do not publish draft text.


## Editorial-closure checkpoint (2026-12-15)

- See [V2_EDITORIAL_SPEC.md](V2_EDITORIAL_SPEC.md) for the controlling proposed W21/W22 editorial specification after independent manuscript assessment at e2e8442.
- [Historical level-convention audit](../research/v2_editorial_closure_2026-12-15/README.md) at f6c76c8: 332 path rows, same-convention comparisons. The five native Direct cohort-strength combinations satisfying three necessary guards become zero under either E-oracle level convention. This is aggregate arithmetic on exposed cohorts, not new fits or operational selection. Both selected Direct 2025 raw RMSE gains become small centered-RMSE increases. Report both methods and their signed accuracy effects; no universal empirical cost or superiority claim.
- [Editorial-closure review](reviews/2026-12-15_editorial_closure_review.md): the audit was rerun exactly (Node 22) and reimplemented in Python. Amendments A1–A5 were added to V2_EDITORIAL_SPEC: median-oracle sign, threshold-sensitive guard counts, signed Cov(e,f) by cohort, Table 16 cost and 2025 values, and the unverified tuning claim removed.
- Private draft changes belong in the authoring workspace, not this public companion. The latest private Table 20 recovery and author decisions remain uninspected here; retain the disaggregated trace and sign-off gate. Track P not executed; its protocol is unchanged by this editorial work.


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

Each branch stacks on the previous one. None is merged into `main` (`d8bac28`). "Pushed" means the head was confirmed on GitHub with `git ls-remote`.

| Branch | Head | Base | Content | Remote |
|---|---|---|---|---|
| `review/consolidation-2026-12-14` | `abee3c4` | `main` | PR #16 (draft): clarifications, protocol v0.1, evidence status | pushed (PR #16 open) |
| `research/canonical-data-map-2026-12-14` | `ada1fab` | `abee3c4` | Canonical data map; v1 Table 6/path recomputation | pushed by the owner (authorized 2026-12-14) |
| `review/closure-package-2026-12-14` | `dae0bc3` | `ada1fab` | Review of assessments and the stage I package; dCor/N1/N8 checks | pushed by the owner |
| `research/closure-stage2-2026-12-15` | see `git log` | `dae0bc3` | Stage I + II packages (verbatim), corrections, W01/W02/mechanism execution, Track P code (gated), protocol v0.3 | push authorized by the owner 2026-12-15; pending |

Not in Git by design:

- **Private, under the owner's scratch area:** prediction manifests, the stable sale map and Track P smoke outputs.
- **Untracked `reviews/`:** the two package zips (sha256 recorded in commits `ed76271` and `234a1b1`).

No pull request has been opened for the last three branches; `gh` is not installed. Open a PR by comparing each branch with its base on GitHub.
