"""Exact finite-distribution checks of the v2 theory additions (synthetic; not CCAO evidence).
1. Information-set frontier: for random I-measurable f with Cov(f,Y)=k, risk >= B-2k+k^2/A_I,
   equality at EY+(k/A_I)(m_I-EY); nested premium and tower identity.
2. Weighted (Surrogate) conditional optimum: f_w - m = rho(2 a v + kappa3)/(1 + rho(a^2+v)).
3. Weighted score sufficiency: R_w(g_w)-R_w(f_w) = E[w (g_w-f_w)^2].
4. Frozen M-rematch transfer: 1+beta_E = (1+beta*_M)(k_E/B_E)/(k_M/B_M).
5. Two-ordering risk decomposition: both orderings reproduce R(f)-R(g); they differ in the split.
Population = uniform distribution over finitely many atoms, so expectations are exact averages."""
import numpy as np
rng = np.random.default_rng(20261216)
E = lambda z: float(np.mean(z))
cov = lambda a, b: E((a - E(a)) * (b - E(b)))
err = dict(frontier_attain=0., frontier_min_violation=0., tower=0., premium=0., cond_moment=0.,
           sufficiency=0., transfer=0., decomp_order1=0., decomp_order2=0.)
split_gap = 0.
for _ in range(300):
    nx, rep = 24, 7
    x = np.repeat(np.arange(nx), rep); s = x % 6            # S coarser than X (nested)
    y = rng.normal(size=nx)[x] + rng.gamma(2, .5, size=nx * rep) * rng.choice([-1, 1], nx * rep)
    def cm(g, z): return np.array([z[g == i].mean() for i in g])
    mx, ms = cm(x, y), cm(s, y); B, Ax, As = np.var(y), np.var(mx), np.var(ms)
    k = rng.uniform(.05, 1.0) * Ax
    for m_I, A_I, g in ((mx, Ax, x), (ms, As, s)):
        f_star = E(y) + k / A_I * (m_I - E(y)); front = B - 2 * k + k * k / A_I
        err['frontier_attain'] = max(err['frontier_attain'], abs(E((f_star - y) ** 2) - front))
        for _ in range(20):                                # random I-measurable f rescaled to Cov = k
            h = rng.normal(size=g.max() + 1)[g]; c = cov(h, y)
            if abs(c) < 1e-6: continue
            f = rng.normal() + h * (k / c)
            err['frontier_min_violation'] = max(err['frontier_min_violation'], front - E((f - y) ** 2))
    err['tower'] = max(err['tower'], abs(Ax - As - E((mx - ms) ** 2)))
    Rx, Rs = B - 2 * k + k * k / Ax, B - 2 * k + k * k / As
    err['premium'] = max(err['premium'], abs(Rs - Rx - k * k * (Ax - As) / (As * Ax)))
    rho = rng.uniform(.1, 5); mu = E(y); w = 1 + rho * (y - mu) ** 2
    fw = cm(x, w * y) / cm(x, w); a = mx - mu; v = cm(x, (y - mx) ** 2); k3 = cm(x, (y - mx) ** 3)
    err['cond_moment'] = max(err['cond_moment'], float(np.max(np.abs(fw - mx - rho * (2 * a * v + k3) / (1 + rho * (a * a + v))))))
    gw = cm(s, w * y) / cm(s, w); Rw = lambda f: E(w * (y - f) ** 2)
    err['sufficiency'] = max(err['sufficiency'], abs(Rw(gw) - Rw(fw) - E(w * (gw - fw) ** 2)))
    yM, yE = rng.normal(size=200), rng.normal(size=200) * 1.3 + .4
    pM, pE = .8 * yM + .5 * rng.normal(size=200), .7 * yE + .5 * rng.normal(size=200)
    bstar = -rng.uniform(.05, .3); bb = (1 + bstar) * np.var(yM) / cov(pM, yM); aa = E(yM) - bb * E(pM)
    gE = aa + bb * pE
    err['transfer'] = max(err['transfer'], abs((1 + cov(gE, yE) / np.var(yE) - 1) - (1 + bstar) * (cov(pE, yE) / np.var(yE)) / (cov(pM, yM) / np.var(yM))))
    f = .9 * yE + .3 * rng.normal(size=200) + .1; g = gE
    kf, kg = cov(f, yE), cov(g, yE); Af, Ag = kf * kf / np.var(f), kg * kg / np.var(g)
    df, dg = E(f - yE), E(g - yE); total = E((f - yE) ** 2) - E((g - yE) ** 2)
    o1 = (kf * kf * (1 / Af - 1 / Ag), (kf - kg) * ((kf + kg) / Ag - 2), df * df - dg * dg)
    o2 = (kg * kg * (1 / Af - 1 / Ag), (kf - kg) * ((kf + kg) / Af - 2), df * df - dg * dg)
    err['decomp_order1'] = max(err['decomp_order1'], abs(sum(o1) - total))
    err['decomp_order2'] = max(err['decomp_order2'], abs(sum(o2) - total))
    split_gap = max(split_gap, abs(o1[0] - o2[0]))
assert err['frontier_min_violation'] <= 1e-10, err
assert max(v for kk, v in err.items() if kk != 'frontier_min_violation') < 1e-9, err
print('PASS 300 random finite populations (6000 random competitors for minimality)')
for kk, v in err.items(): print(f'{kk}: {v:.3e}')
print(f'max |direction term order1 - order2| = {split_gap:.3e}  (decomposition is order-dependent)')
