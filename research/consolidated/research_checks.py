"""Independent numerical checks; no restricted records used."""
import itertools, json
from pathlib import Path
import numpy as np
rng=np.random.default_rng(7260)
err_ridge=err_batch=err_u=err_mm=err_decomp=0.
for _ in range(100):
    n,p=37,6
    x=rng.normal(size=(n,p)); x-=x.mean(0)
    X=np.column_stack([np.ones(n),x]); y=rng.normal(size=n)+2
    c=y-y.mean(); B=np.mean(c*c); Q=X.T@X/n; g=X.T@c/n; q=X.T@y/n
    lam=10**rng.uniform(-3,0); rho=10**rng.uniform(-2,2)
    Q+=np.diag([0]+[lam]*p)
    b0=np.linalg.solve(Q,q); A=g@b0
    b1=np.linalg.solve(Q+rho/2*np.outer(g,g),q+rho/2*B*g)
    b2=b0.copy(); b2[1:]*=(2+rho*B)/(2+rho*A)
    err_ridge=max(err_ridge,np.max(np.abs(b1-b2)))
    pred=X@b1; e=pred-y
    cv=lambda u,v: np.mean((u-u.mean())*(v-v.mean()))
    err_decomp=max(err_decomp,abs(cv(e,y)+np.mean(e*e)-cv(e,pred)-e.mean()**2))
    z=rng.normal(size=8); b=3; N=len(z); gamma=(N-b)/(b*(N-1)); batches=np.array(list(itertools.combinations(range(N),b)))
    zbatch=z[batches]; m=zbatch.mean(1); ms=(zbatch*zbatch).mean(1)
    u=(b*m*m-ms)/(b-1); corrected=(N-1)/N*u+ms/N
    err_batch=max(err_batch,abs(np.mean(m*m)-(z.mean()**2+gamma*z.var())))
    err_u=max(err_u,abs(corrected.mean()-z.mean()**2))
    h=np.mean(np.abs(c))*np.abs(c); d=rng.normal(size=n)
    err_mm=max(err_mm,max(0,np.mean(c*d)**2-np.mean(h*d*d)))
result=dict(cases=100,ridge_independent_normal_equations_max_abs=err_ridge,finite_population_batch_identity_max_abs=err_batch,finite_population_unbiased_square_max_abs=err_u,diagonal_majorization_max_violation=err_mm,risk_decomposition_max_abs=err_decomp)
assert max(v for k,v in result.items() if k!='cases')<1e-9
Path(__file__).with_name('verification.json').write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result,indent=2))
