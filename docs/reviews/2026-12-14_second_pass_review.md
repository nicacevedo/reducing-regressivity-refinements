# Second-pass review: PR #13 response, external assessment and refinements 3.1–3.4 (2026-12-14)

> **Clarified 2026-12-14:** see [dated clarifications](2026-12-14_clarifications.md) (C1–C6). They qualify the "binds" check, "pure sampling noise", the ΔNL numerator ratios, the cost-rule scope and the §6.7 interpretation rules, which are withdrawn. The text below is unchanged.

**Status labels.** Everything here is one of four kinds, and each statement is marked:

- **verified**: recomputed or re-executed by this reviewer;
- **executed-exploratory**: a new synthetic run, with no CCAO data and no confirmatory status;
- **arithmetic**: derived from published aggregates only;
- **judgement**: the reviewer's assessment.

No restricted data, no raw transactions and no parcel-level predictions were used or written.

**Scope.** This pass makes no new open-ended exploration and no larger sweep. It covers four things:

1. An independent check of PR #13 (head `d9c0eb7`) covering code, reproducibility and interpretation.
2. A check of the second external assessment's claims and requested refinements 3.1–3.4.
3. A small reanalysis on exactly the same 12 synthetic scenarios as PR #13, with the same seeds, splits, ordinary models, candidate grids and 2% budget. It adds the comparators the assessment asked for.
4. Explicit corrections to the first review (`2026-12-14_critical_review.md`). That file is left unchanged as the historical record.

---

## 1. Bottom line

1. **PR #13 reproduces.** Every PR #13 artifact re-executes and matches:
   - King/Ames JS re-run: ≤3.8e-13.
   - Archived `benchmark.mjs`: within 5e-5 pp; King CIs identical.
   - Spatial level audit: ≤1.5e-11.
   - Python `spatial_ridge.py` on the hash-matched King data: all archived spatial CSVs to 8 decimals.
   - `shape_benchmark.py`: the selected settings are identical, and test gap, dev gap and test slope differ by ≤4.9e-11.

   The E08 provenance gap is closed (**verified**). The PR is sound as an evidence package. Its weaknesses are in interpretation, not reproducibility.
2. **Its key new experiment (R08) does not test monotonicity.** In the reanalysis, the monotonicity constraint binds in only **8 of 96** candidate maps and in **0 of 36** selected maps. The selected "monotone" policy is identical to an unconstrained, non-monotone score-only map, with a maximum test-gap difference of 4.5e-8 (**executed-exploratory**).

   R08's "monotone vs Surrogate" contrast is therefore really a contrast between a **flexible, shape-penalised score-only recalibration** and Surrogate retraining. The label and the T12 "monotone restriction" interpretation should change (refinement 3.3 confirmed).
3. **Selecting on the signed development gap rewards noise and buys a small shape gain at a real accuracy cost** (refinement 3.2 confirmed).
   - Under the PR's rule, 15/36 selected development gaps are negative (affine 3, monotone 7, Surrogate 5). A negative cross-fitted gap is pure sampling noise.
   - For the monotone family, moving from "lowest dev RMSE within budget" to "lowest signed dev gap" raises the test RMSE cost from +0.15% to +1.10% (scale .5) and from +0.09% to +1.09% (scale 1). The gap gain moves from −0.0001 to −0.0002, and from −0.0002 to −0.0009.
   - Clipping the rule to max(0, G) removes about half of that cost at scale .5 (+0.50%), but not at scale 1 (+1.08%).
4. **Pure Surrogate and rematched Surrogate behave differently and must be reported separately** (refinement 3.1 confirmed).
   - Level-only Surrogate misses the common slope target by 0.034 on average (maximum 0.121).
   - At scale 1, its apparent RMSE advantage (−1.25%, 6/6) comes with a slope of −0.325 vs the −0.269 target, i.e. **less correction**. Its |VEI| is worse by 15.4 pp.
   - Its RMSE "gain" is the price-of-correction trade-off, not a better method.
5. **Shape gains do not reliably become equity gains** (refinement 3.4 confirmed).
   - No corrected family improves |VEI| in more than 4/6 scenarios at either scale.
   - At scale .5 under the PR's rule, both monotone (+0.82 pp, 2/6 better) and Surrogate (+0.54 pp, 3/6 better) **worsen** mean |VEI| vs affine.
   - Under gap-based selection, COD is worse than affine for all score-only maps at scale 1 (0/6 wins).
