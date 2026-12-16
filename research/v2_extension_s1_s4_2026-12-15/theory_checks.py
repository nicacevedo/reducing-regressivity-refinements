#!/usr/bin/env python3
"""T1 verification on exact finite populations (verification tests, not proofs or priority certificates).

Checks the four corrected statements:
 (a) 0 < A_aff <= A_S <= A_X and the two-term calibration-gap identity R_aff - R_X = k^2(1/A_aff-1/A_S) + k^2(1/A_S-1/A_X);
 (b) COUNTEREXAMPLE to the old claim: S = exp(m_X) carries the full conditional mean (m_S = m_X) yet the affine map of
     S does NOT attain the full-information frontier; the affine map of m_S does;
 (c) affine map of raw S attains R_X iff S is a positive affine function of m_X;
 (d) COUNTEREXAMPLE to the old necessity claim: a richer score S=(m, v) carries m, the Surrogate adjustment delta varies
     at fixed m, yet f_w is S-measurable (weighted score-only optimum attained); with S=m it is not.
Usage: python3 -I theory_checks.py
"""
import itertools

import numpy as np

OUT = []


def ok(cond, name):
    OUT.append((bool(cond), name))
    if not cond:
        raise AssertionError(name)


def pop():
    """Finite population: X=(x1,x2) uniform on a grid; Y | X takes 3 values with X-dependent spread and skew."""
    rows = []
    for x1, x2 in itertools.product(range(5), range(3)):
        m = 0.5 * x1 + 0.2 * x1 ** 2 / 4
        v = 0.2 + 0.3 * x2
        sk = [-1.0, 0.0, 1.5][x2]
        # three-point conditional law with mean m, variance v, third moment sk*v^1.5 (solve weights numerically)
        a = np.sqrt(v)
        pts = np.array([-2 * a, 0.0, 2 * a]) + 0.0
        # weights p for points with mean 0, var v: p_- + p_+ = 1/4 (since 4a^2 (p_-+p_+) = v), skew via asymmetry
        t = np.clip(sk / 16, -0.24, 0.24)
        p_minus, p_plus = 0.125 - t / 2, 0.125 + t / 2
        p0 = 1 - p_minus - p_plus
        # re-center to mean zero exactly
        mu = (pts * [p_minus, p0, p_plus]).sum()
        for y, p in zip(pts - mu + m, (p_minus, p0, p_plus)):
            rows.append((x1, x2, m, y, p / 15))
    R = np.array(rows)
    return R[:, 0], R[:, 1], R[:, 2], R[:, 3], R[:, 4]


def E(w, z):
    return float((w * z).sum())


def cond_mean(w, key, z):
    out = np.empty_like(z)
    for k in np.unique(key):
        i = key == k
        out[i] = (w[i] * z[i]).sum() / w[i].sum()
    return out


