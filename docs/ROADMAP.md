# Research roadmap and gap-closing backlog

P0 correctness and provenance, P1 high-value v2 evidence, P2 conditional or follow-on. Status refers to this workspace, not author approval. Research priorities are proposed, not promised deadlines.

| ID | Priority | Work package / deliverable | Current state / acceptance |
|---|---|---|---|
| W01 | P0 | Final IAAO standard and canonical metric audit | Example numerical check done; archive approved PDF, exact metric parity, tie and grouping tests, recompute v1 and pilots |
| W02 | P0 | Freeze v1 and claim-to-evidence / executed-code audit | Exact published PDF reviewed; obtain canonical source, commits/configs, data manifests; trace all claims; leakage, overlap, external zero anchor, filter and grid audit |
| W03 | P1 | Replication release | This public research import and exact archive supplement; obtain permission, reproducible synthetic/public CCAO baseline, clean rerun, versions and approved aggregates |
| W04 | P1 | Canonical baseline and native/custom parity | Pilot single parity; exact CCAO scaling/weights, feature subsampling, zero controls, tests |
| W05 | P1 | Spatial–temporal information package | Historical King ridge pilot done; exact as-of CCAO comparable package, ablation and frozen evaluation |
| W06 | P1 | Matched and retuned comparative frontiers | Synthetic/historical pilots done; CCAO affine/monotone/K-segment/density weighting and normalized Surrogate, equal budgets, no-intervention. **Review 2026-12-14:** post-hoc affine is the primary comparator (T02; published Table 17). Key acceptance test: Surrogate vs monotone (spline/isotonic) post-hoc at matched development β, with ΔNL, VEI and PRB endpoints. Report direction quality as test corr(f,Y); treat multiple targets as one comparison (T03) |
| W07 | P1 | Ridge/GAM/MLP + NN stochastic objective | Ridge formulas checked; [234 synthetic MLP fits and exact gradient tests completed](../research/neural_w07_20261214/README.md); retuned/compute-matched and real-data NN validation, independent optimizer seeds remain. Review 2026-12-14: T11 independently verified; no v2 value beyond corroborating T02; separate-paper track |
| W08 | P1 | Surrogate conditional moments | Formula and counterexamples derived; crossfit moments on CCAO, compare fitted nonlinear profiles. Review: test the predicted adjustment shape ρ(2av+k₃)/(1+ρ(a²+v)) against realized Surrogate shifts; pair with the W06 ΔNL test |
| W09 | P1 | Population theory and novelty | Independent review of affine closure, approximate gap, moment and measurement error results; targeted literature comparison |
| W10 | P1 | Latent-value sensitivity/simulations | Theory and published thresholds done; robust bounds and validated repeat-sale/independent proxy protocol; no point estimate yet |
| W11 | P1 | Calibration and inference | Common level/price transforms, paired/refit/temporal intervals, noninferiority, prespecified endpoint hierarchy |
| W12 | P1 | Local equity and nonlinear diagnostics | Global vs within/between, fixed bins, local support and deterioration; do not optimize zero in all groups |
| W13 | P1 | Fresh external/admin benchmark | Catalog leads; public Cook/official King or Philadelphia, qualify/link and freeze future data; ATTOM matched data audit if authorized |
| W14 | P1/access | CCAO shadow validation | Public Direct implementation exists; verify official R/assessr, full inventory, cutoff and paired model outputs; not official deployment |
| W15 | P2 | Robust penalty selection | Baseline/small/threshold/Nash, worst period and uncertainty, abstain; prospective policy evaluation |
| W16 | P2 | Exact coupled split / tangential MM | Formula and prototypes done; practical strengths, retune step/budget, compare exact direction/frontiers, runtime; new MM fit not done. **Review 2026-12-14 go/no-go:** by T02 an exact Direct optimizer converges to post-hoc rescaling; E04 negative; E05 comparator handicapped. Continue only if a slope-matched, practical-strength test gain over post-hoc is shown on real data |
| W17 | P2 | Structured multigroup/multimoment local objectives | Develop only if material group problems survive; noise-aware targets, pooling vs graph smoothing |
| W18 | P2 | Latent identification and inventory selection | Independent repeated appraisals/qualified repeats, permits, indexes; partial ID; sold/unsold support |
| W19 | P2 | Downstream tax microsimulation | Validate levy-consistent bills, districts, exemptions, appeal stages; separate policy study |
| W20 | P2 | Learned spatial attention/GNN and transfer domains | Defer until simpler baselines and transferable theory justify |
| W21 | P1 | Manuscript v2 | 20-item edit register (plus review items E21–E25) and candidate LaTeX; include only verified and material additions; preserve human author style and move detailed multi-jurisdiction analyses to appendix |
| W22 | P1 | Independent adversarial review | Separate math, ML, stats and assessor reviews; rerun tests and check claims; no overstatement of score or novelty |