6. **Rematched Surrogate shows one robust synthetic signal at the lower-noise scale.** Selected by development RMSE within budget, it beats affine on test log-RMSE in **6/6** scenarios at scale .5 (mean −1.02%) and on COD in 5/6. This holds at the same development mean and slope. At scale 1 the signal disappears (+0.29%, 1/6).

   This agrees with the paper's Table 17 COD/dCor direction and is worth a pre-registered CCAO test. It is not evidence of a CCAO effect.
7. **The synthetic design is too weakly nonlinear to settle the shape question.**
   - Mean test ΔNL over all candidates is .0125 (affine), .0087 (score-only map) and .0137 (Surrogate). The PR's selected policies average .0055 and .0095. CCAO Table 17 shows .09–.13.
   - Mean paired test-gap differences are 1–9 × 10⁻⁴ with row-level SEs of 1–2 × 10⁻⁴.

   It is a code/protocol harness, not evidence about CCAO.
8. **The external assessment's priorities and its "one consolidated CCAO comparative framework" are correct** (judgement). §6 gives a concrete version that adds the safeguards found here. No further synthetic sweep is warranted.

---

## 2. Verification of the second external assessment's factual claims

| Claim | Verdict | Evidence |
|---|---|---|
| PR #12 open, mergeable, base `main`, head `812706d` | **verified** | `gh pr view 12` |
| PR #13 open, mergeable, stacked on PR #12, head `d9c0eb7` | **verified** | `gh pr view 13` |
| `main` at `44624f2` | **verified** | `git rev-parse origin/main` |
| PR #13 re-executes the archived benchmarks and spatial audit | **verified** | Same-code reruns (§1, item 1) |
| Shape benchmark uses signed-gap selection | **verified** | `shape_benchmark.py`: `min(cand, key=lambda r: (r['dev_gap'], r['dev_logrmse']))` |
| Surrogate candidates are affine-rematched before comparison | **verified** | `match(pred('surrogate',…), yv, beta)`; pure Surrogate never reported |
| Monotone map is score-only; no feature-informed comparator | **verified** | `mono()` uses only `p[0]` |
| R08 outcomes are shape/RMSE only | **partly**: the PR computes `vei_abs_diff` and smeared price RMSE but does not discuss them | Its own `vei_abs_diff` shows |VEI| worsening at scale .5 for both families |
| T12 projection identity is elementary and correct | **verified** by hand | R_w(h) − R_w(f_w) = E[w(h − f_w)²] for h = h(S) when f_w is the weighted minimiser; the cross term vanishes by the weighted first-order condition |

**Labelling errors in PR #13 and the first response.**

- In the PR's own notation, G is the signed out-of-fold numerator (response line 13). "Lower G" counts (11/12, 9/12, 10/12) are therefore literally correct for signed G.
- However, the accompanying chat summary called the means "absolute". Those means (.001149/.001030/.000575) are signed. The true mean |G| values are .001192/.001035/.000660.
- On |G|, the counts are monotone 9/12 and Surrogate 10/12 lower than affine, with monotone below Surrogate in 8/12 (**verified**). Lower signed G includes "more negative noise", so it should not be read as "better shape".
- The IAAO ±10% band is in **§11.2.6**, not "§11.3" as the response states (**verified** against the extracted approved text, ISBN 978-0-88329-208-2).

---

## 3. Corrections to the first review (conceded)

These points from the two external responses are correct. The first review file stays unchanged; this section supersedes it on these points.

1. **"Surrogate is better only on ΔNL" was overstated.**
   - v1 Table 17 also shows lower COD at 5/5 nonzero targets and lower dCor at 4/5.
   - §5.6 already acknowledges Direct's deterioration, and smearing reverses the R²/MAE ordering (Table 19 smeared R²: Surrogate .9010 vs post-hoc .8860) (**verified** against the v1 PDF).
2. **The P0 "price-scale wording fix" was largely already handled in v1.** The abstract already says price R² is "essentially unchanged … reflects overall valuation level", and Appendix E.8 treats it. The issue is at most a minor consistency edit, not P0.
3. **The ΔNL denominator issue was missed.** ΔNL = max(0, G)/Var_S(e) divides by the method's own error variance. A method that inflates error variance mechanically lowers ΔNL.
   - Converting Table 17 to the approximate numerator (Var(e) ≈ RMSE², which upper-bounds Var(e)) shrinks Surrogate's advantage over post-hoc at the five targets from 5.0/15.0/20.9/25.7/28.7% to roughly 4.0/11.9/16.7/19.4/20.0% (**arithmetic**).
   - The advantage stays positive at every target, but smaller.
   - The manuscript should report G and a common-baseline normalisation alongside ΔNL.
