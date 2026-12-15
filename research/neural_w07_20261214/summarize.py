"""Recreate aggregate tables; development-only model choices, exploratory secondary analysis."""
import sys
from pathlib import Path
import pandas as pd
p=Path(sys.argv[1]); a=pd.read_csv(p/'paths.csv'); b=pd.read_csv(p/'matched.csv'); c=pd.read_csv(p/'diagnostic.csv'); g=pd.read_csv(p.parent/'gradient_diagnostic.csv')
assert (len(a),len(b),len(c),len(g))==(234,468,54,36)
assert abs(b.target_beta-b.dev_beta).max()<1e-12
k=['regime','seed','target']
o=b[b.kind.isin(['ordinary','ordinary_batch'])].sort_values('dev_rmse').drop_duplicates(k)[k+['test_rmse','test_vei_floor','batch']].rename(columns={'test_rmse':'best_rmse','test_vei_floor':'best_vei','batch':'best_batch'})
b=b.merge(o,on=k,validate='many_to_one'); b['best_ordinary_diff_pct']=100*(b.test_rmse/b.best_rmse-1); b['best_ordinary_vei_abs_diff']=abs(b.test_vei_floor)-abs(b.best_vei); b['win']=b.best_ordinary_diff_pct<0
s=b[~b.kind.isin(['ordinary','ordinary_batch'])].sort_values('dev_rmse').drop_duplicates(k+['kind'])
a.groupby(['rho','kind','batch'],as_index=False)[['train_C','test_beta','test_rmse','seconds']].mean().to_csv(p/'raw_summary.csv',index=False,float_format='%.9g')
b.groupby(['rho','kind','batch'],as_index=False)[['test_rmse_diff_pct','best_ordinary_diff_pct','best_ordinary_vei_abs_diff','win']].mean().to_csv(p/'matched_summary.csv',index=False,float_format='%.9g')
s.groupby('kind',as_index=False)[['best_ordinary_diff_pct','best_ordinary_vei_abs_diff','win']].mean().to_csv(p/'selected_summary.csv',index=False,float_format='%.9g')
g.groupby(['rho','batch','method'],as_index=False)[['exact_gradient_norm','exact_bias_norm','mc_rms_around_expected','mc_rms_around_direct']].mean().to_csv(p/'gradient_summary.csv',index=False,float_format='%.9g')
c.groupby(['rho','batch'],as_index=False).extra_share.agg(['mean','min','max']).to_csv(p/'diagnostic_summary.csv',index=False,float_format='%.9g')
a['abs_beta']=a.test_beta.abs();a['positive']=a.test_beta>0
a[a.rho==32].groupby(['kind','batch'],as_index=False)[['test_beta','abs_beta','positive']].mean().to_csv(p/'signed_absolute_summary.csv',index=False,float_format='%.9g')
# Seed-level selections retain paired units and actual development choices.
s.to_csv(p/'selected_detail.csv',index=False)
print('Rows verified; ordinary batch choices:',o.best_batch.value_counts().to_dict())
