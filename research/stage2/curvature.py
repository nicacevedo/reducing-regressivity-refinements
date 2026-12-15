"""Independent diagnostic boosting implementation, not LightGBM. Compare diagonal vs exact leaf Hessian and safe scalar line-search. Protocol fixed before execution."""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
import numpy as np,pandas as pd,pathlib,json,time
from sklearn.tree import DecisionTreeRegressor
from pilot_reference import make,cov,metrics
OUT=pathlib.Path(__file__).parent/'curvature_results';OUT.mkdir(exist_ok=True)
SEEDS=[823,907,1013];REGIMES=['homoskedastic','heteroskedastic','skewed'];STRENGTHS=[0.,.5,2.,8.,32.]
def J(p,y,c,r):return np.mean((p-y)**2)+r/2*np.mean((p-y)*c)**2
def train(X,y,Xv,Xt,rho,method,rounds=80,eta=.1):
 n=len(y);c=y-y.mean();p=np.full(n,y.mean());pv=np.full(len(Xv),y.mean());pt=np.full(len(Xt),y.mean());hist=[J(p,y,c,rho)];damp=[];gap=[]
 for it in range(rounds):
  e=p-y;C=np.mean(e*c);g=2*e+rho*C*c;h=2+rho*c*c/n
  # All variants propose a partition using the same diagonal Newton split-scoring rule.
  tree=DecisionTreeRegressor(max_leaf_nodes=15,min_samples_leaf=40,random_state=17);tree.fit(X,-g/h,sample_weight=h);ids=tree.apply(X);ng=np.bincount(ids,weights=g,minlength=tree.tree_.node_count);nn=np.bincount(ids,minlength=len(ng));s=np.bincount(ids,weights=c,minlength=len(ng));hh=np.bincount(ids,weights=h,minlength=len(ng));active=nn>0;D=2*nn[active];sv=s[active];gv=ng[active];a=rho/n
  exact= -gv/D+a*(sv/D)*np.sum(sv*gv/D)/(1+a*np.sum(sv*sv/D))
  diag=-gv/hh[active]
  # Quadratic improvement on same partition; calculate full-step comparison before applying eta.
  Q=lambda w:gv@w+.5*np.sum(D*w*w)+.5*a*(sv@w)**2
  gap.append(Q(diag)-Q(exact));assert gap[-1]>-1e-7
  if method=='exact':w=exact
  else:w=diag
  if method=='line_search':
   den=np.sum(D*w*w)+a*(sv@w)**2;factor=-gv@w/den if den>1e-20 else 0.;w=w*factor;damp.append(factor)
  allw=np.zeros(len(ng));allw[active]=w;p+=eta*allw[ids];pv+=eta*allw[tree.apply(Xv)];pt+=eta*allw[tree.apply(Xt)];hist.append(J(p,y,c,rho))
 return p,pv,pt,np.array(hist),np.array(damp),np.array(gap)
def main():
 rows=[];histrows=[]
 for reg in REGIMES:
  for seed in SEEDS:
   X,y,_=make(seed,reg,2000);Xv,yv,_=make(seed+30000,reg,1500);Xt,yt,_=make(seed+60000,reg,4000)
   for strength in STRENGTHS:
    rho=strength/np.var(y);base=None
    for method in ['diagonal','exact','line_search']:
     start=time.perf_counter();p,pv,pt,hs,dam,gap=train(X,y,Xv,Xt,rho,method);elapsed=time.perf_counter()-start
     if strength==0:
      if base is None:base=pt.copy()
      else:assert np.max(abs(pt-base))<1e-10
     if method!='diagonal':assert np.max(np.diff(hs))<1e-10
     dm=metrics(pv,yv);tm=metrics(pt,yt)
     rows.append(dict(regime=reg,seed=seed,strength=strength,method=method,initial_J=hs[0],final_J=hs[-1],increases=int(np.sum(np.diff(hs)>1e-10)),max_increase=max(0,np.max(np.diff(hs))),avg_leaf_Q_gap=np.mean(gap),min_linesearch=float(dam.min()) if len(dam) else np.nan,seconds=elapsed,**{'dev_'+k:v for k,v in dm.items()},**{'test_'+k:v for k,v in tm.items()}))
     histrows.extend(dict(regime=reg,seed=seed,strength=strength,method=method,iteration=i,J=h) for i,h in enumerate(hs))
   pd.DataFrame(rows).to_csv(OUT/'results.csv',index=False);pd.DataFrame(histrows).to_csv(OUT/'paths.csv',index=False);print(reg,seed,flush=True)
if __name__=='__main__':main()
