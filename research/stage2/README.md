# Fair Property Tax: research continuation, stage 2

This package extends the November 20, 2026 arXiv v1 (2611.27009) and the earlier synthetic research pilot. No restricted data are included. These are exploratory research contributions, not a revision of the published manuscript, a confirmatory CCAO experiment, or an established claim of mathematical priority.

## Contents
- `research_notes.md`: proofs, findings, publication decisions and limitations.
- `paper_additions.tex`: candidate LaTeX text, for coauthor review (not applied to published source).
- `protocol.md`, `retuned.py`, `results/`: 12 fresh synthetic runs, 432 fits, exact-target and raw matched comparisons. Bounded four-config grid, unequal fit budget, not exhaustive tuning.
- `curvature_protocol.md`, `curvature.py`, `curvature_results/`: 135 independent greedy-tree diagnostic fits, diagonal vs exact leaves vs line search.
- `split_protocol.md`, `exact_split.py`, `split_results/`: 24 histogram-tree prototype fits; isolate split score, exact leaf update in both arms.
- `theory_verify.py`, `theory_verification.json`: 250 randomized verification cases and a constructed diagonal-update ascent counterexample.
- `latent_thresholds.py`, `published_latent_sensitivity.csv`: calculations from rounded published Tables 22–23; corrected signs not reported, both signs retained. No noise estimate.
- `pilot_reference.py`: frozen generator and metrics copied from earlier pilot. Stage 2 uses new seed blocks.
- `summarize.py`: regenerate paired summaries from results.

## Reproduction
Python 3.13.5, numpy 2.3.5, pandas 2.2.3, scipy, lightgbm 4.6.0, scikit-learn 1.8.0. In a clean environment run:

```sh
pip install -r requirements.txt
python theory_verify.py
python retuned.py
python curvature.py
python exact_split.py
python latent_thresholds.py
python summarize.py
```

Scripts overwrite their own outputs; copy this package before rerunning if preserving the exact released results. Timings are environment-dependent. Run logs and a file checksum manifest are included. The scripts use deterministic seeds but independent numerical reproduction has not yet been performed by a third party. All results use simulated data except the aggregate arithmetic in `published_latent_sensitivity.csv`. No original CCAO/ATTOM artifacts accessible; Ames data download failed (network resolution/download errors). The previous pilot and this package should not be conflated with the paper's experiments.
