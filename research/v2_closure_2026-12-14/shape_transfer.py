"""Standalone diagnostics for CCAO v2. Inputs are log-scale arrays, never written.
Not the canonical assessor metric implementation. No CCAO access. Fit on calibration
only; use the returned transforms unchanged on development/test. All moments ddof=0.
"""
from dataclasses import dataclass
import numpy as np
from sklearn.preprocessing import SplineTransformer


def cov(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    return float(np.mean((x-x.mean())*(y-y.mean())))


def metrics(y, f):
    y, f = np.asarray(y,float), np.asarray(f,float)
    B, k, V = np.var(y), cov(f,y), np.var(f)
    if B <= 0: raise ValueError('zero outcome variance')
    e = f-y
    return dict(mean_error=float(e.mean()), var_error=float(np.var(e)), mse=float(np.mean(e**2)),
                beta=float(k/B-1), outcome_var=float(B), prediction_var=float(V), covariance=k,
                correlation=float(k/np.sqrt(B*V)) if V>0 else np.nan,
                orthogonality=cov(e,f))


def positive_match(y, s, beta):
    y, s = np.asarray(y,float), np.asarray(s,float)
    k = cov(s,y); target = (1+beta)*np.var(y)
    if min(k,target)<=0: raise ValueError('nonpositive source or target covariance')
    b = target/k
    return float(y.mean()-b*s.mean()), float(b)


def oof_residuals(y, values, folds, extrapolation='constant', explicit_affine=False, n_knots=8):
    """Fixed Y-dependent fold designs, linear in values. Supports vector or matrix.
    explicit_affine first fits the affine term, then residualized spline columns.
    This preserves affine predictions even when spline columns are rank deficient.
    Historical comparator: explicit_affine=False, extrapolation='constant'.
    This function takes arbitrary fold ids; callers must use canonical v1 fold ids.
    """
    y, v, folds = np.asarray(y,float), np.asarray(values,float), np.asarray(folds)
    if y.ndim!=1 or v.shape[0]!=len(y) or folds.shape!=y.shape or np.var(y)<=0:
        raise ValueError('incompatible shapes or zero variance')
    z=((y-y.mean())/y.std())[:,None]
    A=np.column_stack((np.ones(len(y)),z))
    ra=np.empty_like(v); rs=np.empty_like(v)
    for k in np.unique(folds):
        tr=folds!=k; te=~tr
        if len(np.unique(y[tr]))<n_knots: raise ValueError('too few distinct calibration outcomes')
        S=SplineTransformer(n_knots=n_knots,degree=3,knots='quantile',include_bias=False,
                            extrapolation=extrapolation).fit(z[tr]).transform(z)
        ac=np.linalg.lstsq(A[tr],v[tr],rcond=None)[0]
        ra[te]=v[te]-A[te]@ac
        if explicit_affine:
            # Do NOT merely append affine columns: rank deficiency on tr can
            # make extrapolated predictions nonunique, breaking reproduction.
            S=S-A@np.linalg.lstsq(A[tr],S[tr],rcond=None)[0]
            fit=np.linalg.lstsq(S[tr],v[tr]-A[tr]@ac,rcond=1e-10)[0]
            rs[te]=ra[te]-S[te]@fit
        else:
            S=np.column_stack((A[:,[0]],S))
            rs[te]=v[te]-S[te]@np.linalg.lstsq(S[tr],v[tr],rcond=None)[0]
    return ra,rs


def affine_shape_audit(y, f, folds, a, b, **kwargs):
    """Returns actual signed gap and exact finite-operator discrepancy for a frozen map."""
    y, f = np.asarray(y,float), np.asarray(f,float)
    e=f-y
    # Work with all three vectors on identical designs; no test-time calibration.
    ra,rs=oof_residuals(y,np.column_stack([e,y,np.ones_like(y)]),folds,**kwargs)
    re,ry,r1=ra.T; se,sy,s1=rs.T
    gap=lambda x,z: float(np.mean(x*x-z*z))
    G=gap(re,se); G_b=gap(b*re+(b-1)*ry+a*r1,b*se+(b-1)*sy+a*s1)
    direct_ra,direct_rs=oof_residuals(y,a+b*f-y,folds,**kwargs)
    actual=gap(direct_ra,direct_rs)
    return dict(G=G, G_transformed=actual, predicted_b2G=b*b*G, operator_prediction=G_b,
                discrepancy=actual-b*b*G, spline_Y_rms=float(np.sqrt(np.mean(sy**2))),
                affine_Y_rms=float(np.sqrt(np.mean(ry**2))), spline_constant_rms=float(np.sqrt(np.mean(s1**2))),
                normalized=G/np.var(e), normalized_transformed=actual/np.var(a+b*f-y))


def transfer(y_dev,s_dev,y_test,s_test,beta):
    a,b=positive_match(y_dev,s_dev,beta)
    d,t=metrics(y_dev,s_dev),metrics(y_test,s_test)
    pred=metrics(y_test,a+b*np.asarray(s_test))
    tau=(1+t['beta'])/(1+d['beta'])
    return dict(a=a,b=b,tau=tau,beta_prediction=(1+beta)*tau-1,
                mean_prediction=float(np.mean(y_dev)-np.mean(y_test)+b*(np.mean(s_test)-np.mean(s_dev))),
                **pred)


@dataclass(frozen=True)
class MomentNeutralMap:
    mu_y: float
    mean_s: float
    mean_q: np.ndarray
    alpha: np.ndarray
    base_b: float
    theta: np.ndarray

    def predict(self,s,q):
        s=np.asarray(s,float); q=np.asarray(q,float)
        if q.ndim==1:q=q[:,None]
        H=q-self.mean_q-(s-self.mean_s)[:,None]*self.alpha
        return self.mu_y+self.base_b*(s-self.mean_s)+H@self.theta


def fit_neutral(y,s,q,Z_extra,beta,lam=0.,ridge=1e-8):
    """Fit on calibration only. q: frozen score/feature basis columns; Z_extra: fixed
    extra nonlinear residual-vs-Y basis. No test labels accepted by predict.
    Unconstrained reference; monotonicity needs a separate constrained fit.
    Returns map and diagnostics; positive slope of base does not certify monotonicity.
    """
    y,s,q,Z_extra=map(lambda v:np.asarray(v,float),(y,s,q,Z_extra))
    if q.ndim==1:q=q[:,None]
    if Z_extra.ndim==1:Z_extra=Z_extra[:,None]
    if lam<0 or ridge<0:raise ValueError('nonnegative penalty required')
    _,b=positive_match(y,s,beta); n=len(y); k=cov(s,y)
    alpha=np.array([cov(q[:,j],y)/k for j in range(q.shape[1])])
    H=q-q.mean(0)-(s-s.mean())[:,None]*alpha
    A=np.column_stack([np.ones(n),y-y.mean()])
    Z=Z_extra-A@np.linalg.lstsq(A,Z_extra,rcond=None)[0]
    U,d,_=np.linalg.svd(Z,full_matrices=False)
    # Relative tolerance also references original design: avoid retaining pure numerical noise.
    scale=max(float(np.linalg.norm(Z_extra,ord=2)),1.)
    U=U[:,d>np.finfo(float).eps*max(Z.shape)*scale]
    r=y.mean()+b*(s-s.mean())-y
    Q=U.T@H
    M=(H.T@H+lam*Q.T@Q)/n+ridge*np.eye(H.shape[1])
    v=(H.T@r+lam*Q.T@(U.T@r))/n
    theta=-np.linalg.lstsq(M,v,rcond=None)[0]
    fit=MomentNeutralMap(float(y.mean()),float(s.mean()),q.mean(0),alpha,b,theta)
    p=fit.predict(s,q); e=p-y
    return fit,dict(**metrics(y,p),shape_in_sample=float(np.sum((U.T@e)**2)/n),
                    shape_rank=int(U.shape[1]),matrix_rank=int(np.linalg.matrix_rank(M)),
                    condition_number=float(np.linalg.cond(M)),stationarity=float(np.linalg.norm(M@theta+v)),
                    max_mean_constraint=float(np.max(np.abs(H.mean(0)))),
                    max_cov_constraint=float(np.max(np.abs(H.T@(y-y.mean())/n))),
                    loss_with_ridge=float(np.mean(e**2)+ridge*(theta@theta)))


def prb_proxy_decomposition(y,f):
    """Exact identity for the v1 equal-weight value proxy, not final-standard QC."""
    y,f=np.asarray(y,float),np.asarray(f,float);e=f-y
    # Ratios at ordinary CCAO scale. Reject overflow rather than trim silently.
    r=np.exp(e)
    if not np.isfinite(r).all() or np.median(r)<=0:raise ValueError('invalid ratios')
    l=e-np.log(np.median(r));R1=np.expm1(l)-l
    R2=np.logaddexp(l/2,-l/2)-np.log(2.)
    u=y+l/2+R2;B=np.var(y);C=cov(e,y);v=np.var(e)
    a=C+v/2;b=cov(l,R2);c=cov(R1,u)
    d=B+C+v/4;dd=2*cov(y+l/2,R2);ddd=np.var(R2)
    return dict(prb=float(np.log(2)*cov(np.expm1(l),u)/np.var(u)),
                reconstructed=float(np.log(2)*(a+b+c)/(d+dd+ddd)),
                first_order=float(np.log(2)*a/d),linear_cov=float(a),proxy_nonlinearity=b,
                ratio_nonlinearity=c,linear_proxy_var=float(d),proxy_cross_var=dd,proxy_nonlinear_var=float(ddd))
