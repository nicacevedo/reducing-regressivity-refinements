# Second-pass review reanalysis (2026-12-14) — executed-exploratory, synthetic only

Robustness reanalysis of the PR #13 shape benchmark (`research/review_response_2026-12-14/shape_benchmark.py`, imported unchanged)
on the identical 12 scenarios, seeds, splits and grids. Adds selection-rule sensitivity (signed / clipped gap / dev RMSE),
paired row-level SEs, level-only Surrogate, a non-monotone score-only map and a score-plus-features calibration, and
|VEI| / |PRB| / COD outcomes. No CCAO or restricted data. Interpretation: `docs/reviews/2026-12-14_second_pass_review.md`.

| File | Content |
|---|---|
| `shape_pass2.py` | Reanalysis (writes `candidates.csv`, `selected.csv`, `summary.csv`, `manifest.json` to a new `--out` dir) |
| `summarize_pass2.py` | Reproduction check against PR #13 and the tables quoted in the review |
| `outputs/` | Run used in the review (~40 s, single-threaded) |
| `summary_output.txt` | Output of `summarize_pass2.py` |

Run from repo root:
`PYTHONPATH=research/stage2:research/review_response_2026-12-14 python research/review_pass2_2026-12-14/shape_pass2.py --out <new_dir>`