4. **The price-of-correction rule is not a universal lower bound.**
   - The relative MSE increase r²|β₀|/(1 − |β₀|) is exact along the calibrated affine direction, and it is the minimum at a Bayes/global optimum.
   - For an arbitrary calibrated but non-Bayes predictor, a nonlinear correction can cost less.
   - Wording "the cost is at least …" must become "along the affine calibrated direction the cost equals …; at the Bayes predictor this is the minimum" (THEORY and E23 text need this edit).
5. **The first review did not argue for abandoning spatial work or the Surrogate.** Parts of the first response rebut that position, which the first review did not hold. No change is needed. It is noted so the record is accurate.

---

## 4. Independent review of PR #13

### 4.1 Code (`research/review_response_2026-12-14/`)

| Item | Finding | Severity |
|---|---|---|
| Data separation | train/cal/dev/test are drawn from disjoint seeds (`seed+0/10000/20000/30000`). Maps are fitted on cal; selection is on dev; test is used only for reporting. Correct. | ok |
| Target | `beta = .75 × ordinary dev slope` (25% reduction). The calibration map targets `.75 × ordinary cal slope`; all candidates are then rematched on dev. Correct and consistent with T03. | ok |
| `mono()` | Correct SLSQP with equality (mean/cov) and monotone constraints; it raises on failure. Shape penalty λ‖U′(Bα − y)‖² uses U orthogonal to [1, z], fitted on **cal outcomes**. This penalises the cal-sample nonlinear residual, so it is a direct shape-targeting fit. | ok, but name it as such |
| Monotonicity | Binds in 8/96 candidates and 0/36 selected maps (§5.3). The "monotone" label is inaccurate for what drives results. | **material (interpretation)** |
| Selection | Lexicographic (signed dev gap, dev RMSE) within the 2% budget. Rewards negative-noise gaps (15/36 selected dev gaps < 0). | **material** |
| Scales | Scale .5 and scale 1 share the same draws (`V[0] + scale·(y − V[0])`), so the 12 scenarios are 6 draws × 2 noise levels, not 12 independent populations. The PR states this correctly. | ok (disclosed) |
| Diagnostic | Fixed 5-fold KFold(701), 8 quantile knots, refitted per evaluation sample. A faithful implementation of Eq. 33 as described, but not verified against canonical CCAO code. The PR discloses this. | ok (disclosed) |
| Ordinary selection | Chosen by dev log-RMSE among two configs, before any correction. No test exposure. | ok |
| Surrogate | Retrained LightGBM at 4 strengths × 2 configs. No tuning beyond this grid; one scale-1 fallback (all candidates outside budget). | ok |

### 4.2 Reproducibility

Everything in PR #13 re-executed locally in `fairness_env`:

- Python 3.13.5, numpy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0, scipy 1.17.0, LightGBM 4.6.0, Node 22.

All results matched within the tolerances in §1, item 1 (**verified**).

### 4.3 Interpretation: what PR #13 gets right and where it should be narrowed

- **Right.**
  - "No clear dominance, no claim that Surrogate is useless."
  - Level adjustment explains almost all of the 25% spatial correction gain, while the spatial information gain remains large.
  - Table 17 verified.
  - T12 labelled as elementary, with no priority claim.
  - Exact CCAO results unavailable; synthetic results must not fill placeholders.
- **Narrow.**
  - R08 should say "flexible shape-penalised score-only recalibration (monotonicity non-binding)" rather than "monotone".
  - It should report |G| and selection-rule sensitivity.
  - It should report |VEI|/COD outcomes, which its own output shows are mixed or adverse at scale .5.
  - The T12 discussion should not suggest monotonicity is what separates score-only maps from the Surrogate. In this design the difference is the information set and the fitting target, not the order restriction.

---

## 5. Refinements 3.1–3.4 executed on the same 12 scenarios (**executed-exploratory**, synthetic)

**Script:** `research/review_pass2_2026-12-14/shape_pass2.py`. It imports PR #13's `shape_benchmark.py` unchanged. Summaries come from `summarize_pass2.py` and are saved in `summary_output.txt`.

**Added comparators.** All are fitted on the calibration split under the same mean/covariance equality constraints and shape penalty, then rematched on dev like every other candidate:

