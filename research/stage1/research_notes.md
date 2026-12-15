# Research extension: mathematical and statistical foundations

## A. Population Surrogate

Let m=E[Y|X], mu=E[Y], a=m-mu, v=Var(Y|X), k3=E[(Y-m)^3|X]. With finite fourth moments, the population objective E[(1+rho(Y-mu)^2)(f-Y)^2] is minimized pointwise by E[Yw|X]/E[w|X]. Expanding Y=m+e yields f-m=rho(2av+k3)/(1+rho(a^2+v)). Since Cov(f-Y,Y)=-E[v]+E[a(f-m)], its path is C=-E[v]+E[rho a(2av+k3)/(1+rho(a^2+v))]. The derivative is E[a(2av+k3)/(1+rho(a^2+v))^2]; the finite fourth moments justify differentiation by dominated convergence. Under conditional symmetry (or zero third central moments), signed C is nondecreasing, not necessarily its absolute magnitude. With nonzero skewness even directional improvement is not guaranteed.

Counterexample 1: two equal groups, means +2,-2, symmetric errors +/-1. C=-1+8rho/(1+5rho), crosses zero at 1/3 and tends to .6. Direct in the same population gives -1/(1+2rho), never overshooting.

Counterexample 2: two equal groups, means +1,-1. Positive group error -4 with probability 1/17 and .25 with probability 16/17, negative group mirrors it. Mean zero, variance 1, third moment -3.75 in positive group and +3.75 in negative. C=-1-1.75rho/(1+2rho), strictly decreasing from -1. Thus the upper-bound surrogate can worsen the targeted covariance even at the exact population optimum. Jensen gives a static upper bound, not an iterative majorization-minimization guarantee: the bound need not touch the squared covariance at the current solution.

## B. Latent outcome identification and robust correction

Let Y=V+U, E[U|X]=0, Cov(V,U)=0. For any square-integrable f(X), Cov(f-Y,Y)=Cov(f-V,V)-Var(U). Proof: expand covariance, use Cov(f,U)=0 and Cov(V,U)=0. For Y|X Gaussian with mean m and variance sigma^2(X), all q in [0,1] are compatible with observed data through V=m+W and U independent conditional on X with Gaussian variances q sigma^2 and (1-q)sigma^2. Hence q is not identified from (X,Y) alone. The simulated construction V=m+q eps+sqrt(q(1-q)) independent_noise preserves exactly the same observed Y and yields conditional independence of W,U in the Gaussian regimes. Endpoints are also valid for the non-Gaussian example (degenerate W or U).

Let A=Var(m)>0, S=E Var(Y|X)>0. Since R(f)-R(m)=E[(f-m)^2] and C_Y(f)=-S+E[(f-m)(m-mu)], Cauchy-Schwarz implies minimal squared-risk correction to C_Y=-(1-r)S is f_r=m+rS(m-mu)/A, with excess risk r^2 S^2/A. In the Gaussian decomposition C_V=(r-q)S, so latent covariance neutrality requires r=q; the observed covariance at this point is -(1-q)S. The result pertains to covariance as a chosen diagnostic, not a universal definition of fairness. Minimizing worst-case absolute latent covariance over q in [qL,qU] gives r=(qL+qU)/2; restricting to relative MSE cost <=delta yields r=min(midpoint,sqrt(delta*A/S)). To disallow progressivity for all q in interval, additionally require r<=qL. No q bounds have been estimated for actual data. Repeat sales are not independent measurements of a fixed latent value without adjustments/assumptions.

## C. Empirical findings and action

Nine independent runs (three regimes times three seeds). Threshold-selected comparison at minimum 25% development beta reduction: affine passes all nine, averages 25.5% held-out beta reduction with +0.85% log RMSE; Direct averages 46.6% beta reduction with +3.75% RMSE (coarse grid overshoot); normalized Surrogate averages 33.5% with +7.04%. At exact achieved development beta matched against affine, Direct's mean +3.75% RMSE compares with +6.41% for affine; Direct wins in all nine on log RMSE and direct-exponentiated price RMSE. Surrogate normalized +7.04% vs affine +2.34%; it wins on log RMSE in one of nine. These findings are specific to the synthetic pilot and fixed learner; lower target threshold results alone do not establish comparable efficiency. At 50% threshold, Direct worsens absolute latent covariance in six of nine q=0 scenarios despite reducing observed covariance; in all nine q=1 scenarios latent covariance improves. No proof of policy impact. Native weighted custom parity at the one tested configuration max abs prediction difference 9.97e-9. Use this to motivate verification on real data, not to claim official pipeline parity.

## D. Closest literature to check before submission

- Treder et al. (2021), Correlation Constraints for Regression Models: Controlling Bias in Brain Age Prediction, https://pmc.ncbi.nlm.nih.gov/articles/PMC7930839/
- McMillen and Singh (2023), Measures of Vertical Inequality in Assessments, https://doi.org/10.1016/j.jhe.2023.101950
- IAAO Statistical Tools and Measures Task Force, A review of vertical equity measures in property assessments, https://researchexchange.iaao.org/jptaa/vol20/iss2/7/
- Lee and Chen (2026), Outcome-Calibrated Regression and Predicted Outcome-Based Inference, https://arxiv.org/abs/2605.29255
- Candogan, Han and Lu, Achieving Fairness and Accuracy in Regressive Property Taxation, https://arxiv.org/abs/2312.05996
- Smith et al. (2026), Tradeoffs are Domain Dependent, https://reglab.stanford.edu/publications/tradeoffs-are-domain-dependent-improving-accuracy-and-fairness-in-property-tax-assessments/

These sources establish substantial prior art for residual-outcome correction and assessment measurement issues; the above derivations are research candidates, not priority claims. Complete proof and novelty review, particularly of the new 2026 OCR preprint, remains necessary.
