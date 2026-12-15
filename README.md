# Fair Property Tax — research refinements

Companion research workspace for [Fair Property Tax: Reducing Regressivity in Machine-Learning Valuation](https://arxiv.org/abs/2611.27009v1), Acevedo Villena, Lu, Wagner and Sparer (v1, 20 November 2026). This is a research extension, not the official paper repository or an assessor production system.

## Start here

- [Research findings and limitations](docs/FINDINGS.md): consolidated claim-to-evidence map, including unfavorable results.
- [Prioritized research backlog](docs/ROADMAP.md): work packages, dependencies, acceptance gates and publication scope.
- [Theory register](docs/THEORY.md): exact formulations, assumptions, proof obligations and novelty caveats.
- [Empirical protocols](docs/PROTOCOL.md): common chronological, matched-target and operational comparisons.
- [Literature and data sources](research/consolidated/sources_and_data.md): targeted prior-art and public-data register.
- [Critical review of all directions (2026-12-14)](docs/reviews/2026-12-14_critical_review.md): verification ledger, value-to-paper assessment and prioritized next steps.
- [Response to critical review](docs/reviews/2026-12-14_response.md): published-table audit, public-data reproduction, level controls and new shape comparator.
- [Manuscript edit register](research/consolidated/edit_register.md) and [candidate LaTeX](research/consolidated/candidate_additions.tex): proposed insertions, not a revised manuscript.
- [Collaboration instructions](AGENTS.md): shared workflow for humans and coding/research agents.
- [Import provenance](docs/IMPORT.md): original artifacts, transfer limitations and reproduction status.

## Current collaboration status

See [the handoff and verification report](docs/HANDOFF.md) and the [nine research issues](https://github.com/nicacevedo/reducing-regressivity-refinements/issues). The initial import contains the complete experiment source code and the principal numerical outputs; the exact artifact restoration workflow is documented in [IMPORT.md](docs/IMPORT.md).

## Research packages

| Path | Contents | Evidence status |
|---|---|---|
| research/stage1 | Synthetic LightGBM pilot, native weighting parity, matched recalibration, latent-value scenarios | Exploratory executed experiments |
| research/stage2 | Retuning, exact matched directions, curvature and tree split prototypes, sensitivity analysis | Exploratory executed experiments and checked mathematics |
| research/majorizer | Trace-minimal diagonal-majorizer verification | Mathematical construction; not a trained method benchmark |
| research/real_data | Ames and King County chronological comparisons, policy and repeat-sales audit | Historical public-data pilots; same-code rerun in review response |
| research/spatial_pilot | Smaller spatial ridge pilot | Historical exploratory result |
| research/consolidated | Expanded spatial ridge, updated VEI example, minibatch diagnostic, literature and manuscript register | Exploratory results and numerical checks |
| research/review_response_2026-12-14 | Shape-aware matched comparator, public-data reruns and spatial level audit | Synthetic and historical evidence; CCAO execution pending |
| research/review_pass2_2026-12-14 | Second-pass reanalysis of the shape benchmark: selection rules, paired SEs, pure vs rematched Surrogate, non-monotone and score-plus-features maps, VEI/PRB/COD ([review](docs/reviews/2026-12-14_second_pass_review.md)) | Executed-exploratory, synthetic only |
| research/review_checks_2026-12-14 | Independent derivation checks, same-code LightGBM re-run comparison, W07 mixed-objective check | Review evidence; not new experiments on new data |

| [research/neural_w07_20261214](research/neural_w07_20261214) | Mixed Direct–Surrogate population solution, limiting covariance, 234 MLP fits, gradient checks and matched comparisons | Executed synthetic pilot; real-data and retuned validation outstanding |

## Research priorities

Current controlling documents (2026-12-14): [CCAO_V2_PROTOCOL.md](docs/CCAO_V2_PROTOCOL.md) for the principal CCAO comparison, [CANONICAL_EVIDENCE_STATUS.md](docs/CANONICAL_EVIDENCE_STATUS.md) for W01/W02/W04 status, [CANONICAL_DATA_MAP.md](docs/CANONICAL_DATA_MAP.md) for data availability and verification by claim, and the latest [HANDOFF](docs/HANDOFF.md) checkpoint. The list below is the original backlog order.


1. Freeze published evidence, verify the final IAAO standard and audit metrics, temporal feature availability and test exposure.
2. Reproduce the original CCAO baseline; compare existing and historically enriched information sets with independently retuned ordinary, Direct, Surrogate and simple calibration alternatives.
3. Separate learned-direction tests at equal development mean/covariance from operational selection using equity, accuracy, level, uniformity and local guardrails.
4. Test objective-consistent ridge/GAM/MLP and minibatch neural variants; investigate conditional moments explaining Surrogate. *(2026-12-14: neural/MLP work deferred; conditional moments run inside the CCAO protocol, W08.)*
5. Establish defensible latent-value sensitivity, fresh administrative validation and official workflow evidence.

## Important boundaries

No restricted CCAO or ATTOM data, parcel-level predictions, unpublished source drafts, credentials or raw public transaction records are distributed here. Public source URLs and hashes are recorded in the research packages. Previous test periods were inspected during development; they are not confirmatory. No claim of official compliance, actual tax-burden effects, identified transaction-noise shares, universal method superiority or certified mathematical priority is made. A checked formula, synthetic experiment, historical pilot, full independent reproduction and prospective institutional validation are distinct evidence levels.

Do not optimize for a third-party paper score. The objective is scientifically defensible results, including negative results. See individual packages for reproduction commands and limitations; preserve archived results before rerunning scripts that overwrite output.

Initial research import: December 2026. Review and contributions welcome. Licensing of new code and institutional artifacts requires owner/coauthor approval; no new license is inferred by this import.
