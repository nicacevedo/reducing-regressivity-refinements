# December 15 research closure addendum: measurement, correction geometry, and nuisance estimation

**Status:** derived and locally numerically checked, not a new empirical CCAO fit or priority claim. Base: `dae0bc387feb0e49d139054bdba57581c1ec4c38` and the independently reviewed December 14 package (N1–N8). Correct the previous summary's overstated importance claims. Equations below are new refinements or clarifications, not claims that the underlying algebra/projection machinery is novel. Independent proof review still required. In what follows `Y=log P`, `f=log A`, `e=f−Y`, `B=Var(Y)`, `v=Var(e)`, `C=Cov(e,Y)`; use a single population or empirical denominator throughout. Assume finite moments as needed (exponential moments for ratio calculations).

## S1. Why does PRB remain negative? A joint-Gaussian reference and a falsifiable empirical contrast

The published proxy `V=(P+A/m_r)/2`, where `m_r=median(A/P)`, gives `ell=e−log(m_r)`, `L=log V=Y+ell/2+H(ell)` with `H(x)=log cosh(x/2)`. The exact PRB is `ln(2) Cov(exp(ell)−1,L)/Var(L)`. Its numerator is

`C + v/2 + Cov(ell,H(ell)) + Cov(exp(ell)−1−ell,L)`.

The last term is negative in every one of the 12 recovered configurations, but nonnegativity of the exponential remainder does **not** imply negative covariance. This is not a sign theorem about convexity or tails. Divide *each* term by the actual method-specific variance and multiply by ln(2) to express contributions in PRB units.

**Proposition (reference model).** If `(Y,e)` is jointly Gaussian with `B>0`, `v>0`, `C²≤Bv`, then `ell=e−E[e]` is centered normal with variance v, `E[Y|ell]=E[Y]+(C/v)ell`, and

```
D_G = B+C+v/4+Var(H(ell))
N_G = exp(v/2)(C+v/2) + Cov(cosh(ell), H(ell))
PRB_G = ln(2) N_G / D_G
PRD_G = exp(−C).
```

Proof: conditional regression is linear; centered normal symmetry kills odd/even covariances, including Cov(Y,H) and Cov(ell,H). The Gaussian mgf derivative gives Cov(exp(ell),ell)=v exp(v/2). Only the even cosh part contributes to Cov(exp(ell),H). Both cosh(ell) and H(ell) increase strictly with |ell|, so their covariance is strictly positive for v>0 (use one half the expected product of differences of two independent copies). For PRD, `E[exp(Y+e)]/(E exp(Y) E exp(e))=exp(C)`. The variance D_G is positive for nondegenerate Y; when the linear component is degenerate, H remains nonconstant. In the perfect-prediction limit v=0, C=0 and PRB=0, PRD=1. At linear neutrality C=−v/2 (feasible if v≤4B), PRB_G is strictly positive, not negative. Thus the observed negative ratio remainder cannot be ascribed to exponentiation alone. This is a counterfactual benchmark, not an assumption about CCAO or proof that any particular tail is causal.

### Aggregate evaluation (executed here)

Source: `research/review_closure_package_2026-12-14/prb_decomposition.csv` at dae0bc3, `research/canonical_data_map_2026-12-14/v1_table6_recomputation_cohort_moments.csv` at ada1fab. Recover v from `4(B + linear_cov − linear_proxy_var)`; C=linear_cov−v/2. This uses the identities in the committed review, not new access to predictions. Gauss-Hermite integration, 80 nodes; results in `gaussian_reference_aggregate.csv`, rerunnable `aggregate_gaussian.py`. At held-out ordinary, observed PRB −.08845 vs Gaussian −.05196 (rounded −.0520). At quadratic observed −.02780 vs Gaussian +.0071; at Surrogate 2.56 observed −.01997 vs Gaussian +.0138. The observed ratio numerator is near −.02 to −.024; Gaussian ratio numerator roughly −.00092 to +.00138 over the twelve cases. Full table is delivered. This separates second-moment mechanics from higher-order joint behavior. It is not a normality test or a quantitative attribution of the discrepancy to any specific feature. Exposed cohorts only; no superiority conclusion.

