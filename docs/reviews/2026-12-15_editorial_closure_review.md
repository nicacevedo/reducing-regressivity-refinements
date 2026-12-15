# Review of the editorial-closure response and package — 15 December 2026

**Work package:** W02/W21 (manuscript evidence and editorial specification).
**Branch:** `review/editorial-closure-review-2026-12-15`, based on `90eef91` (`review/v2-editorial-closure-2026-12-15`).

**Inputs:**
1. External response to the [manuscript assessment](2026-12-15_manuscript_assessment.md) (pasted; not in repo).
2. External finalization memo ("V2 finalization") with commits `f6c76c8` (level-convention audit) and `90eef91` ([V2_EDITORIAL_SPEC.md](../V2_EDITORIAL_SPEC.md)).
3. Private package `CCAO_v2_editorial_closure.zip` (22 files; SHA256SUMS all OK). It stays outside Git, per AGENTS.md.

**Status labels:** *verified* = recomputed from committed artifacts or re-derived; *reported* = stated by the input, not checkable here; *error* = contradicted by committed evidence.

## 1. Verification performed

| Check | Result |
|---|---|
| Rerun `node research/v2_editorial_closure_2026-12-15/audit.mjs .` (Node 22.23.5, `fairness_env`) on a clean worktree of `90eef91` | **Exact match** with committed `results.json` (max difference 0). This upgrades the README's "Node CLI not rerun" status. |
| Independent Python reimplementation (join on evaluation/root/family/config_id; native, mean-oracle and median-oracle conventions; three guards) | Same counts (2/0/0, 0/0/0, 3/0/0, 0/0/0) and minima (1.724/2.850/2.691, 3.807/2.749/2.562, 1.642/2.376/2.126, 3.774/3.053/2.750 %). |
| Strong-Direct 2025 points ρ = 18.421, 21.210, 24.421 | Verified: log-RMSE +1.64/+1.71/+1.99 %, VEI −9.11/−9.05/−8.99 %, median ratio 0.9866/0.9891/0.9880. On held-out sales the same strengths exceed the 2 % budget (+2.21 to +2.83 %); the held-out native passes are ρ = 12.07 and 13.89. |
| Surrogate interaction signs | Verified: 59/82 negative held-out and 75/82 in 2025; range −0.4800 to +0.0336 and −0.7436 to +0.0200 (G₀ units). Positive values occur **only** at ρ ≤ 0.049 (held-out) and ρ ≤ 0.0079 (2025). |
| Direction/spread/level change, Direct ρ = 1.677 vs custom-zero | Verified. B is recovered from `sd_e²/(cov_e_f_over_B − beta_test)`, and the identity error is < 1e−16. Held-out: +0.000180 / +0.000798 / −0.000608, total +0.000371. 2025: −0.000038 / +0.000120 / −0.000688, total −0.000605. |
| "Nonorthogonality term exceeds level term in magnitude, both cohorts" | Verified: \|Cov(e,f)\|/B = 0.0155 vs E[e]²/B = 0.0068 (held-out); 0.0085 vs 0.0022 (2025). **The sign differs:** Cov(e,f) > 0 held-out, < 0 in 2025 (see §3, item 3). |
| Rescaling identity R_c(b) − R_c(1) = 2(b−1)(W−k) + (b−1)²W | Verified algebraically; W − k = Cov(e,f). |
| v1 Table 16 contrast (C held-out D1 root) | Verified in the W02 cell trace (all 132 cells TRACED): b = 1.160, slope −0.0106, VEI +14.77 %, log-RMSE 0.3071 vs 0.2894. 2025: slope −0.0266, VEI +11.37 %. |
| "20,988 repeated validation appearances" (draft §4) | Derived: from v1 Table 11, fold 6 validation block ends at 331,135 and fold 7's starts at 310,147. This assumes the most-recent-10 % blocks are contiguous. |
| "994 trees tuned on the seven development folds" (draft §4) | **Not traceable** in the companion evidence; verify against v43. |
| Draft compile (Tectonic/XeTeX, scratch copy) | One 5.1 pt overfull hbox (l. 58–59). The pdfLaTeX "no overfull" claim is engine-specific and could not be rerun here (no pdfLaTeX installed). |
| Claims of 473/473 package tests, literature checks, Table 20 v1 provenance | Reported; `CCAO_v2_finish.zip` and the web sources were not available here. |

## 2. Assessment of the response to the manuscript assessment

The response is accurate and its qualifications are justified. Three corrections to my [earlier assessment](2026-12-15_manuscript_assessment.md) follow; they are recorded there in a dated addendum, and the original text is preserved.

1. **Strong-Direct values.** I wrote that ρ = 18.421 and 24.421 "do not appear in the protocol or the evidence". They are in the committed `level_slope_transfer.csv` and `w01_vei_approved_audit.csv` at `e222bb8`. They are absent only from the protocol text.
2. **Scope of "every LightGBM configuration is unacceptable".** This is too broad. It holds for the selected Table 6 configurations, while stronger path members attain the VEI point band.
3. **Table 20 cells in the main-text exhibit.** Ten original cells are untraced; eight of them appear in the compact exhibit (the two `c_med` constants are omitted).

The response's refinement of the theory–evidence reconciliation is correct and better than my original wording. Departures from the ideal cost come from nonorthogonality as well as level.