- `nonmonotone_score`: the same piecewise basis and knots as the monotone map, without the order constraint. Closed-form KKT.
- `score_features`: the piecewise score basis plus the six standardised features, with a 1e-4 ridge on the feature coefficients. This is a score-plus-features calibration using no information beyond the training features.
- `surrogate_level`: the Surrogate shifted to the dev mean only (no slope rematch). It is not budget-capped, because it does not hit the target.

**Selection rules:**

- `signed_gap`: the PR's rule.
- `clipped_gap`: min max(0, dev G), then dev RMSE.
- `dev_rmse`: min dev log-RMSE within budget.

**Paired SE.** The row-level SD of per-row test-gap contributions (selected − affine) over √4000, with folds held fixed. This is **anti-conservative**: it ignores fold-fitting and selection uncertainty, and there is no multiplicity correction. Read the "2SE" counts as screening only.

### 5.1 Reproduction of PR #13 inside the reanalysis

The signed-gap rule reproduces all 36 PR #13 selections. Settings are identical; test G, dev G and test slope differences are ≤4.9e-11.

### 5.2 Headline table

Each row is the selected policy minus affine at the common development target: the mean over the 6 scenarios per scale, plus counts out of 6.

| Rule | Family | Scale | Test RMSE % | RMSE wins | ΔG (×10⁻⁴) | G better > 2SE | ΔΔNL | Δ\|VEI\| pp | VEI wins | ΔCOD pp | COD wins |
|---|---|---|---|---|---|---|---|---|---|---|---|
| signed (PR) | score-only map | .5 | +1.10 | 0 | −2 | 3 | −.0070 | +0.82 | 2 | +0.13 | 1 |
| signed (PR) | score-only map | 1 | +1.09 | 0 | −9 | 5 | −.0071 | −0.90 | 4 | +0.30 | 0 |
| signed (PR) | score + features | 1 | +1.08 | 0 | −9 | 4 | −.0069 | −1.70 | 4 | +0.41 | 0 |
| signed (PR) | Surrogate (rematched) | .5 | +0.06 | 3 | −2 | 5 | −.0049 | +0.54 | 3 | +0.04 | 2 |
| signed (PR) | Surrogate (rematched) | 1 | +0.57 | 1 | −1 | 1 (1 worse) | −.0011 | −0.05 | 2 | +0.27 | 0 |
| clipped | score-only map | .5 | +0.50 | 2 | −2 | 2 | −.0063 | −0.06 | 3 | +0.04 | 2 |
| clipped | score-only map | 1 | +1.08 | 0 | −9 | 5 | −.0071 | −0.51 | 4 | +0.29 | 0 |
| dev RMSE | score-only map | .5 | +0.15 | 3 | −1 | 2 | −.0030 | −0.28 | 3 | +0.00 | 3 |
| dev RMSE | score-only map | 1 | +0.09 | 1 | −2 | 3 | −.0012 | −0.36 | 4 | +0.01 | 3 |
| dev RMSE | Surrogate (rematched) | .5 | **−1.02** | **6** | −1 | 2 | −.0028 | +0.49 | 2 | −0.13 | 5 |
| dev RMSE | Surrogate (rematched) | 1 | +0.29 | 1 | −1 | 1 | −.0007 | −0.64 | 2 | +0.18 | 0 |
| dev RMSE | Surrogate (level only) | 1 | −1.25 | 6 | −5 | 3 | −.0031 | **+15.41** | 0 | −0.31 | 5 |

"Score-only map" covers both `monotone` and `nonmonotone_score`; their selections are identical (§5.3). Full rows, including PRB and the clipped rule for every family, are in `summary_output.txt`.

### 5.3 Refinement 3.3: information advantage vs monotonicity restriction

- **Monotonicity is not the operative restriction.** The order constraint binds in 8/96 candidates, mostly 9-knot λ = 100 maps, which the budget usually excludes. It binds in 0/36 selected maps. Selected `monotone` ≡ selected `nonmonotone_score` under all three rules (maximum test-gap difference 4.5e-8).
- **Adding features to the calibration adds little here.** Score-plus-features gives a similar gap gain at similar RMSE cost. It does somewhat better on |VEI| at scale 1 (−1.70 vs −0.90 pp), but worse COD.
- **Interpretation (judgement).** In this DGP, LightGBM already uses all six features, so the ordinary score captures most of the information a post-hoc map can use. The relevant contrast for T12 is information (score-only vs all features) and fitting target (explicit shape penalty vs Surrogate weighting), not order restriction.
- **Implication for CCAO.** A real-data test needs a score-only flexible map, a score-plus-features map (as-of features only, no added information), and a monotone map, all under identical budgets. Only then can "Surrogate uses information beyond the score" be separated from "Surrogate is a smoother function of the score".

