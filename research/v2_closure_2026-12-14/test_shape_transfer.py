"""Numerical identity tests only. Deterministic finite distributions + randomized algebra.
No model training, no restricted data, no simulation study or scientific inference.
"""
import json,platform,sys
from pathlib import Path
import numpy as np, scipy, sklearn
from shape_transfer import *


def run():
    rng=np.random.default_rng(20261214); errors={}; checks=0
    def close(name,a,b,tol=1e-9):
        nonlocal checks
        err=float(np.max(np.abs(np.asarray(a)-np.asarray(b))))
        if not np.isfinite(err) or err>tol:raise AssertionError((name,err,tol))
        errors[name]=max(errors.get(name,0),err);checks+=1
    # Finite exact joint distribution (equiprobable X, discrete Y), conditional means exact.
    X=np.repeat(np.arange(6),4); y=np.array([-4,-3,-2,0,-3,-2,-1,0,-2,0,1,2,-1,1,1,3,0,2,3,5,1,3,5,6.],float)
    m=np.array([y[X==j].mean() for j in X]); B=np.var(y); A=np.var(m)
    def L(v):
        z=np.array([v[y==a].mean() for a in y]); D=np.c_[np.ones(len(y)),y]
        return z-D@np.linalg.lstsq(D,z,rcond=None)[0]
    G=lambda v:np.mean(L(v)**2)
    # Mean-covariance neutral directions in X space, orthogonal to m.
    raw=np.array([0,2,-1,4,-3,1.])[X]
    h=raw-raw.mean()-cov(raw,y)/A*(m-m.mean())
    for b in [.6,1.,1.2,B/A,2.0]:
        f=y.mean()+b*(m-y.mean())
        close('population_G_scaling',G(f),b*b*G(m))
        close('beta_affine',metrics(y,f)['beta'],b*A/B-1)
        delta=lambda t:G(t*m)/np.var(t*m-y)
        step=1e-5
        close('normalized_shape_derivative',(delta(b+step)-delta(b-step))/(2*step),2*b*G(m)*(B-b*A)/(b*b*A+B-2*b*A)**2,1e-8)
        for c in [-.3,0,.15,.5]:
            g=f+c*h
            close('risk_cost_at_fixed_covariance',np.mean((g-y)**2)-np.mean((f-y)**2),np.mean((c*h)**2))
            close('fixed_covariance',cov(g,y),cov(f,y))
            bound=max(0.,np.sqrt(G(f))-np.sqrt(G(g)))**2
            if bound>np.mean((c*h)**2)+1e-10:raise AssertionError('shape bound')
            checks+=1
    # Nest coarse information in full information; exact optimum risk gap.
    group=X//2; ms=np.array([y[group==g].mean() for g in group]); As=np.var(ms);k=.8*B
    fs=y.mean()+k/As*(ms-y.mean());fx=y.mean()+k/A*(m-y.mean())
    close('information_variance',A-As,np.mean((m-ms)**2))
    close('information_frontier',np.mean((fs-y)**2)-np.mean((fx-y)**2),k*k*(A-As)/(As*A))
    # Fixed example includes out-of-fold extrema: constant extrapolation is not affine preserving.
    y=np.linspace(-3,3,105); s=.8*y+.15*y*y+rng.normal(0,.15,len(y));folds=np.arange(len(y))%5
    for mode,extra in [('constant',False),('linear',False),('constant',True)]:
        a=affine_shape_audit(y,s,folds,.23,1.4,extrapolation=mode,explicit_affine=extra)
        close('finite_operator_identity',a['G_transformed'],a['operator_prediction'])
        if mode=='linear' or extra:close('affine_preserving_OOF',a['G_transformed'],a['predicted_b2G'])
        else:
            if a['spline_Y_rms']<=1e-6:raise AssertionError('expected tail discrepancy')
            tail=a;checks+=1
    # Same chronological transform evaluated on different joint samples.
    for i in range(50):
        y=rng.normal(size=80); s=.65*y+rng.normal(size=80)*.4
        z=rng.normal(.4,1.2,90); p=.5*z+rng.normal(size=90)*.5
        t=transfer(y,s,z,p,-.10)
        close('transfer_slope',t['beta'],t['beta_prediction']);close('transfer_level',t['mean_error'],t['mean_prediction'])
        close('error_decomposition',t['mse'],t['var_error']+t['mean_error']**2)
        close('orthogonality_identity',t['beta'],(t['orthogonality']-t['var_error'])/t['outcome_var'])
        prb=prb_proxy_decomposition(z,p);close('PRB_proxy_decomposition',prb['prb'],prb['reconstructed'])
        close('PRB_level_invariance',prb['prb'],prb_proxy_decomposition(z,p+.7)['prb'])
    # Moment-neutral shape fit with stable ridge: exact constraints, monotone training frontier.
    y=rng.normal(size=300);s=.8*y+.4*rng.normal(size=300)+.12*y*y
    q=np.c_[s*s,s*s*s];Z=np.c_[y*y,y*y*y]
    prevG=np.inf;prevR=-np.inf
    for lam in [0,1,10,100]:
        fit,d=fit_neutral(y,s,q,Z,-.05,lam,ridge=1e-6)
        close('neutral_mean',d['mean_error'],0.);close('neutral_beta',d['beta'],-.05)
        close('neutral_cov',d['max_cov_constraint'],0.);close('neutral_stationarity',d['stationarity'],0.)
        if d['shape_in_sample']>prevG+1e-10 or d['loss_with_ridge']<prevR-1e-10:raise AssertionError('frontier monotonicity')
        prevG=d['shape_in_sample'];prevR=d['loss_with_ridge'];checks+=2
        assert len(fit.predict(s[:3],q[:3]))==3
    for rho in [0,.01,.1,1,10,10000]:
        v=1.3; a=np.linspace(-40,40,10001); t=rho*a*a/(1+rho*v)
        derivative=1+2*rho*v/(1+rho*v)*(1-t)/(1+t)**2
        if derivative.min()<1-rho*v/(4*(1+rho*v))-1e-12:raise AssertionError('surrogate derivative bound')
        checks+=1
    return dict(status='PASS',checks=checks,max_absolute_errors=errors,constant_tail_example=tail,
                versions=dict(python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,sklearn=sklearn.__version__),
                seed=20261214,scope='algebra and implementation checks; no empirical model fitting or CCAO evidence')

if __name__=='__main__':
    out=run(); print(json.dumps(out,indent=2));
    if len(sys.argv)>1:Path(sys.argv[1]).write_text(json.dumps(out,indent=2)+'\n')
