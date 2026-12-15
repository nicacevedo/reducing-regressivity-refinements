"""python test_vei_point_r7.py PATH_TO_CANONICAL_STAGE2_DIRECTORY"""
import sys
from pathlib import Path
import numpy as np
from vei_point_r7 import vei_point_r7
sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
from vei_approved import vei, group_counts
rng=np.random.default_rng(20261215)
ns=list(range(20,61))+list(range(491,521))+list(range(1000,1010))+list(range(26640,26660))+list(range(38280,38300))
count=0; discrepancy=0.; old_mismatch=0
for n in ns:
    for tie in (False,True):
        p=np.exp(rng.uniform(10,15,n)); a=p*np.exp(rng.normal(0,.3,n))
        if tie:
            p[:n//4]=p[0]; a[:n//4]=a[0]
        r=a/p; m=np.median(r); V=.5*p+.5*(a/m)
        expected=vei(p,a,method='R7')['point']; found=vei_point_r7(r,m,V)
        discrepancy=max(discrepancy,abs(found-expected)); assert abs(found-expected)<1e-12
        count+=1
        if n>500:
            order=np.argsort(V,kind='stable'); q=10
            old=100*(np.median(r[order[-(n//q):]])-np.median(r[order[:(n+q-1)//q]]))/m
            old_mismatch+=abs(old-expected)>1e-12
n=2200; sizes=rng.choice([1,2,3],size=n,p=[.9,.08,.02]); cl=np.repeat(np.arange(n),sizes)
p=np.exp(rng.normal(12.5,.7,len(cl))); a=p*np.exp(rng.normal(0,.3,len(cl)))
members=[np.flatnonzero(cl==i) for i in range(n)]
for seed in range(50):
    d=np.random.default_rng([20261215,seed]).integers(0,n,n); idx=np.concatenate([members[i] for i in d]); pp,aa=p[idx],a[idx]; r=aa/pp; m=np.median(r); V=.5*pp+.5*(aa/m)
    exp=vei(pp,aa,method='R7')['point']; act=vei_point_r7(r,m,V); assert abs(exp-act)<1e-12; discrepancy=max(discrepancy,abs(exp-act));count+=1
for n in [0,1,19]:
    try: vei_point_r7(np.ones(n),1,np.ones(n)); raise AssertionError('accepted insufficient sample')
    except ValueError: pass
print(f'PASS {count} canonical R7 point parity cases; max discrepancy {discrepancy:.3g}; {old_mismatch} legacy extreme-count mismatches on synthetic cases; 3 insufficient-sample checks. No private bootstrap rerun.')
