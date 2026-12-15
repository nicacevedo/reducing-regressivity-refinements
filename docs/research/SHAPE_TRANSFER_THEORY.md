# Shape, correction geometry and temporal transfer

Status: new derivations for independent proof review, relative to v1 and THEORY.md at ada1fab. Elementary projection and optimization tools; do not claim mathematical priority. All expectations are for one explicitly specified distribution unless P/Q is written. Y = log sale price; f(X) a deployable predictor; e=f-Y; B=Var(Y)>0; k=Cov(f,Y); beta=k/B-1. Assume square integrability, nonzero variances when dividing. Use population or empirical n-denominator consistently. The Direct objective is R(f)+rho C(f)^2/2, C=k-B; Surrogate is E[(1+rho(Y-mu)^2)e^2]. Neither guarantees PRB, VEI, tax incidence or future performance.

## N1. Affine amplification of nonlinear residual structure (principal new result)

Define the operator L: L2(X) -> L2(Y) by Lh = (I-P_A) E[h|Y], where P_A projects onto span{1,Y}. For any residual e, L_Y e is its nonlinear conditional mean; L_Y(f-Y)=Lf since Y is in the affine span. Define G_pop(f)=||Lf||². This is precisely the numerator of the population nonlinearity gap in v1 Eq. 32. Conditional expectation and orthogonal projection are contractions; L has norm at most one. For an affine transformation g=a+b f, Lg=b Lf, so

    G_pop(g)=b² G_pop(f).
    beta(g)=b(1+beta(f))-1.
    Var(g-Y)=b² Var(f)+B-2b k.
    Delta_NL(g)=b² G_pop(f)/(b² Var(f)+B-2b k).

The level a has no effect on these quantities. For b>0 and positive residual variance, differentiation gives

    d Delta_NL(g)/db = 2b G_pop(f)(B-b k)/(b² Var(f)+B-2b k)^2.

If G_pop>0 and k>0, normalized Delta_NL strictly increases as b expands up to b=B/k (beta=0), and decreases beyond; unnormalized G_pop strictly increases with b throughout. If G_pop=0 there is no nonlinear component to amplify. If k<=0, positive expansion cannot correct beta to zero; the normalized derivative is nonnegative. If the prediction perfectly determines Y up to affine change, the residual variance can vanish and the normalized diagnostic is undefined at that point. These facts concern the same distribution and do not imply the same path across evaluation cohorts.

**Consequence.** The ideal globally solved Direct path is positive affine expansion of the optimal ordinary predictor under the established affine-closure assumptions (T01/T02). The observed Direct increase in shape diagnostics need not signal optimization failure. It is the expected geometry of such a correction. Nonlinear post-hoc and Surrogate can alter the direction Lf, while affine scaling cannot. A normalized Delta_NL fall after slope overshoot is not necessarily shape improvement. dCor, COD, PRB, VEI and conditional variance are not determined by this identity.

**Finite estimator caveat (important).** Let D_a and D_s be linear residual operators on the entire evaluation vector: each row is the held-out error from a fixed fold-specific affine or spline OLS fit. Both depend on Y, folds and knots, not f. Set Ghat(e)=(||D_a e||²-||D_s e||²)/n. If both fit intercept and reproduce Y exactly on held-out rows, Ghat(a+b f-Y)=b² Ghat(e), including negative estimates. With sklearn SplineTransformer's default constant extrapolation, fold-held-out Y outside training knot range need not be reproduced. The v1 implementation uses that default. Provided intercepts are reproduced and affine model reproduces Y, the *exact* discrepancy is

    Ghat(e_b)-b² Ghat(e) = -2b(b-1)<D_s e,D_s Y>_n - (b-1)²||D_s Y||²_n.

A rank-deficient training design that fails to reproduce Y must use the full operator expression including D_a terms. Verify rank and residual tolerance. The historical estimate must remain unchanged; add an affine-preserving sensitivity with the same folds and a linear-extrapolating spline, or explicitly include [1,Y] in both fits and regress on additional spline columns residualized against that span on each training fold. Test whether each implementation reproduces constants and Y on held-out rows. Report boundary count and discrepancy, not a silent replacement. This distinction reconciles a genuine population theorem with approximate empirical scaling in v1. Cross-fitted Ghat can be negative due to generalization/estimation errors; |Ghat| is a sensitivity, not a population parameter. A finite-sample positive gap does not certify the full conditional mean.

