# Review of two external assessments and the "CCAO v2 research closure package" (2026-12-14)

**Scope.** This document reviews three inputs supplied by the user:

- **A1:** "Assessment of the canonical data recovery and verification";
- **A2:** "Research consolidation…" plus its chat summary;
- **P:** the zip `reviews/CCAO_v2_research_closure.zip` (sha256 `f70f09f29d7e647d7a928c6cef83e2f98ba31285059c3d3f5c611e17d22f2c42`; 11 files, 802 lines; internal SHA256SUMS all verify).

**Method.** I re-derived every theorem in P by hand and ran P's two test suites in both its stated environment and the original project's environment. I tested P's empirical claims on the canonical frozen CCAO arrays, using Slurm, with prediction-only aggregates and no fits. I checked A1's protocol criticisms against the text of `docs/CCAO_V2_PROTOCOL.md`, checked bibliographic claims against the v1 `.bbl` and web sources, and checked repository state against GitHub. Evidence: [research/review_closure_package_2026-12-14](../../research/review_closure_package_2026-12-14/README.md).

**Bottom line.**

- **Theory:** P's mathematics is correct as stated (N1–N8). Every equation I re-derived holds, with one wording error.
- **Data:** on canonical data, N8 (exact PRB decomposition) and N1 for affine maps hold exactly, and P's dCor estimator reproduces all 1,508 path values. N1 explains only part of trained Direct's shape change (§3).
- **Framing:** A1 is accurate in its numbers and its protocol criticisms, but wrong on one governance fact (§1.1). A2's chat summary oversells the novelty and the practical informativeness of several results that P's own documents correctly describe as elementary (§2.2).
- **Execution:** the main problem is the next step. P's execution plan cannot reuse the stored arrays for its central comparator bank as written, because the held-out and 2025 models have no same-model out-of-sample calibration predictions (§4). Some new base fits are unavoidable.
- **Scope:** A2's nine-step instruction is broader than the scope now fixed in AGENTS.md and should be staged (§5).

## 1. Assessment A1

### 1.1 Correct, with one factual error

| A1 claim | Check | Verdict |
|---|---|---|
| Remote: `main` d8bac28; PR #16 open at abee3c4; canonical branch at `ada1fab` | `git ls-remote` | Correct |
| "Contrary to the agent's statement that nothing had been pushed… may not have been authorized" | When reported, the branch was absent on the remote (checked with `ls-remote`). The user then explicitly authorized the push ("yes, push the branch and summary of findings") and ran the push command themselves. | **Incorrect framing.** Authorization by the repository owner (a v1 author) exists. Coauthor consent for unpublished aggregates is a legitimate separate question. |
| 84.1% / 71.5% of the quadratic-vs-Surrogate squared-error gap is squared mean residual | Recomputed from `quadratic_level_check.csv`: 84.1% / 71.6% | Correct (rounding) |
| min G = 0.00592; max variance ratio 1.555 ⇒ 35.7%; 0/1,508 negative | Recomputed | Correct |
| The "min 0.065" in CANONICAL_DATA_MAP is normalized ΔNL_raw, not G | The map's wording was ambiguous | **Valid; fix the wording** |
| R03: the failure of β = −MSE/Var(Y) is not only the mean residual; it also needs Cov(e,f) = 0 | Exact: β = −MSE/B + mean²/B + Cov(e,f)/B. Quantified in §3.2: **the orthogonality term dominates** | **Valid and important.** The canonical map's attribution to the mean residual alone was wrong |
| 2016 provenance is not yet "wording only" | The partial byte match and populated outlier flags support the provenance but do not prove feature or vintage identity | **Valid.** The map overstated certainty |
| A lower MKI is not universally "more conservative" | It is the lowest value, and its interpretation depends on the band | Valid |
| Seven protocol criticisms (realized slope ranked before accuracy; Direct native vs rematched unspecified; D1 vs T/C/V; same-PIN/comparable exclusion; sale-date vs assessment-date cutoff; quadratic monotonicity beyond support; undefined "smallest correction") | Each checked against `CCAO_V2_PROTOCOL.md` v0.1: hierarchy item 1 = realized slope (§6 l.106); Direct has only "≤ 8 strengths" (l.60), with no a/b/c forms; T/C/V refit design (l.37–42); PIN-disjoint sensitivity but no target-PIN exclusion rule; "timestamps against the sale date" (l.44); no quadratic comparator; "smallest correction" undefined (l.91) | **All seven valid** |

### 1.2 Recommendations

