"""Second-pass review reanalysis of the PR #13 synthetic shape benchmark (exploratory, synthetic only).

Reuses shape_benchmark.py unchanged (same DGP, seeds, splits, ordinary/affine/monotone/Surrogate candidates)
and adds, without touching test labels during fitting or selection:
  R1  selection-rule sensitivity: original min signed dev gap vs min max(0, dev gap) vs min dev log-RMSE;
  R2  paired row-level standard errors for test gap differences vs affine (fixed-fold approximation);
  R3  'surrogate_level': Surrogate shifted to the development mean only (no affine rematch), reported separately;
  R4  two extra post-hoc comparators fitted on the calibration split under the same mean/covariance constraints
      and shape penalty: a non-monotone score-only piecewise map and a score-plus-features map;
  R5  assessor-facing outcomes (|VEI|, |PRB|, COD) for every selected policy.
Run from repo root:
  PYTHONPATH=research/stage2:research/review_response_2026-12-14 python research/review_pass2_2026-12-14/shape_pass2.py --out NEW_DIR
"""
import os
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import argparse, json, hashlib
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.preprocessing import SplineTransformer
from sklearn.model_selection import KFold
from pilot_reference import make, cov, metrics, piecewise
from retuned import fit
import shape_benchmark as sb


def diag_rows(y):
    """Same fixed-fold cross-fitted estimator as shape_benchmark.diagnostic, but returning per-row contributions."""
    z = (y - y.mean()) / y.std(); ops = []; A = np.column_stack([np.ones(len(y)), z])
    for tr, te in KFold(5, shuffle=True, random_state=701).split(y):
        S = SplineTransformer(n_knots=8, degree=3, knots='quantile', include_bias=True).fit(z[tr, None]).transform(z[:, None])
        ops.append((tr, te, A[te], np.linalg.pinv(A[tr]), S[te], np.linalg.pinv(S[tr])))
    def rows(p):
        e = p - y; a = np.empty(len(y)); s = a.copy()
        for tr, te, Ate, Ainv, Ste, Sinv in ops: a[te] = e[te] - Ate @ (Ainv @ e[tr]); s[te] = e[te] - Ste @ (Sinv @ e[tr])
        return a * a - s * s
    return rows


def constrained_ls(M, y, beta, lam, ridge_cols=None):
    """min |M a - y|^2/n + lam |U'(M a - y)|^2/n  s.t. mean(M a)=mean(y), (y-ybar)'M a/n=(1+beta)Var(y). Closed-form KKT."""
    n = len(y); U = sb.basis(y); Q = U.T @ M
    H = M.T @ M / n + lam * Q.T @ Q / n; g = (M.T @ y + lam * Q.T @ (U.T @ y)) / n
    if ridge_cols is not None: H = H + np.diag(ridge_cols)
    C = np.stack([M.mean(0), (y - y.mean()) @ M / n]); rhs = np.array([y.mean(), (1 + beta) * np.var(y)])
    q = M.shape[1]; K = np.block([[2 * H, C.T], [C, np.zeros((2, 2))]])
    sol = np.linalg.lstsq(K, np.r_[2 * g, rhs], rcond=None)[0][:q]
    assert np.max(abs(C @ sol - rhs)) < 1e-7
    return sol


