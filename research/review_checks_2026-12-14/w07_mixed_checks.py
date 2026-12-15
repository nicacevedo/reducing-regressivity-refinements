"""Independent check of the W07 mixed Direct-Surrogate solution (research/neural_w07_20261214/THEORY.md).
Brute-force numerical minimisation over finite-support predictors (scipy), not the repo's normal equations.
Run: python w07_mixed_checks.py > w07_mixed_checks_output.json
"""
import json
import numpy as np
from scipy.optimize import minimize

def closed_form(y, p, alpha, tau):
    mass = p.sum(1); mu = (p * y).sum(); c = y - mu; a = (p * c).sum(1) / mass
    m = (p * y).sum(1) / mass; v = (p * (y - m[:, None]) ** 2).sum(1) / mass; k3 = (p * (y - m[:, None]) ** 3).sum(1) / mass
    w = 1 + tau * (a * a + v); mt = m + tau * (2 * a * v + k3) / w
    Ct = (p * (mt[:, None] - y) * c).sum(); H = (mass * a * a / w).sum()
    C = Ct / (1 + alpha * H / 2)
    return mt - alpha * C * a / (2 * w), C

def objective(f, y, p, alpha, tau):
    mu = (p * y).sum(); c = y - mu; e = f[:, None] - y
    return (p * e * e).sum() + alpha / 2 * (p * e * c).sum() ** 2 + tau * (p * e * e * c * c).sum()

rng = np.random.default_rng(1214); worst_f = worst_J = 0.0
for _ in range(300):
    p = rng.uniform(.1, 1, (4, 6)); p /= p.sum(); y = rng.normal(size=p.shape) * rng.uniform(.5, 2, (4, 1)) + rng.normal(size=(4, 1))
    rho = 10 ** rng.uniform(-1, 2); g = rng.uniform(0, 1); alpha, tau = rho * (1 - g), rho * g / 2
    f, _ = closed_form(y, p, alpha, tau)
    res = minimize(objective, x0=(p * y).sum(1) / p.sum(1), args=(y, p, alpha, tau), method='BFGS', options=dict(gtol=1e-12, maxiter=5000))
    worst_f = max(worst_f, float(np.max(np.abs(res.x - f))))
    worst_J = max(worst_J, float(objective(f, y, p, alpha, tau) - res.fun))
# Limits as rho -> infinity with fixed gamma (README examples)
lim = {}
for name, y, p, formula in [('symmetric', np.array([[1, 3], [-1, -3.]]), np.full((2, 2), .25), lambda g: 3 * g / (4 + g)),
                            ('adverse_skew', np.array([[-3, 1.25], [3, -1.25]]), np.array([[1, 16], [1, 16.]]) / 34, lambda g: -3.75 * g / (1 + g))]:
    for b in [2, 8, 32, 512]:
        g = 1 / b; rho = 1e9; _, C = closed_form(y, p, rho * (1 - g), rho * g / 2)
        lim[f'{name}_b{b}'] = dict(C=float(C), formula=formula(g), abs_err=float(abs(C - formula(g))))
print(json.dumps(dict(random_cases=300, max_abs_prediction_diff_vs_bfgs=worst_f, closed_form_minus_bfgs_objective_max=worst_J, limits=lim), indent=1))