Agree with: private, hashed archive first; W01 → W02 → W06 ordering; quadratic post-hoc as a named comparator; Surrogate "temporal transfer" as a hypothesis, not a result; no large model-fitting campaign before prediction-only work is exhausted.

Disagree with: "do not authorize further public publication until coauthor approval" as a blanket rule. The owner has authorized the current branch; the open question is coauthor consent for the October aggregates specifically.

## 2. Assessment A2 and package P

### 2.1 Mathematics: verified

All derivations were re-done by hand:

- **N1:** G(a + bf) = b²G(f); β(g) = b(1 + β) − 1; the ΔNL derivative 2bG(B − bk)/D², peaking at β = 0. The finite-estimator discrepancy −2b(b − 1)⟨D_s e, D_s Y⟩ − (b − 1)²‖D_s Y‖² holds, because only the spline operator fails to annihilate Y under constant extrapolation.
- **N2:** risk identity via E[hm] = E[hY] = 0, then the contraction bound.
- **N2 constructive:** moment-neutral columns give E h = 0 and Cov(h, Y) = 0.
- **N3:** frontier difference k²(A_X − A_s)/(A_s A_X).
- **N4:** derivative minimum −1/8 at t = 3, giving the bound 1 − ρv₀/(4(1 + ρv₀)) > 3/4.
- **N5:** transfer identity, and the importance-ratio covariance bound.
- **N6:** invariances.
- **N7:** β = (Cov(e,f) − Var(e))/B and the latent identity, including the general form.
- **N8:** log V_p = Y + ℓ/2 + log cosh(ℓ/2) and the numerator decomposition; PRD covariance identity; MKI tie bounds by rearrangement.

Corrections:

1. **N7 wording.** "β improves exactly by the log-R² improvement" should read: under Bayes predictions, β = −(1 − R²) with R² = A/B on the log scale, so the improvement equals the increase in log-scale R² (A_X − A_s)/B.
2. **V2_CLOSURE §2 wording.** It says the MKI tie difference is "already discussed in v1 App A.1". v1 states its own tie rule (decreasing prediction, App A MKI definition) but never discusses `assessr`'s input-order ties.
3. **Hou (2026) URL.** The paper exists (Yilin Hou, preprint dated 2026-11-19, Syracuse), but the matrix's maxwell.syr.edu URL was not confirmed. Pin the DOI or listing actually found.

### 2.2 Value claims: several are overstated in A2's summary, not in P

P itself labels N1–N8 "elementary projection/algebraic results… not an unsupported novelty claim", and that is the right register. A2's chat summary calls N1, N2 and N5 "Exceptional". My assessment:

- **N1 (affine amplification): high value, elementary.** It turns the v1 observation "Direct increases ΔNL" into an expected geometric consequence. It holds on CCAO to ~3e-5 relative (§3.3). For trained Direct fits it is only an approximation, because Direct is not exactly affine (§3.3).
- **N2 lower bound: correct but nearly vacuous empirically.** For the October quadratic map, the bound implies extra MSE ≥ (√0.009361 − √0.007227)² ≈ 1.4e-4. The map's observed log-MSE increase over ρ = 0 is ≈ 4.5e-3, though that is not a matched-covariance comparison. It is a statement about the population matched optimum, not a usable cost estimate. The **constructive** moment-neutral basis is the useful part.
- **N5 (transfer factor): a definition and identity, not a theorem.** It is useful as a reporting statistic. It cannot by itself explain why Surrogate transfers more first-order correction.
- **N8 (exact PRB decomposition): genuinely useful.** On canonical data the first-order approximation misses badly and the exact remainders close the gap (§3.1). It explains why β and PRB diverge.
- **N4: useful, conditional.** It sharpens W08 into a falsifiable test: does the Surrogate's adjustment depend on features beyond the score?

### 2.3 Code and tests