## 3. Assessment of the finalization memo and package

**Correct and valuable:**
- The level-convention audit (reproduced exactly).
- The balanced abstract and §5.1.
- The corrected PRB ordering and shape-sign language.
- The qualified linear benchmark.
- The Table 16 contrast.
- The existence wording.
- The disaggregated trace counts.
- The cross-generator calibration lineage.
- [V2_EDITORIAL_SPEC.md](../V2_EDITORIAL_SPEC.md) as a single controlling contract. It consolidates the earlier overlapping plans and does not touch the experiment protocol.

**Errors and omissions, all corrected in the private rev1 draft:**

1. **Error: median-oracle result described as "similar"** (draft §5.3; memo §1.1 omits it).
   - Under median normalization the selected Direct 2025 changes stay **negative** (−0.047 %, −0.016 %); they turn positive only under mean normalization (+0.054 %, +0.100 %).
   - The sign of Direct's 2025 accuracy change therefore depends on the level convention.
   - The claim ledger (C35) already says this; the draft text and memo did not.
2. **Threshold sensitivity of the guard counts.**
   - "All five native Direct successes disappear" holds at the 2 % budget.
   - The best normalized Direct increases are 2.13–2.85 %, close to that budget.
   - The counts are a knife-edge summary; the minima are the informative quantity and should lead.
3. **Omission: the sign of Cov(e, f) differs by cohort.**
   - Custom-zero has Cov(e,f) = +0.0155B on held-out sales and −0.0085B in 2025.
   - By the rescaling identity, spread expansion has a positive first-order risk change on held-out sales but a negative one in 2025.
   - This is consistent with Direct's centered log-RMSE change (+0.56 to +0.61 % held-out vs +0.05 to +0.10 % in 2025). It is the precise version of "nonorthogonality matters", and it is one sentence long.
   - Direct is not an exact affine expansion, so this is an explanation, not a proof.
4. **Table 16 contrast missing its cost.**
   - The near-neutral-slope point raises log-RMSE by 6.1 % (0.2894 → 0.3071), and 2025 shows the same pattern (slope −0.0266, VEI +11.37 %).
   - These are VEI point estimates; post-hoc arrays were not in the W01 Step 6 audit.
5. **Unverified design claim.** The statement that the 994 trees were "tuned using the seven chronological development folds before the penalty sweeps" is removed from the draft pending v43 verification.
6. **Minor.**
   - Weak-strength range of positive Surrogate interactions added.
   - Fold-overlap phrasing clarified.
   - Bibliography fixed: double period, IAAO URL printed, raggedright.
   - `\emergencystretch` added; the Tectonic build now has 0 overfull/underfull boxes and 0 undefined references across 13 pages.

**Value judgements:**
- The memo's three contributions (attainable correction, learned prediction behavior, assessment measurement and comparative evidence) are consistent with the draft.
- The "stop rule" in the spec is the right control on further growth.
- I would not add Birch et al. without reading its formulation, which the spec already notes.

## 4. Changes made

**Public (this branch):**
- This review.
- A dated correction addendum to `2026-12-15_manuscript_assessment.md`.
- A dated amendment section in `docs/V2_EDITORIAL_SPEC.md` (items 1–5 above); existing rows unchanged.
- A dated rerun note in `research/v2_editorial_closure_2026-12-15/README.md`.

**Private (not in Git):**
- `manuscript/v2_editorial_closure_rev1/`, containing:
  - the corrected `working_draft.tex`;
  - the Tectonic PDF;
  - C39–C43 in the claim ledger and 8 change-register rows;
  - `REVISION_NOTES.md`, `rev1_changes.diff` and new SHA256SUMS.
- The original extracted package and both ZIPs are unchanged.

## 5. Remaining gates (unchanged)

- Inspect the Table 20 recovery (`7409393`) and the 473-test original-environment run.
- Record author sign-offs (R10) in a frozen protocol.
- Integrate into v43 with a crosswalk, compile with the authors' engine, and run the final claim/figure audit.
- Read the Hou full text.
- Run Track P.

**Tests run:**
- Node audit rerun (exact).
- Independent Python reimplementation.
- Recomputation of all quoted numbers above.
- Algebraic checks.
- Tectonic build and page inspection.

**Not run:** pdfLaTeX, web literature checks, `CCAO_v2_finish.zip` tests.

## Addendum (2026-12-15, later): published-v1 corrections

This addendum is checked against the arXiv HTML of 2611.27009v1 and agrees with `2026-12-15_editorial_final_check.md` (A5). Three statements above need correcting:

1. **The LightGBM tuning sentence** ("tuned … (994 trees) on the seven folds using price-scale RMSE") is stated verbatim in published v1 §4.2. Removing it was over-conservative. It should be kept and attributed to v1; only the tuning *artifacts* remain untraced.
2. **The 20,988 overlapping validation sales** are stated verbatim in v1 §4.2 and its appendix. The number is published, not derived.
3. **The largest positive Surrogate interaction strengths** are 0.0494171 (held-out) and 0.0079060 (2025). The bounds "ρ ≤ 0.049 / ≤ 0.0079" exclude these points and should not be used.

See `2026-12-15_publication_readiness_review.md`.
