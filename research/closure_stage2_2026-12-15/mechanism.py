"""Exact PRB/PRD mechanism and moment-matched Gaussian benchmark; descriptive only."""
import numpy as np
from numpy.polynomial.hermite import hermgauss

def cov(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float)
    return float(np.mean((x-x.mean())*(y-y.mean())))

def gaussian_reference(B,v,C,nodes=80):
    """Joint normal (Y,e), v=Var(e), C=Cov(Y,e), B=Var(Y).
    No estimated normality assumption for actual data. E[e] cancels via median ratio.
    """
    if not np.isfinite([B,v,C]).all() or B<=0 or v<0 or C*C>B*v+1e-12: raise ValueError('invalid covariance matrix')
    z,w=hermgauss(nodes); w=w/np.sqrt(np.pi); ell=np.sqrt(2*v)*z
    L2=np.logaddexp(ell/2,-ell/2)-np.log(2); r=np.exp(ell)
    ev=lambda a: float(w@a)
    k=ev(r*L2)-ev(r)*ev(L2)
    den=B+C+v/4+ev(L2**2)-ev(L2)**2
    if den<=0: raise ValueError('degenerate proxy')
    linear=C+v/2; ratio=(np.exp(v/2)-1)*linear+k
    scale=np.log(2)/den
    return dict(prb=float(scale*(linear+ratio)),prd=float(np.exp(-C)),linear_numerator=linear,ratio_numerator=float(ratio),cosh_cov=k,proxy_variance=den,ratio_prb=float(scale*ratio))

def grouped_covariance(a,b,groups):
    """Total covariance = mean within-group + between-group. One row per group; private until disclosure review."""
    a,b,g=np.asarray(a,float),np.asarray(b,float),np.asarray(groups)
    if a.ndim!=1 or b.shape!=a.shape or g.shape!=a.shape or not len(a) or not np.isfinite(a).all() or not np.isfinite(b).all(): raise ValueError('invalid aligned vectors')
    rows=[]
    for key in np.unique(g):
        ix=g==key; w=ix.mean(); aa=a[ix]; bb=b[ix]
        rows.append(dict(group=str(key),n=int(ix.sum()),within=w*cov(aa,bb),between=w*(aa.mean()-a.mean())*(bb.mean()-b.mean()),total=float(np.mean(np.where(ix,(a-a.mean())*(b-b.mean()),0)))))
    return rows

def prb_audit(y,f,price_cutpoints,tail_cutpoints):
    y,f=np.asarray(y,float),np.asarray(f,float)
    if y.ndim!=1 or f.shape!=y.shape or len(y)<2 or not np.isfinite(y).all() or not np.isfinite(f).all(): raise ValueError('invalid arrays')
    e=f-y; r=np.exp(e); ell=e-np.log(np.median(r)); L2=np.logaddexp(ell/2,-ell/2)-np.log(2); L=y+ell/2+L2; R=np.expm1(ell)-ell
    B=np.var(y); v=np.var(e); C=cov(e,y); den=np.var(L)
    if min(B,den)<=0 or not np.isfinite(R).all(): raise ValueError('invalid variance or exponential')
    s=np.log(2)/den; linear=C+v/2; proxy=cov(ell,L2); ratio=cov(R,L)
    pc=np.asarray(price_cutpoints,float); tc=np.asarray(tail_cutpoints,float)
    for cuts in (pc,tc):
        if cuts.ndim!=1 or not np.isfinite(cuts).all() or (np.diff(cuts)<=0).any(): raise ValueError('strict finite prespecified cutpoints required')
    # price groups based on observed Y; tail groups based on residuals (thresholds frozen earlier)
    pg=grouped_covariance(R,L,np.searchsorted(pc,y,side='right')); tg=grouped_covariance(R,L,np.searchsorted(tc,ell,side='right'))
    for rows in (pg,tg):
        for d in rows:
            for k in ('within','between','total'): d[k+'_prb']=s*d[k]
    return dict(prb=s*(linear+proxy+ratio),direct_prb=s*cov(np.expm1(ell),L),linear_prb=s*linear,proxy_prb=s*proxy,ratio_prb=s*ratio,linear_numerator=linear,proxy_numerator=proxy,ratio_numerator=ratio,proxy_variance=den,gaussian=gaussian_reference(B,v,C),price_groups=pg,tail_groups=tg)