### Empirical audit that closes the mechanism question as far as these data permit

1. Run exact terms for every configuration, both penalty roots, both cohorts and relevant development folds. Use common row set and historical ratio median convention. Plot signed C, v/2, numerator remainders, proxy variance, actual PRB, Gaussian-reference PRB; no normalization across incompatible cohorts. PRD covariance identity `PRD=1/[1+Cov(P,r)/(E[P]E[r])]` and Gaussian reference are complementary; PRD not a replacement for VEI.
2. Freeze observed-log-price cutpoints from preceding development data (e.g. deciles of ordinary development Y) and tail cutpoints from preceding calibration ell (e.g. −0.5, 0, 0.5 log-ratio, or fixed 1/99% cutoffs, never optimize on E). With `R=exp(ell)−1−ell`, report within and between groups: `Cov(R,L)=Σ p_h Cov(R,L|h)+Σ p_h(E[R|h]−E R)(E[L|h]−E L)`. Also report each group's contribution to the original globally centered covariance and its count; the two decompositions sum to same total but answer different questions. Compute for fixed observed-price groups and fixed residual cutoffs; moving method-specific proxy groups separately for standard VEI. Code `prb_audit` outputs both. Keep group-level outputs private until disclosure checks; no removal of sales from the primary metric. Tail-deletion and winsorized descriptive sensitivities must recompute all medians/proxies and clearly label a different estimand; no selection on these results. No claim of a causal source from this accounting.
3. To refine higher-order structure, inspect E[ell|Y], Var(ell|Y), E[R|Y], conditional upper/lower quantiles and overlap. Use fixed bins with sample counts and clustered intervals. As an explanatory secondary diagnostic use `Cov(R,L)=Cov(R,E[L|ell])`, since R is a deterministic function of ell. Compare estimated E[Y|ell] with the linear conditional regression from the Gaussian reference and use symmetry/tail profiles. Do not estimate infinite moments via unstable high-order series. Gaussian reference is a benchmark, not an adequacy criterion. Predetermine the plots/contrasts before accessing any fresh cohort.
4. If negative remainder persists across the exposed cohorts, report it as a stable *historical pattern*. Only a separately frozen unseen cohort can confirm. If not, report heterogeneity. No new PRB-specific training objective unless the primary comparison demonstrates a practically relevant remaining failure and authors authorize W17.

## S2. Exact signed cross-fit shape accounting (corrects a subtle distinction in prior proposal)

For population or a single in-sample nested orthogonal projection, G(f)=||L f||², with L the nonlinear conditional mean operator, hence G(b f0+h)=b²G(f0)+2b〈Lf0,Lh〉+G(h). The signed *cross-fitted* diagnostic is generally not a PSD norm. Let D_a,D_s be the fixed linear out-of-fold residual operators on an outcome-based affine/spline design. With an affine-preserving construction, D_a Y=D_s Y=D_a 1=D_s 1=0. For `fρ=a+b f0+h` (a,b chosen descriptively to match same-cohort mean and covariance, not a deployable policy),

```
G_cv(fρ) = b² G_cv(f0)
         + 2b mean[(D_a f0)(D_a h) − (D_s f0)(D_s h)]
         + G_cv(h).
```

This is polarization of a signed quadratic form. The last term can be negative; it must not be called a nonnegative introduced shape norm. Cross term can cancel or reinforce base contribution. Use fixed fold assignments and linear least-squares fit/prediction operators shared across f0,h,fρ, same knot locations, rank decisions, weights, same original positional IDs for historical estimator. The previous constant-extrapolation discrepancy arises because D_s Y need not be zero; preserve historical G separately, use explicit affine plus residualized spline term with affine-preserving extrapolation for exact decomposition, and report numerical closure error. Do not clip before summing. `signed_gap_parts` implements this exact arithmetic. The in-sample nested PSD version is appropriate for optimization, not out-of-fold signed G. Report both in separate columns.