### 5.4 Refinement 3.2: selection on the signed gap

- Under the PR's signed rule, 15/36 selected development gaps are negative (affine 3/12, score-only map 7/12, Surrogate 5/12). A negative cross-fitted G means the spline fits out-of-fold worse than the affine fit, i.e. noise.
- The signed rule favours strong shape penalties: 9-knot λ ≥ 10 in 6/12 selections, and 5-knot λ = 0 never. It spends most of the 2% budget. Mean test RMSE cost is about +1.1% for the score-only map at both scales, vs +0.15%/+0.09% under the dev-RMSE rule.
- Clipping halves the scale-.5 cost but not the scale-1 cost. At scale 1 the larger true nonlinear signal makes the shape-penalised maps genuinely reduce G: 5/6 beat affine by more than 2SE.
- **Recommendation.** Present the accuracy–shape frontier (all candidates), not one selected point. If one point must be selected, pre-register:
  - a selection rule on a denoised quantity, e.g. max(0, G), or G minus 1 SE estimated by repeated fold splits;
  - a fixed RMSE budget that is smaller than the effect being tested.

### 5.5 Refinement 3.1: pure Surrogate vs Surrogate + affine rematch

- The pure Surrogate does not hit the common target: mean |dev β − target| = 0.034, maximum 0.121. At scale 1 it under-corrects on average (−0.325 vs −0.269 test slope).
- Its RMSE advantage (−1.25%, 6/6) and COD advantage are therefore partly or wholly the price-of-correction trade-off. Its |VEI| is far worse (+15.4 pp at scale 1; 0/6 better at both scales under the dev-RMSE rule).
- After affine rematching, the Surrogate's scale-.5 RMSE advantage **survives** (−1.02%, 6/6, dev-RMSE rule). This is the one robust Surrogate-favouring signal in this design.
- **Recommendation.** Report three Surrogate rows wherever Surrogate is compared:
  - native;
  - level-matched;
  - mean-and-slope-matched (primary for direction comparisons, per AGENTS.md).

  Never compare a pure Surrogate to an affine-matched baseline at different realised slopes.

### 5.6 Refinement 3.4: observed equity outcomes

- Shape (G/ΔNL) improvements do not map monotonically into |VEI|, |PRB| or COD:
  - the PR's monotone selection worsens |VEI| at scale .5;
  - no family improves |VEI| in more than 4/6 scenarios;
  - under gap-based selection, every score-only map worsens COD at scale 1.
- VEI at n = 4000 uses deciles of a sales-price proxy. Its sampling noise (several pp) is larger than most differences here. A paired bootstrap would be needed before any statement.
- **Recommendation.** The primary endpoint hierarchy for W06 should be:
  1. the realised test slope or PRB at the target;
  2. |VEI| with the 2026 grouping;
  3. COD;
  4. log and smeared price RMSE;
  5. shape (|G|, common-baseline normalised G, ΔNL).

  Shape is a mechanism diagnostic, not an endpoint.

---

## 6. Assessment of the proposed single CCAO comparative framework (judgement)

The external assessment's proposal is the right next step. It needs the following safeguards, several of which come from this pass:

1. **Frozen artifacts.** Canonical CCAO ordinary predictions (W04 native parity), as-of features, same-PIN exclusion, and hashed calibration/development/test folds. Fix the test cohort before any map is fitted. No previously inspected 2025 test set may be described as fresh confirmation.
2. **Candidates under one budget.**
   - No correction (ordinary).
   - Mean-only.
   - Affine at matched dev mean/slope.
   - Score-only flexible (shape-penalised) map.
   - Monotone map, reported only if the constraint binds.
   - Score-plus-features calibration.
   - Direct.
   - Surrogate in native, level-matched and mean-and-slope-matched forms.
   - K-segment/density weighting, if W06 keeps them.
   - The strength grid and knots fixed in advance.