- Both suites pass. `test_shape_transfer.py`: 413 checks in Python 3.13/numpy 2.3 (P's record) and in the original project's environment (Python 3.9.19, numpy 1.26.4, scikit-learn 1.6.1). `test_distance_audit.py`: 72/72, max error 1.1e-14.
- The code is plain numpy/scikit-learn and writes only when given an output path.
- **A2's integration instructions are not runnable as written.** They say `git apply CCAO_v2_research_closure.patch`, but the zip contains no patch. P's own README instead says to copy the two directories in, which is what should be done.

### 2.4 Protocol v0.2 (P/EXECUTION_PROTOCOL.md)

v0.2 resolves all seven A1 criticisms:

- V-loss-first selection;
- native, level and exact-rematch forms for every trained direction, Direct included;
- H/P/F tracks;
- target-PIN exclusion;
- assessment-date availability in Track F;
- tangent tails for quadratic and monotone maps;
- a lexicographic "smallest correction" rule.

It also keeps `[SIGN-OFF]` items explicit. Remaining issues are in §4.

## 3. Package claims tested on canonical CCAO arrays

All numbers below are from canonical arrays. Commands and hashes: [run folder](../../research/review_closure_package_2026-12-14/README.md). Every Slurm output was reproduced by a redundant job to ≤ 1.6e-13.

### 3.1 N8 (exact PRB proxy decomposition): confirmed, and informative

The decomposition reproduces the v1 PRB exactly in 12/12 cases (6 configurations × 2 cohorts). The first-order approximation misses by 0.031–0.037, matching P's table. The decomposition shows *why*: the exponential-ratio remainder Cov(R₁, log V) contributes an almost constant −0.020 to −0.024 to the numerator for every method.

| Held-out | PRB | linear term C + Var(e)/2 | ratio remainder | proxy term |
|---|---|---|---|---|
| ρ = 0 | −0.0885 | −0.0326 | −0.0242 | +0.0018 |
| quadratic b = 1.13, c = −0.06 | −0.0278 | **+0.0038** | −0.0220 | −0.0004 |
| Surrogate ρ = 2.56 | −0.0200 | **+0.0082** | −0.0209 | −0.0008 |

**Implication.** Once the linear term is neutralized, PRB stays about −0.02 because of ratio convexity and tails, which no slope correction targets. This is the strongest new mechanistic result, and it is prediction-only.

> **Correction (2026-12-15).** Two statements above are wrong.
> 1. **Units.** −0.020 to −0.024 is the *covariance-numerator* contribution. In PRB units the remainder is −0.029 to −0.039.
> 2. **Attribution.** "Convexity" does not explain the remainder. Under a moment-matched joint-Gaussian reference the same remainder is ≈ 0 (−0.0014 to +0.0020 PRB), and at linear neutrality the reference PRB is *positive*.
>
> On canonical arrays the remainder is a **between-price-decile** effect (−0.035 to −0.046 PRB; within-decile +0.005 to +0.008), led by the lowest price decile and by sales with ratio > 2× the median. See [stage II execution](../../research/closure_stage2_execution_2026-12-15/README.md) §4.

### 3.2 R03 attribution: A1 is right, and the orthogonality term dominates

β = −MSE/B + mean(e)²/B + Cov(e,f)/B:

- held-out ρ = 0: −0.1697 + 0.0068 + **0.0155** = −0.1474;
- 2025: −0.1550 + 0.0022 **− 0.0085** = −0.1612.

The canonical map's statement that "the ρ = 0 fit is not calibrated (mean residual …)" is wrong in emphasis: non-orthogonality is the main term, and it changes sign between cohorts. The corrected noise thresholds (0.197/0.217) are unaffected, because they use actual variances.

### 3.3 N1 (affine amplification): exact for affine maps; partial for trained Direct

- **b = 1.07 map, canonical folds.** Historical G(map) − 1.07²G(ρ = 0) = 2.95e-7 (held-out) and 3.65e-7 (2025). These equal P's exact finite-operator prediction. Linear extrapolation or an explicit affine term reduces the discrepancy to ~1e-18. P's explanation is exactly right.
- **Trained Direct path,** with b_eff = (1 + β)/(1 + β₀) on the same cohort:
  - held-out: G grows *more* than b_eff²: 1.070 vs 1.058 at ρ = 1.677 (law ≈ 82% of the increase), and 1.286 vs 1.166 at ρ = 100 (≈ 58%);
  - 2025: mixed (1.036 vs 1.061 at ρ = 1.677; 1.201 vs 1.169 at ρ = 100).

  N1 is therefore the right *baseline* explanation, but the finite Direct fits depart from affine expansion. A2's "deterioration is a mathematical consequence of the correction geometry" holds only approximately.
- **Surrogate path.** G falls below baseline only for ρ ≈ 0.1–9 (minimum 0.87× held-out, 0.77× 2025) and exceeds baseline from ρ ≈ 28. The shape benefit is confined to moderate strengths. Report it that way.

### 3.4 dCor gap closed

P's O(n log n) estimator reproduces all 1,508 canonical dCor(e, Y) values to ≤ 1.1e-11, taking 0.3 s per 38k-row array. Together with the earlier recomputation, every metric in the canonical path table has now been reproduced from the frozen arrays by implementations other than the authors' code.

## 4. Feasibility problems the proposals do not resolve

1. **No same-model calibration predictions exist for the held-out and 2025 models.** For the held-out generator (fit on the 344,607-sale development pool) and the 2025 generator (fit on 382,897 sales), the stored `train_predictions` are **in-sample**. The fold generators score only their own validation windows. So every label-using post-hoc map in P's bank evaluated on held-out or 2025 must either be fit on a different generator's out-of-fold predictions or use new base fits:
   - affine at a development target;
   - moment-neutral quadratic;
   - isotonic;
   - piecewise-linear;
   - score + features;
   - residual LightGBM.

   Cross-generator transfer is exactly the lineage problem P's Track H warns about. P's statement that the October quadratic can be reproduced holds only because that map used fitting-block *prediction* moments and the label mean, with grid-chosen b and c. Its "development slope" came from fold-specific constants. **Conclusion: Track H can reproduce historical maps and run the prediction-only audits (N1, N5, N6, N8, dCor, transfer), but the principal comparison needs Track P base refits.**
2. **Cost is small.** Recorded fold-7 fits take ~3 CPU-minutes each (994 trees, n_jobs=1, 310k rows; mean 184 s Direct, 179 s Surrogate, 173 s ordinary). One origin with ordinary, custom-zero, ≤ 8 Direct and ≤ 8 Surrogate is ~18 fits, about 1 CPU-hour. Three origins with three seeds is ~10 CPU-hours, fully parallel on Slurm. Compute does not constrain the decision; sign-off does.
3. **`row_id` is positional in the held-out and 2025 files** (0…n−1, re-indexed per evaluation frame), but development-indexed in the fold files. Any join to the extract (W08 moments, score + features, PIN clustering, townships) must rebuild the canonical loader order and verify row by row, as the authors' `cook_county_ratio_drivers` did. The ΔNL fold hash also depends on these positional IDs. Record this in the protocol manifest.
4. **No implementation of the approved-standard VEI procedure (W01) was found** in this repository, in P, or in the original-project artifacts inventoried in PR #16 §A2 (P1 implements the May 2026 draft); v1 still cites the draft. P's protocol correctly makes it Gate B but does not implement it, so A2's "Experiment I" remains the true critical path.
5. **"Exact rematch on V" plus "selection on V" use the same labels twice** (P §4). This is acceptable for Analysis A as a mechanism comparison, but it biases V-based family selection towards rematched candidates. Either split V or state that the selected-candidate comparison is optimistic for every family equally.

## 5. Scope

AGENTS.md now restricts work to W01/W02/W04, then the frozen CCAO_V2_PROTOCOL comparison. It excludes further synthetic sweeps, new neural or exact-boosting experiments, and unrestricted methodological exploration.

A2's nine-step instruction (archive → W01/W02/W04 → prediction-only audits → October reconciliation → protocol → W06/W08/W11/W12 → W05 → W10 + literature → manuscript) is consistent in *order*. But it bundles P1 work (W05, W08, W10, K-segment, residual LightGBM, conformal remarks) into one mandate. **Recommendation:** adopt steps 1–4 now; run step 5 as the decision point; treat steps 6–9 as separately authorized. P's comparator bank (≈ 11 families × up to 8 settings) is compact enough, but the K-segment baseline should be dropped unless a faithful reproduction exists. P already says so.

## 6. Recommended next actions (in order)

1. **Governance (author).** Archive the 178 unpushed commits (git bundle), the v43 bundle, `extra_corrections/` and the arrays to approved private storage with a SHA-256 manifest and a restore test. Decide on coauthor consent for the public October aggregates.
2. **Fix this repository's wording.** *Done on this branch:* CANONICAL_DATA_MAP §6 and FINDINGS R17–R19 correct the R03 attribution (§3.2), the ΔNL_raw vs G label, the 2016 provenance certainty and the MKI "conservative" wording. Original text is kept.
3. **W01:** implement the approved VEI grouping and E.3 Step 6 inference; recompute on all 336 test arrays; produce an old/new marker table.
4. **W02:** re-anchor the Tier-B0 map to `7f8b3db1`. dCor is now closed (§3.4). Add the N8 decomposition (§3.1) to the v1-trace table for every PRB claim.
5. **Integrate P as proposals:** copy `docs/research/*` and `research/v2_closure_2026-12-14/*` into a branch, with the §2.1 corrections, labelled "proposed, unreviewed". Merge P's EXECUTION_PROTOCOL v0.2 into CCAO_V2_PROTOCOL as v0.2 together with the §4 feasibility notes.
6. **Author sign-off** on Track P design, margins and endpoint hierarchy. Then run the Track P bank on Slurm. A2's stage-1 prediction-only audits (N1, N5, N8, transfer, level) can run immediately alongside.
