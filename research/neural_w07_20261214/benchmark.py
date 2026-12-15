"""Synthetic neural-objective pilot for W07. Run: python benchmark.py --out NEW_DIR."""
import argparse,csv,hashlib,itertools,json,platform,time
from pathlib import Path
import numpy as np
import torch
from torch import nn
torch.set_num_threads(1)
REGIMES=['homoskedastic','heteroskedastic','skewed']
SEEDS=[1701,1811,1933]; BATCHES=[32,128,512]; STRENGTHS=[4.,32.]
N,NV,NT,STEPS,LR=2048,1536,4096,400,.005

def make(seed,regime,n):
    rng=np.random.default_rng(seed); x=rng.normal(size=(n,6)); a,z=x[:,0],x[:,1]
    m=12+.43*a+.20*np.sin(1.6*z)+.16*x[:,2]*x[:,3]+.1*(x[:,4]>0)
    if regime=='homoskedastic': e=.36*rng.normal(size=n)
    elif regime=='heteroskedastic': e=(.16+.31/(1+np.exp(-1.6*a)))*rng.normal(size=n)
    else: e=(.30+.12/(1+np.exp(-a)))*np.where(a>0,-1.,1.)*(rng.exponential(size=n)-1)
    return x,m+e

def gamma(n,b): return (n-b)/(b*(n-1))
def penalty(z,kind,n,b):
    q=z.mean().square(); v=z.square().mean()
    if kind in ('direct','naive'): return q
    if kind=='mixture':
        g=gamma(n,b); return (1-g)*q+g*v
    if kind=='unbiased': return (n-1)/n*(b*q-v)/(b-1)+v/n
    if kind=='surrogate': return 2*v
    return q*0

def verify():
    rng=np.random.default_rng(713); worst=0.
    for n in [5,8,10]:
        y=torch.tensor(rng.normal(size=n),dtype=torch.float64); y=y-y.mean()
        for b in [2,3,n]:
            p=torch.tensor(rng.normal(size=n),dtype=torch.float64,requires_grad=True); z=(p-y)*y
            for kind,truth in [('naive',penalty(z,'mixture',n,b)),('unbiased',penalty(z,'direct',n,n))]:
                actual=torch.stack([penalty(z[list(i)],kind,n,b) for i in itertools.combinations(range(n),b)]).mean()
                d=torch.autograd.grad(actual,p,retain_graph=True)[0]-torch.autograd.grad(truth,p,retain_graph=True)[0]
                worst=max(worst,float(abs(actual-truth).detach()),float(d.abs().max()))
    assert worst<1e-12
    return worst

def cov(a,b): return np.mean((a-a.mean())*(b-b.mean()))
def metrics(p,y):
    e=p-y; r=np.exp(e); m=np.median(r); P=np.exp(y); F=np.exp(p)
    proxy=(P+F/m)/2; z=np.log2(proxy); order=np.argsort(proxy,kind='stable'); k=len(y)//10
    return dict(rmse=float(np.sqrt(np.mean(e*e))),beta=float(cov(e,y)/np.var(y)),prb=float(cov(r/m-1,z)/np.var(z)),vei_floor=float(100*(np.median(r[order[-k:]])-np.median(r[order[:k]]))/m),cod=float(100*np.mean(abs(r-m))/m),median=float(m),price_rmse=float(np.sqrt(np.mean((F-P)**2))))

def train(X,y,seed,kind,rho,b):
    torch.manual_seed(seed); model=nn.Sequential(nn.Linear(6,32),nn.Tanh(),nn.Linear(32,32),nn.Tanh(),nn.Linear(32,1))
    opt=torch.optim.Adam(model.parameters(),lr=LR); n=len(y); rng=np.random.default_rng(seed+987654); start=time.perf_counter()
    full=kind in ('ordinary','direct','mixture','surrogate')
    for step in range(STEPS):
        idx=slice(None) if full else rng.choice(n,b,replace=False)
        e=model(X[idx]).squeeze(-1)-y[idx]; z=e*y[idx]
        loss=e.square().mean()+rho/2*penalty(z,kind,n,b)
        opt.zero_grad(); loss.backward(); opt.step()
    elapsed=time.perf_counter()-start
    with torch.no_grad():
        e=model(X).squeeze(-1)-y; z=e*y; C=float(z.mean()); V=float(z.var(unbiased=False)); mse=float(e.square().mean())
    return model,dict(seconds=elapsed,train_mse=mse,train_C=C,train_Zvar=V,train_direct=mse+rho/2*C*C,train_expected_naive=mse+rho/2*(C*C+gamma(n,b)*V),observations_processed=STEPS*(n if full else b))

