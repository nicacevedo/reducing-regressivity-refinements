import sys,tempfile
from pathlib import Path
import numpy as np
from closure import *
# CLI argument points to stage II module (actual approved VEI implementation)
sys.path.insert(0,sys.argv[1]); from vei_approved import vei
ncheck=0
def check(v):
    global ncheck
    assert v; ncheck+=1
def fails(fn):
    try: fn()
    except (ValueError,FileExistsError): check(True)
    else: raise AssertionError('must fail')
rng=np.random.default_rng(21)
for _ in range(30):
    y=rng.normal(12,.5,100); f=y+rng.normal(-.06,.25,100); q=level_diagnostics(y,f)
    check(abs(q['mse']-q['var_e']-q['mean_e']**2)<1e-13)
    check(abs(q['scaled_price_mse']-q['scaled_price_oracle_mse']-q['scaled_price_level_cost'])<1e-13)
    check(q['price_oracle_r2']>=q['price_r2']-1e-13)
    a=metrics(y,f,vei); b=metrics(y,f+.2,vei)
    for k in ['beta','prb','vei','cod']: check(abs(a[k]-b[k])<1e-10)
    check(abs(a['median_ratio']*np.exp(.2)-b['median_ratio'])<1e-12)
    check(abs(np.mean(f+np.log(factors(y,f)['log_mean'])-y))<1e-12)
def row(id,fam,beta,rmse,prb=-.04,ve=-9,**kwargs):
    return dict(id=id,family=fam,beta=beta,rmse=rmse,prb=prb,vei=ve,cod=21.,median_ratio=.95,displacement=.1,complexity=1,mechanism=True,operational=True,**kwargs)
a=row('affine','affine',-.11,.30); n=row('native','native',-.15,.295,prb=-.09); n['mechanism']=False
b=row('S','surrogate',-.10,.302); bad=row('D','direct',-.07,.29); bad['operational']=False
res=select_v([a,n,b,bad],target_beta=-.08)
check(res['target_transfer_failed']);check(res['mechanism']['surrogate']['selected']=='S');check(res['mechanism']['direct']['selected'] is None);check(res['operational']['selected']=='affine');check(not next(x for x in res['audit'] if x['id']=='native')['A'])
fails(lambda:select_v([a,n,a],target_beta=-.08))
for r in [a,b]:r['prb']=-.2
res=select_v([a,n,b,bad],target_beta=-.08);check(res['operational']['selected'] is None);check(res['operational']['fallback']=='native')
h='a'*64; m=dict(run_id='test',origin='o',seed=2025,protocol_sha256=h,data_sha256=h,code_sha256=h,feature_sha256=h,config_sha256=h,alignment_sha256=h,block_counts={k:20 for k in 'TCMVE'},direct_rho=list(range(1,9)),surrogate_rho=list(range(1,9)))
expected=[('native',0),('custom_zero',0)]+[(fam,i) for fam in ['direct','surrogate'] for i in range(1,9)]
meta=[dict(m,task=i,family=f,rho=r,technical_smoke=False,pred_sha256=h) for i,(f,r) in enumerate(expected)];check(validate_bank(m,meta));fails(lambda:validate_bank(m,meta[:-1]));fails(lambda:validate_bank(m,meta[:-1]+[meta[0]]));meta[0]['technical_smoke']=True;fails(lambda:validate_bank(m,meta));meta[0]['technical_smoke']=False;meta[0]['seed']=9;fails(lambda:validate_bank(m,meta))
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'f.json';write_once(p,{'x':1});fails(lambda:write_once(p,{'x':2}));check(json.loads(p.read_text())=={'x':1})
y=rng.normal(12,.4,120); f=y+rng.normal(0,.2,120); groups=np.repeat(np.arange(40),3); z=paired_cluster(y,f,f,groups,vei,reps=31)
for x in z['intervals'].values():check(all(abs(v)<1e-12 for v in x.values()))
check(z['clusters']==40);check(z['largest_cluster']==3)
for _ in range(30):
    y=rng.normal(12,.5,100); f=.8*y+rng.normal(2,.3,100); ref=y+rng.normal(0,.2,100)
    d=direction_diagnostics(y,f); check(abs(d['mse']-d['direction_floor']-d['spread_cost']-d['level_cost'])<1e-12)
    dd=direction_diagnostics(y,d['oracle_intercept']+d['oracle_slope']*f)
    check(abs(dd['mse']-d['direction_floor'])<1e-12)
    v=vei_membership_decomposition(y,f,ref,vei); check(abs(v['delta']-v['ratio_component']-v['membership_component'])<1e-12)
    check(abs(v['candidate']-metrics(y,f,vei)['vei'])<1e-12)
    v=vei_membership_decomposition(y,ref+.2,ref,vei);check(abs(v['delta'])<1e-10);check(abs(v['membership_component'])<1e-10)
print(f'{ncheck} assertions passed; numerical fixtures only, no CCAO')
