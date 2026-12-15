"""Development-selected synthetic pilot, independent train/dev/test. No assessor data.
Run: OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python benchmark.py --out results
"""
import os
os.environ.setdefault('OMP_NUM_THREADS','1')
import argparse, pathlib, json, hashlib, platform
import numpy as np
import pandas as pd
import lightgbm as lgb
from scipy.optimize import minimize
METHODS=['baseline','direct','surrogate_raw','surrogate_normalized','absolute','capped','density','affine','monotone_piecewise']
GRID=[.25,1.,4.,16.]
TARGETS=[.10,.25,.50]
SEEDS=[71,93,117,153,199]
REGIMES=['homoskedastic','heteroskedastic','skewed']

def cov(a,b): return np.mean((a-a.mean())*(b-b.mean()))
def metrics(f,y):
    p=np.exp(y); h=np.exp(f); r=h/p; med=np.median(r)
    proxy=(p+h/med)/2; z=np.log2(proxy/np.median(proxy)); order=np.argsort(proxy); k=len(y)//10
    return dict(beta=cov(f-y,y)/np.var(y), logrmse=np.sqrt(np.mean((f-y)**2)), price_rmse=np.sqrt(np.mean((h-p)**2)),
                price_r2=1-np.mean((h-p)**2)/np.var(p), prb=cov((r-med)/med,z)/np.var(z),
                vei=100*(np.median(r[order[-k:]])-np.median(r[order[:k]]))/med,
                cod=100*np.mean(abs(r-med))/med, medratio=med,
                low_ratio=np.median(r[np.argsort(y)[:k]]))

def make(seed,regime,n):
    rng=np.random.default_rng(seed); X=rng.normal(size=(n,6)); x=X[:,0]; z=X[:,1]
    m=12+.43*x+.20*np.sin(1.6*z)+.16*X[:,2]*X[:,3]+.1*(X[:,4]>0)
    if regime=='homoskedastic': sig=np.full(n,.36); eps=sig*rng.normal(size=n)
    elif regime=='heteroskedastic': sig=.16+.31/(1+np.exp(-1.6*x)); eps=sig*rng.normal(size=n)
    else:
        sig=.30+.12/(1+np.exp(-x)); base=(rng.exponential(size=n)-1); eps=sig*np.where(x>0,-base,base)
    y=m+eps; independent=rng.normal(size=n)*sig
    V={0.:m,1.:y}
    if regime!='skewed': V[.5]=m+.5*eps+.5*independent
    return X,y,V

# All custom objectives scaled by n: gradient/hessian equal at rho=0.
# Training labels shifted by training mean; objective centers on training labels.
def fit(X,y,kind='baseline',strength=0.):
    mu=y.mean(); yy=y-mu; var=np.var(yy); z=yy/np.sqrt(var)
    if kind=='direct':
        rho=strength/var
        def objective(pred,data):
            c=data.get_label().astype(float); c=c-c.mean(); e=pred-data.get_label(); C=np.mean(e*c)
            return 2*e+rho*C*c, 2+rho*c*c/len(c)
    else:
        if kind in ['surrogate_raw','surrogate_normalized']: w=1+strength*z*z
        elif kind=='absolute': w=1+strength*abs(z)
        elif kind=='capped': w=1+strength*np.minimum(z*z,4.)
        elif kind=='density':
            edges=np.linspace(z.min()-1e-8,z.max()+1e-8,25); idx=np.clip(np.digitize(z,edges)-1,0,23)
            freq=np.bincount(idx,minlength=24)+10.; multiplier=np.clip(np.median(freq)/freq[idx],.25,8.)
            w=1+strength*multiplier
        else: w=np.ones(len(y))
        if kind!='surrogate_raw': w=w/w.mean()
        def objective(pred,data): return 2*w*(pred-data.get_label()), 2*w
    ds=lgb.Dataset(X,label=yy,free_raw_data=True)
    model=lgb.train(dict(objective=objective,verbosity=-1,learning_rate=.08,num_leaves=15,min_data_in_leaf=40,lambda_l2=4.,num_threads=1,deterministic=True,force_col_wise=True,seed=19),ds,num_boost_round=35)
    return lambda X: model.predict(X,num_threads=1)+mu

def native_parity(X,y):
    mu=y.mean(); z=(y-mu)/np.std(y); w=(1+2*z*z); w=w/w.mean()
    params=dict(objective='regression',boost_from_average=False,verbosity=-1,learning_rate=.08,num_leaves=15,min_data_in_leaf=40,lambda_l2=2.,num_threads=1,deterministic=True,force_col_wise=True,seed=19)
    native=lgb.train(params,lgb.Dataset(X,label=y-mu,weight=w),num_boost_round=35)
    custom=fit(X,y,'surrogate_normalized',2.)
    d=native.predict(X,num_threads=1)+mu-custom(X)
    return dict(max_abs=float(np.max(abs(d))),rmse=float(np.sqrt(np.mean(d*d))))

def piecewise(p,knots):
    basis=np.zeros((len(p),len(knots))); idx=np.clip(np.searchsorted(knots,p)-1,0,len(knots)-2); t=(p-knots[idx])/(knots[idx+1]-knots[idx]); ii=np.arange(len(p))
    basis[ii,idx]=1-t; basis[ii,idx+1]=t
    return basis

