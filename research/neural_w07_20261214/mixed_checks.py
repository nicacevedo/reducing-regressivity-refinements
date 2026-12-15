"""Independent finite-support normal equations and two-pass exact-gradient checks."""
import json
import numpy as np
import torch
from torch import nn

def solution(y,p,alpha,tau):
    # rows are X support, columns equiprobability not required
    mass=p.sum(1); mu=(p*y).sum(); c=y-mu; a=(p*c).sum(1)/mass
    D=(p*c*c).sum(1)/mass; w=1+tau*D
    mt=(p*(1+tau*c*c)*y).sum(1)/mass/w
    Ct=(p*(mt[:,None]-y)*c).sum(); H=(mass*a*a/w).sum()
    C=Ct/(1+alpha*H/2); f=mt-alpha*C*a/(2*w)
    A=np.diag(2*mass*w)+alpha*np.outer(mass*a,mass*a)
    rhs=2*(p*(1+tau*c*c)*y).sum(1)+alpha*(p*c*c).sum()*mass*a
    direct=np.linalg.solve(A,rhs)
    return f,C,float(np.max(abs(f-direct))),float(abs(C-(p*(f[:,None]-y)*c).sum()))

def main():
    rng=np.random.default_rng(3191); errs=[]
    for _ in range(200):
        p=rng.uniform(.1,1,(5,7)); p/=p.sum(); y=rng.normal(size=p.shape)
        rho=10**rng.uniform(-2,3); g=rng.uniform(0,1)
        _,_,e,c=solution(y,p,rho*(1-g),rho*g/2); errs.append(max(e,c))
    assert max(errs)<1e-10
    examples=[]
    for name,y,p in [('symmetric',np.array([[1,3],[-1,-3.]]),np.full((2,2),.25)),('adverse_skew',np.array([[-3,1.25],[3,-1.25]]),np.array([[1,16],[1,16.]])/34)]:
        for b in [2,8,32,128,512]:
            g=1/b; rho=1e8
            _,C,e,c=solution(y,p,rho*(1-g),rho*g/2)
            lim=3*g/(4+g) if name=='symmetric' else -3.75*g/(1+g)
            assert abs(C-lim)<1e-6
            examples.append(dict(example=name,batch=b,limit=lim,at_rho_1e8=C))
    torch.manual_seed(172); model=nn.Sequential(nn.Linear(4,9),nn.Tanh(),nn.Linear(9,1)).double()
    X=torch.randn(103,4,dtype=torch.float64); Y=torch.randn(103,dtype=torch.float64); c=Y-Y.mean(); rho=32.; n=len(Y)
    e=model(X).flatten()-Y; J=e.square().mean()+rho/2*(e*c).mean().square(); J.backward()
    reference=[p.grad.clone() for p in model.parameters()]; model.zero_grad()
    with torch.no_grad(): C=sum(((model(X[i:i+17]).flatten()-Y[i:i+17])*c[i:i+17]).sum() for i in range(0,n,17))/n
    for i in range(0,n,17):
        e=model(X[i:i+17]).flatten()-Y[i:i+17]; (e.square().sum()/n+rho*C*(e*c[i:i+17]).sum()/n).backward()
    error=max(float((p.grad-g).abs().max()) for p,g in zip(model.parameters(),reference)); assert error<1e-12
    print(json.dumps(dict(random_quadratic_cases=len(errs),max_solution_covariance_error=max(errs),two_pass_gradient_max_error=error,limits=examples),indent=2))
if __name__=='__main__':main()
