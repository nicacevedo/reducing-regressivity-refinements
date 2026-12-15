"""Exploratory shape-matched synthetic comparator. Separate train/cal/dev/test."""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']: os.environ[k]='1'
import argparse,json,hashlib
from pathlib import Path
import numpy as np,pandas as pd
from scipy.optimize import minimize,LinearConstraint
from sklearn.preprocessing import SplineTransformer
from sklearn.model_selection import KFold
from pilot_reference import make,cov,metrics,piecewise
from retuned import fit,CONFIGS

def basis(y):
    z=(y-y.mean())/y.std(); A=np.column_stack([np.ones(len(y)),z]); S=SplineTransformer(n_knots=8,degree=3,knots='quantile',include_bias=False).fit_transform(z[:,None]); S-=A@np.linalg.lstsq(A,S,rcond=None)[0]; U,s,_=np.linalg.svd(S,full_matrices=False); return U[:,s>1e-8]

def diagnostic(y):
    z=(y-y.mean())/y.std(); ops=[]; A=np.column_stack([np.ones(len(y)),z])
    for tr,te in KFold(5,shuffle=True,random_state=701).split(y):
        S=SplineTransformer(n_knots=8,degree=3,knots='quantile',include_bias=True).fit(z[tr,None]).transform(z[:,None]);ops.append((tr,te,A[te],np.linalg.pinv(A[tr]),S[te],np.linalg.pinv(S[tr])))
    def score(p):
        e=p-y; a=np.empty(len(y));s=a.copy()
        for tr,te,A,Ainv,S,Sinv in ops:a[te]=e[te]-A@(Ainv@e[tr]);s[te]=e[te]-S@(Sinv@e[tr])
        gap=np.mean(a*a-s*s);return dict(gap=gap,dnl=max(0,gap)/np.var(e))
    return score

def match(p,y,beta,idx=1):
    b=(1+beta)*np.var(y)/cov(p[idx],y);assert b>0
    return tuple(y.mean()+b*(a-p[idx].mean()) for a in p)

def mono(p,y,beta,k,lam):
    pc=p[0]; knots=np.unique(np.quantile(pc,np.linspace(.02,.98,k))); B=piecewise(pc,knots); U=basis(y); c=(y-y.mean())@B/len(y); mean=B.mean(0); Q=U.T@B; d=U.T@y; n=len(y); b=(1+beta)*np.var(y)/cov(pc,y); init=y.mean()+b*(knots-pc.mean()); C=np.stack([mean,c]); rhs=np.array([y.mean(),(1+beta)*np.var(y)]); D=np.diff(np.eye(len(knots)),axis=0); h=B.T@B/n+lam*(Q.T@Q)/n; g=(B.T@y+lam*Q.T@d)/n
    # Optimize knot deviations from mean for numerical conditioning.
    init=init-y.mean(); rhs=rhs-C@np.full(len(knots),y.mean()); g=g-h@np.full(len(knots),y.mean())
    res=minimize(lambda a:a@h@a-2*g@a,init,jac=lambda a:2*(h@a-g),constraints=[LinearConstraint(C,rhs,rhs),LinearConstraint(D,0,np.inf)],method='SLSQP',options={'ftol':1e-11,'maxiter':300})
    if not res.success or max(abs(C@res.x-rhs))>1e-7 or min(D@res.x)<-1e-7:raise RuntimeError(res.message)
    return tuple(piecewise(a,knots)@(res.x+y.mean()) for a in p)

def main(out):
    out=Path(out);out.mkdir(exist_ok=False);rows=[];selected=[]
    manifest=dict(seeds=[7101,8191],regimes=['homoskedastic','heteroskedastic','skewed'],noise_scales=[.5,1.],n=[3500,1500,1500,4000],target=.25,configs=[CONFIGS[1],CONFIGS[2]],surrogate=[.125,.5,2.,8.],knots=[5,9],shape_weights=[0,1,10,100],budget=.02,source_sha=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2))
    for scale in manifest['noise_scales']:
      for regime in manifest['regimes']:
       for seed in manifest['seeds']:
        def data(i,n):
            X,y,V=make(seed+i,regime,n);return X,V[0.]+scale*(y-V[0.])
        X,y=data(0,3500);Xc,yc=data(10000,1500);Xv,yv=data(20000,1500);Xt,yt=data(30000,4000);ds=diagnostic(yv);ts=diagnostic(yt)
        def pred(kind,s,conf):
            model,mu=fit(X,y,kind,s,conf);return tuple(model.predict(z,num_threads=1)+mu for z in (Xc,Xv,Xt))
        ordinary=[(c,pred('baseline',0,c)) for c in manifest['configs']];conf,p=min(ordinary,key=lambda a:metrics(a[1][1],yv)['logrmse']);beta=.75*metrics(p[1],yv)['beta'];bc=.75*metrics(p[0],yc)['beta']
        bank=[('ordinary','raw',p),('mean_only','raw',tuple(z+yv.mean()-p[1].mean() for z in p)),('affine',conf[0],match(p,yv,beta))]
        for k in manifest['knots']:
          for lam in manifest['shape_weights']:bank.append(('monotone',f'{k}:{lam}',match(mono(p,yc,bc,k,lam),yv,beta)))
        for config in manifest['configs']:
          for s in manifest['surrogate']:bank.append(('surrogate',f'{config[0]}:{s}',match(pred('surrogate',s,config),yv,beta)))
        local=[]
        for method,setting,(pc,pv,pt) in bank:
            d=metrics(pv,yv)|ds(pv);t=metrics(pt,yt)|ts(pt);t['smear_price_rmse']=metrics(pt+np.log(np.mean(np.exp(yv-pv))),yt)['price_rmse']
            if method not in ['ordinary','mean_only']:assert abs(d['beta']-beta)<1e-10
            local.append(dict(scale=scale,regime=regime,seed=seed,method=method,setting=setting,target=beta,**{'dev_'+k:v for k,v in d.items()},**{'test_'+k:v for k,v in t.items()}))
        base=next(r for r in local if r['method']=='affine');cap=base['dev_logrmse']*1.02
        for family in ['affine','monotone','surrogate']:
            cand=[r for r in local if r['method']==family and r['dev_logrmse']<=cap+1e-12];fallback=not cand;choice=min(cand,key=lambda r:(r['dev_gap'],r['dev_logrmse'])) if cand else base
            selected.append(dict(choice,selected_family=family,fallback=fallback,rmse_diff_pct=100*(choice['test_logrmse']/base['test_logrmse']-1),gap_diff=choice['test_gap']-base['test_gap'],dnl_diff=choice['test_dnl']-base['test_dnl'],vei_abs_diff=abs(choice['test_vei'])-abs(base['test_vei'])))
        rows+=local;print(scale,regime,seed,'complete',flush=True);pd.DataFrame(rows).to_csv(out/'paths.csv',index=False);pd.DataFrame(selected).to_csv(out/'selected.csv',index=False)
    pd.DataFrame(selected).groupby(['scale','selected_family'])[['fallback','rmse_diff_pct','gap_diff','dnl_diff','vei_abs_diff','test_beta']].mean().to_csv(out/'summary.csv')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);main(p.parse_args().out)