## N2. Matched-slope nonlinear correction: cost lower bound and a constructive frontier

Let m=E[Y|X], A=Var(m)>0, S=E Var(Y|X). For target covariance k*>0 and mean mu, the unrestricted squared-error minimum is f_D=mu+(k*/A)(m-mu). Every other feasible predictor f_D+h has E[h]=0 and Cov(h,Y)=E[h(m-mu)]=0. Orthogonality gives the *exact* excess risk

    R(f_D+h)-R(f_D)=E[h²].

By contraction of L and the reverse triangle inequality,

    sqrt(G_pop(f_D)) - sqrt(G_pop(f_D+h)) <= ||Lh|| <= ||h||.

Thus achieving G_pop(f)<=g_target<G_pop(f_D) requires extra MSE at least (sqrt(G_pop(f_D))-sqrt(g_target))². This is a lower bound relative to the exact Bayes-matched optimum, not arbitrary LightGBM or a finite spline estimate. The same proof works inside a closed linear score/feature space where the least-risk matched solution is its calibrated projection. The bound may be loose or unattainable; no claim that exact zero shape is feasible. If the feasible correction subspace H has L restricted norm alpha<1, divide the squared bound by alpha²; alpha=0 implies shape cannot change at fixed covariance. With a finite nonlinear moment basis, compute that operator norm on the development Gram matrix, not test labels.

### Constructive score-only shape direction

Take ordinary score s, k_s=Cov(s,Y)>0. On a calibration sample C fit a finite basis q(s) (quadratic, piecewise-linear or spline, fixed knots). Define a moment-neutralized column

    h_j=q_j(s)-E_C q_j - (Cov_C(q_j,Y)/k_s)(s-E_C s).

Each h_j is a function of score only, has mean zero and covariance zero with Y on C. Set g_0=mu_C+(k*/k_s)(s-E_C s). For g=g_0+H theta, both matching constraints hold on C, no matter theta. All constants are fitted on C and carried frozen to V/test; do not use a property's realized sale price in prediction. If calibration and selection use different cohorts, rematch positively on V for Analysis A, and keep native C map in operational Analysis B. If k_s is zero or nonpositive, flag infeasible (no negative rescaling disguised as a monotone map). If s is calibrated to its own conditional mean, covariance-neutralizing a centered quadratic is equivalent to orthogonalizing against centered s. The historic quadratic map orthogonalizes against s, not directly Y; hence it is not guaranteed to maintain the target slope for an uncalibrated fitted score or different cohort.

### Finite, stable shape-aware fit

