"""Check the trace-minimal diagonal covariance majorizer and pseudo-label expansion.
A numerical check, not a claim of priority or fitted-model performance.
"""
import json
from pathlib import Path
import numpy as np
rng=np.random.default_rng(20261214)
max_psd_violation=0.; max_bound_violation=0.; max_pseudolabel_error=0.; trace_ratios=[]
for i in range(500):
    n=40
    c=rng.standard_t(3,size=n) if i%2 else rng.normal(size=n)
    c-=c.mean()
    if i%5==0: c[0]=0; c[1]-=c.sum() # exact zero and centering
    d=rng.normal(size=n); f=rng.normal(size=n); y=c+2
    a=np.abs(c).mean(); h=a*np.abs(c); H=np.outer(c,c)/n
    max_psd_violation=max(max_psd_violation,-np.linalg.eigvalsh(np.diag(h)-H)[0])
    assert np.linalg.eigvalsh(np.diag(h)-H)[0]>=-1e-10
    bound=np.mean(h*d*d); actual=np.mean(c*d)**2
    max_bound_violation=max(max_bound_violation,actual-bound); assert actual<=bound+1e-10
    s=np.sign(c); assert abs(np.mean(h)-np.mean(c*s)**2)<1e-10
    rho=float(np.exp(rng.uniform(-3,4))); C=np.mean((f-y)*c)
    w=1+rho*h/2; z=(y-rho*C*c/2+rho*h*f/2)/w
    J=lambda g: np.mean((g-y)**2)+rho/2*np.mean((g-y)*c)**2
    M=lambda g: np.mean((g-y)**2)+rho/2*(C*C+2*C*np.mean((g-f)*c)+np.mean(h*(g-f)**2))
    err=abs((M(f+d)-M(f))-(np.mean(w*(f+d-z)**2)-np.mean(w*(f-z)**2)))
    max_pseudolabel_error=max(max_pseudolabel_error,err); assert err<1e-9
    assert abs(J(f)-M(f))<1e-10 and J(f+d)<=M(f+d)+1e-10
    trace_ratios.append(np.mean(h)/np.mean(c*c))
result=dict(trials=500,max_psd_violation=max_psd_violation,max_bound_violation=max_bound_violation,max_pseudolabel_error=max_pseudolabel_error,mean_trace_ratio=float(np.mean(trace_ratios)),min_trace_ratio=float(np.min(trace_ratios)),max_trace_ratio=float(np.max(trace_ratios)))
Path(__file__).with_name('majorizer_check.json').write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result,indent=2))
