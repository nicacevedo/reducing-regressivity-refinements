"""Fresh synthetic benchmark; selection/calibration development only."""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
import pathlib,json,hashlib,time,argparse
import numpy as np,pandas as pd,lightgbm as lgb
from pilot_reference import make,cov,metrics
CONFIGS=[('small',35,15,40,.08,4.),('medium',150,15,40,.08,4.),('large',400,31,25,.05,4.),('regularized',250,15,80,.05,12.)]
STRENGTHS={'direct':[.125,.5,2.,8.],'surrogate':[.25,1.,4.,16.]}
REGIMES=['homoskedastic','heteroskedastic','skewed']; SEEDS=[211,307,419,521];TARGETS=[.25,.5];N=(3500,2000,6000)
def fit(X,y,kind,s,config):
 name,rounds,leaves,minleaf,lr,l2=config;mu=y.mean();yy=y-mu;c=yy-yy.mean();var=np.var(c);w=1+s*c*c/var;w=w/w.mean()
 def obj(p,d):
  e=p-d.get_label()
  if kind=='direct':
   r=s/var;C=np.mean(e*c);return 2*e+r*C*c,2+r*c*c/len(c)
  if kind=='surrogate':return 2*w*e,2*w
  return 2*e,np.full(len(e),2.)
 model=lgb.train(dict(objective=obj,verbosity=-1,learning_rate=lr,num_leaves=leaves,min_data_in_leaf=minleaf,lambda_l2=l2,num_threads=1,deterministic=True,force_col_wise=True,seed=19),lgb.Dataset(X,label=yy),num_boost_round=rounds)
 return model,mu

def calibrate(pv,pt,yv,target):
 scale=(1+target)*np.var(yv)/cov(pv,yv)
 if scale<=0:return None
 return yv.mean()+scale*(pv-pv.mean()),yv.mean()+scale*(pt-pv.mean()),scale

def calc(pv,pt,yv,yt):
 d=metrics(pv,yv);t=metrics(pt,yt);adjmed=np.median(yv-pv);smear=np.log(np.mean(np.exp(yv-pv)))
 t['median_cal_price_rmse']=metrics(pt+adjmed,yt)['price_rmse'];t['smear_price_rmse']=metrics(pt+smear,yt)['price_rmse'];t['corr']=cov(pt,yt)/np.std(pt)/np.std(yt)
 return d,t

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--out',default='results');ap.add_argument('--seeds',nargs='+',type=int,default=SEEDS);args=ap.parse_args();out=pathlib.Path(args.out);out.mkdir(exist_ok=True,parents=True)
 (out/'manifest.json').write_text(json.dumps(dict(seeds=args.seeds,regimes=REGIMES,n=N,configs=CONFIGS,strengths=STRENGTHS,targets=TARGETS,script_sha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),lgb=lgb.__version__),indent=2))
 rows=[];choices=[];paths=[]
 for regime in REGIMES:
  for seed in args.seeds:
   X,y,_=make(seed,regime,N[0]);Xv,yv,_=make(seed+30000,regime,N[1]);Xt,yt,V=make(seed+60000,regime,N[2]);bank=[];start=time.time()
   for config in CONFIGS:
    for kind,s in [('baseline',0.)]+[(k,s) for k,ss in STRENGTHS.items() for s in ss]:
     model,mu=fit(X,y,kind,s,config);pv=model.predict(Xv,num_threads=1)+mu;pt=model.predict(Xt,num_threads=1)+mu;d,t=calc(pv,pt,yv,yt)
     bank.append(dict(config=config[0],kind=kind,s=s,pv=pv,pt=pt,d=d,t=t));paths.append(dict(regime=regime,seed=seed,config=config[0],kind=kind,s=s,**{'dev_'+k:v for k,v in d.items()},**{'test_'+k:v for k,v in t.items()}))
   baselines=[b for b in bank if b['kind']=='baseline'];ref=min(baselines,key=lambda b:b['d']['logrmse']);assert ref['d']['beta']<0
   for q in TARGETS:
    target=(1-q)*ref['d']['beta']
    for cap in ['small','all']:
     eligible=[b for b in bank if cap=='all' or b['config']=='small']
     for kind in ['baseline','direct','surrogate']:
      cand=[]
      for b in eligible:
       if b['kind']!=kind:continue
       cal=calibrate(b['pv'],b['pt'],yv,target)
       if cal is None:continue
       pv,pt,scale=cal;d,t=calc(pv,pt,yv,yt);assert abs(d['beta']-target)<1e-10;cand.append((d['logrmse'],b,pv,pt,scale,d,t))
      _,b,pv,pt,scale,d,t=min(cand,key=lambda a:a[0]);row=dict(regime=regime,seed=seed,target=q,capacity=cap,method=kind,config=b['config'],strength=b['s'],scale=scale,baseline_config=ref['config'],target_beta=target,**{'dev_'+k:v for k,v in d.items()},**{'test_'+k:v for k,v in t.items()},ref_test_beta=ref['t']['beta'],ref_test_logrmse=ref['t']['logrmse'],ref_test_vei=ref['t']['vei']);row['test_gain']=1-abs(t['beta'])/abs(ref['t']['beta']);row['test_rmse_pct']=100*(t['logrmse']/ref['t']['logrmse']-1);row['test_vei_gain']=abs(ref['t']['vei'])-abs(t['vei']);rows.append(row)
    for kind in ['direct','surrogate']:
     for cap in ['small','all']:
      feasible=[b for b in bank if b['kind']==kind and (cap=='all' or b['config']=='small') and target<=b['d']['beta']<=0]
      if not feasible:continue
      b=min(feasible,key=lambda b:b['d']['logrmse']);rawtarget=b['d']['beta'];pv=b['pv']+yv.mean()-b['pv'].mean();pt=b['pt']+yv.mean()-b['pv'].mean();d,t=calc(pv,pt,yv,yt);cand=[]
      for a in baselines:
       if cap=='small' and a['config']!='small':continue
       av,at,sc=calibrate(a['pv'],a['pt'],yv,rawtarget);ad,atmet=calc(av,at,yv,yt);assert abs(ad['beta']-rawtarget)<1e-10;cand.append((ad['logrmse'],a,atmet))
      _,a,am=min(cand,key=lambda a:a[0]);choices.append(dict(regime=regime,seed=seed,target=q,capacity=cap,method=kind,config=b['config'],strength=b['s'],affine_config=a['config'],dev_beta=rawtarget,**{'trained_'+k:v for k,v in t.items()},**{'affine_'+k:v for k,v in am.items()}))
   pd.DataFrame(rows).to_csv(out/'exact_target.csv',index=False);pd.DataFrame(choices).to_csv(out/'raw_matched.csv',index=False);pd.DataFrame(paths).to_csv(out/'paths.csv',index=False);print(regime,seed,'completed',round(time.time()-start,1),'s',flush=True)
if __name__=='__main__':main()