## Critical path
> **2026-12-14 ordering (supersedes the review priority "decisive ΔNL experiment" below):**
> 1. W01/W02/W04 per [CANONICAL_EVIDENCE_STATUS.md](CANONICAL_EVIDENCE_STATUS.md).
> 2. Freeze and execute [CCAO_V2_PROTOCOL.md](CCAO_V2_PROTOCOL.md) (W06/W08/W11/W12). Shape is a mechanism diagnostic, not the primary endpoint.
> 3. W21/W22.
>
> W07/W16 and further synthetic sweeps are deferred. The list below is preserved.

1. W01–04 and W09 in parallel with obtaining W05/W13/W14 data and approvals.
2. W05–08 on development only, common protocol; W11–12 accompany evaluation, do not run massive grids before baseline quality known.
3. Freeze and execute W13/14 when available; if unavailable report scope explicitly. Do not delay a defensible applied paper indefinitely.
4. W21/22 after evidence; separate theoretical/operational/policy work if distinct contribution warrants it.

Review 2026-12-14 ([critical review](reviews/2026-12-14_critical_review.md)) recommends these near-term priorities:
- P0: wording fixes (cost budget, post-hoc in the main table) and W01. Second pass: the price-scale point is a minor consistency edit only (v1 abstract and Appendix E.8 already attribute price R² stability to valuation level).
- P1 low effort: theory additions (T02 short theorem, price-of-correction corollary, calibration framing) and the latent sensitivity in noise-SD units.
- P1 decisive experiment: the W06/W08 ΔNL comparison.
- Defer: W07, W16 and W18–W20 for v2.

### Review-response execution update

- Completed: published Table 17 all-target audit, Appendix G slope-label and input verification, same-code public benchmark reruns, corrected pilot VEI grouping, independent spatial level/spread decomposition, synthetic shape-aware monotone comparator (R05–R09).
- W01 remains open: official adoption text verified, but exact PDF archival and canonical predictions/ties/inference outstanding.
- W06/W08: execute the [shape-aware protocol](../research/review_response_2026-12-14/README.md) on authorized CCAO predictions; report signed absolute shape gap and normalized metric, mean-only reference and all guardrail failures.
- W05: spatial information comparison remains high-value on CCAO; use mean-only reference, historically verified features, fresh dates. Public reproduction is not new validation.
- W07/W16 remain follow-on; no further algorithm expansion before principal comparison.

### Canonical-data update (2026-12-14)

- W02: v1 source located (R10); Table 6 and the path table traced (R11). Remaining: re-anchor Tier-B0 to `arxiv_upload_v43/source/main.tex`.
- W01: `assessr` parity done (R12). Remaining: approved-standard VEI CI and R6/R7 on the existing 336 arrays (no refit), plus v1 wording that still cites the exposure draft.
- W06: the authors already ran (Oct 2026, unpublished) second-order post-hoc, S+L, blends and level calibration on CCAO (R15). Add only the missing comparators (isotonic/spline score-only, score-plus-features) and report level-free error, realized PRB and common-denominator ΔNL.
- W10: use R13 variances. W13 remains blocked (no 2026 cohort).

## Scope
Current-paper essentials: standards, baseline/reproducibility, credible comparisons and calibration, population characterization, measurement-error sensitivity, stronger uncertainty/local diagnostics and concise communication. Conditional: spatial information and neural validation if completed, official shadow and fresh external. Follow-on: full identification, multimoment/local theory, exact boosting/MM, robust operational policies, unsold inventory and tax bills, specialized architecture. No further penalty grids or unrelated datasets solely for volume.

## Collaboration
Use GitHub issues for active work packages and this versioned table for the full backlog. Each issue defines hypothesis, dependencies, acceptance, expected artifacts and failure condition. Use branches per workstream and PR review. Record run IDs, claims and changes in status, not chat-only notes. Avoid parallel edits to the same files; use new dated/run-specific folders for fresh results.
