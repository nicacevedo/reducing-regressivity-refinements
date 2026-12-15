"""Histogram prototype: exact coupled split scoring vs diagonal split scoring, both exact leaf weights. No LightGBM changes."""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
import numpy as np,pandas as pd,pathlib,time
from pilot_reference import make,metrics
OUT=pathlib.Path(__file__).parent/'split_results';OUT.mkdir(exist_ok=True)
def fit(X,y,Xv,Xt,rho,kind,rounds=40,eta=.2,maxleaves=8,minleaf=30,nb=16):
 n=len(y);c=y-y.mean();a=rho/n;cuts=[np.unique(np.quantile(X[:,j],np.arange(1,nb)/nb)) for j in range(X.shape[1])];bins=lambda Z:np.column_stack([np.searchsorted(t,Z[:,j],side='right') for j,t in enumerate(cuts)]);B,Bv,Bt=map(bins,[X,Xv,Xt]);p=np.full(n,y.mean());pv=np.full(len(Xv),y.mean());pt=np.full(len(Xt),y.mean());J=lambda p:np.mean((p-y)**2)+rho/2*np.mean((p-y)*c)**2;history=[J(p)]
 def contrib(N,G,S,H):
  D=2*N;return np.array([G*G/D,G*S/D,S*S/D,G*G/H])
 def score(v):return .5*(v[0]-a*v[1]**2/(1+a*v[2])) if kind=='exact' else .5*v[3]
 for _ in range(rounds):
  e=p-y;g=2*e+rho*np.mean(e*c)*c;h=2+rho*c*c/n;leaves=[(np.arange(n),np.arange(len(Xv)),np.arange(len(Xt)))];tot=contrib(n,g.sum(),c.sum(),h.sum());oldscore=score(tot)
  for _leaf in range(maxleaves-1):
   best=None
   for k,(ii,iv,it) in enumerate(leaves):
    N=len(ii);G=g[ii].sum();S=c[ii].sum();H=h[ii].sum();parent=contrib(N,G,S,H)
    for j,t in enumerate(cuts):
     if len(t)==0:continue
     b=B[ii,j];nn=np.cumsum(np.bincount(b,minlength=len(t)+1))[:-1];mask=(nn>=minleaf)&(N-nn>=minleaf)
     if not mask.any():continue
     gg=np.cumsum(np.bincount(b,weights=g[ii],minlength=len(t)+1))[:-1];ss=np.cumsum(np.bincount(b,weights=c[ii],minlength=len(t)+1))[:-1];hh=np.cumsum(np.bincount(b,weights=h[ii],minlength=len(t)+1))[:-1]
     inds=np.flatnonzero(mask);nn=nn[mask];gg=gg[mask];ss=ss[mask];hh=hh[mask];vv=tot[:,None]-parent[:,None]+contrib(nn,gg,ss,hh)+contrib(N-nn,G-gg,S-ss,H-hh);scores=score(vv);ix=int(np.argmax(scores));value=float(scores[ix]);
     if best is None or value>best[0]+1e-10:best=(value,k,j,int(inds[ix]),vv[:,ix])
   if best is None or best[0]<=oldscore+1e-10:break
   value,k,j,cut,tot=best;oldscore=value;ii,iv,it=leaves[k];mi=B[ii,j]<=cut;mv=Bv[iv,j]<=cut;mt=Bt[it,j]<=cut;leaves[k]=(ii[mi],iv[mv],it[mt]);leaves.append((ii[~mi],iv[~mv],it[~mt]))
  # exact coupled leaves in both methods; isolates split score
  G=np.array([g[ii].sum() for ii,_,_ in leaves]);s=np.array([c[ii].sum() for ii,_,_ in leaves]);D=2*np.array([len(ii) for ii,_,_ in leaves]);w=-G/D+a*(s/D)*np.sum(s*G/D)/(1+a*np.sum(s*s/D));
  for v,(ii,iv,it) in zip(w,leaves):p[ii]+=eta*v;pv[iv]+=eta*v;pt[it]+=eta*v
  history.append(J(p));assert history[-1]<=history[-2]+1e-10
 return p,pv,pt,history

def main():
 rows=[]
 for reg in ['homoskedastic','heteroskedastic','skewed']:
  seed=1409;X,y,_=make(seed,reg,1200);Xv,yv,_=make(seed+30000,reg,1000);Xt,yt,_=make(seed+60000,reg,2500)
  for strength in [0.,2.,8.,32.]:
   base=None
   for kind in ['diagonal','exact']:
    start=time.perf_counter();p,pv,pt,h=fit(X,y,Xv,Xt,strength/np.var(y),kind);d=metrics(pv,yv);t=metrics(pt,yt)
    if strength==0:
     if base is None:base=pt.copy()
     else:assert np.max(abs(pt-base))<1e-9
    rows.append(dict(regime=reg,seed=seed,strength=strength,method=kind,initial_J=h[0],final_J=h[-1],seconds=time.perf_counter()-start,**{'dev_'+k:v for k,v in d.items()},**{'test_'+k:v for k,v in t.items()}));print(reg,strength,kind,h[-1],flush=True)
  pd.DataFrame(rows).to_csv(OUT/'results.csv',index=False)
if __name__=='__main__':main()
