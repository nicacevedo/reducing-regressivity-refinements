"""Independent re-derivation checks written for the review (not repo code).
Run: conda run -n fairness_env python independent_checks.py <repo_research_dir>
"""
import sys, json, itertools, pathlib
import numpy as np, pandas as pd
R = pathlib.Path(sys.argv[1])
out = {}
rng = np.random.default_rng(20261214)

# 1. Affine-closed theorem in a nonconvex class of nonlinear predictors (all
#    a+b*h, b>0, h from a finite dictionary of random step/tree-like functions).
def cv(a, b): return np.mean((a - a.mean()) * (b - b.mean()))
worst = 0.0; fail_bounded = 0
for t in range(200):
    n = 60; x = rng.normal(size=(n, 3)); y = np.sin(2 * x[:, 0]) + x[:, 1] * (x[:, 2] > 0) + rng.normal(size=n) * .5
    dic = [np.where(x[:, rng.integers(3)] > rng.normal(), 1., 0.) * rng.normal() + np.tanh(x @ rng.normal(size=3)) for _ in range(15)]
    mu, B = y.mean(), y.var(); rho = float(np.exp(rng.uniform(-2, 4)))
    J = lambda f: np.mean((f - y) ** 2) + rho / 2 * np.mean((f - y) * (y - mu)) ** 2
    # brute-force Direct optimum over the class: for each h, optimise (a,b>0) in closed form via 1-D search over b
    best = np.inf
    for h in dic:
        if cv(h, y) <= 0: h = -h  # class contains -h too only if listed; enforce positive direction
        for b in np.linspace(1e-3, 6 / np.std(h), 4000):
            f = mu + b * (h - h.mean()); best = min(best, J(f))
    A_list = [cv(h, y) ** 2 / np.var(h) for h in [d if cv(d, y) > 0 else -d for d in dic]]
    h0 = [d if cv(d, y) > 0 else -d for d in dic][int(np.argmax(A_list))]
    f0 = mu + cv(h0, y) / np.var(h0) * (h0 - h0.mean()); A = np.var(f0)
    fr = mu + (2 + rho * B) / (2 + rho * A) * (f0 - mu)
    worst = max(worst, J(fr) - best)
    # predicted residual covariance
    assert abs(np.mean((fr - y) * (y - mu)) + (B - A) / (1 + rho * A / 2)) < 1e-10
out['affine_closed_formula_minus_bruteforce_max'] = worst  # should be <= ~0 (grid search can only be worse)

# Necessity of scale closure: cap b<=1.05 (class not closed under rescaling) -> formula infeasible
f_cap = mu + min(1.05, (2 + rho * B) / (2 + rho * A)) * (f0 - mu)
out['scale_cap_counterexample_J_gap'] = float(J(f_cap) - J(fr))

# 2. Surrogate conditional-moment formula with continuous skewed conditionals (numerical quadrature by large MC)
n = 2_000_000; g = rng.integers(0, 3, n); means = np.array([-1., 0.2, 1.3])[g]
eps = np.where(g == 2, -(rng.gamma(2., .3, n) - .6), rng.gamma(2., .3, n) - .6)
y = means + eps; mu = y.mean(); errs = []
for rho in [.1, 1., 5.]:
    w = 1 + rho * (y - mu) ** 2
    for k in range(3):
        m = g == k; fk = np.sum(w[m] * y[m]) / np.sum(w[m])
        mk = y[m].mean(); v = y[m].var(); k3 = np.mean((y[m] - mk) ** 3); a = mk - mu
        errs.append(abs(fk - mk - rho * (2 * a * v + k3) / (1 + rho * (a * a + v))))
out['surrogate_formula_max_abs_err_empirical'] = max(errs)

# 3. Latent break-even: brute check of |b1+k|<|b0+k| <=> k < -(b0+b1)/2 for b1>b0
ok = True
for _ in range(100000):
    b0, b1 = np.sort(rng.uniform(-.6, .3, 2)); k = rng.uniform(0, .6)
    if b1 == b0: continue
    lhs = abs(b1 + k) < abs(b0 + k); rhs = k < -(b0 + b1) / 2
    ok &= (lhs == rhs)
out['latent_break_even_equivalence_holds'] = bool(ok)

# 4. Minimum-trace diagonal majorizer: random diagonal search never beats (sum|v|)^2
v = rng.normal(size=6); best_tr = (np.abs(v).sum()) ** 2; beaten = False
for _ in range(20000):
    d = np.abs(v) * np.abs(v).sum() * np.exp(rng.normal(0, .3, 6))
    if np.linalg.eigvalsh(np.diag(d) - np.outer(v, v))[0] >= -1e-12 and d.sum() < best_tr - 1e-9: beaten = True
out['trace_minimal_diagonal_not_beaten'] = not beaten

# 5. Minibatch identity via simulation with replacement
Z = rng.normal(.3, 1, 50); b = 4; sims = rng.choice(Z, size=(400000, b)).mean(1) ** 2
out['minibatch_iid_rel_err'] = float(abs(sims.mean() - (Z.mean() ** 2 + Z.var() / b)) / (Z.mean() ** 2 + Z.var() / b))