3. **Targets.** One moderate operational target and the strongest shared target, as PR #13's E-items propose. By T03 the 25% and 50% targets select the same direction, so a second target only checks magnitude.
4. **Selection.** On development only. The rule is pre-registered and noise-aware (max(0, G) or a fold-repeated lower bound), and accuracy-first ties are broken by RMSE. Report the full frontier.
5. **Endpoints.** As in §5.6, all at realised test values:
   - signed and absolute slope;
   - PRB/VEI/COD with the official 2026 grouping;
   - log and smeared price errors;
   - |G| and ΔNL.

   Inference uses paired bootstrap or refit intervals (W11).
6. **Diagnostics.** Cross-fitted conditional variance/skewness beyond the score (W08) to test whether Surrogate uses non-score information (T12). Local/subgroup equity (W12) only as fixed bins, not optimised.
7. **Interpretation rules.** Fixed in advance:
   - What counts as "Surrogate adds information beyond score recalibration": it beats the score-plus-features map on primary endpoints at an equal budget.
   - What counts as "Surrogate is equivalent to a recalibration": it does not.

This framework covers W01/W04 (canonical metrics and baseline), W06, W08, W11 and W12 in one run. That matches the assessment's P0/P1 ordering.

## 7. Priorities (judgement)

- **Agree:**
  - P0 = W01 (canonical 2026 metric implementation and grouping tests) and W02/W04 (claim-to-evidence audit, native/custom parity). Without these, no CCAO comparison is interpretable.
  - P1 ordering: W06 framework first, with W08/W11/W12 inside it; then W09/W05/W10; W13/W14 depend on access; W21/W22 last.
  - P2 for W07/W16/W15/W17–W20.
- **Add.** The theory edits in §3 (cost-rule wording, ΔNL numerator) are cheap and should go into W21 now. They do not depend on new data.
- **Agree that the following are not useful now:**
  - more synthetic sweeps (this pass shows the synthetic design cannot resolve sub-10⁻³ shape differences);
  - a manuscript rewrite;
  - a further unrestricted exploration.

## 8. Edits

Applied as small commits (no numbers changed; the first review file is unchanged):

- **PR #12 (`2a41242`):**
  - FINDINGS: second-pass corrections note (§3 items 1–4);
  - ROADMAP: price-scale point downgraded from P0;
  - THEORY: cost rule is not a lower bound for non-Bayes predictors, plus a ΔNL normalisation note (report G, |G| and a common-baseline denominator; see also the existing E12);
  - candidate_additions.tex: matching qualification.
- **PR #13 (`7c029cd`):**
  - FINDINGS R08 qualified: monotonicity non-binding 36/36, |G| counts, 15/36 negative selected dev gaps, |VEI| at scale .5, weak synthetic ΔNL;
  - story paragraph: compare on |G|/ΔNL/COD/VEI/PRB against flexible post-hoc;
  - edit register E21: post-hoc beats Direct at 4/5 targets, not all;
  - E24: COD/dCor, flexible and score-plus-features comparators, pure vs matched Surrogate;
  - response §11.3 → §11.2.6.

Not applied (for the authors):

- T12 text: say that in R08 monotonicity did not bind, so the observed contrasts concern information and fitting target.
- All manuscript changes.

## 9. Reproducibility

```
git checkout d9c0eb7    # PR #13 head; this pass adds only new files
PYTHONPATH=research/stage2:research/review_response_2026-12-14 \
  python research/review_pass2_2026-12-14/shape_pass2.py --out <new_dir>
python research/review_pass2_2026-12-14/summarize_pass2.py   # reads research/review_pass2_2026-12-14/outputs/
```

- **Environment:** Python 3.13.5, numpy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0, scipy 1.17.0, LightGBM 4.6.0. Single-threaded BLAS/LightGBM; about 40 s.
- **Seeds, scenarios and grids:** identical to PR #13 (`research/review_response_2026-12-14/manifest.json`).
- **SHA-256 of inputs:**
  - `shape_benchmark.py`: `25308df5a7c2843fb684b24974945006c040a958e25936b4d8fbe0837dfc244b`
  - `retuned.py`: `dcbae05dd1229c48e23aa33c49325680d666f58715549e04ba0914ecaa4c6dac`
  - `pilot_reference.py`: `4b04ac3c5c3d9ca373630b50775c65350193c9eeba51f9d124e7cf7acd21688e`
- **SHA-256 of this script:** recorded in `outputs/manifest.json`.
- **Test exposure:** test labels are used only for reported metrics. No candidate, rule or grid was chosen after seeing test results. The three selection rules and the two added comparators were fixed before the run, from the external assessment's refinement list.
