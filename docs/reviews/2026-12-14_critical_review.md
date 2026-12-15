# Critical review of all extension directions (14 December 2026)

**Scope.** This review covers every tested, explored, formalized or proposed direction in this repository (T01–T10, E01–E16, W01–W22 and the candidate manuscript text) for the polished v2 of arXiv:2611.27009v1. It checks four things: whether each direction is correct, what evidence it actually has, whether it adds value to the paper, and what to do next.

**Status.** This is a review, not new evidence. Nothing in `research/` was modified. Re-runs were done in a scratch copy, as AGENTS.md requires. New check scripts and their outputs are in `research/review_checks_2026-12-14/`. Evidence labels follow `docs/FINDINGS.md`.

---

## 0. What was actually done for this review

| Check | Result |
|---|---|
| Read all docs, package READMEs, research notes, protocols, scripts, the candidate LaTeX and the result CSVs | Done |
| Re-ran `stage1/theory_checks.py`, `stage2/theory_verify.py`, `stage2/summarize.py`, `stage2/latent_thresholds.py`, `majorizer/majorizer_check.py`, `consolidated/research_checks.py`, `consolidated/vei_2026.py`, `consolidated/spatial_ridge.py --smoke` and `real_data/benchmark.mjs --smoke-test` | All pass. Regenerated summaries equal the archived ones up to last-digit float rounding. |
| **Full re-run of the LightGBM experiments**: `stage2/retuned.py` (432 fits) and `stage1/benchmark.py` with the archived arguments (387 candidates) | **Reproduced.** Same row counts, identical selections and categorical fields, max absolute numeric difference ≤1.6e-10 (stage 2) and ≤1.3e-9 (stage 1). The native/custom parity of 9.97e-9 was reproduced exactly. Environment: Python 3.13.5, numpy 2.3.5, pandas 2.2.3, LightGBM 4.6.0, scipy 1.17.0; repo commit 113690a. This is a same-code re-run on one machine, not an independent reimplementation. |
| Independent re-derivation of every formal claim (by hand), plus new numerical checks (`independent_checks.py`) | See §2. All formal claims are correct under their stated assumptions. |
| Cross-check of every number in `docs/FINDINGS.md` against the artifacts | All verifiable numbers match. One claim (E08's VEI .45% vs 7.50%) has no supporting artifact (§2.2). |
| Comparison with the published paper (arXiv HTML v1: Sections 2–6 and Appendices A–F) | Used to judge novelty and value. **Appendix G (Tables 22–23) could not be retrieved**, so the external-county arithmetic was checked only for internal consistency. Paper numbers quoted below came from a delegated fetch of the arXiv HTML; check them against the PDF before citing. |

**W07 addendum.** The main review was done at commit `113690a`. The W07 neural pilot (`research/neural_w07_20261214`, PR #10; FINDINGS T11, E17, E18) was merged into `main` afterwards (`44624f2`) and is reviewed separately in §3.14:
- T11 was re-derived by hand and checked with an independent brute-force solver (`w07_mixed_checks.py`).
- E17 and E18 were checked against the summary CSVs.
- The MLP runs were **not** re-run, because torch is not installed in the review environment.

Not done: no CCAO or ATTOM data were accessed; no public-data (Ames/King) re-run, because the CSVs are not in the repo; no `curvature.py` or `exact_split.py` re-run (their summaries were regenerated from archived tables only); no full-text prior-art review.

---

## 1. Executive summary

### 1.1 Bottom line

The repository is careful and unusually honest: claims are labelled, negative results are kept, and the formal results are correct. It also contains one insight that should reshape the v2 story.

The findings that matter most, in order:

1. **In-training Direct cannot beat post-hoc affine rescaling at an ideal optimum (T02). The paper's own CCAO table already shows post-hoc doing better in practice.**
   - T02 extends the paper's linear-space Corollary 1 to any class closed under intercept shifts and positive rescaling. Tree ensembles of fixed structure, ridge, GAMs and MLPs with a free output scale all qualify.
   - Consequence: any empirical advantage of Direct over "fit ordinary, then rescale" comes from optimization, regularization or generalization imperfections, not from the objective.
   - Synthetic and public-data experiments agree. Direct beats affine for deliberately small learners (−2.7% to −3.0% log-RMSE) but the gap vanishes after even minimal retuning (−0.01% synthetic; +0.86% to +0.90% King).
   - The published Table 17 (via fetch) shows the same on CCAO. At the matched held-out target β = −0.079, post-hoc C reaches RMSE_log 0.2920 versus Direct 0.3170 and Surrogate 0.3094. R²_P is 0.8966 (post-hoc), 0.8760 (Direct) and 0.8963 (Surrogate).
   - v2 must present post-hoc rescaling as the primary competitor and reposition Direct as an implementation of the same correction in the ideal limit. It should not be presented as a superior method.
2. **Regressivity measured by β_log is mostly an accuracy deficit, and zero β conflicts with calibration (T10).**
   - For any calibrated predictor (E[Y | f] = f, or OLS-calibrated), β_log = −MSE/Var(Y) exactly.
   - So "reduce regressivity" in the penalized metric means "deliberately mis-calibrate". Driving β to 0 is not a sensible target.
   - The paper's Table 16 shows the consequence: the D1-root post-hoc map takes β from −0.147 to −0.011 but VEI from −26.2% to **+14.8%**.
   - This is elementary and has prior art (regression dilution and the sales-ratio literature). It is still the most important framing fact for the paper.
3. **A simple closed-form "price of correction" predicts the realized costs well.**
   - Statement: for a calibrated baseline with slope β₀, the minimum relative log-MSE increase to remove a fraction r of the slope with an affine map is **r²·|β₀|/(1−|β₀|)**. This is exact in-sample and a population lower bound for Bayes predictors.
   - New check, using Table 16 aggregates: it predicts RMSE costs of +7.2% and +11.9%. The paper reports +6.1% and +10.6%.
   - On King static ridge it predicts +0.87% and +3.42%; observed +0.66% and +2.97%.
   - This one line explains every cost number in the paper and gives practitioners a planning rule. **High value, low effort.**
4. **The Surrogate's defensible niche is nonlinear shape (ΔNL), not global slope.**
   - T04 gives the exact population mechanism: f − m = ρ(2av + k₃)/(1 + ρ(a² + v)). It is larger where conditional variance is high, saturates and then vanishes at extreme values, and can be reversed by conditional skewness.
   - The paper's own matched table shows post-hoc beating Surrogate on RMSE and MAE. Surrogate is better only on ΔNL.
   - The critical missing experiment is Surrogate versus a **monotone nonlinear post-hoc map** (spline or isotonic) at matched β, compared on ΔNL. Without it, the Surrogate's claimed advantage is not established.
5. **The headline price-scale R² gains are at least partly a retransformation artifact.**
   - Direct exponentiation of log predictions compresses high prices. Widening the log spread partly offsets this, so price RMSE and R²_P can improve while log loss worsens.
   - Evidence:
     - In 58% of attained stage-1 corrections, price RMSE improved while log-RMSE worsened.
     - In King, the slope-50 policy raised log-RMSE 1.3% but cut price RMSE 6.5%.
     - In Table 6, Direct (c) has R²_P 0.8928 → 0.9006 with essentially unchanged log-RMSE.
   - Price metrics need a common price-scale calibration (smearing, median or price-scale regression). This is a **P0 wording issue**, and the repo already flags it (E01/E10).
6. **Latent-value sensitivity is correct and useful, but it should be stated in interpretable units.**
   - The break-even condition is κ < −(β₀+β₁)/2.
   - Translated with the paper's aggregates, the held-out and 2025 corrections reduce latent covariance unless transaction-specific log-price noise has an SD above about **0.21 log points**. This is arithmetic under stated assumptions (§3.5). It is easier to read than "7.9% of variance".
   - Hou (Nov 2026) must be read in full before any novelty language.
7. **The optimization and algorithm line (exact leaves, exact split scoring, tangential MM, line search) has low value for this paper.**
   - Given T02, a perfect Direct optimizer converges to post-hoc rescaling.
   - Exact leaves alone made the final objective *worse* (E04).
   - The split-scoring "improvement" (E05) was measured against a handicapped comparator (§3.6), not the paper's Direct.
   - Keep one remark about the diagonal Hessian. Defer the rest.
8. **Minibatch and NN theory (T09, T11; pilot E17, E18) is correct but irrelevant to the current paper.** LightGBM computes the global C each iteration. The W07 MLP pilot independently reproduces the T02 pattern: Direct is −0.17% against a selected ordinary + affine reference, and Surrogate is +11%. Keep it for a separate NN paper.

### 1.2 Value map

| Direction | Correct? | Evidence level | Value to v2 | Recommendation |
|---|---|---|---|---|
| T02 affine-closed equivalence, approximation gap, matched-direction rule (T03) | Yes | A/N, synthetic and public-data corroboration, consistent with paper Table 17 | **Very high** (reframes the contribution) | Main text, short theorem; proof in appendix |
| T10 / calibration identity: β = −MSE/Var(Y) for calibrated predictors | Yes (elementary) | A/N/H | **Very high** (framing) | Main text, one paragraph |
| Price-of-correction formula r²\|β₀\|/(1−\|β₀\|) (from T01; new validation here) | Yes | A, plus arithmetic on published aggregates | **High** | Main text plus a one-line check against Table 16 |
| T04 Surrogate conditional moments and counterexamples | Yes | A/N | **High**, if paired with the ΔNL experiment | Appendix C.2; explains ΔNL and overshoot |
| T05 / E15 latent-value sensitivity | Yes | A, arithmetic | **Medium-high** (limitations and robustness) | Discussion and Appendix B, in noise-SD units |
| Price-scale retransformation correction (E01/E10) | Yes | H/S plus published tables | **High (P0)** | Fix abstract, intro and Table 6 wording |
| VEI 2026 / IAAO audit (E14, W01) | Example verified only | N | **High (P0 correctness)** | Must finish before submission |
| Spatial and information ablation (E06, E07, E11–E13) | Numbers correct; confounded comparisons noted | H, public, reused tests | Medium | Appendix illustration at most; the real test is CCAO W05 |
| Real-data GBM pilots (E06–E09) | Transcribed; not re-run | H | Medium-low (corroborative) | Appendix or drop; paper Table 17 is stronger |
| Synthetic benchmarks (E02, E03) | Reproduced | S | Medium-low | Appendix, one paragraph |
| Band policy (E09) | Correct arithmetic; designed post hoc | H | Medium as a *competitor definition* | Add "minimal post-hoc spread within bands" as a baseline |
| Diagonal-Hessian ascent (T07) | Yes | A/N/S | Low-medium | One remark, plus a hypothesis about Table 17 Direct at large ρ |
| Exact split / leaves / MM (T06, T08, E04, E05) | Algebra correct | A/N/S | **Low** for v2 | Defer (W16) or drop |
| Minibatch / NN (T09, T11, E16–E18) | Yes (T11 verified independently) | A/N/arithmetic; S for MLPs | **None** for v2 (E17 is useful corroboration of T02) | Separate follow-on |
| Repeat-sales audit (E10) | Correctly labelled non-estimate | H | Low | Drop from paper; keep as a caution |
| Native parity (E01) | Yes (one configuration) | S | Low | One sentence |
| Structured, local and moment-projection proposals (W12, W17) | Correct decompositions, standard | A (proposal) | Medium (W12 diagnostics) / Low (W17) | W12 diagnostics yes; W17 follow-on |

---

## 2. Verification ledger

### 2.1 Formal claims (T01–T10, THEORY.md)

Each item was re-derived by hand. "Novelty" means plausibility only; no full-text priority check was possible.

| ID | Claim | Verdict | Notes and caveats |
|---|---|---|---|
| T01 | Population Direct optimum f = m + [ρS/(2+ρA)]·a; C = −S/(1+ρA/2); target fraction r costs r²S²/A, relative r²(1−R²)/R² | **Correct** | Special case of T02 with f₀ = m. Relative cost uses the Bayes risk S as denominator. If A = 0, no positive covariance is attainable. |
| T02 | Affine-closed class: f_ρ = μ + [(2+ρB)/(2+ρA)](f₀−μ); C_ρ = −(B−A)/(1+ρA/2) | **Correct** | Proof steps check: calibration of f₀ gives Cov = Var = A; the ray bound gives Var(g) ≥ k²/A; nonpositive k gives J ≥ B + ρB²/2; the scalar optimum follows. New check: brute force over a nonconvex dictionary class never beat the formula. Capping the scale (closure violated) gives a strictly worse J (gap 0.103), showing the assumption is necessary. Extends paper Prop. 2 / Cor. 1 from closed linear spaces. The homogeneous-penalty Ω extension is also correct (A' = Var f₀ + Ω(f₀)). Requires a *global* minimizer; LightGBM's greedy path is not covered, as the repo says. |
| T02b | Approximation gap: matched-k gain ≤ k²ε/[A_g(A_g+ε)] | **Correct** | ε is unknown in practice. Useful as an explanation, not as a computable bound. |
| T03 | At matched development mean and covariance, risk = B − 2k + k²/A_g, so direction choice depends only on corr(g, Y) | **Correct** | Important implication that is not used enough (§3.1): matched comparisons at different targets k select **the same direction**. Verified: in stage 2, 100% of selected configurations and strengths are identical across the 25% and 50% targets. Those rows are therefore **not separate evidence**. |
| T04 | Surrogate unrestricted minimizer f − m = ρ(2av+k₃)/(1+ρ(a²+v)); derivative formula; two counterexamples | **Correct** | Re-derived. Counterexample moments check (variance 1, k₃ = ∓3.75; C = −1 + 8ρ/(1+5ρ) with root at 1/3; C = −1 − 1.75ρ/(1+2ρ)). New Monte Carlo check with continuous skewed conditionals: error 2e-16 (exact identity in the empirical measure). The weight convention w = 1 + ρ(Y−μ)² matches paper Eq. 23. Population or unrestricted only; the paper's Prop. 4 covers fixed linear spaces. |
| T05 | C_V = C_Y + Var(U) under E[U \| X] = 0 and Cov(V, U) = 0; Gaussian observational equivalence; C_V = (r−q)S; minimax midpoint; break-even κ < −(β₀+β₁)/2 | **Correct** | Break-even equivalence brute-checked on 1e5 random cases. Needs f = f(X) only (no use of sale-specific information) and *classical* noise; non-classical errors (Cov(V, U) ≠ 0, e.g. distressed or non-arm's-length sales at the low end) change the formula, as the repo notes. |
| T06 | Exact rank-one leaf solution (Sherman–Morrison) and split score ½[U − αV²/(1+αW)] | **Correct** | Gradient 2e + ρCc and Hessian 2I + (ρ/n)cc' for nJ are verified. Standard linear algebra; the novelty is at most the application. |
| T07 | Diagonal Newton can ascend; exact line search gives descent | **Correct** | Example re-derived exactly: J = 65 → 570.8 (diagonal) versus 52.65 (exact). The diagonal underestimates curvature along c by about a factor of n for the rank-one term. |
| T08 | Tangential majorizer; minimum-trace diagonal D = (Σ\|c\|)·diag(\|c\|)/n | **Correct** | Short proof: for D ≻ 0, D ⪰ vv' iff v'D⁻¹v ≤ 1, and Cauchy–Schwarz gives (Σ\|v_i\|)² ≤ (Σd_i)(Σv_i²/d_i) ≤ Σd_i. Random search found nothing better. A known result (McGaffin–Fessler type); not novel. |
| T09 | Naive minibatch E[C_b²] = (1−γ)C² + γE[Z²]; U-statistic correction; finite-population version | **Correct** | Exact enumeration (repo) and Monte Carlo (new; relative error 2e-4) agree. Standard U-statistic material. |
| T10 | β = −(1−R²_log) + [Cov(e, f) + (Ee)²]/B; nested information identity | **Correct** | Remainders recomputed from `spatial_baseline.csv`: −0.0041, −0.0106, +0.0104, +0.0059. These are small, so β ≈ −(1−R²) holds closely in the pilots. |
| THEORY | Calibration identity E[Y \| f] = f ⇒ Cov(f−Y, Y) = −MSE | **Correct** | The paper's Remark 1 and Cor. 1 (C₀ = −‖f₀−y‖²) already contain the in-sample version; v2 should make the general calibrated-predictor statement explicit. |
| THEORY | Within/between decomposition; moment projection δ* = g'A†d | **Correct** | Law of total covariance and standard projection. Not new. |

**Notation risk (P0):** the paper uses Direct (ρ/2)C² with LightGBM derivatives scaled by n/2 (g_i = e_i + (ρ/2)z·c_i, h_i = 1 + ρc_i²/(2n)). The repo uses nJ scaling (g = 2e + ρCc, h = 2 + ρc²/n). Both are consistent with the same minimizer and the same ρ. But the Surrogate's ρ has **no ½**, and the normalized strength ρ̃ = ρ·Var(y) does **not** equalize the two families (the paper says so). Any v2 text must state which ρ is meant.

### 2.2 Empirical claims (E01–E16)

| ID | Verdict | Detail |
|---|---|---|
| E01 | **Verified and reproduced** | Parity 9.966e-9 reproduced exactly. One configuration only. |
| E02 | **Verified and reproduced** | 387 / 243 / 36 rows. Direct 3.75% vs affine 6.41%. Surrogate 7.04%/7.32% vs 2.34%/2.37%. Direct wins 9/9; Surrogate (normalized) wins 1/9. |
| E03 | **Verified and reproduced** | −2.73%/−3.01% (small); −0.0098%/−0.0089% (all); Surrogate +0.76%/+0.80%; slope gains 25.63/51.19 vs 25.59/51.16. **Caveat:** the 25% and 50% rows use identical directions (T03), so "12/12 at each target" is one set of 12 comparisons, not two. |
| E04 | **Verified (summary)** | Zero upward steps. Exact and line-search final J is *worse* than diagonal at every positive strength, e.g. at s = 32: 0.1249 and 0.1359 vs 0.1057. |
| E05 | **Verified (summary)**, but comparator issue | 0.45% / 5.51% / 13.49% and 8/9 are correct. Both arms use **exact** leaves, and E04 shows exact leaves underperform diagonal leaves at fixed η. The "improvement" is therefore over a handicapped baseline, not over the paper's Direct (diagonal split plus diagonal leaf). n = 1200, one seed per regime. |
| E06 | **Verified** against transcribed CSVs | 32–34% log-RMSE and 45–64% slope reductions recomputed. Transcriptions of connector runs; the local JS companion has not been run on the data. |
| E07 | **Verified** against CSVs | 41.3%, 63.5%, 0.86%/0.90%, 2.23%/2.39% and the CIs. Consistency check: with the β ≈ −MSE/B identity, a 41.3% RMSE drop implies a 65.5% MSE drop against an observed 63.5% slope drop, which is consistent. |
| E08 | **Partly unverifiable** | +7.45% is in `standalone_matched_logrmse.csv`. **The VEI figures 0.45% vs 7.50% appear only in `research_notes.md`; no artifact contains them.** Ames 2009/10 VEI overshoot (−1.07 → 7.74; −0.52 → 3.65) is verified in `band_policy.csv`. |
| E09 | **Verified** | Spread 1.04; PRB −0.0443; VEI −9.68; log-RMSE −0.19%; COD +0.097 pp; Ames 2008 fails both bands. The policy was designed after seeing pilot results. |
| E10 | **Verified**, correctly labelled | 175 pairs; median +56%; shares 7.8–14.2% are confounded and are not noise estimates. |
| E11, E12 | **Verified** | 30.1%/50.2%; 32.0%/28.4%; 49.9%/49.0%; 45.4%/52.4%. |
| E13 | **Verified**, but the identity is tautological here | Direct in `spatial_ridge.py` is *constructed* as the affine rescaling, so "Direct = affine" carries no empirical information. The Surrogate's extra cost of +0.30% to +0.36% is verified for the enhanced information set; it is about +1.0% for static 2014-11. |
| E14 | **Verified** (worked example only) | Maximum discrepancy 0.0048 pp. Tie rules, the final PDF and canonical predictions are still pending. Note the paper itself calls the VEI band an *exposure-draft* proposal; v2 wording depends on W01. |
| E15 | **Verified arithmetic** | 7.90 / 7.62 / 5.83 / 9.39 / 9.12 / 7.35%. The Table 22–23 inputs could not be checked against the paper (Appendix G not retrieved). Whether those "slopes" are β_log or PRB matters, and is unverified. |
| E16 | **Verified arithmetic** | 23.37% and 96.94%; minimum batch of 66 at zero correction. |
| T11 | **Correct** | Mixed objective E[e²] + αC²/2 + τE[e²c²]. The solution f = m_τ − αCa/(2w) and the limit C∞ = C∞,Sur/[1 + ((1−γ)/γ)E[a²/D]] were re-derived by hand. An independent BFGS check on 300 random finite-support cases matched (closed-form objective never above BFGS; predictions within 1e-6, the solver tolerance), and both limit examples matched to ~1e-9. Population or unrestricted only; B2P-Corr (2026) limits generic novelty. |
| E17 | **Consistent with summary CSVs**; not re-run | Selected-family differences −0.174 / −0.241 / −0.322 / −0.330 / +11.134% and the win shares are in `selected_summary.csv`. **Caveat (T03):** the 18 "target/run pairs" use matched-development selection, so the 25% and 50% targets should pick the same direction. That means about 9 independent comparisons, not 18. This is expected from T03 and verified for stage 2, but not checkable for W07 because the seed-level table was not transferred to GitHub. |
| E18 | **Consistent with summary CSVs**; not re-run | A gradient diagnostic at six frozen networks; correctly scoped by the authors. |

---

## 3. Direction-by-direction assessment

### 3.1 Affine-closed equivalence and matched learned directions (T02, T03; W06, W09)

**What it says.** If optimization were exact over any class that allows intercept shifts and positive rescaling, the Direct solution is the ordinary solution stretched about the mean, at every ρ. Training-time Direct and post-hoc affine rescaling coincide in that ideal case.

**Correctness.** Verified (§2.1). Scope: a global minimizer exists, the class is affine-closed, and the risk is squared log error. It says nothing about price-scale metrics, VEI or PRB, or test-set behaviour.

**Prior art and novelty risk.**
- The paper already proves the closed-linear-space version (Prop. 2, Cor. 1).
- Treder et al. (2021) and Lee & Chen (2026, OCR) cover correlation and outcome-calibrated constraints.
- The nonlinear extension is a short argument, so treat it as a clarifying generalization, not a headline theorem.
- **Do not claim priority** until Lee & Chen and Treder are read in full.

**Value to the paper: very high.** It changes what the paper can honestly claim:
- **Overclaim to remove:** implying that building the correction into training yields a better accuracy–equity frontier than post-hoc adjustment. Theory says no at the optimum. The paper's own Table 17 says no on CCAO (post-hoc RMSE 0.2920 vs Direct 0.3170). The repo's synthetic and public pilots agree once learners are minimally tuned.
- **What survives:**
  1. The characterization itself: a clear account of when and why in-training correction equals post-hoc.
  2. Direct as an operationally convenient, auditable implementation inside CCAO's software. The paper says it was incorporated.
  3. The Surrogate's *nonlinear* effect (§3.4).
  4. The operational selection framework (bands, constrained, Nash).

**What the evidence actually shows (mechanism).** The Direct gradient is 2e + ρCc. With C < 0, the extra term pushes predictions toward the centered labels, which works like a larger effective learning rate on the signal. For an under-fit booster (35 trees, or 30 iterations), that buys accuracy along the right direction. Retuning removes the advantage:

| Comparison | Small learner | Retuned |
|---|---|---|
| Synthetic | −2.7% | −0.01% |
| King | −2.2% | +0.9% |
| Ames | −0.8% to −3.3% | −0.7% to +2.2% |

The "retuned" grids are still tiny (four configurations; depth {2, 3} × {30, 100–120} iterations), so the true gap for a well-tuned learner is probably even smaller. This is a hypothesis consistent with all evidence. A direct test would compare small-Direct with ordinary boosting at a larger learning rate.

**Under-used implication of T03.** At matched development mean and covariance, direction quality is *only* the correlation with Y. Hence:
- Report out-of-sample corr(f, Y), or A_g, as the direction metric. In stage 2 the sign of the RMSE difference agrees with the sign of the test-correlation difference 88.5% of the time.
- Stop presenting several targets as separate replications.

**Recommended v2 text.** A short theorem: "affine-closed equivalence plus approximation gap". Add a sentence that differences between training-time and post-hoc corrections therefore reflect optimization or regularization rather than the objective. Put post-hoc affine (and monotone post-hoc) in the main results table next to Direct and Surrogate at matched development targets.

### 3.2 Calibration identity and "regressivity as an accuracy deficit" (T10, THEORY calibration remark)

**What it says.** For an OLS-calibrated predictor, β_log = −MSE/Var(Y) exactly. For the Bayes predictor, β = −(1−R²) even if valuations are perfectly fair with respect to latent value.

**Correctness.** Verified. The pilots' remainders are within ±0.011 of the identity.

**Novelty.** None. This is regression dilution, known in the assessment literature since at least the 1990s (e.g. Clapp 1990), and is why IAAO's PRB uses a value proxy. The paper's Remark 1 already gives the in-sample case.

**Value: very high for framing**:
- It explains why richer information "reduces regressivity" (E06, E07, E11, E12): that is mostly an accuracy gain. The repo's King numbers fit it (65.5% predicted vs 63.5% observed).
- It explains why zero β requires deliberate mis-calibration and why β → 0 overshoots VEI: Table 16 shows β −0.0106 with VEI +14.77%.
- It is the strongest argument for choosing correction targets on **VEI/PRB bands**, not on β = 0. The penalty targets the sale-price-conditioned covariance that IAAO deliberately avoids with a proxy.

**Recommendation.** Main text, early (Section 2 or 3). Frame β as the training surrogate and VEI/PRB as the evaluation targets, and say plainly that they disagree by construction.

### 3.3 Price of correction (from T01/T02; new quantitative check)

**Statement (exact in-sample for affine maps of a calibrated g; population lower bound for Bayes).** Removing a fraction r of a calibrated predictor's slope β₀ along its own direction increases MSE by at least the factor r²|β₀|/(1−|β₀|). Derivation: R(k) − R(A_g) = (k − A_g)²/A_g, with k − A_g = r|β₀|B and A_g = (1−|β₀|)B.

**Check against published and pilot numbers** (arithmetic only; RMSE % = 100(√(1+ΔMSE) − 1)):

| Case | r | Predicted ΔRMSE | Observed ΔRMSE |
|---|---|---|---|
| CCAO held-out, Table 16 D1 root (β −0.1474 → −0.0106) | 0.93 | +7.2% | +6.1% |
| CCAO held-out, Table 16 b_max (→ +0.0309) | 1.21 | +11.9% | +10.6% |
| King 2014-11 static ridge, 25% / 50% | 0.25 / 0.5 | +0.87% / +3.42% | +0.66% / +2.97% |
| King 2015-03 static ridge, 25% / 50% | 0.25 / 0.5 | +1.07% / +4.21% | +0.00% / +2.45% |

The 2015-03 and comparables rows are confounded. Their "observed" cost includes a level correction to the development mean, which the uncorrected baseline lacks; the test-period median ratio was 0.926–0.939 (§4). Otherwise the formula is a slightly conservative predictor of realized cost.

**Value: high.** One line explains the cost numbers across the paper, gives assessors a planning rule ("at |β| = 0.15, halving β costs at least 4.4% MSE ≈ 2.2% RMSE"), and links directly to the 2% development budget in the paper. **Recommendation:** add it as a corollary next to the paper's Prop. 3, which is its fixed-space analogue.

### 3.4 Surrogate conditional-moment mechanism (T04; W08)

**Correctness.** Verified, including both counterexamples and a new check with continuous skewed conditionals.

**Value: high, but only together with an experiment.** The formula makes falsifiable predictions:

| Prediction | Implication |
|---|---|
| The adjustment scales with v(x) | Surrogate moves predictions most where noise is highest, typically the low-value segment. |
| It is non-monotone in a: it peaks at moderate \|a\| and decays like 2v/a at the extremes | This is exactly a ΔNL-type shape change. |
| It is shifted by k₃ | Left-skewed low-end residuals, such as distressed sales, can weaken or reverse it. |

Together these give a principled explanation for the paper's finding that Surrogate improves ΔNL while post-hoc does not.

**Critical missing comparison.** Post-hoc *affine* cannot change shape, so a ΔNL advantage over it is unsurprising. The fair competitor is a **monotone nonlinear post-hoc map**: the stage-1 `monotone_piecewise`, isotonic regression, or a spline calibrated to the same development β. Stage 1 implemented it but compared only log-RMSE, VEI and PRB, not ΔNL. At the 25% target, monotone post-hoc had +COD 0.48 vs Surrogate's 2.90 and similar PRB gains. **Run it on CCAO predictions with ΔNL as the endpoint.** If monotone post-hoc matches Surrogate on ΔNL at lower cost, the Surrogate's last distinctive advantage disappears, and the paper must say so.

**Recommendation.** Appendix C.2 gets the formula and the two counterexamples, framed as "why Surrogate can overshoot or worsen". The main text gets one sentence and the ΔNL experiment.

### 3.5 Latent-value sensitivity (T05, E15, stage-2 county thresholds; W10, W18)

**Correctness.** Verified. Classical-error assumptions are explicit, which is good.

**Value: medium-high, as robustness and limitation.** It answers the obvious referee objection that sale prices are noisy. Two improvements:

1. **Express thresholds in noise-SD units.** If the baseline is approximately calibrated, Var(Y) ≈ MSE/|β₀|, which gives about 0.568 (held-out) and 0.483 (2025) from the Table 16 aggregates. The D1-root thresholds κ = 7.90% and 9.39% then correspond to transaction-noise SDs of about **0.212 and 0.213 log points** (≈ 24% price noise). The correction improves latent covariance unless idiosyncratic noise is at least that large.
   - Replace the implied Var(Y) with the actual development variance before publication.
   - Compare with sourced estimates of idiosyncratic sale-price dispersion. **No such estimate exists in this repo yet, and none should be asserted.**
2. **State the opposite risk too.** Under pure-noise residuals (q = 0), the Bayes predictor is latent-neutral and *every* correction creates latent progressivity. Stage 1 shows this: Direct at the 50% target worsened |latent covariance| in 6/9 runs at q = 0 and improved it in 9/9 at q = 1.

**Caveats.**
- The external-county thresholds depend on whether Tables 22–23 report β_log or PRB and on the unreported corrected sign. Both are unverified here (Appendix G not retrieved).
- Non-classical noise, such as low-end non-arm's-length sales, breaks the formula.
- **Read Hou (Nov 2026) in full**: it is the closest theory and may already contain the decomposition.
- The repeat-sales audit (E10) should not be used for κ. The repo's caution is correct, and the King sample (175 selected pairs, median +56%) is unsuitable.

### 3.6 Optimization and algorithms: diagonal Hessian, exact leaves, line search, exact split, MM (T06–T08, E04, E05; W16)

**Correctness.** All algebra is verified, and the experiments reproduce their summaries.

**Value for v2: low.**
1. **T02 caps the payoff.** A perfect Direct optimizer approaches post-hoc affine rescaling, at least in-sample, so better optimization of Direct cannot beat the post-hoc competitor on the training objective.
2. **E04 is negative.** Exact leaf curvature and line search gave *worse* final objectives at fixed η and iteration budgets, by 1–30%. The honest summary is that the paper's diagonal-Hessian Direct is not harmed at tested strengths (up to 32), which is a mildly reassuring finding *for the paper*.
3. **E05's comparator is not the paper's method.** Both arms use exact leaves, which E04 found inferior, so the 0.45%–13.5% improvement is over a handicapped baseline. Strengths 8 and 32 are stress levels, n = 1200, one seed per regime, and slopes are unmatched.
4. MM and Sherman–Morrison are established. The trace-minimal majorizer is a known construction.

**One item worth keeping, as a hypothesis.** Paper Table 17 reports Direct needing ρ = 86.85 at the β = −0.079 target. That is roughly normalized ρ̃ ≈ 49 if Var(Y) ≈ 0.57, outside the tested range (≤32) and where diagonal-Hessian overshoot (T07) is plausible. Direct's poor RMSE there (0.3170) may partly be an optimization artifact.
- The cheapest fix is not a new solver; just use post-hoc rescaling, the ideal limit.
- A remark in D.2 is appropriate: the Hessian is diagonal, extreme ρ can overshoot, a line search is a safe guard, and the observed Table 17 gap is consistent with this.

**Recommendation.** One remark plus the counterexample in Appendix D. Move W16 to "no-go unless a practical-strength, slope-matched, test-set gain over post-hoc is shown on real data".

### 3.7 Minibatch and NN stochastic objectives (T09, E16; W07)

**Correctness.** Verified. The diagnostic arithmetic is verified.

**Value to v2: none.** The paper uses full-batch LightGBM gradients; C is global. This is a sound basis for a *separate* NN or fairness-loss paper, because naive batch-squared covariance penalties are common in the fairness-loss literature. Stochastic compositional optimization and B2P-Corr are prior art. Ridge or GAM tracks (W07) are only useful as T02 demonstrations, which E13 already shows by construction. The W07 MLP pilot is assessed in §3.14.

### 3.8 Synthetic benchmarks (E02, E03)

**Strengths.**
- Exactly reproducible (confirmed).
- Development-only selection.
- Protocols written before stage-2 runs.
- Fallbacks included.
- Negative results retained.

**Weaknesses.**
- The data-generating process is far from CCAO: β ≈ −0.45 vs −0.15, price R² ≈ 0.46 vs 0.89. This exaggerates any optimization gap.
- Fixed 35-tree learner in stage 1.
- Unequal candidate budgets: 4 ordinary vs 16 per penalized family. This favours the penalized families, and they still did not win after retuning.
- Same data-generating process as stage 1.
- 25%/50% redundancy (T03).

**Value.** Medium-low. One appendix paragraph: "with small fixed learners Direct appears better; minimal retuning removes the difference, as T02 predicts."

### 3.9 Real public-data pilots: Ames and King GBM, band policy, repeat audit (E06–E10)

**Strengths.**
- Chronological splits.
- Same-ID exclusion.
- Development-only selection.
- Clear statement that tests are reused and exploratory.
- Paired cluster bootstrap.

**Weaknesses.**
1. Results are **transcriptions**; the local companion has never been run on the data, so numerical parity is unconfirmed.
2. The learner is a custom JS booster with a minimal grid.
3. Ames cohorts are small (301 test sales in 2010) with decile VEI.
4. King is a Kaggle mirror with no qualification filter and unverified feature vintages.
5. The band policy was designed after seeing the pilots.
6. E08's VEI numbers lack an artifact.

**Value.** Corroborative only. The paper's own CCAO Table 17 is stronger evidence for the same conclusion. The **band policy idea** is valuable as a competitor *definition*: the smallest post-hoc spread change that brings development VEI and PRB into bands within an accuracy budget, with abstention. That is a transparent operational baseline against which the paper's constrained and Nash rules should be compared. Drop the repeat audit from the paper.

### 3.10 Spatial and historical information (E11–E13; W05, W13)

**Correctness.** Numbers verified. The feature construction respects as-of cutoffs (30-day assumed lag, same-ID exclusion, frozen development/test history).

**Interpretation issues.**
1. By the T10 identity, "information reduces regressivity" is largely "information reduces MSE". That is true and important, but not a separate mechanism. The non-trivial part is that the proxy-based VEI and PRB also fell 45–52%.
2. Comparisons between the "ordinary" rows and the corrected rows are confounded by **level recalibration**. Corrected rows use the development mean as intercept; ordinary rows do not. With rising 2015 prices (test median ratio 0.926–0.939), affine "corrections" *improve* test RMSE by up to 3.7%. The protocol's "mean-only reference" exists for this reason, but the spatial tables do not report it.
3. Direct = affine by construction (E13).
4. One market, retrospective static attributes, and reused tests.

**Value.** Medium for the *story* (information before penalties, consistent with Smith et al.). As evidence it is an appendix illustration at most. The paper-relevant version is W05 on CCAO with verified as-of features, which needs data access.

### 3.11 IAAO 2026 VEI and metric audit (E14; W01)

**Correctness.** The worked example is reproduced (R6 and R7 within 0.005 pp). The implementation follows the stated group rules (≤50: halves; 51–500: quartiles; ≥501: deciles).

**Value: high, and it is P0.** If the September 2026 standard formally adopted VEI and its bands, the paper's "exposure-draft, proposed not adopted" wording is outdated and every VEI must be recomputed with the final grouping and tie rules. The stale-cache problem with the IAAO endpoint is real; archive the exact PDF and its hash. Until then, avoid all compliance language (the repo already says so).

### 3.12 Structured, local and multi-moment equity (W12, W17)

The decompositions are correct and standard. **W12 diagnostics** (within/between decomposition, fixed observed-price bins, township profiles, worst-group harm) add value because a global β or PRB can hide local offsets and the Surrogate's claimed advantage is shape. **W17 new objectives** are follow-on work. Develop them only if W12 reveals material, supported local problems, as the repo's own stop rule says.

### 3.13 Proposed, unexecuted directions (W13–W15, W18–W20)

| Item | Assessment |
|---|---|
| W14 CCAO shadow validation | The most valuable *external* evidence, and feasible because Direct is in CCAO's public software. It should compare baseline, Direct, Surrogate, **post-hoc affine and monotone post-hoc** on a frozen future cycle. |
| W13 fresh benchmark | Needed for any confirmatory claim, since all current tests were seen. |
| W15 robust penalty selection | Reasonable, but after T02 the decision variable may simply be the post-hoc spread b; the selection logic transfers directly. |
| W18–W20 | Separate projects: identification, tax microsimulation, GNNs. Keep out of v2. |

### 3.14 W07 neural pilot addendum (T11, E17, E18; merged after the main review)

**Correctness.**
- **T11 (mixed Direct–Surrogate population solution and non-vanishing limit): correct.** I re-derived it by completing the weighted conditional square and solving the scalar fixed point for C. An independent brute-force optimizer agrees (§2.1).
- **Key qualitative result:** a fixed-size naive minibatch penalty does not drive covariance to zero as ρ → ∞, and can even make it progressive (C∞ = 3γ/(4+γ) > 0 in the symmetric example). It is a clean, specific statement and the most defensible original element of W07, subject to the authors' own B2P-Corr comparison.

**Empirical pilot.** 234 MLP fits on the stage-1 synthetic data-generating process, three seeds.
- **Strengths:**
  - Identical initializations and paired batch draws.
  - Development-only selection.
  - Signed and absolute slopes reported separately.
  - Clear statement that a deterministic mixture is not minibatch training.
- **Weaknesses:**
  - Only two (large) penalty strengths.
  - A fixed update budget is not compute-matched across batch sizes.
  - Nine runs, with the 25%/50% targets probably duplicating directions (T03).
  - The same synthetic data-generating process as stages 1 and 2.
- **Most informative finding:** the apparent 5–6% Direct advantage over the full-batch ordinary MLP almost disappears against the selected ordinary + affine reference (−0.17%). This is the same under-fitting mechanism as in §3.1, now replicated in a third model family, and it corroborates T02.
- **Robustness:** the unbiased U-statistic gave unstable signs at b = 32 (4/9 progressive), so variance matters more than bias in practice.

**Value.** None for v2 beyond, at most, one sentence citing E17 as cross-family corroboration that in-training correction tracks post-hoc rescaling once the ordinary reference is tuned. As a separate paper it needs:
- low and mid penalty strengths;
- compute-matched budgets;
- independent optimizer and data seeds;
- a full comparison with B2P-Corr;
- real chronological data.

---

## 4. Cross-cutting issues found in the repository

1. **Redundant targets.** Stage-2 and real-data matched comparisons at 25% and 50% use the same selected direction (T03; 100% identical in stage 2). Report them as one comparison and use test correlation as the direction metric.
2. **Level-shift confound.** In the spatial and consolidated tables, "uncorrected" predictions are not level-matched to the development mean while corrected ones are. Add a mean-only row everywhere, as PROTOCOL E3 already prescribes; the band-policy table does this correctly.
3. **Handicapped comparator in E05** (§3.6).
4. **Unequal tuning budgets** favour penalized families. The conclusion ("no advantage after retuning") survives, but magnitudes should not be quoted as fair frontiers.
5. **Unverifiable number.** E08's VEI 0.45% vs 7.50% has no artifact. Either add the source output or mark it as transcription-only.
6. **Transcribed real-data results** have not been re-executed. Running `benchmark.mjs` on the hashed CSVs is cheap (needs only the two public files) and should precede any citation.
7. **Price-scale conventions.** Many tables report direct-exponentiation price RMSE alongside log loss. The repo already reports smearing and median variants in stage 2 (differences mostly within ±0.5%); make the common calibration the default everywhere.
8. **Readability.** FINDINGS, THEORY, PROTOCOL and the notes are written in a very compressed, telegraphic style ("Match development means and covariance to 25%..."). Coauthors and reviewers will struggle. Before W21/W22, rewrite the key paper-facing items (§5) in full sentences with numbered assumptions.
9. **Novelty hygiene is good, with gaps.** Several key sources were "abstract only" (Hou 2026) or not compared in full (Lee & Chen 2026, Treder 2021, Kuo 2021). For T02, T04 and T05 these are mandatory reads before any "we show" language.
10. **Test exposure** is correctly acknowledged everywhere. Keep it that way; nothing here is confirmatory.

---

## 5. Recommended v2 story and the most critical next steps

### 5.1 A defensible v2 narrative

> Covariance-guided training reduces a sale-price-based regressivity measure. That measure is mechanically tied to accuracy (β = −MSE/Var(Y) for calibrated predictors) and to transaction noise, so the objective is to reach professional VEI/PRB bands at minimum accuracy cost, not zero covariance. At an ideal optimum, in-training Direct equals post-hoc rescaling (affine-closed theorem), with a closed-form accuracy price r²|β₀|/(1−|β₀|). On CCAO, post-hoc rescaling is at least as accurate at matched targets. The Surrogate differs by reshaping predictions nonlinearly, explained by conditional variance and skewness; whether that beats monotone post-hoc calibration is tested directly. Conclusions are robust to classical transaction noise below about 0.21 log-point SD. Richer information reduces measured regressivity mainly by improving accuracy.

This is less "method wins" than v1, but every sentence is supported or testable. It also turns the paper into a clear guide for practitioners, which fits a CCAO coauthored paper.

### 5.2 Prioritized actions

| Priority | Action | Effort | Why |
|---|---|---|---|
| **P0** | Fix wording: price-scale retransformation (report smearing or price-calibrated R²), log-RMSE cost over budget, no superiority-by-nonsignificance (E01, E10) | Low | Prevents the most likely referee objection |
| **P0** | Finish the IAAO 2026 audit (archive PDF; recompute VEI with R6/R7 and ties) (W01) | Low-medium | Correctness of the main metric |
| **P0** | Put post-hoc affine as the main comparator next to Direct and Surrogate in the main table; cite Table 17 honestly | Low (data exist) | The paper's own evidence demands it |
| **P1** | Add the T02 theorem (short) plus the approximation gap, and the price-of-correction corollary with the Table 16 check | Low | Highest-value theory; elementary, verifiable |
| **P1** | Calibration-identity framing (β vs VEI/PRB; why β → 0 overshoots VEI) | Low | Central interpretation |
| **P1** | **ΔNL experiment:** Surrogate vs monotone (spline or isotonic) post-hoc at matched development β, on CCAO development folds, then the held-out set flagged as previously seen | Medium (needs CCAO predictions) | Decides whether the Surrogate has any distinctive advantage |
| **P1** | T04 formula in Appendix C.2; cross-fit v(x) and k₃(x) on CCAO development data to test the predicted adjustment profile | Medium | Mechanism evidence for the ΔNL claim |
| **P1** | Latent sensitivity in noise-SD units, using actual Var(Y); read Hou (2026) in full first | Low | Robustness section |
| **P1** | Full-text prior-art comparison: Lee & Chen, Treder, Kuo, Hou, Candogan–Han–Lu | Medium | Novelty language |
| P2 | Run `benchmark.mjs` on the hashed public CSVs to confirm the transcriptions; add mean-only rows to the spatial tables; fix the E08 artifact | Low | Repository hygiene |
| P2 | W14 shadow validation with post-hoc competitors on a frozen future cycle | High (access) | Only route to confirmatory evidence |
| Defer | Exact split, MM, line search (W16); minibatch/NN (W07, T09); GNN (W20); tax microsimulation (W19); identification (W18) | n/a | Little value for v2; separate papers if pursued |
| Drop from paper | Repeat-sales audit numbers; synthetic stage-1 latent tables beyond one sentence | n/a | Weak or redundant |

### 5.3 Formal statements ready to polish (all verified here)

1. **Theorem (affine-closed equivalence).** Assumptions: F is closed under f ↦ a + bf (a ∈ ℝ, b > 0); a global nonconstant squared-loss minimizer f₀ exists; B > 0. Then f_ρ = μ + [(2+ρB)/(2+ρA)](f₀−μ) and C_ρ = −(B−A)/(1+ρA/2). The extension holds with a degree-two homogeneous, intercept-invariant penalty, using A' = Var f₀ + Ω(f₀). *State the global-optimization scope explicitly.*
2. **Proposition (matched directions).** At equal mean and positive covariance k, R = B − 2k + k²/A_g. The optimal direction maximizes corr(g, Y) independently of k. Approximation gap ≤ k²ε/[A_g(A_g+ε)].
3. **Corollary (price of correction).** For a calibrated g with slope β₀ < 0, moving to slope (1−r)β₀ along g raises MSE by exactly r²|β₀|/(1−|β₀|) relative to calibrated MSE. For the Bayes predictor this is the minimum over all functions of X.
4. **Proposition (calibration conflict).** If E[Y | f] = f, then Cov(f−Y, Y) = −E(f−Y)². Zero residual–outcome covariance and calibration are incompatible unless the fit is perfect.
5. **Proposition (Surrogate mechanism).** The unrestricted weighted minimizer satisfies f − m = ρ(2av + k₃)/(1+ρ(a²+v)), with the two counterexamples (symmetric overshoot; skew-induced worsening).
6. **Proposition (classical-noise break-even).** Under Y = V + U, E[U | X] = 0 and Cov(V, U) = 0: latent covariance = observed covariance + Var(U), and a correction β₀ → β₁ > β₀ reduces |latent covariance| iff κ < −(β₀+β₁)/2.

---

## 6. Reproducibility notes for this review

- Commits reviewed:
  - `113690a56c84c69760ff3e0bb7939ae7687e1776` (main review). Its `research/` tree is identical to `main` apart from the W07 additions.
  - `44624f2` (`main`, W07 addendum §3.14).
- W07 check: `w07_mixed_checks.py` and `w07_mixed_checks_output.json` (numpy/scipy; torch MLP runs not repeated).
- Environment: conda `fairness_env`, Python 3.13.5, numpy 2.3.5, pandas 2.2.3, LightGBM 4.6.0, scipy 1.17.0, Node 22.
- Scripts and outputs: `research/review_checks_2026-12-14/`
  - `independent_checks.py` and `independent_checks_output.json`: new derivation checks, cost-formula table, T03 redundancy check, row counts.
  - `compare_rerun.py` and `lightgbm_rerun_comparison.txt`: stage-1 and stage-2 re-run against the archive.
  - `environment.txt`.
- Commands:
  - `python stage2/retuned.py --out rerun`
  - `python stage1/benchmark.py --out rerun_results --seeds 71 93 117 --ntrain 2000 --ndev 1500 --ntest 4000` (single-threaded BLAS/OMP)
  - Run both in a copy of `research/`.
- Paper facts (Tables 6, 16, 17; Props. 2–4; metric definitions) came from a delegated fetch of the arXiv HTML. Appendix G was not obtained. Verify every quoted paper number against the PDF before using it in the manuscript.
