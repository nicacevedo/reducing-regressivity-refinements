"""Numerical checks supplement, not replace, proofs. All random cases use fixed seeds."""
import numpy as np,json,pathlib
rng=np.random.default_rng(734);max_union=0.;max_bound=0.;max_leaf=0.;max_split=0.;max_major=0.;max_tangent=0.;count=0
for _ in range(250):
 n=40;y=rng.normal(size=n);c=y-y.mean();B=np.mean(c*c);subs=[]
 # union of arbitrary subspaces, generally nonconvex
 for j in range(5):
  Q,_=np.linalg.qr(np.column_stack([np.ones(n),rng.normal(size=(n,j+1))]));g=Q@(Q.T@c);A=np.mean(g*g);subs.append((g,A))
 g,A=max(subs,key=lambda z:z[1]);rho=float(np.exp(rng.uniform(-3,5)))
 F=lambda z: np.mean((z-c)**2)+rho/2*np.mean((z-c)*c)**2
 pred=(2+rho*B)/(2+rho*A)*g
 best=min(F((2+rho*B)/(2+rho*a)*h) for h,a in subs)
 max_union=max(max_union,abs(F(pred)-best));assert abs(F(pred)-best)<1e-10
 for h,a in subs:
  eps=A-a;k=.8*B;actual=k*k*(1/a-1/A);upper=k*k*eps/(a*(a+eps));max_bound=max(max_bound,actual-upper);assert actual<=upper+1e-10
 # arbitrary nonempty partition and quadratic leaf penalty
 ids=np.arange(n)%5;rng.shuffle(ids);z=np.eye(5)[ids];e=rng.normal(size=n);G=z.T@(2*e+rho*np.mean(e*c)*c);s=z.T@c;lam=rng.uniform(0,3);D=2*z.sum(axis=0)+lam;a=rho/n
 w=-G/D+a*(s/D)*np.sum(s*G/D)/(1+a*np.sum(s*s/D));dense=-np.linalg.solve(np.diag(D)+a*np.outer(s,s),G);max_leaf=max(max_leaf,np.max(abs(w-dense)));assert np.max(abs(w-dense))<1e-10
 S=lambda u,v,w:.5*(u-a*v*v/(1+a*w))
 parts=lambda G,s,D:np.array([G*G/D,G*s/D,s*s/D]);tot=parts(G,s,D).sum(axis=1)
 # split the last parent in two; remove its contribution and replace with children
 ids2=ids.copy();ii=np.flatnonzero(ids==4);ids2[ii[:len(ii)//2]]=5;z2=np.eye(6)[ids2];G2=z2.T@(2*e+rho*np.mean(e*c)*c);s2=z2.T@c;D2=2*z2.sum(axis=0)+lam
 updated=tot-parts(G[-1],s[-1],D[-1])+parts(G2[4],s2[4],D2[4])+parts(G2[5],s2[5],D2[5]);direct=.5*G2@np.linalg.solve(np.diag(D2)+a*np.outer(s2,s2),G2);max_split=max(max_split,abs(S(*updated)-direct));assert abs(S(*updated)-direct)<1e-9
 # tangential majorizer for covariance penalty (not static surrogate)
 f=rng.normal(size=n);d=rng.normal(size=n);C=np.mean((f-c)*c);diff=np.mean(d*c);major=C*C+2*C*diff+np.mean((d*c)**2);true=(C+diff)**2;max_major=max(max_major,true-major);assert true<=major+1e-10
 # tangent pseudolabel expansion
 wgt=1+rho/2*c*c;label=(c-rho/2*C*c+rho/2*c*c*f)/wgt
 J=lambda z:np.mean((z-c)**2)+rho/2*np.mean((z-c)*c)**2
 M=lambda z:np.mean((z-c)**2)+rho/2*(C*C+2*C*np.mean((z-f)*c)+np.mean(((z-f)*c)**2))
 err=abs((M(f+d)-M(f))-(np.mean(wgt*(f+d-label)**2)-np.mean(wgt*(f-label)**2)));max_tangent=max(max_tangent,err);assert err<1e-9
 count+=1
# Exact diagonal-Newton ascent example: two equal groups y=+-1, f=0, n=100, normalized rho=128, eta=.1
n=100;c=np.tile([-1.,1.],n//2);rho=128.;g=-(2+rho)*c;h=2+rho/n;d=-g/h;J=lambda f:np.mean((f-c)**2)+rho/2*np.mean((f-c)*c)**2
initial=J(0);diagonal=J(.1*d);exact=J(.1*c);assert diagonal>initial>exact
result=dict(random_trials=count,max_union_objective_error=max_union,max_bound_violation=max_bound,max_leaf_solution_error=max_leaf,max_split_score_error=max_split,max_majorizer_violation=max_major,max_tangent_expansion_error=max_tangent,diagonal_ascent_example=dict(n=n,rho=rho,eta=.1,initial_J=initial,diagonal_J=diagonal,exact_J=exact,full_exact_J=J(c)))
path=pathlib.Path(__file__).parent/'theory_verification.json';path.write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