# 6. Information identity from spatial_baseline.csv
sb = pd.read_csv(R / 'consolidated/spatial_baseline.csv')
sb['remainder'] = sb.beta + (1 - sb.log_r2)
out['spatial_remainders'] = sb[['cohort', 'information', 'remainder']].round(5).values.tolist()

# 7. Closed-form price-of-correction: relative MSE increase ~ r^2 |b0|/(1-|b0|)  (calibrated baseline, Bayes-type cost)
rows = []
for (coh, info), grp in pd.read_csv(R / 'consolidated/spatial_matched.csv').groupby(['cohort', 'information']):
    base = sb[(sb.cohort == coh) & (sb.information == info)].iloc[0]
    b0 = -(1 - base.log_r2)  # calibrated-slope proxy from test R2
    for _, r in grp[grp.method == 'ridge_affine'].iterrows():
        pred = r.target ** 2 * abs(b0) / (1 - abs(b0))
        rows.append(dict(cohort=coh, info=info, target=r.target, pred_rmse_pct=100 * (np.sqrt(1 + pred) - 1), obs_rmse_pct=100 * (r.log_rmse / base.log_rmse - 1)))
# CCAO Table 16 (published values, held-out): b0=-.1474; D1 root -> -.0106 ; bmax -> +.0309; RMSE .2894 -> .3071, .3200
for name, b1, rm in [('CCAO D1 root', -.0106, .3071), ('CCAO bmax', .0309, .3200)]:
    r_ = (b1 + .1474) / .1474; pred = r_ ** 2 * .1474 / (1 - .1474)
    rows.append(dict(cohort=name, info='published', target=round(r_, 3), pred_rmse_pct=100 * (np.sqrt(1 + pred) - 1), obs_rmse_pct=100 * (rm / .2894 - 1)))
out['cost_formula_vs_observed'] = pd.DataFrame(rows).round(3).values.tolist()

# 8. Stage-2: selected direction identical across 25/50% targets? (matched selection depends only on dev correlation)
et = pd.read_csv(R / 'stage2/results/exact_target.csv')
k = ['regime', 'seed', 'capacity', 'method']
piv = et.pivot_table(index=k, columns='target', values=['config', 'strength'], aggfunc='first')
same = ((piv[('config', .25)] == piv[('config', .5)]) & (piv[('strength', .25)] == piv[('strength', .5)])).mean()
out['stage2_share_same_direction_across_targets'] = float(same)
# sign agreement of test RMSE difference with test correlation difference (direct vs baseline, all capacity)
pa = pd.read_csv(R / 'stage2/results/paired_exact_target.csv')
out['stage2_sign_rmse_vs_corr_agreement'] = float(((pa.rmse_diff_pct < 0) == (pa.corr_diff > 0)).mean())
# slope gains claimed 25.63/51.19 (direct) 25.59/51.16 (ordinary), all-capacity
out['stage2_test_gain_means'] = {f'{a}_{b}': v for (a, b), v in et[et.capacity == 'all'].groupby(['target', 'method']).test_gain.mean().mul(100).round(2).items()}
# row counts
out['row_counts'] = dict(stage1_paths=len(pd.read_csv(R / 'stage1/results/paths.csv')), stage1_selected=len(pd.read_csv(R / 'stage1/results/selected.csv')), stage1_matched=len(pd.read_csv(R / 'stage1/results/exact_matched_affine.csv')), stage2_paths=len(pd.read_csv(R / 'stage2/results/paths.csv')), stage2_exact=len(et))
# Stage-1 Direct wins on log rmse among the nine
em = pd.read_csv(R / 'stage1/results/exact_matched_affine.csv')
out['stage1_direct_wins_logrmse'] = int((em[em.method == 'direct'].trained_logrmse_pct < em[em.method == 'direct'].affine_logrmse_pct).sum())
out['stage1_surrnorm_wins_logrmse'] = int((em[em.method == 'surrogate_normalized'].trained_logrmse_pct < em[em.method == 'surrogate_normalized'].affine_logrmse_pct).sum())
# Stage-1: overshoot / price-scale discrepancy: count selections where price RMSE improves while log RMSE worsens
sel = pd.read_csv(R / 'stage1/results/selected.csv')
s = sel[sel.attained & (sel.method != 'baseline')]
out['stage1_price_better_log_worse_share'] = float(((s.test_price_rmse_pct < 0) & (s.test_logrmse_pct > 0)).mean())
# Stage-1 latent: direct worsens |latent cov| at q=0, target .5
lt = pd.read_csv(R / 'stage1/results/latent.csv')
q0 = lt[(lt.method == 'direct') & (lt.target == .5) & (lt.latent_fraction == 0) & lt.attained]
q1 = lt[(lt.method == 'direct') & (lt.target == .5) & (lt.latent_fraction == 1) & lt.attained]
out['stage1_latent_direct50_worsen_q0'] = f"{int((q0.latent_abs_cov_gain < 0).sum())}/{len(q0)}"
out['stage1_latent_direct50_improve_q1'] = f"{int((q1.latent_abs_cov_gain > 0).sum())}/{len(q1)}"
print(json.dumps(out, indent=1, default=str))
