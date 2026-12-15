# Collaboration handoff — initial import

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

## Next research action

Restore exact historical artifacts, audit the 2026 standard and canonical baseline. Then freeze an information × correction comparison on development-only CCAO data while implementing the objective-consistent NN pilot independently. Preserve failed and null results. Revisit the scope only after evidence.
