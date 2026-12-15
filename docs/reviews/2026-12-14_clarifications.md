# Dated clarifications to the 2026-12-14 reviews (consolidation pass)

**Status.** This file clarifies wording in the 2026-12-14 review series:

- [critical review](2026-12-14_critical_review.md)
- [response](2026-12-14_response.md)
- [second-pass review](2026-12-14_second_pass_review.md)

It changes no numerical result, and the original documents stay as they were. Where a statement below conflicts with earlier wording, this file controls.

**Method.** The pass used existing artifacts and hand derivation only. It ran no new experiments or model fits.

---

## C1. T12 and R08: what the synthetic contrast does and does not isolate

- **The identity stands.** For positive weights w, the weighted-risk minimiser f_w over all functions of X, and any h measurable in the score S:

  R_w(h) − R_w(f_w) = E[w(h − f_w)²]

  The cross term vanishes by the weighted first-order condition. The excess is zero iff f_w is a function of S. This is elementary and makes no metric-dominance or priority claim.
- **Monotonicity had no material numerical effect on the selected R08 policies.**
  - Under each of the three selection rules, the selected monotone and selected unconstrained score-only maps have identical settings in 36/36 cases.
  - Their test nonlinear gaps differ by at most 4.5e-8.
- **R08 does not isolate the source of the Surrogate vs score-only-map difference.** The contrast between Surrogate retraining and a shape-penalised score-only map varies several things at once:
  - information (full features vs score);
  - model capacity (a retrained boosted ensemble vs a 5- or 9-knot piecewise map);
  - fitting objective (Surrogate weighting vs explicit penalty on calibration-sample nonlinear residuals);
  - data use (training split vs calibration split).

  R08 is comparative performance evidence for two specific implementations. It is not evidence about which of these factors is responsible.

## C2. How "binding" was checked

The figures "binds in 8/96 candidates and 0/36 selected maps" come from an **output-level** check:

- The constrained (SLSQP) and unconstrained (closed-form KKT) maps were compared.
- A candidate was counted as "differing" when its test log-RMSE changed by more than 1e-6.

The check did not inspect constraint slack or KKT multipliers. The two solvers also do not solve numerically identical problems. Read the result as: monotonicity changed outputs in at most 8/96 candidates and in none of the selected maps. It is not a statement about active constraints.

A direct slack check would take seconds on the existing maps. It has not been run.

## C3. Signed and absolute nonlinear gap

The cross-fitted gap is G = mean(affine OOF residual² − spline OOF residual²) on standardized Y. Within the knot range, the spline class contains the affine functions, so the population quantity is ≥ 0.

Negative cross-fitted gaps can arise from:

- **sampling variability**;
- **differential estimation and generalization error** between the affine and spline residual regressions. Both are estimated out of fold. The sign and size of any bias in the estimate depend on the difference between their excess prediction risks. No unconditional direction is claimed; a downward bias is plausible when true nonlinear structure is weak, because the spline has more parameters, but it is not guaranteed.

Negative estimates do not imply negative population nonlinear structure.

The first two review documents called negative values "pure sampling noise". That is too strong; they are not necessarily noise alone.

Consequences:

- |G| is a sensitivity summary, not an unbiased estimator of nonlinear structure.
- Selection on minimum signed G favours candidates whose estimate happened to be low.
- Keep four quantities together: signed G, |G|, the original ΔNL = max(0, G)/Var_S(e), and the common-reference normalization G/Var_S(e_ref).

The 15/36 count of negative selected development gaps stands as a count. Its interpretation is the one above.

## C4. Converting published ΔNL to numerators

When ΔNL > 0, G = ΔNL · Var(e) and Var(e) = RMSE² − ē², where ē is the method's mean log error on the same sample. Hence:

**U = ΔNL · RMSE² ≥ G**, with equality iff ē = 0.

The second-pass figures (Surrogate advantage over post-hoc of about 4.0/11.9/16.7/19.4/20.0% "in the numerator") are **ratios of these upper bounds**, not of the true numerators. An ordering of U does not by itself imply the same ordering of G.

