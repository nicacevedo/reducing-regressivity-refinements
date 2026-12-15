"""Reproduction companion for connected-computation King County pilot.
Usage: python spatial_ridge.py kc_house_data.csv --out reproduced.json
Actual CSV unavailable locally when prepared. Checks Git blob before real run.
"""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
SHA='2abd61d2f7a5c8cbb5f793fa30d52cb8f7a8ecd1'
def cov(x,y): return np.mean((x-x.mean())*(y-y.mean()))
def design(r):
    a=np.log(r.sqft_living.to_numpy()); g=r.grade.to_numpy(); lat=r.lat.to_numpy(); lon=r.long.to_numpy()
    return np.column_stack([r.bedrooms,r.bathrooms,a,np.log1p(r.sqft_lot),r.floors,r.waterfront,r.view,r.condition,g,np.log1p(r.sqft_above),np.log1p(r.sqft_basement),r.yr_built,r.yr_renovated>0,lat,lon,np.log1p(r.sqft_living15),np.log1p(r.sqft_lot15),a*g,lat*lon,lat*lat,lon*lon])
def metrics(p,y):
    e=p-y; ratio=np.exp(e); m=np.median(ratio); P=np.exp(y); F=np.exp(p); proxy=(P+F/m)/2; z=np.log2(proxy); k=len(y)//(10 if len(y)>=501 else 4 if len(y)>=51 else 2); ix=np.argsort(proxy,kind='stable')
    return dict(rm=float(np.sqrt(np.mean(e*e))),r2=float(1-np.mean(e*e)/np.var(y)),beta=float(cov(p,y)/np.var(y)-1),prb=float(cov(ratio/m-1,z)/np.var(z)),vei=float(100*(np.median(ratio[ix[-k:]])-np.median(ratio[ix[:k]]))/m),cod=float(100*np.mean(abs(ratio-m))/m),priceRM=float(np.sqrt(np.mean((F-P)**2))),median=float(m))
def fit(X,y,l,w=None):
    if w is None:w=np.ones(len(y))
    return np.linalg.solve(X.T@(w[:,None]*X)/len(y)+np.diag([0]+[l]*(X.shape[1]-1)),X.T@(w*y)/len(y))
def calibrate(pv,pt,y,target):
    a=(1+target)*np.var(y)/cov(pv,y); return y.mean()+a*(pv-pv.mean()),y.mean()+a*(pt-pv.mean())
