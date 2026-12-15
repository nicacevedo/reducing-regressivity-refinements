"""Post-pilot sensitivity: compare each selected fit to affine recalibration with exact
same achieved development beta, without any test-driven parameter choice."""
import pathlib, json
import numpy as np
import pandas as pd
from benchmark import make,fit,cov,metrics

def main():
 out=pathlib.Path(__file__).parent/'results'; manifest=json.load(open(out/'manifest.json')); args=manifest['args']; d=pd.read_csv(out/'selected.csv'); d=d[(d.target==.25)&d.method.isin(['direct','surrogate_raw','surrogate_normalized','capped']) & d.attained]; rows=[]
 for (reg,seed),block in d.groupby(['regime','seed']):
    X,y,_=make(seed,reg,args['ntrain']); Xv,yv,_=make(seed+10000,reg,args['ndev']); Xt,yt,V=make(seed+20000,reg,args['ntest']); base=fit(X,y); pv=base(Xv); pt=base(Xt); bm=metrics(pt,yt)
    for r in block.itertuples():
        model=fit(X,y,r.method,r.selected_strength); v=model(Xv); t=model(Xt); vm=metrics(v,yv); tm=metrics(t,yt)
        b=(1+vm['beta'])*np.var(yv)/cov(pv,yv); a=pv.mean(); av=a+b*(pv-a); at=a+b*(pt-a); am=metrics(at,yt); avm=metrics(av,yv)
        assert abs(vm['beta']-avm['beta'])<1e-10
        assert abs(tm['beta']-r.test_beta)<1e-9
        row=dict(regime=reg,seed=seed,method=r.method,strength=r.selected_strength,dev_beta=vm['beta'],matched_affine_dev_beta=avm['beta'],affine_spread=b,trained_test_beta=tm['beta'],affine_test_beta=am['beta'],trained_logrmse_pct=100*(tm['logrmse']/bm['logrmse']-1),affine_logrmse_pct=100*(am['logrmse']/bm['logrmse']-1),trained_price_rmse_pct=100*(tm['price_rmse']/bm['price_rmse']-1),affine_price_rmse_pct=100*(am['price_rmse']/bm['price_rmse']-1),trained_vei_gain=abs(bm['vei'])-abs(tm['vei']),affine_vei_gain=abs(bm['vei'])-abs(am['vei']),trained_prb_gain=abs(bm['prb'])-abs(tm['prb']),affine_prb_gain=abs(bm['prb'])-abs(am['prb']),trained_cod_change=tm['cod']-bm['cod'],affine_cod_change=am['cod']-bm['cod'])
        rows.append(row)
    print(reg,seed,flush=True)
 df=pd.DataFrame(rows); df.to_csv(out/'exact_matched_affine.csv',index=False); df.groupby('method').mean(numeric_only=True).to_csv(out/'exact_matched_summary.csv')
if __name__=='__main__':main()