Run on all 83 strengths × two families × two cohorts, plus baseline/reference arrays and chosen development folds; include lower-rho extension. Calculate b=(1+βρ)/(1+β0), a from means. QC requires positive finite covariance for b and exact same labels/rows. Evaluate direction magnitude `E[h²]`, covariance with f0, residual mean and correlation; calculate actual risk difference from affine `E[eρ²]−E[e_aff²]=2E[e_aff h]+E[h²]` (not just E[h²] unless matched optimum). Direction is not uniquely identified as a causal mechanism; this is descriptive evaluation-cohort decomposition. Existing Direct and Surrogate minima on 51-strength subset are historical (0.859 and 0.760 for Surrogate); do not generalize range until all roots checked. New operator decomposition must be rerun locally; no CCAO result invented here.

## S3. Tight finite-basis shape/risk frontier (rather than an uninformative universal bound)

For fixed calibration distribution and moment-neutral basis H, let `f=f_aff+Hθ`, `e=f_aff−Y`, `u=L f_aff`, `A=L H`; use a PSD fixed outcome-shape projection or population operator. Denote the Gram Q=E[H'H] (remove rank deficiency first). Define θ0=−Q⁻¹E[H'e], the risk-only optimum in the neutral subspace. Then

`R(θ)=R(θ0)+(θ−θ0)'Q(θ−θ0)`.

The ordinary affine baseline need not be θ0. This is why the old universal lower bound is not tightness evidence when applied to arbitrary fitted baselines at different targets. Whiten `z=Q^{1/2}(θ−θ0)`, `u0=u+Aθ0`, `Z=AQ^{-1/2}`. With the L2 norm over the calibration distribution, the penalized problem is

`min_z ||z||²+λ||u0+Z z||²`, `λ≥0`.

Solution `zλ=−λ(I+λ Z*Z)⁻¹ Z* u0`. Let singular values of Z be s_i>0, q_i=〈u0,l_i〉, and u_perp the orthogonal component outside its range. The exact achievable curve is

```
G(λ)=||u_perp||²+Σ q_i²/(1+λ s_i²)²
R(λ)−R(0)=Σ [λ s_i q_i/(1+λ s_i²)]².
```

Hence G is nonincreasing, risk is nondecreasing, the minimum attainable shape within this basis is ||u_perp||², and the least additional risk to attain that floor is Σ q_i²/s_i². If all q_i=0, no shape reduction is available; if singular values are very small, reduction may require large cost. For a target strictly between floor and G(0), solve the monotone scalar equation for λ (uniqueness unless flat); the solution also minimizes risk subject to that shape cap (Lagrange multiplier/KKT). Stronger bound than N2: use the operator norm of Z, `(sqrt(G0)−sqrt(Gtarget))²/||Z||²` if ||Z||>0. The exact curve is preferable. With monotonicity constraints, the unconstrained curve is a lower envelope and floor is a lower bound, not necessarily feasible. Penalized convex program and slack/KKT checks are available for calibration maps. Shape operator choice matters; do not call PSD in-sample curve out-of-sample attainable guarantee.

`shape_frontier` computes the exact finite-basis curve, rank and floor, and refuses rank deficiency. `score_maps.py` fits C-only moment-neutral quadratic (tangent tails) and hinge spline maps (linear tails) with optional global nonnegative derivative; uses fixed affine-residualized cubic outcome spline PSD projection. Model coefficients, support, knots, min derivative and solver checks are returned. Positive M rematching preserves monotonicity. Report C fit curve, later V/E realized risk and signed cross-fit G; never select on in-sample shape alone. This is the practical replacement for overemphasizing N2's universal bound. The reference fitter is not yet integrated into the original training code.

## S4. Conditional moments: reduce nuisance-estimation bias and avoid an unnecessary mechanism bottleneck

T04 expresses Surrogate's ideal weighted-mean shift through conditional mean m, variance v(X), central third moment κ3. Set δ=m_hat−m, ε=Y−m, r=Y−m_hat=ε−δ. Then exactly