def main():
    x1, x2, mX, Y, w = pop()
    ok(abs(w.sum() - 1) < 1e-12, "probabilities sum to 1")
    EY = E(w, Y)
    B = E(w, (Y - EY) ** 2)
    mXc = cond_mean(w, x1 * 10 + x2, Y)
    ok(np.allclose(mXc, mX, atol=1e-12), "m_X recovered")
    AX = E(w, (mX - EY) ** 2)
    k = 0.6 * AX

    def risk(f):
        return E(w, (f - Y) ** 2)

    def affine_at(s):
        cs = E(w, (s - E(w, s)) * (Y - EY))
        return EY + (k / cs) * (s - E(w, s))

    # (b) S = exp(m_X): m_S = m_X (injective transform), nonlinear in m_X
    S = np.exp(mX)
    mS = cond_mean(w, np.round(S, 12), Y)
    ok(np.allclose(mS, mX, atol=1e-12), "(b) S=exp(m_X) carries the full conditional mean")
    A_aff = E(w, (S - E(w, S)) * (Y - EY)) ** 2 / E(w, (S - E(w, S)) ** 2)
    A_S = E(w, (mS - EY) ** 2)
    ok(0 < A_aff < A_S - 1e-9 and abs(A_S - AX) < 1e-12, "(a,b) 0 < A_aff < A_S = A_X")
    R_X = B - 2 * k + k ** 2 / AX
    fa = affine_at(S)
    ok(abs(E(w, fa) - EY) < 1e-12 and abs(E(w, (fa - EY) * (Y - EY)) - k) < 1e-12, "affine map matched mean and covariance")
    ok(abs(risk(fa) - (B - 2 * k + k ** 2 / A_aff)) < 1e-12, "(a) R_aff = B - 2k + k^2/A_aff")
    ok(risk(fa) > R_X + 1e-6, "(b) COUNTEREXAMPLE: affine map of S does not attain R_X although m_S = m_X")
    ok(abs(risk(affine_at(mS)) - R_X) < 1e-12, "(b) affine map of m_S attains R_X")
    # (a) identity with a coarser score that loses information: S2 = exp(x1) (drops x2 -> m_S2 = m_X here since m depends on x1)
    S2 = np.exp(x1) + 0.3 * x2 ** 2       # carries x1 and x2; nonlinear
    for s in (S, S2, x1 + 0.0, np.sqrt(x1 + 1.0)):
        mS_ = cond_mean(w, np.round(s, 12), Y)
        A1 = E(w, (s - E(w, s)) * (Y - EY)) ** 2 / E(w, (s - E(w, s)) ** 2)
        A2 = E(w, (mS_ - EY) ** 2)
        lhs = risk(affine_at(s)) - R_X
        rhs = k ** 2 * (1 / A1 - 1 / A2) + k ** 2 * (1 / A2 - 1 / AX)
        ok(0 < A1 <= A2 + 1e-12 <= AX + 2e-12 and abs(lhs - rhs) < 1e-12, "(a) ordering and two-term identity")
    # (c) S positive affine in m_X attains R_X; negative slope has negative covariance (excluded by assumption)
    ok(abs(risk(affine_at(3 + 2 * mX)) - R_X) < 1e-12, "(c) positive affine function of m_X attains R_X")
    # (d) weighted Surrogate optimum with rho
    rho = 0.7
    wt = 1 + rho * (Y - EY) ** 2
    key = x1 * 10 + x2
    fw = cond_mean(w * wt, key, Y)
    delta = fw - mX
    # delta varies at fixed m (x2 changes v and skew; m depends on x1 only)
    var_at_m = max(np.ptp(delta[x1 == a]) for a in range(5))
    ok(var_at_m > 1e-3, "(d) adjustment delta varies at fixed m")
    S_rich = x1 * 10 + x2                           # richer score: carries m and (v, skew)
    gw_rich = cond_mean(w * wt, S_rich, Y)
    ok(np.allclose(gw_rich, fw, atol=1e-12), "(d) COUNTEREXAMPLE: richer score attains f_w although delta is not constant at fixed m")
    gw_m = cond_mean(w * wt, np.round(mX, 12), Y)
    ok(E(w, wt * (gw_m - fw) ** 2) > 1e-6, "(d) S = m alone does not attain f_w (weighted gap > 0)")
    # Proposition 2 identity: R_w(g) - R_w(f_w) = E[w (g - f_w)^2]
    Rw = lambda h: E(w, wt * (h - Y) ** 2)  # noqa: E731
    ok(abs(Rw(gw_m) - Rw(fw) - E(w, wt * (gw_m - fw) ** 2)) < 1e-12, "Proposition 2 gap identity")
    print(f"PASS {len(OUT)} checks")
    for c, n in OUT:
        print(" -", n)
    print(f"Numbers: A_aff={A_aff:.6f} A_S=A_X={AX:.6f}; R_aff-R_X={risk(fa) - R_X:.6e}; max within-m range of delta={var_at_m:.4f}")


if __name__ == "__main__":
    main()