def main(out):
    out = Path(out); out.mkdir(exist_ok=False)
    man = json.loads((Path(sb.__file__).parent / 'manifest.json').read_text())
    sel_rows, cand_rows = [], []
    for scale in man['noise_scales']:
        for regime in man['regimes']:
            for seed in man['seeds']:
                def data(i, n):
                    X, y, V = make(seed + i, regime, n); return X, V[0.] + scale * (y - V[0.])
                X, y = data(0, 3500); Xc, yc = data(10000, 1500); Xv, yv = data(20000, 1500); Xt, yt = data(30000, 4000)
                ds, ts = sb.diagnostic(yv), sb.diagnostic(yt); trow = diag_rows(yt)
                def pred(kind, s, conf):
                    model, mu = fit(X, y, kind, s, conf); return tuple(model.predict(z, num_threads=1) + mu for z in (Xc, Xv, Xt))
                ordinary = [(c, pred('baseline', 0, c)) for c in man['configs']]
                conf, p = min(ordinary, key=lambda a: metrics(a[1][1], yv)['logrmse'])
                beta = .75 * metrics(p[1], yv)['beta']; bc = .75 * metrics(p[0], yc)['beta']
                bank = [('affine', conf[0], sb.match(p, yv, beta))]
                for k in man['knots']:
                    knots = np.unique(np.quantile(p[0], np.linspace(.02, .98, k)))
                    Bs = [piecewise(z, knots) for z in p]
                    mu_x, sd_x = Xc.mean(0), Xc.std(0)
                    Ms = [np.column_stack([B, (Z - mu_x) / sd_x]) for B, Z in zip(Bs, (Xc, Xv, Xt))]
                    for lam in man['shape_weights']:
                        bank.append(('monotone', f'{k}:{lam}', sb.match(sb.mono(p, yc, bc, k, lam), yv, beta)))
                        a = constrained_ls(Bs[0], yc, bc, lam)
                        bank.append(('nonmonotone_score', f'{k}:{lam}', sb.match(tuple(B @ a for B in Bs), yv, beta)))
                        a = constrained_ls(Ms[0], yc, bc, lam, ridge_cols=np.r_[np.zeros(len(knots)), np.full(X.shape[1], 1e-4)])
                        bank.append(('score_features', f'{k}:{lam}', sb.match(tuple(M @ a for M in Ms), yv, beta)))
                for config in man['configs']:
                    for s in man['surrogate']:
                        q = pred('surrogate', s, config)
                        bank.append(('surrogate', f'{config[0]}:{s}', sb.match(q, yv, beta)))
                        bank.append(('surrogate_level', f'{config[0]}:{s}', tuple(z + yv.mean() - q[1].mean() for z in q)))
                local = []
                for method, setting, (pc, pv, pt) in bank:
                    d = metrics(pv, yv) | ds(pv); t = metrics(pt, yt) | ts(pt)
                    local.append(dict(scale=scale, regime=regime, seed=seed, method=method, setting=setting, target=beta,
                                      **{'dev_' + k: v for k, v in d.items()}, **{'test_' + k: v for k, v in t.items()}, _rows=trow(pt)))
                base = next(r for r in local if r['method'] == 'affine'); cap = base['dev_logrmse'] * 1.02
                rules = {'signed_gap': lambda r: (r['dev_gap'], r['dev_logrmse']),
                         'clipped_gap': lambda r: (max(0., r['dev_gap']), r['dev_logrmse']),
                         'dev_rmse': lambda r: (r['dev_logrmse'],)}
                for family in ['affine', 'monotone', 'nonmonotone_score', 'score_features', 'surrogate', 'surrogate_level']:
                    for rule, key in rules.items():
                        pool = [r for r in local if r['method'] == family]
                        cand = pool if family == 'surrogate_level' else [r for r in pool if r['dev_logrmse'] <= cap + 1e-12]
                        fallback = not cand; c = min(cand, key=key) if cand else base
                        dd = c['_rows'] - base['_rows']; se = dd.std(ddof=1) / np.sqrt(len(dd))
                        sel_rows.append(dict(scale=scale, regime=regime, seed=seed, family=family, rule=rule, setting=c['setting'], fallback=fallback,
                                             dev_beta=c['dev_beta'], test_beta=c['test_beta'],
                                             rmse_diff_pct=100 * (c['test_logrmse'] / base['test_logrmse'] - 1),
                                             gap_diff=c['test_gap'] - base['test_gap'], gap_diff_se=se,
                                             absgap_diff=abs(c['test_gap']) - abs(base['test_gap']), dnl_diff=c['test_dnl'] - base['test_dnl'],
                                             absvei_diff=abs(c['test_vei']) - abs(base['test_vei']), absprb_diff=abs(c['test_prb']) - abs(base['test_prb']),
                                             cod_diff=c['test_cod'] - base['test_cod'], test_gap=c['test_gap'], dev_gap=c['dev_gap']))
                cand_rows += [{k: v for k, v in r.items() if k != '_rows'} for r in local]
                print(scale, regime, seed, 'complete', flush=True)
    S = pd.DataFrame(sel_rows); S.to_csv(out / 'selected.csv', index=False); pd.DataFrame(cand_rows).to_csv(out / 'candidates.csv', index=False)
    S['gap_sig_better'] = S.gap_diff < -2 * S.gap_diff_se; S['gap_sig_worse'] = S.gap_diff > 2 * S.gap_diff_se
    g = S.groupby(['scale', 'rule', 'family'])
    summ = g[['rmse_diff_pct', 'gap_diff', 'gap_diff_se', 'absgap_diff', 'dnl_diff', 'absvei_diff', 'absprb_diff', 'cod_diff', 'fallback', 'gap_sig_better', 'gap_sig_worse']].mean()
    summ['n'] = g.size(); summ.to_csv(out / 'summary.csv')
    (out / 'manifest.json').write_text(json.dumps(dict(base_manifest=man, source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        shape_benchmark_sha256=hashlib.sha256(Path(sb.__file__).read_bytes()).hexdigest(), rules=list(rules), cap='1.02 x affine dev log-RMSE (not applied to surrogate_level)'), indent=2))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); main(ap.parse_args().out)
