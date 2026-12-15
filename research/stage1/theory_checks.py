"""Deterministic checks for exact population formulas and counterexamples."""
import json, pathlib
import numpy as np

def verify_case(name, a, errors, prob, formulas):
    # X has two equally likely strata; conditional errors mirrored.
    a=np.array(a,dtype=float); err=np.array(errors,dtype=float); p=np.array(prob,dtype=float)
    ys=np.array([a[0]+err,a[1]-err]); mu=(ys@p).mean(); means=ys@p
    var=((ys-means[:,None])**2)@p; skew=((ys-means[:,None])**3)@p
    np.testing.assert_allclose(means,a,atol=1e-14)
    out=[]
    for rho in [0,.01,.1,1/3,.5,1,3,100]:
        w=1+rho*(ys-mu)**2
        f=(w*ys)@p/(w@p)
        delta=rho*(2*(a-mu)*var+skew)/(1+rho*((a-mu)**2+var))
        np.testing.assert_allclose(f,a+delta,atol=1e-12)
        c=np.mean(((f[:,None]-ys)*(ys-mu))@p)
        np.testing.assert_allclose(c,formulas(rho),atol=1e-12)
        out.append(dict(rho=rho,covariance=c,predictions=f.tolist()))
    return dict(name=name,conditional_variance=var.tolist(),conditional_skewness=skew.tolist(),path=out)

def main():
    results=[verify_case('symmetric_overshoot',[2,-2],[-1,1],[.5,.5],lambda r:-1+8*r/(1+5*r)),verify_case('skew_worsening',[1,-1],[-4,.25],[1/17,16/17],lambda r:-1-1.75*r/(1+2*r))]
    rng=np.random.default_rng(11); n=500000; m=rng.normal(size=n)*.5; eps=rng.normal(size=n)*.3; y=m+eps; u=rng.normal(size=n)*.3
    A=.25; S=.09; rows=[]
    def cv(a,b):return np.mean((a-a.mean())*(b-b.mean()))
    for q in [0,.25,.5,.75,1]:
        v=m+q*eps+np.sqrt(q*(1-q))*u
        for r in [0,.25,.5,1]:
            f=m+r*S/A*m
            cv_lat=cv(f-v,v); cv_y=cv(f-y,y); risk=np.mean((f-y)**2)-np.mean((m-y)**2)
            np.testing.assert_allclose(cv_lat,(r-q)*S,atol=.0015)
            np.testing.assert_allclose(cv_y,-(1-r)*S,atol=.0015)
            np.testing.assert_allclose(risk,r*r*S*S/A,atol=.0015)
            rows.append(dict(q=q,r=r,latent_cov=cv_lat,exact_latent_cov=(r-q)*S,observed_cov=cv_y,exact_observed_cov=-(1-r)*S,excess_risk=risk,exact_excess_risk=r*r*S*S/A))
    for lo,hi in [(0,1),(.1,.3),(.4,.9),(.2,.2)]:
        for cap in [.1,.4,1]:
            r=min((lo+hi)/2,cap); grid=np.linspace(0,cap,10001); g=np.maximum(abs(grid-lo),abs(grid-hi)); assert max(abs(r-lo),abs(r-hi))<=g.min()+1e-9
    out=pathlib.Path(__file__).parent/'results'/'theory_checks.json'; out.write_text(json.dumps({'counterexamples':results,'latent_mc_checks':rows,'status':'all passed','note':'Monte Carlo checks corroborate but do not replace proofs.'},indent=2)); print('All exact counterexample, Monte Carlo and minimax checks passed.')
if __name__=='__main__':main()