**Sufficient condition** (as in the PR #13 response): if ē_S is arbitrary, the Surrogate's true numerator is lower whenever

ē_P² < (U_P − U_S) / ΔNL_P.

From the Table 17 aggregates, this requires |ē_P| < .0577 / .0998 / .1186 / .1280 / .1304 at the five targets (**arithmetic**, recomputed from the published 4-decimal values).

The calculation assumes three things:

- ΔNL, RMSE and ē refer to the same evaluation sample and the same scale (log);
- ΔNL uses the n-denominator variance;
- published 4-decimal rounding is immaterial. At target 1 the bound difference is about 4%, so rounding is not negligible there.

The post-hoc mean residual is not published, so the condition is plausible but unverified.

## C5. Price-of-correction rule: exact scope

Let g have mean μ and be OLS-calibrated (Var g = Cov(g, Y) = A_g). Let B = Var(Y) and β₀ = −(B − A_g)/B.

1. **Exact along the affine path.** The affine map of g with slope (1 − r)β₀ raises MSE by exactly the factor r²|β₀|/(1 − |β₀|). For any calibrated g this holds in-sample on the matching sample.
2. **Minimum within an affine-closed class.**

   *Assumptions:*

   - (i) Y and all f ∈ F have finite second moments, and B = Var(Y) > 0. Risk is R(f) = E(f − Y)² under one fixed distribution: the population, or the same empirical sample throughout.
   - (ii) **Affine closure with intercept:** f ∈ F ⇒ a + bf ∈ F for every a ∈ ℝ and b > 0.
   - (iii) **Global squared-loss optimality:** g ∈ F with R(g) ≤ R(f) for all f ∈ F.
   - (iv) **Nondegeneracy:** Var(g) > 0 and A_g = Cov(g, Y) > 0.
   - (v) **Feasible target:** k > 0. It is attained on the affine path by b = k/A_g > 0, a = μ − b·E[g].

   *Claim.* Among f ∈ F with E[f] = μ and Cov(f, Y) = k, the affine image of g has minimum risk, B − 2k + k²/A_g.

   *Proof.*

   1. By (ii)–(iii), g is calibrated: E[g] = μ and Var(g) = A_g, so R(g) = B − A_g.
   2. For any f ∈ F with Var(f) > 0 and Cov(f, Y) > 0, the best affine image of f (b = Cov(f, Y)/Var(f) > 0, which is in F by (ii)) has risk B − Cov(f, Y)²/Var(f) ≥ R(g) by (iii). Hence corr(f, Y)² ≤ corr(g, Y)².
   3. For f with mean μ and Cov(f, Y) = k > 0, Var(f) > 0 necessarily, and R(f) = Var(f) + B − 2k with Var(f) = k²/(corr(f, Y)² B) ≥ k²/A_g.
   4. So R(f) ≥ B − 2k + k²/A_g, which is the affine-path risk (T03). Equality holds iff corr(f, Y)² = corr(g, Y)². ∎

   Elementary; no priority claim.
3. **Minimum over all functions of X** holds only when F contains the Bayes predictor, i.e. g = E[Y|X].
4. **Not a lower bound otherwise.** For a calibrated g that is not optimal in a class containing the alternatives, the rule is not a lower bound. Another predictor with higher correlation with Y, nonlinear in g or refit on X, can reach the same slope at lower cost.

The wording in THEORY, edit register E23 and `candidate_additions.tex` is updated to match. Proposition-level text in the paper should state assumption 2 or 3 explicitly.

## C6. Interpretation rules for the CCAO comparison (replaces second-pass §6.7)

The second-pass rules are withdrawn:

- "beats score-plus-features ⇒ information advantage";
- "does not ⇒ equivalent".

The replacements are:

- **Outperformance.** Surrogate beating the score-plus-features calibration on primary endpoints at an equal budget is evidence of **better comparative performance than that implementation**, under that protocol. It is not evidence of an information advantage. Capacity, objective, regularisation and calibration-sample size may explain it.
- **Information claims** need a design in which information is the only varied factor. Examples:
  - the same model class and capacity, with and without access to non-score features;
  - the W08 test: does the realised Surrogate adjustment depend on features after conditioning on the ordinary score and cross-fitted conditional moments?
- **Non-outperformance is not equivalence.** Equivalence may be claimed only for prespecified endpoints, using prespecified margins δ, when the paired interval of the difference lies within ±δ. Two one-sided tests (TOST), or the equivalent (1 − 2α) confidence-interval inclusion rule, are appropriate procedures, but not the only valid ones; the procedure is fixed in the protocol. Otherwise the result is inconclusive.

The controlling statement of these rules is in [`docs/CCAO_V2_PROTOCOL.md`](../CCAO_V2_PROTOCOL.md) §7.
