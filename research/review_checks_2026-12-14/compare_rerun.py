"""Compare re-run LightGBM outputs (made in a copy of research/) with the archived outputs.
Usage: python compare_rerun.py <archived_research_dir> <rerun_copy_research_dir>
"""
import sys, pandas as pd, numpy as np, json
S=sys.argv[2]
O=sys.argv[1]
for a,b in [('stage2/results/exact_target.csv','stage2/rerun/exact_target.csv'),('stage2/results/paths.csv','stage2/rerun/paths.csv'),('stage2/results/raw_matched.csv','stage2/rerun/raw_matched.csv'),('stage1/results/paths.csv','stage1/rerun_results/paths.csv'),('stage1/results/selected.csv','stage1/rerun_results/selected.csv'),('stage1/results/latent.csv','stage1/rerun_results/latent.csv')]:
    x=pd.read_csv(f'{O}/{a}'); y=pd.read_csv(f'{S}/{b}')
    num=x.select_dtypes('number').columns
    print(a, x.shape, y.shape, 'max abs diff', float(np.nanmax(np.abs(x[num].to_numpy(float)-y[num].to_numpy(float)))), 'nonnum equal', bool((x.drop(columns=num).astype(str).values==y.drop(columns=num).astype(str).values).all()))
print(json.load(open(f'{S}/stage1/rerun_results/manifest.json'))['native_custom_parity'])