`E[r²|X]=v+δ²`, `E[r³|X]=κ3−3δv−δ³`.

The naive third moment has first-order error in mean estimation even with cross-fitting. Define pseudo-outcome `r³−3 v_hat r`. Conditional expectation is `κ3+3δ(v_hat−v)−δ³`; derivative w.r.t. both nuisances vanishes at truth. This elementary central-moment influence adjustment motivates a practical W08 sensitivity. It does **not** guarantee finite-sample precision, correct model specification, root-n rates under dependent time series, or an unbiased ratio/shift. Requires appropriate moment existence (sixth moments for squared-error evaluation of cubic pseudo-outcomes), honest temporal crossfit, stable variance estimates, support and shrinkage; negative fitted variances must be handled by a predeclared floor and logged. `central_moment_targets` implements the pseudo-outcomes; no CCAO fits here.

**Preferred triangulation:** (i) direct weighted conditional regression of Y using w=1+ρ(Y−μ_T)², same learner/capacity score-only vs score+features, assessing weighted out-of-time risk; (ii) conditional moments via raw vs orthogonalized third pseudo-outcomes, using chronological training predictions (not in-sample residuals); (iii) compare theoretical shift with finite trained Surrogate difference, separating variance component (signed covariance gain nonnegative for population m) and skewness component, plus unexplained difference. Use same μ_T and effective ρ scaling; no claim that covariance sign determines PRB or VEI. A simpler alternative to estimating full third moments is estimate E[wY|I], E[w|I] and take their ratio with positivity guard; direct weighted regression targets same conditional mean under squared weighted loss. Score-only vs feature-aware with fixed learner and comparable data access isolates tested information increment more cleanly, not arbitrary Bayes information sufficiency. Pre-specify moderate strengths, diagnostics and no expanded hyperparameter sweep. W08 only after core Track P technical gate.

## S5. Temporal transfer: from identity to a testable distributional accounting

For a frozen direction g(X), `Cov_Q(g,Y)=Cov_{Q_X}(g,m_Q(X))`. Add/subtract m_P to obtain

`Cov_Q(g,Y)−Cov_P(g,Y) = [Cov_{Q_X}(g,m_P)−Cov_{P_X}(g,m_P)] + Cov_{Q_X}(g,m_Q−m_P)`.

The first bracket is covariate-composition change relative to a fixed conditional mean, the second conditional-mean shift. Dividing by changing Var(Y) gives the slope-transfer change; separately report B_Q/B_P. This is an identity with unobserved conditional means, not identified from unlabeled future data or a causal attribution. On exposed origins, approximate via common-support density weights and cross-fitted mean regressions; report weighted overlap/ESS, missing support and uncertainty. A reweighting of P to Q_X is valid for the conditional-fixed counterfactual only with overlap and correctly estimated density ratios; residual conditional shift estimates are exploratory and optional. Do not let this expand the initial comparator. Primary simple transfer diagnostics remain the exact N5 ratio, achieved M/V/E slopes, means, and signed PRB/VEI transfer; no universal future guarantee.

## S6. Information, latent value, and inferential scope

The earlier Bayes and affine-closed frontier remains correct; cite Smith et al. Appendix C for the existing log-coefficient/MSE covariance identity, and McMillen–Singh for mechanically induced regressivity. Do not claim discovery of the general relationship. Joint Gaussian and moment-neutral results complement, not replace, these precedents. W10: `C_latent=C_obs+Var(U)+2Cov(V,U)−Cov(f,U)`; corrected 0.197/0.217 illustrative thresholds use actual cohort variance, not identified noise. Nonorthogonality, not merely level, drives the historical calibration identity failure. W05: improving information may move the attainable frontier; require as-of vintage and inventory support. If only sold properties observed, results characterize those qualified sales. Unsold-stock and actual tax-incidence claims require a different design. W07/W16/W17–W20 remain deferred; no new synthetic/model sweep proposed here.
