"""Recompute the moment-matched benchmark from existing aggregate files, no restricted data."""
import argparse
from pathlib import Path
import pandas as pd
from mechanism import gaussian_reference

def run(prb_path,moments_path,output):
    if Path(output).exists():raise FileExistsError("refuse to overwrite existing output")
    p=pd.read_csv(prb_path); m=pd.read_csv(moments_path).set_index('stage'); rows=[]
    for r in p.itertuples():
        B=float(m.loc[r.evaluation,'var_log_price']); lin=float(r.linear_cov); v=4*(B+lin-float(r.linear_proxy_var)); C=lin-v/2;g=gaussian_reference(B,v,C)
        rows.append(dict(cohort=r.evaluation,config=r.config,B=B,v=v,C=C,observed_prb=r.prb,observed_ratio_numerator=r.ratio_nonlinearity,gaussian_prb=g['prb'],gaussian_ratio_numerator=g['ratio_numerator'],gaussian_prd=g['prd']))
    pd.DataFrame(rows).to_csv(output,index=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('prb_path');p.add_argument('moments_path');p.add_argument('output');a=p.parse_args();run(a.prb_path,a.moments_path,a.output)
