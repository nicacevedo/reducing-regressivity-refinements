"""Summaries quoted in docs/reviews/2026-12-14_second_pass_review.md. Run from repo root after shape_pass2.py."""
import pandas as pd, numpy as np
d = 'research/review_pass2_2026-12-14/outputs/'
S = pd.read_csv(d + 'selected.csv'); C = pd.read_csv(d + 'candidates.csv')
P = pd.read_csv('research/review_response_2026-12-14/shape_selected_compact.csv')
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40)
m = S[S.rule == 'signed_gap'].merge(P, left_on=['scale', 'regime', 'seed', 'family'], right_on=['scale', 'regime', 'seed', 'selected_family'], suffixes=('', '_pr'))
print('== reproduction of PR #13 selections (signed rule):', len(m), 'rows; settings equal:', (m.setting == m.setting_pr).all(),
      '; max |test_gap|, |dev_gap|, |test_beta| diffs:', *[float(np.max(abs(m[c] - m[c + '_pr']))) for c in ['test_gap', 'dev_gap', 'test_beta']])
k = ['scale', 'regime', 'seed', 'setting']
a = C[C.method == 'monotone'].merge(C[C.method == 'nonmonotone_score'], on=k)
print('== monotonicity constraint binding (test log-RMSE differs > 1e-6):', int((abs(a.test_logrmse_x - a.test_logrmse_y) > 1e-6).sum()), '/', len(a), 'candidates')
b = S[S.family == 'monotone'].merge(S[S.family == 'nonmonotone_score'], on=['scale', 'regime', 'seed', 'rule'])
print('   selected monotone == selected non-monotone:', int((b.setting_x == b.setting_y).sum()), '/', len(b), '; max |test_gap diff|', np.max(abs(b.test_gap_x - b.test_gap_y)))
L = C[C.method == 'surrogate_level']
print('== pure (level-only) Surrogate: mean |dev beta - target|', round((L.dev_beta - L.target).abs().mean(), 4), 'max', round((L.dev_beta - L.target).abs().max(), 4))
print('== mean test dNL by candidate family'); print(C.groupby('method').test_dnl.mean().round(4).to_string())
S = S[S.family != 'affine'].copy()
S['sig_better'] = S.gap_diff < -2 * S.gap_diff_se; S['sig_worse'] = S.gap_diff > 2 * S.gap_diff_se
S['rmse_win'] = S.rmse_diff_pct < 0; S['vei_win'] = S.absvei_diff < 0; S['cod_win'] = S.cod_diff < 0; S['neg_dev_gap'] = S.dev_gap < 0; S['neg_test_gap'] = S.test_gap < 0
t = S.groupby(['rule', 'family', 'scale']).agg(n=('seed', 'size'), fallback=('fallback', 'sum'), test_beta=('test_beta', 'mean'), rmse_pct=('rmse_diff_pct', 'mean'), rmse_win=('rmse_win', 'sum'),
    gap_diff=('gap_diff', 'mean'), gap_se=('gap_diff_se', 'mean'), sig_better=('sig_better', 'sum'), sig_worse=('sig_worse', 'sum'), dnl_diff=('dnl_diff', 'mean'),
    absvei_pp=('absvei_diff', 'mean'), vei_win=('vei_win', 'sum'), absprb=('absprb_diff', 'mean'), cod_pp=('cod_diff', 'mean'), cod_win=('cod_win', 'sum'), neg_dev_gap=('neg_dev_gap', 'sum'), neg_test_gap=('neg_test_gap', 'sum'))
print('== selected policy vs affine at common development target (means over 6 scenarios per scale; counts out of 6)'); print(t.round(4).to_string())
