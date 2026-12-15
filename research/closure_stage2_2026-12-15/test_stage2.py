import numpy as np
from vei_approved import vei,group_counts,interval,decision
from mechanism import gaussian_reference,prb_audit,signed_gap_parts,cov
from track_p import chronological_masks,alignment_digest,match,select_mechanism
ncheck=0
def ck(cond):
    global ncheck
    assert cond
    ncheck+=1
rng=np.random.default_rng(1712)
for n in (0,19,20,21,49,50,51,54,99,100,499,500,501,502,509,1000,38290,26641):
    for method in ('R6','R7'):
        cs=group_counts(n,method); ck((not cs) if n<20 else sum(cs)==n and min(cs)>=10 and len(cs)==(2 if n<=50 else 4 if n<=500 else 10))
ck(group_counts(54,'R6')==[13,14,14,13]);ck(group_counts(54,'R7')==[14,13,13,14])
z=interval(.8678,.7280,1.1491,.29626,.18075,14,14)
ck(abs(z['point']-48.53)<.02);ck(abs(z['lo']-29.52)<.02);ck(abs(z['hi']-67.54)<.02)
for p,lo,hi,expected in [(10,5,15,'within_band'),(-10,-12,-8,'within_band'),(15,10,20,'outside_point_interval_overlaps_band'),(-15,-20,-10,'outside_point_interval_overlaps_band'),(15,11,20,'outside_progressive'),(-15,-20,-11,'outside_regressive')]:ck(decision(p,lo,hi)==expected)
for n in (20,51,54,501,1200):
    p=np.exp(rng.normal(12,.7,n));a=p*np.exp(rng.normal(0,.3,n));ids=np.arange(n);perm=rng.permutation(n)
    for method in ('R6','R7'):
        x=vei(p,a,method=method,stable_id=ids); q=vei(p[perm],a[perm]*3,method=method,stable_id=ids[perm]);ck(np.allclose([x[k] for k in ('point','lo','hi')],[q[k] for k in ('point','lo','hi')],atol=1e-12));ck(vei(p,p,method=method)['point']==0)
# exact proxy tie: p + a / median ratio constant (median ratio = 1)
p=np.array([8.]*9+[12.]*2+[16.]*9); a=24-p; ids=np.arange(20); x=vei(p,a,stable_id=ids);q=vei(p[::-1],a[::-1],stable_id=ids[::-1]);ck(x['boundary_ties']==1 and x['point']==q['point']);ck(vei(p,a,tie='ratio_ascending')['point']!=vei(p,a,tie='ratio_descending')['point'])
for a in ([0]*20,[float('nan')]*20):
    try:vei(p,a);raise AssertionError('accepted invalid')
    except ValueError: ncheck+=1
for i in range(40):
    y=rng.normal(12,.7,1000);f=y+rng.normal(0,.3,1000)-.15*(y-12); d=prb_audit(y,f,[11,12,13],[-.5,0,.5]);ck(abs(d['prb']-d['direct_prb'])<1e-13)
    for g in ('price_groups','tail_groups'):
        ck(abs(sum(z['within']+z['between'] for z in d[g])-d['ratio_numerator'])<1e-13);ck(abs(sum(z['total_prb'] for z in d[g])-d['ratio_prb'])<1e-13)
    u,v,p,q=rng.normal(size=(4,100));r=signed_gap_parts(u,v,p,q,1.2);ck(abs(r['total']-r['direct'])<1e-13)
for v in (.001,.04,.08,.2,.5):
    r=gaussian_reference(.5,v,-v/2);ck(r['prb']>0);ck(r['cosh_cov']>0);ck(abs(r['prd']-np.exp(v/2))<1e-12)
# deterministic numerical integration via large seeded normal sample: diagnostic, not a new model sweep
for C in (-.07,-.04,-.02):
    B=.5;v=.08; e=rng.normal(0,np.sqrt(v),500000);y=C/v*e+rng.normal(12,np.sqrt(B-C*C/v),len(e)); d=prb_audit(y,y+e,[12],[-.5,.5]);g=gaussian_reference(B,v,C);ck(abs(d['prb']-g['prb'])<.004)
y=rng.normal(size=1000);s=y+rng.normal(size=1000);a,b=match(y,s,-.1);g=a+b*s;ck(abs(g.mean()-y.mean())<1e-12);ck(abs(cov(g,y)/np.var(y)-.9)<1e-12)
dates=['2020-01-01','2020-02-01','2020-03-01','2020-04-01','2020-05-01'];cuts=dates+['2020-06-01'];ck(all(m.sum()==1 for m in chronological_masks(dates,cuts).values()));ck(alignment_digest([1,2],dates[:2],[2,3])!=alignment_digest([2,1],dates[:2],[2,3]))
r=select_mechanism([dict(id='a',rmse=1.,beta=-.2),dict(id='b',rmse=.99,beta=-.15)],affine_rmse=1.,target_beta=-.2,transfer_tolerance=.01);ck(r['selected']=='a');ck(select_mechanism([],affine_rmse=1,target_beta=-.2,transfer_tolerance=.01)['fallback'])
print(f'{ncheck} assertions passed')
from mechanism import shape_frontier
for i in range(10):
    H=rng.normal(size=(100,4));A=rng.normal(size=(100,4));e,u=rng.normal(size=(2,100));z=shape_frontier(e,H,u,A,[0,1,10,100]);r=z['rows'];ck(all(r[k]['shape']>=r[k+1]['shape']-1e-12 for k in range(3)));ck(all(r[k]['risk']<=r[k+1]['risk']+1e-12 for k in range(3)))
    for t in r:
        th=np.array(t['theta']);lam=t['lam'];direct=np.linalg.solve(H.T@H+lam*A.T@A,-H.T@e-lam*A.T@u);ck(np.max(np.abs(th-direct))<1e-10);ck(abs(t['risk']-z['risk_opt']-t['excess_risk'])<1e-10);ck(t['shape']>=z['shape_floor']-1e-10)
print(f'{ncheck} total assertions passed (including frontier)')
from score_maps import fit_score_map
s=np.linspace(-2,2,800); y=s+.35*s*s+rng.normal(0,.3,len(s)); grid=np.linspace(-5,5,10001)
for kind in ('quadratic','hinge'):
    for lam in (0,1,10,100):
        for monotone in (False,True):
            mod=fit_score_map(y,s,-.10,kind=kind,lam=lam,monotone=monotone); f=mod.predict(s);ck(abs(f.mean()-y.mean())<1e-10);ck(abs(cov(f,y)/np.var(y)-.9)<1e-10)
            if monotone:ck(np.min(np.diff(mod.predict(grid)))>=-1e-8)
            ck(mod.audit['kkt_stationarity']<1e-5)
print(f'{ncheck} total assertions passed (including calibration maps)')
from mechanism import central_moment_targets
x=np.array([-2.,-1.,0.,.5,2.5]);x=x-x.mean();v=np.mean(x*x);k=np.mean(x**3)
for delta in (-.3,0.,.3):
    for dv in (-.1,0.,.1):
        z2,z3=central_moment_targets(x,np.full(len(x),delta),np.full(len(x),v+dv));ck(abs(z2.mean()-(v+delta**2))<1e-12);ck(abs(z3.mean()-(k+3*delta*dv-delta**3))<1e-12)
print(f'{ncheck} total assertions passed (including moment pseudo-outcomes)')