def signed_gap_parts(aff_res_base,spline_res_base,aff_res_h,spline_res_h,b):
    """Residual operators must be linear, fixed folds and affine-preserving.
    Inputs are OUT-OF-FOLD residuals of f0 and h, not residuals of f0-Y.
    Cross-fitted quadratic is signed/possibly indefinite, not a squared norm.
    """
    u,v,p,q=map(lambda a:np.asarray(a,float),(aff_res_base,spline_res_base,aff_res_h,spline_res_h))
    if u.ndim!=1 or any(x.shape!=u.shape or not np.isfinite(x).all() for x in (u,v,p,q)) or not len(u): raise ValueError('invalid aligned arrays')
    base=b*b*np.mean(u*u-v*v); cross=2*b*np.mean(u*p-v*q); h=np.mean(p*p-q*q); direct=np.mean((b*u+p)**2-(b*v+q)**2)
    return dict(affine=float(base),cross=float(cross),direction=float(h),total=float(base+cross+h),direct=float(direct))

def shape_frontier(residual, neutral_basis, shape_base, shape_basis, lambdas, rtol=1e-10):
    """Exact finite linear-basis risk/PSD-shape frontier on a FIT sample.
    Basis already moment-neutral; shape is fixed orthogonal-projection feature matrix,
    NOT the signed cross-fitted G. All arrays use same rows and mean-square norm.
    Risk origin is best risk within span, not arbitrary baseline. Reject rank deficiency.
    """
    e,H,u,A=map(lambda x:np.asarray(x,float),(residual,neutral_basis,shape_base,shape_basis))
    if e.ndim!=1 or u.shape!=e.shape or H.ndim!=2 or H.shape[0]!=len(e) or A.shape!=H.shape or not all(np.isfinite(x).all() for x in (e,H,u,A)) or not len(e):raise ValueError('bad shape frontier arrays')
    n=len(e);Q=H.T@H/n; d,U=np.linalg.eigh(Q)
    if not len(d) or d.min()<=rtol*d.max():raise ValueError('rank deficient neutral basis: remove aliases before frontier')
    W=(U/np.sqrt(d))@U.T; theta0=-np.linalg.solve(Q,H.T@e/n); u0=u+A@theta0; Z=A@W; L,s,Vt=np.linalg.svd(Z/np.sqrt(n),full_matrices=False); q=L.T@(u0/np.sqrt(n)); rank=s>rtol*(s.max() if len(s) else 0)
    floor=max(0.,np.mean(u0**2)-float(q[rank]@q[rank])); rows=[]
    for lam in lambdas:
        if not np.isfinite(lam) or lam<0:raise ValueError('finite nonnegative lambda required')
        z=-Vt.T@((lam*s/(1+lam*s*s))*q); theta=theta0+W@z
        rows.append(dict(lam=float(lam),theta=theta.tolist(),risk=float(np.mean((e+H@theta)**2)),excess_risk=float(z@z),shape=float(np.mean((u+A@theta)**2))))
    return dict(risk_opt_theta=theta0.tolist(),risk_opt=float(np.mean((e+H@theta0)**2)),shape_floor=float(floor),rank=int(rank.sum()),rows=rows)

def central_moment_targets(y,mean_hat,var_hat):
    """Cross-fitted nuisance predictions required; returns second and orthogonalized third pseudo-outcomes."""
    y,m,v=map(lambda a:np.asarray(a,float),(y,mean_hat,var_hat))
    if y.ndim!=1 or m.shape!=y.shape or v.shape!=y.shape or not all(np.isfinite(a).all() for a in (y,m,v)) or (v<0).any():raise ValueError('invalid moment inputs')
    r=y-m;return r*r,r*r*r-3*v*r