Build an orthonormal basis U for the extra nonlinear columns of a fixed residual-versus-Y basis after removing span{1,Y} on C (ordinary Euclidean inner product). In-sample shape numerator is ||U' (g-Y)||²/n. Fit

    min_theta (||g_0+H theta-Y||² + lambda ||U'(g_0+H theta-Y)||²)/n + gamma||theta||².

Let M=H'H/n, Q=U'H, r=g_0-Y, v=H'r/n, u=U'r. The unconstrained solution solves

    (M+lambda Q'Q/n+gamma I)theta = -(v+lambda Q'u/n).

Use rank-revealing SVD/pseudoinverse, and report rank, condition number, regularization and residual moment constraints. For one quadratic direction, this is a single coefficient with an explicit solution; for calibrated Bayes/score-space optimum v=0. For lambda=0 it is the loss-minimizing candidate in the selected finite basis. The objective is convex, unique for gamma>0. Over a fixed feasible convex set and exact solves, increasing lambda weakly decreases the shape objective and increases the unpenalized (including fixed gamma) loss objective (compare the two optimality inequalities). This is a **calibration-sample** guarantee only. The cross-fitted Ghat is generally indefinite, so do not optimize it as though it were a PSD quadratic or claim monotone validation/test behavior. Use it for V selection sensitivity and evaluation.

For a monotone piecewise-linear map, constrain adjacent fitted knot heights to be nondecreasing and use nonnegative boundary slopes with linear tails. For a quadratic, derivative is affine in s: enforce it at both ends of a preregistered support interval; extend with tangent linear tails, or use a monotone clipped derivative. Report outside-support counts, direct slack and active-set/KKT diagnostics. A negative quadratic coefficient cannot be globally monotone on all R unless quadratic term is zero. Tie behavior and rank changes should be logged. For isotonic comparator, a positive affine rematch preserves monotonicity; isotonic fitting minimizes ordinary squared error, not shape. Do not equate a nonbinding constraint with a different method.

### Infinite-dimensional counterpart (appendix only if needed)

Within H={h:E h=0, Cov(h,Y)=0}, let L_H be the restriction and L_H* its adjoint. Unique minimizer of ||h||²+lambda||Lf_D+L_H h||² is

    h_lambda = -lambda (I+lambda L_H*L_H)^(-1) L_H* Lf_D.

The inverse exists and is bounded since I+lambda L_H*L_H >= I for lambda>=0. Exact shape cancellation is feasible iff -Lf_D belongs to Range(L_H); membership in the closure permits approximation, not necessarily finite-risk exact cancellation. This is standard Tikhonov regularization; finite implementation suffices. Main paper should prioritize N1 and the cost bound; do not add this operator formulation unless it earns its place.

## N3. Score sufficiency and the maximum gain from additional information

For information I, m_I=E[Y|I], A_I=Var(m_I)>0. At fixed mean and covariance k*, the minimum risk is R_I*=B-2k*+k*²/A_I. If I_s= sigma(s) subset I_x=sigma(X), A_x-A_s=E[(m_x-m_s)²]. Therefore the exact best attainable improvement from allowing full features rather than score alone is

    R_s*-R_x* = k*² (A_x-A_s)/(A_s A_x) >= 0.

Equality iff the Bayes conditional mean is measurable in s. This is an unweighted matched-risk result; distinct from T12 weighted risk. It identifies a genuine ideal information gain at fixed target, not a guarantee that a fitted feature-aware calibration or retrained Surrogate achieves it. If the ordinary score equals m_x, flexible score-only correction cannot beat the ideal affine correction at matched mean/covariance on MSE, although it can reduce G at a cost. It may still improve over a finite fitted affine path on future data because of estimation error or drift. Estimate A_s/A_x from independent cross-fitted predictions with uncertainty (not in-sample fitted variance); compare model classes under matched information; do not interpret finite point differences causally.

Weighted analogue (T12): with w=1+rho(Y-mu)², f_w=E[wY|X]/E[w|X], h_w=E[wY|s]/E[w|s]; weighted excess = E[w(h_w-f_w)²]. Equality iff f_w measurable in s. For fixed moments the conditional shift is rho(2av+k3)/(1+rho(a²+v)), a=m-mu, v=conditional variance, k3=third central moment. Finite fourth moment suffices for weighted risk. Even if s=m, feature dependence in v,k3 can yield additional weighted-risk value. It need not improve unweighted matched risk, PRB, VEI or latent equity.

### N4. A monotone score-only Surrogate regime and no universal dominance

If conditional residuals are symmetric (k3=0) and homoskedastic (v=v0>0), f_rho=mu+a+2rho v0 a/(1+rho v0+rho a²). The mapping is strictly increasing in a. Let A0=1+rho v0, t=rho a²/A0. Its derivative is 1+(2rho v0/A0)(1-t)/(1+t)². Since the minimum of (1-t)/(1+t)² for t>=0 is -1/8 (at t=3), derivative >=1-rho v0/[4(1+rho v0)]>3/4 for finite rho. It is therefore a smooth monotone score-only map, despite the training objective being weighted. Its relative expansion is strongest near the center and attenuates with |a|; absolute shift is not monotone in |a|. As rho->infinity, shift ->2av0/(a²+v0). It can cross covariance zero depending on distribution; T04 already has an example. If v or k3 varies beyond s or the ordinary score is not Bayes, the score-only argument fails. Nonzero skew can reverse correction direction. No universal monotonicity in rho for |beta|, no guaranteed PRB/VEI improvement. Use the conditional-moment mechanism as a falsifiable explanatory model, not a proof of why the actual trees behave as observed.

## N5. Transfer: exact decomposition of realized slope and accuracy

Let P be development and Q future, B_j=Var_j(Y)>0, k_j(s)=Cov_j(s,Y). Match s by a_P=mu_P-b_P E_P[s], b_P=k*_P/k_P(s)>0. Then

    1+beta_Q(g) = (1+beta*_P) [k_Q(s)/B_Q]/[k_P(s)/B_P].

Define transfer factor tau_s = (1+beta_Q(s))/(1+beta_P(s)); for two directions s1,s2 matched in P, realized slope difference = (1+beta*_P)(tau_s1-tau_s2). Report tau, k, B, mean drift, Var(s), correlation by period. This is an identity, not a causal claim. A change in Y variance alone can alter slope; separate changes in covariance, correlation and scale using k=r_corr sd(s)sd(Y). Mean residual in Q equals (mu_P-mu_Q)+b_P(E_Q s-E_P s). Thus RMSE_Q² = Var_Q(g)+B_Q-2 Cov_Q(g,Y)+mean_error_Q². Paired differences decompose exactly into these terms. For any nonlinear correction h with Cov_P(h,Y)=0, its future covariance is not constrained: beta_Q(g+h)-beta_Q(g)=Cov_Q(h,Y)/B_Q. This is the diagnostic for transfer failure of a shape adjustment. Compute within origin and by fixed price bands, township, transaction period. Do not pool overlapping origins as independent.

Conditional shift: if Q is absolutely continuous w.r.t. P on (X,Y), density ratio w=dQ/dP, bounded or finite L2 as required, |Cov_Q(h,Y)| for P-centered h,Y with Cov_P=0 is bounded by ||w-1||_2 ||h(Y-mu_P)||_2 + |E_Q h| |E_Q Y-mu_P| (Cauchy-Schwarz, requiring product in L2); |E_Q h|<=||w-1||_2||h||_2. This is an illustrative sensitivity, not identified from a future unlabeled sample except under assumptions. Under pure covariate shift E_Q[Y|X]=E_P[Y|X], historical conditional models can support importance-weighting sensitivity with overlap and capped weights; concept/market drift cannot be repaired by input weights alone. No distribution-free transport guarantee.

## N6. Level invariance versus operational level

A constant log shift a multiplies all predicted prices by t=exp(a)>0. Ratios and their median scale by t. The equal-weight proxy (P+A/median_ratio)/2 is invariant. PRB, VEI (same groups/tie rule), COD, COV, PRD and MKI (same sale-price ordering including prediction-based tie convention) are invariant to common positive price rescaling, including their paired resample point statistics when the algorithm uses the same rule. beta, G and Delta_NL are invariant to a log shift, as is distance correlation. Median ratio, price R², MAE, MAPE, log-RMSE and tax bills are generally not invariant. Price squared-error optimal global factor t*=sum(A P)/sum(A²) on an evaluation sample is an oracle diagnostic only. Train/development smearing and conditional smearing are deployable only with appropriate data and validated retransformation assumptions. Expected price E[P|X], conditional median price and exp(E[log P|X]) are different estimands. This cleanly separates level from the equity metrics and explains why mean-only corrections can materially improve accuracy without moving those equity diagnostics. No automatic correction to horizontal uniformity from changing level.

## N7. Further theoretical scope (retain existing register)

- Direct exact affine theorem assumes global optima, positive covariance and affine closure; tree regularization/early stopping violate some assumptions. Objective value, solver parity and effective capacity should be compared separately from risk. Full Hessian rank-one and descent/MM results are already documented; no new exact-tree work justified until practical-strength residual gap is observed. The Surrogate upper bound on C² follows from Cauchy-Schwarz and is not generally tight or an MM update. Its weights can reduce effective sample size, alter regularization, level, tails, and conditional score shape. Report n_eff=(sum w)^2/sum w², price-quantile mass and leaf Hessian summaries. Raw and mean-normalized weights are same minimizer only absent incompatible penalties, tolerances or algorithmic regularization.
- T05 latent value sensitivity: Y=V+U; under E[U|X]=0 and Cov(V,U)=0, C_latent=C_observed+Var(U). For an arbitrary f, general exact identity C_latent=C_observed+Var(U)+2 Cov(V,U)-Cov(f,U). Sign, scale and noise split are unidentified from sale distribution. Break-even thresholds use actual evaluation variance, not calibration identity. Repeat-sales residual changes confound latent appreciation, quality change and selection; valid instrument or independent value proxy needs a credible exclusion restriction. Report sensitivity bands, not measured noise.
- T10: beta=(Cov(e,f)-Var(e))/B= -MSE/B+[Cov(e,f)+mean(e)^2]/B. Mean calibration alone is insufficient. For two nested information sets under Bayes predictions, beta improves exactly by the increase in log-scale R² = A/B (i.e. by (A_X - A_s)/B; correction 2026-12-15, wording only) improvement. This reconciles fixed-information tradeoff with simultaneous improvement through better features. General multi-moment and local group projection, minimax partial identification, mixed stochastic objectives and rank-one optimization remain valuable conditional/follow-on results already in THEORY.md. Do not add all to main paper.

## N8. Why sale-conditioned beta and assessor PRB/VEI disagree (exact proxy decomposition)

Let r=exp(e)>0, m_r=median(r)>0, l=e-log(m_r), and V_p=(P+exp(f)/m_r)/2 with P=exp(Y). Let u=log V_p. Then exactly

    u = Y + log[(1+exp(l))/2] = Y + l/2 + log cosh(l/2).
    PRB = log(2) Cov(exp(l)-1, u)/Var(u).

Here the log2 proxy is centered at its median in the regression; constants do not affect the slope. Define R1=exp(l)-1-l and R2=log cosh(l/2). The covariance numerator is

    C + Var(e)/2 + Cov(l,R2) + Cov(R1,Y+l/2+R2).

The denominator is Var(Y+l/2)+2 Cov(Y+l/2,R2)+Var(R2), with Var(Y+l/2)=B+C+Var(e)/4. Thus a *first-order* approximation is PRB_1=log(2)(C+Var(e)/2)/(B+C+Var(e)/4). This is not a generic equality or valid approximation for large tails: one needs small l in appropriate moments, bounded exponential remainder, and nondegenerate proxy variance. The exact residual terms can be evaluated directly and are the meaningful mechanism diagnostic. In particular beta=0 does not force PRB=0: even the leading numerator then contains half residual variance. A median ratio shift alone leaves l invariant (N6). VEI additionally uses medians and method-dependent groups; it is not implied by beta or PRB.

**Arithmetic from committed historical aggregates (ada1fab, quadratic_posthoc_rederivation.csv + cohort_moments.csv).** First-order PRB approximation is systematically less negative than actual in these examples; it even changes sign for two held-out corrected points. Do not use it as a policy or claim small-error accuracy.

| Cohort and configuration | First-order PRB | Actual PRB |
|---|---:|---:|
| Held-out rho=0 | -.05117 | -.08845 |
| Held-out quadratic b=1.13,c=-.06 | +.00547 | -.02780 |
| Held-out Surrogate rho=2.56 | +.01184 | -.01997 |
| Held-out Surrogate rho=.954 | -.01242 | -.04544 |
| Forward 2025 rho=0 | -.06706 | -.10284 |
| Forward quadratic b=1.13,c=-.06 | -.01969 | -.05048 |
| Forward Surrogate rho=2.56 | -.00923 | -.03818 |
| Forward Surrogate rho=.954 | -.03112 | -.06229 |

Next compute the exact covariance contributions R1 and R2 on existing arrays, by tails and period, including high-ratio outlier influence, not another model sweep. This is a falsifiable explanation of metric divergence, particularly at strong corrections. For PRD, exact identity PRD=E[r]/(E[r]+Cov(P,r)/E[P]); positive prices ensure denominator>0. PRD>1 iff Cov(P,r)<0, but this is a different price scale and weighting from beta. MKI with tied sale prices: replacing rank q by group midrank is tie-order invariant; rearrangement inequality gives descending/ascending predictions as min/max concentration numerator within tied groups (for positive Gini denominator). The final standard's tie rule must be checked separately. All of these are mathematical diagnostics, not replacements for official measures.
