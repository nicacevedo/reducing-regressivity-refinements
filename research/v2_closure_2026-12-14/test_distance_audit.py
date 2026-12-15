import json,sys
from pathlib import Path
import numpy as np
from distance_audit import distance_correlation,direct_reference
rng=np.random.default_rng(20261214);errors=[]
for n in [2,3,7,30,100,300]:
    for i in range(12):
        x=rng.normal(size=n);y=.5*x+rng.normal(size=n)
        if i%3==0:x=np.round(x);y=np.round(y,1)
        if i%3==1:y=y[::-1]
        if i==11:x=np.ones(n)
        a=distance_correlation(x,y);b=direct_reference(x,y)
        errors.append(abs(a-b))
        assert abs(a-b)<1e-9,(n,i,a,b)
        assert abs(a-distance_correlation(3*x+4,2-y))<1e-9
out=dict(status='PASS',paired_cases=len(errors),max_abs_error=max(errors),scope='biased exponent-one univariate estimator; direct n² parity on small fixed/random tied vectors; no CCAO or historical dcor-package test')
print(json.dumps(out,indent=2))
if len(sys.argv)>1:Path(sys.argv[1]).write_text(json.dumps(out,indent=2)+'\n')