def calibrations(pv,yv,pt):
    mu=pv.mean(); C=cov(pv,yv); base_beta=cov(pv-yv,yv)/np.var(yv)
    knots=np.unique(np.quantile(pv,np.linspace(.02,.98,7))); B=piecewise(pv,knots); T=piecewise(pt,knots); c=(yv-yv.mean())@B/len(yv); vy=np.var(yv)
    for q in [.05,.10,.15,.25,.35,.50,.65,.80,1.]:
        target=(1-q)*base_beta; b=(1+target)*vy/C
        if b<=0: continue
        yield 'affine',q,mu+b*(pv-mu),mu+b*(pt-mu)
        init=mu+b*(knots-mu); d2=np.diff(np.eye(len(knots)),n=2,axis=0); penalty=.02
        fun=lambda a: np.mean((B@a-yv)**2)+penalty*np.sum((d2@a)**2)
        jac=lambda a: 2*B.T@(B@a-yv)/len(yv)+2*penalty*d2.T@(d2@a)
        res=minimize(fun,init,jac=jac,method='SLSQP',constraints=[{'type':'eq','fun':lambda a:c@a-(1+target)*vy,'jac':lambda a:c},{'type':'eq','fun':lambda a:np.mean(B@a)-mu,'jac':lambda a:B.mean(axis=0)},{'type':'ineq','fun':lambda a:np.diff(a),'jac':lambda a:np.diff(np.eye(len(knots)),axis=0)}],options={'ftol':1e-10,'maxiter':100})
        if res.success and abs(c@res.x-(1+target)*vy)<1e-7 and np.min(np.diff(res.x))>=-1e-7:
            yield 'monotone_piecewise',q,B@res.x,T@res.x

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--out',default='results'); ap.add_argument('--seeds',nargs='+',type=int,default=SEEDS); ap.add_argument('--ntrain',type=int,default=6000); ap.add_argument('--ndev',type=int,default=4000); ap.add_argument('--ntest',type=int,default=10000); args=ap.parse_args(); out=pathlib.Path(args.out); out.mkdir(parents=True,exist_ok=True)
    paths=[]; selections=[]; latent=[]; parity=None
    for reg in REGIMES:
      for seed in args.seeds:
        X,y,_=make(seed,reg,args.ntrain); Xv,yv,_=make(seed+10000,reg,args.ndev); Xt,yt,V=make(seed+20000,reg,args.ntest)
        base=fit(X,y); pv=base(Xv); pt=base(Xt); bm=metrics(pv,yv); bt=metrics(pt,yt); candidates=[]
        if parity is None: parity=native_parity(X,y)
        def add(method,strength,v,t):
            vm=metrics(v,yv); tm=metrics(t,yt); gain=1-abs(vm['beta'])/abs(bm['beta']); candidates.append((method,strength,vm,tm,t,gain))
            paths.append(dict(regime=reg,seed=seed,method=method,strength=strength,dev_beta_gain=gain,**{'dev_'+k:v for k,v in vm.items()},**{'test_'+k:v for k,v in tm.items()}))
        add('baseline',0.,pv,pt)
        for method in METHODS[1:7]:
          for strength in GRID:
            model=fit(X,y,method,strength); add(method,strength,model(Xv),model(Xt))
        for method,s,v,t in calibrations(pv,yv,pt): add(method,s,v,t)
        for q in TARGETS:
          for method in METHODS:
            feasible=[c for c in candidates if c[0]==method and c[5]>=q-1e-7 and c[2]['beta']<=1e-7]
            c=min(feasible,key=lambda a:a[2]['logrmse']) if feasible else candidates[0]
            _,s,vm,tm,t,gain=c
            row=dict(regime=reg,seed=seed,target=q,method=method,selected_strength=s,attained=bool(feasible),dev_beta_gain=gain,test_beta_gain=1-abs(tm['beta'])/abs(bt['beta']),test_logrmse_pct=100*(tm['logrmse']/bt['logrmse']-1),test_price_rmse_pct=100*(tm['price_rmse']/bt['price_rmse']-1),test_vei_gain_pp=abs(bt['vei'])-abs(tm['vei']),test_prb_gain=abs(bt['prb'])-abs(tm['prb']),test_cod_change=tm['cod']-bt['cod'],test_low_ratio=tm['low_ratio'],test_beta=tm['beta'],baseline_beta=bt['beta'])
            selections.append(row)
            for frac,v in V.items():
                C=cov(t-v,v); C0=cov(pt-v,v); latent.append(dict(regime=reg,seed=seed,target=q,method=method,latent_fraction=frac,attained=bool(feasible),latent_cov=C,baseline_latent_cov=C0,latent_abs_cov_gain=abs(C0)-abs(C),latent_mse=np.mean((t-v)**2),baseline_latent_mse=np.mean((pt-v)**2)))
        print(reg,seed,'done',flush=True)
        pd.DataFrame(paths).to_csv(out/'paths.csv',index=False); pd.DataFrame(selections).to_csv(out/'selected.csv',index=False); pd.DataFrame(latent).to_csv(out/'latent.csv',index=False)
    df=pd.DataFrame(selections); pd.DataFrame(paths).to_csv(out/'paths.csv',index=False); df.to_csv(out/'selected.csv',index=False); ld=pd.DataFrame(latent); ld.to_csv(out/'latent.csv',index=False)
    cols=['attained','dev_beta_gain','test_beta_gain','test_logrmse_pct','test_price_rmse_pct','test_vei_gain_pp','test_prb_gain','test_cod_change','test_low_ratio','test_beta','baseline_beta']; df.groupby(['regime','target','method'])[cols].mean().to_csv(out/'summary.csv'); ld.groupby(['regime','target','method','latent_fraction'])[['attained','latent_cov','baseline_latent_cov','latent_abs_cov_gain','latent_mse','baseline_latent_mse']].mean().to_csv(out/'latent_summary.csv')
    json.dump(dict(args=vars(args),native_custom_parity=parity,lightgbm=lgb.__version__,numpy=np.__version__,pandas=pd.__version__,python=platform.python_version(),script_sha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()),open(out/'manifest.json','w'),indent=2)
if __name__=='__main__': main()