def predict(model,X,mu,sd):
    with torch.no_grad(): return model(X).squeeze(-1).numpy().astype(float)*sd+mu

def affine(pv,pt,yv,beta):
    slope=(1+beta)*np.var(yv)/cov(pv,yv)
    if slope<=0: raise ValueError('nonpositive calibration slope')
    return yv.mean()+slope*(pv-pv.mean()),yv.mean()+slope*(pt-pv.mean())

def write(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',required=True);args=ap.parse_args()
    out=Path(args.out);out.mkdir(parents=True,exist_ok=False)
    check=verify(); paths=[]; matched=[]; diag=[]
    manifest=dict(regimes=REGIMES,seeds=SEEDS,batches=BATCHES,strengths=STRENGTHS,n=[N,NV,NT],steps=STEPS,lr=LR,architecture='6-32-tanh-32-tanh-1',optimizer='Adam',normalization='training mean/std; fixed global centered outcome',python=platform.python_version(),torch=torch.__version__,numpy=np.__version__,script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),exhaustive_max_error=check,task='synthetic; independent splits; fixed-budget pilot; no test selection')
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    for regime in REGIMES:
      for seed in SEEDS:
        x,y=make(seed,regime,N); xv,yv=make(seed+10000,regime,NV); xt,yt=make(seed+20000,regime,NT)
        mu,sd=y.mean(),y.std(); xm,xs=x.mean(0),x.std(0)
        X,V,T=[torch.tensor((a-xm)/xs,dtype=torch.float32) for a in [x,xv,xt]]
        Y=torch.tensor((y-mu)/sd,dtype=torch.float32); Y=Y-Y.mean()
        configs=[('ordinary',0.,N)]+[('ordinary_batch',0.,b) for b in BATCHES]+[(kind,rho,b) for rho in STRENGTHS for kind,b in [('direct',N),('surrogate',N)]+[(k,b) for b in BATCHES for k in ['mixture','naive','unbiased']]]
        predictions={}
        for kind,rho,b in configs:
            model,stats=train(X,Y,seed,kind,rho,b)
            pv,pt=predict(model,V,mu,sd),predict(model,T,mu,sd); predictions[(kind,rho,b)]=(pv,pt)
            vm,tm=metrics(pv,yv),metrics(pt,yt)
            paths.append(dict(regime=regime,seed=seed,kind=kind,rho=rho,batch=b,**stats,**{'dev_'+k:v for k,v in vm.items()},**{'test_'+k:v for k,v in tm.items()}))
            if kind=='direct':
                for bb in BATCHES:
                    extra=gamma(N,bb)*stats['train_Zvar']; C=stats['train_C']
                    diag.append(dict(regime=regime,seed=seed,rho=rho,batch=bb,extra_share=extra/(C*C+extra),train_C=C,extra=extra))
        bv,bt=predictions[('ordinary',0.,N)]; base_beta=metrics(bv,yv)['beta']
        for target in [.25,.50]:
            beta=(1-target)*base_beta; _,ba=affine(bv,bt,yv,beta); base=metrics(ba,yt)
            for (kind,rho,b),(pv,pt) in predictions.items():
                av,at=affine(pv,pt,yv,beta); d,t=metrics(av,yv),metrics(at,yt)
                matched.append(dict(regime=regime,seed=seed,kind=kind,rho=rho,batch=b,target=target,target_beta=beta,dev_beta=d['beta'],dev_rmse=d['rmse'],test_rmse_diff_pct=100*(t['rmse']/base['rmse']-1),test_vei_abs_diff=abs(t['vei_floor'])-abs(base['vei_floor']),**{'test_'+k:v for k,v in t.items()}))
        print(regime,seed,'complete',flush=True)
        write(out/'paths.csv',paths);write(out/'matched.csv',matched);write(out/'diagnostic.csv',diag)
    assert len(paths)==234 and len(matched)==468 and len(diag)==54
if __name__=='__main__': main()
