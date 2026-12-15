"""Generate paired comparison tables from completed experiments; no fitting."""
import pathlib,pandas as pd,numpy as np
P=pathlib.Path(__file__).parent
x=pd.read_csv(P/'results/exact_target.csv'); keys=['regime','seed','target','capacity']; b=x[x.method=='baseline'].set_index(keys);a=[]
for m in ['direct','surrogate']:
 d=x[x.method==m].set_index(keys);q=pd.DataFrame(dict(method=m,rmse_diff_pct=100*(d.test_logrmse/b.test_logrmse-1),rmse_cost_diff_pp=d.test_rmse_pct-b.test_rmse_pct,dev_rmse_diff_pct=100*(d.dev_logrmse/b.dev_logrmse-1),corr_diff=d.test_corr-b.test_corr,beta_diff=d.test_beta-b.test_beta,vei_gain_diff=d.test_vei_gain-b.test_vei_gain,price_rmse_diff_pct=100*(d.test_price_rmse/b.test_price_rmse-1),median_cal_price_rmse_diff_pct=100*(d.test_median_cal_price_rmse/b.test_median_cal_price_rmse-1),smear_price_rmse_diff_pct=100*(d.test_smear_price_rmse/b.test_smear_price_rmse-1))).reset_index();a.append(q)
a=pd.concat(a,ignore_index=True);a.to_csv(P/'results/paired_exact_target.csv',index=False)
g=a.groupby(['capacity','target','method']);s=g.mean(numeric_only=True).drop(columns='seed');s['runs']=g.size();s['log_rmse_wins']=g.rmse_diff_pct.agg(lambda z:sum(z<0));s.to_csv(P/'results/paired_exact_target_summary.csv')
r=pd.read_csv(P/'results/raw_matched.csv');r['rmse_diff_pct']=100*(r.trained_logrmse/r.affine_logrmse-1);g=r.groupby(['capacity','target','method']);s=g.rmse_diff_pct.agg(runs='size',mean_pct='mean',wins=lambda z:sum(z<0));s.to_csv(P/'results/raw_matched_summary.csv')
c=pd.read_csv(P/'curvature_results/results.csv');c.groupby(['strength','method']).agg(runs=('seed','size'),upward_steps=('increases','sum'),final_J=('final_J','mean'),test_rmse=('test_logrmse','mean'),avg_leaf_Q_gap=('avg_leaf_Q_gap','mean')).to_csv(P/'curvature_results/summary.csv')
p=pd.read_csv(P/'split_results/results.csv');idx=['regime','strength'];b=p[p.method=='diagonal'].set_index(idx);d=p[p.method=='exact'].set_index(idx);q=pd.DataFrame({'J_reduction_pct':100*(1-d.final_J/b.final_J),'logrmse_diff_pct':100*(d.test_logrmse/b.test_logrmse-1),'diag_beta':b.test_beta,'exact_beta':d.test_beta});q.to_csv(P/'split_results/paired.csv');q.groupby('strength').mean().to_csv(P/'split_results/summary.csv')
assert len(x)==144 and len(pd.read_csv(P/'results/paths.csv'))==432 and len(c)==135 and len(p)==24
print('Verified all expected rows and wrote summaries.')
