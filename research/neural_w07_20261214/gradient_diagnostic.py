"""At frozen fitted parameters, compare exact expected gradient bias and Monte Carlo spread.
Follow-up exploratory diagnostic; separate from initial fixed-budget model fits.
"""
import csv,sys
from pathlib import Path
import numpy as np
import torch
from benchmark import make,train,penalty,N,BATCHES,STRENGTHS,REGIMES

def grad(model,X,Y,rho,kind,b,n):
    e=model(X).flatten()-Y; z=e*Y
    J=e.square().mean()+rho/2*penalty(z,kind,n,b)
    return torch.cat([g.flatten() for g in torch.autograd.grad(J,model.parameters())]).detach().numpy().astype(float)

def main():
    rows=[]; seed=1701; draws=256
    for reg in REGIMES:
      x,y=make(seed,reg,N); X=torch.tensor((x-x.mean(0))/x.std(0),dtype=torch.float32);Y=torch.tensor((y-y.mean())/y.std(),dtype=torch.float32);Y=Y-Y.mean()
      for rho in STRENGTHS:
        model,_=train(X,Y,seed,'direct',rho,N); truth=grad(model,X,Y,rho,'direct',N,N)
        for b in BATCHES:
          mix=grad(model,X,Y,rho,'mixture',b,N); rng=np.random.default_rng(seed+711)
          a=[];u=[]
          for _ in range(draws):
            idx=rng.choice(N,b,replace=False); a.append(grad(model,X[idx],Y[idx],rho,'naive',b,N));u.append(grad(model,X[idx],Y[idx],rho,'unbiased',b,N))
          bias=np.linalg.norm(mix-truth)
          for kind,arr,expectation in [('naive',np.array(a),mix),('unbiased',np.array(u),truth)]:
            spread=np.sqrt(np.mean(np.sum((arr-expectation)**2,axis=1))); total=np.sqrt(np.mean(np.sum((arr-truth)**2,axis=1)))
            rows.append(dict(regime=reg,rho=rho,batch=b,method=kind,draws=draws,exact_gradient_norm=np.linalg.norm(truth),exact_bias_norm=bias if kind=='naive' else 0.,mc_rms_around_expected=spread,mc_rms_around_direct=total,mc_mean_error=np.linalg.norm(arr.mean(0)-expectation)))
    with Path(sys.argv[1]).open('w',newline='') as f:
      w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
if __name__=='__main__':main()