def run(r,origins):
    r=r.reset_index(drop=True); dates=r.date.to_numpy(dtype='datetime64[D]'); ids=r.id.to_numpy(); y=np.log(r.price.to_numpy()); area=np.log(r.sqft_living.to_numpy()); grade=r.grade.to_numpy(); xy=np.column_stack([111*r.lat,75*r.long]); tree=cKDTree(xy); base=design(r)
    def features(ix,origin):
        feat=[]; counts=[]; ess=[]
        for i,o in zip(ix,origin):
            j=np.array(sorted(tree.query_ball_point(xy[i],5)),dtype=int); age=(o-dates[j]).astype(int); keep=(ids[j]!=ids[i])&(age>30)&(age<=210); j=j[keep]; age=age[keep]; dist=np.linalg.norm(xy[j]-xy[i],axis=1); n=len(j); counts.append(n)
            if not n:feat.append([np.log(500000),np.log(500000),0,0,0,0,0,1]);ess.append(0);continue
            w=np.exp(-dist/1.5-age/120-abs(area[i]-area[j])/.35-abs(grade[i]-grade[j])/2); w/=w.sum(); E=1/(w@w); m=w@y[j];ess.append(E);feat.append([m,w@(y[j]-area[j]+area[i]),np.log1p(n),np.log1p(E),(w@age)/180,w@dist,np.sqrt(max(0,w@(y[j]**2)-m*m)),0])
        return np.array(feat),np.array(counts),np.array(ess)
    out=[]
    for origin,test,end in origins:
        origin,test,end=map(np.datetime64,(origin,test,end)); pool=np.flatnonzero(dates<origin); tr=np.flatnonzero((dates>=np.datetime64('2014-07-01'))&(dates<origin)); va=np.flatnonzero((dates>=origin)&(dates<test)&~np.isin(ids,ids[pool])); te=np.flatnonzero((dates>=test)&(dates<end)&~np.isin(ids,np.concatenate([ids[pool],ids[va]])))
        t,nt,et=features(tr,dates[tr].astype('datetime64[M]').astype('datetime64[D]'));v,nv,ev=features(va,np.full(len(va),origin,dtype='datetime64[D]'));e,ne,ee=features(te,np.full(len(te),origin,dtype='datetime64[D]'))
        Y,V,T=y[tr],y[va],y[te]; B=np.var(Y); c=Y-Y.mean()
        for rich in [False,True]:
            X=[np.column_stack([base[ix],extra]) if rich else base[ix] for ix,extra in [(tr,t),(va,v),(te,e)]]; m=X[0].mean(0); sd=X[0].std(0);sd[sd==0]=1; Xd,XdV,XdT=[np.column_stack([np.ones(len(a)),(a-m)/sd]) for a in X]; bank=[]
            for l in [.0001,.001,.01,.1]:
                co=fit(Xd,Y,l); pv=XdV@co;pt=XdT@co;A=cov(Xd@co,Y);bank.append(('ridge',l,0,pv,pt))
                for s in [.5,2,8]:
                    rho=s/B;D=co.copy();D[1:]*=(2+rho*B)/(2+rho*A);bank.append(('direct',l,s,XdV@D,XdT@D));w=1+s*c*c/B;w/=w.mean();S=fit(Xd,Y,l,w);bank.append(('surrogate',l,s,XdV@S,XdT@S))
            b=min((a for a in bank if a[0]=='ridge'),key=lambda a:metrics(a[3],V)['rm']); o=dict(test=str(test),rich=rich,n=[len(tr),len(va),len(te)],median_comparables=float(np.median(ne)),median_ess=float(np.median(ee)),ordinary=metrics(b[4],T),matched=[])
            for fraction in [.25,.5]:
                target=(1-fraction)*metrics(b[3],V)['beta']
                for method in ['ridge','direct','surrogate']:
                    candidates=[(a,calibrate(a[3],a[4],V,target)) for a in bank if a[0]==method]; a,(pv,pt)=min(candidates,key=lambda q:metrics(q[1][0],V)['rm']);o['matched'].append(dict(target=fraction,method=method,lam=a[1],s=a[2],test=metrics(pt,T)))
            out.append(o)
    return out
def smoke():
    rng=np.random.default_rng(9); n=500; r=pd.DataFrame(dict(id=np.arange(n).astype(str),date=pd.Timestamp('2014-05-01')+pd.to_timedelta(rng.integers(0,365,n),unit='D'),price=np.exp(rng.normal(13,.3,n)),lat=47.5+rng.normal(0,.01,n),long=-122.2+rng.normal(0,.01,n)))
    for k in ['bedrooms','bathrooms','floors','waterfront','view','condition','grade','yr_built','yr_renovated']:r[k]=rng.integers(1,8,n)
    for k in ['sqft_living','sqft_lot','sqft_above','sqft_basement','sqft_living15','sqft_lot15']:r[k]=rng.integers(500,3000,n)
    result=run(r,[('2015-01-01','2015-03-01','2015-05-01')]); assert len(result)==2; print('synthetic smoke passed')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('csv',nargs='?');p.add_argument('--out',default='reproduced.json');p.add_argument('--smoke',action='store_true');a=p.parse_args()
    if a.smoke:smoke()
    else:
        raw=Path(a.csv).read_bytes(); assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==SHA,'Wrong source blob';r=pd.read_csv(a.csv,dtype={'id':str});r.date=pd.to_datetime(r.date.str[:8],format='%Y%m%d');r=r[(r.price>0)&(r.sqft_living>0)];Path(a.out).write_text(json.dumps(run(r,[('2014-09-01','2014-11-01','2015-01-01'),('2015-01-01','2015-03-01','2015-05-01')]),indent=2))
