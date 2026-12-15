"""Calibration-block-only reference maps. Fitted map never consumes M/V/E labels.
Positive affine rematching on M is a separate operation (track_p.match).
Shape objective is PSD in-sample projection, not signed cross-fit G.
"""
from dataclasses import dataclass
import numpy as np
from scipy.optimize import minimize, nnls
from sklearn.preprocessing import SplineTransformer
from track_p import match
from mechanism import cov

def features(z,kind,knots,limits):
    if kind=='quadratic':
        lo,hi=limits; c=np.clip(z,lo,hi)
        return (c*c+2*c*(z-c))[:,None]  # tangent linear tails
    if kind=='hinge':return np.maximum(z[:,None]-knots[None,:],0.)
    raise ValueError('unknown basis')

@dataclass
class ScoreMap:
    kind:str; center:float; scale:float; knots:np.ndarray; limits:tuple
    qmean:np.ndarray; qcoef:np.ndarray; qscale:np.ndarray; a:float; b:float; theta:np.ndarray; audit:dict
    def predict(self,s):
        s=np.asarray(s,float)
        if s.ndim!=1 or not np.isfinite(s).all():raise ValueError('invalid scores')
        z=(s-self.center)/self.scale
        H=(features(z,self.kind,self.knots,self.limits)-self.qmean-(s-self.center)[:,None]*self.qcoef)/self.qscale
        return self.a+self.b*s+H@self.theta

def fit_score_map(y,s,target_beta,*,kind='quadratic',knot_count=5,lam=0.,monotone=True,ridge=1e-8):
    y,s=np.asarray(y,float),np.asarray(s,float)
    if y.ndim!=1 or s.shape!=y.shape or len(y)<30 or not np.isfinite(y).all() or not np.isfinite(s).all() or not np.isfinite([lam,ridge]).all() or lam<0 or ridge<0:raise ValueError('invalid calibration data or penalty')
    a,b=match(y,s,target_beta); center=s.mean(); scale=s.std(); z=(s-center)/scale; limits=(z.min(),z.max())
    if kind=='hinge':
        if knot_count not in (5,9):raise ValueError('expected prespecified 5 or 9 interior knots')
        knots=np.unique(np.quantile(z,np.linspace(.02,.98,knot_count)))
        knots=knots[(knots>limits[0])&(knots<limits[1])]
        if not len(knots):raise ValueError('no interior knots')
        # Derivative checks on each segment; includes both extrapolation tails.
        deriv=np.array([[float(j<k) for j in range(len(knots))] for k in range(len(knots)+1)])
    elif kind=='quadratic':
        knots=np.array([],float); deriv=2*np.array(limits)[:,None]
    else:raise ValueError('unknown basis')
    q=features(z,kind,knots,limits); qm=q.mean(axis=0); qc=np.array([cov(q[:,j],y)/cov(s,y) for j in range(q.shape[1])]); H=q-qm-(s-center)[:,None]*qc; qs=H.std(axis=0)
    if (qs<=1e-12).any():raise ValueError('degenerate nonlinear basis')
    H=H/qs; D=(deriv-scale*qc)/qs; e=a+b*s-y
    # Fixed, affine-residualized outcome spline projection on C only.
    yc=(y-y.mean())/y.std(); F=np.column_stack((np.ones(len(y)),yc)); S=SplineTransformer(n_knots=8,degree=3,knots='quantile',include_bias=False).fit_transform(yc[:,None]); S-=F@np.linalg.lstsq(F,S,rcond=None)[0]
    U,d,_=np.linalg.svd(S,full_matrices=False); U=U[:,d>1e-10*d.max()] if len(d) and d.max()>0 else U[:,:0]
    u=U.T@e; A=U.T@H; n=len(y); Q=(H.T@H+lam*A.T@A)/n+ridge*np.eye(H.shape[1]); qlin=(H.T@e+lam*A.T@u)/n
    theta=-np.linalg.solve(Q,qlin)
    # derivative wrt standardized score; actual price monotonicity follows exp.
    slack=lambda th:b*scale+D@th
    if monotone and slack(theta).min() < -1e-10:
        ans=minimize(lambda th:float(th@Q@th+2*qlin@th),np.zeros_like(theta),jac=lambda th:2*(Q@th+qlin),constraints=[{'type':'ineq','fun':slack,'jac':lambda th:D}],method='SLSQP',options={'ftol':1e-12,'maxiter':500})
        if not ans.success or slack(ans.x).min() < -1e-8:raise RuntimeError('monotone solver failure; candidate ineligible')
        theta=ans.x
    grad=2*(Q@theta+qlin); sl=slack(theta); active=sl<=1e-7
    if monotone and active.any():
        mult=nnls(D[active].T,grad)[0]; kkt=float(np.linalg.norm(grad-D[active].T@mult,np.inf)); comp=float(np.max(np.abs(mult*sl[active])))
    else:kkt=float(np.linalg.norm(grad,np.inf));comp=0.
    if kkt>1e-5 or comp>1e-6:raise RuntimeError('KKT verification failed; candidate ineligible')
    f=a+b*s+H@theta
    audit=dict(monotone=monotone,min_derivative=float(sl.min()/scale),constraint_slacks=sl.tolist(),kkt_stationarity=kkt,kkt_complementarity=comp,rank=int(np.linalg.matrix_rank(H)),condition=float(np.linalg.cond(Q)),target_beta=float(target_beta),realized_beta=float(cov(f,y)/np.var(y)-1),mean_error=float(np.mean(f-y)),rmse=float(np.sqrt(np.mean((f-y)**2))),projected_shape=float(np.sum((u+A@theta)**2)/n),lam=float(lam),ridge=float(ridge))
    if abs(audit['realized_beta']-target_beta)>1e-8 or abs(audit['mean_error'])>1e-8:raise RuntimeError('calibration moment constraints failed')
    return ScoreMap(kind,center,scale,knots,limits,qm,qc,qs,a,b,theta,audit)
