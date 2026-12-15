"""Reference helpers for retrospective Track P. No loader, trainer, or public-data export.
Caller must supply V only for selection; E only after selection is frozen.
Use approved vei_approved.py from Stage II for the supplied VEI callback.
"""
from __future__ import annotations
import hashlib, json, math
from pathlib import Path
import numpy as np


def arrays(y, f):
    y,f=np.asarray(y,float),np.asarray(f,float)
    if y.ndim!=1 or f.shape!=y.shape or len(y)<2 or not np.isfinite(y).all() or not np.isfinite(f).all():
        raise ValueError('invalid aligned finite vectors')
    return y,f


def cov(a,b):
    return float(np.mean((a-np.mean(a))*(b-np.mean(b))))


def level_diagnostics(y,f):
    """Exact same-sample diagnostics. Oracle factors are NOT deployable."""
    y,f=arrays(y,f); e=f-y; B=np.var(y)
    if B<=0: raise ValueError('constant outcome')
    # common scale stabilizes exponentiation; factors dimensionless
    shift=max(float(y.max()),float(f.max())); P=np.exp(y-shift); A=np.exp(f-shift)
    if min(P.min(),A.min())<=0: raise ValueError('underflow')
    t=float(np.dot(A,P)/np.dot(A,A)); sse=float(np.mean((A-P)**2)); optimum=float(np.mean((t*A-P)**2)); denom=float(np.mean(A*A))
    return dict(mse=float(np.mean(e*e)),mean_e=float(e.mean()),var_e=float(e.var()),beta=cov(e,y)/B,
                log_oracle_shift=-float(e.mean()), price_oracle_factor=t,
                scaled_price_mse=sse, scaled_price_oracle_mse=optimum,
                scaled_price_level_cost=(1-t)**2*denom, scaled_price_variance=float(P.var()),
                exp_common_shift=shift, price_r2=1-sse/P.var(), price_oracle_r2=1-optimum/P.var())


def factors(y,f):
    """Fit scalar factors on a designated calibration sample only."""
    y,f=arrays(y,f); d=level_diagnostics(y,f)
    return dict(raw=1., log_mean=float(np.exp(-np.mean(f-y))),
                median_ratio=float(1/np.median(np.exp(f-y))),
                smear=float(np.mean(np.exp(y-f))), price_ls=d['price_oracle_factor'])


def slope(y,f):
    y,f=arrays(y,f); B=float(y.var())
    if B<=0: raise ValueError('constant outcome')
    return cov(f,y)/B-1


def metrics(y,f,vei_func):
    y,f=arrays(y,f); P,A=np.exp(y),np.exp(f)
    if not np.isfinite(P).all() or not np.isfinite(A).all() or min(P.min(),A.min())<=0: raise ValueError('invalid prices')
    r=A/P;m=np.median(r); L=np.log(.5*P+.5*A/m); e=f-y
    if L.var()<=0: raise ValueError('constant proxy')
    v=vei_func(P,A,method='R7')
    if 'point' not in v: raise ValueError('insufficient VEI sample')
    return dict(rmse=float(np.sqrt(np.mean(e**2))),mse=float(np.mean(e**2)),beta=slope(y,f),
                prb=math.log(2)*cov(r/m-1,L)/L.var(),vei=float(v['point']),cod=float(100*np.mean(np.abs(r-m))/m),
                median_ratio=float(m),vei_status=v['status'])


def select_v(rows, *, native_id='native', affine_id='affine', target_beta, tau=.02, budget=.02,
             prb=.05, vei=10., cod_cap=1., level=(.9,1.1)):
    """V-only rows: one per candidate, explicit mechanism eligibility and operational eligibility.
    Required fields id, family, mechanism (bool), operational (bool), rmse,beta,prb,vei,cod,median_ratio,
    displacement,complexity. For failed candidates use failed reason. No reference replacement counted as family success.
    """
    if not np.isfinite([target_beta,tau,budget,prb,vei,cod_cap,*level]).all() or min(tau,budget,prb,vei,cod_cap)<0 or not 0<level[0]<=level[1]: raise ValueError('invalid thresholds')
    ids=[r['id'] for r in rows]
    if len(set(ids))!=len(ids): raise ValueError('duplicate candidate')
    by={r['id']:r for r in rows}; numeric=('rmse','beta','prb','vei','cod','median_ratio','displacement','complexity')
    def valid(r):
        return not r.get('failed') and all(k in r and np.isfinite(r[k]) for k in numeric) and r['rmse']>0 and r['median_ratio']>0 and min(r['cod'],r['displacement'],r['complexity'])>=0
    if native_id not in by or affine_id not in by or not valid(by[native_id]) or not valid(by[affine_id]): raise ValueError('missing/invalid reference')
    n,a=by[native_id],by[affine_id]; out=[]
    for r in rows:
        whyA=[];whyB=[]
        if not valid(r): whyA.append('invalid');whyB.append('invalid')
        else:
            if r.get('mechanism') is not True: whyA.append('not_rematched')
            if abs(r['beta']-a['beta'])>tau+1e-12: whyA.append('relative_slope')
            if r['rmse']>a['rmse']*(1+budget)+1e-12: whyA.append('rmse_vs_affine')
            if r.get('operational') is not True: whyB.append('not_operational')
            if abs(r['prb'])>prb: whyB.append('prb')
            if abs(r['vei'])>vei: whyB.append('vei_point')
            if r['rmse']>n['rmse']*(1+budget)+1e-12: whyB.append('rmse_vs_native')
            if not level[0]<=r['median_ratio']<=level[1]: whyB.append('level')
            if r['cod']>n['cod']+cod_cap: whyB.append('cod')
        out.append(dict(id=r['id'],family=r['family'],A=not whyA,B=not whyB,A_reasons=whyA,B_reasons=whyB))
    fams=sorted({r['family'] for r in rows if r.get('mechanism') is True}); A={}
    for fam in fams:
        eligible=[by[x['id']] for x in out if x['family']==fam and x['A']]
        best=min(eligible,key=lambda r:(r['rmse'],abs(r['beta']-a['beta']),r['id'])) if eligible else None
        A[fam]=dict(selected=None if best is None else best['id'], fallback=affine_id if best is None else None, eligible=len(eligible))
    feasible=[by[x['id']] for x in out if x['B']]; best=min(feasible,key=lambda r:(r['rmse'],r['displacement'],r['complexity'],r['id'])) if feasible else None
    return dict(target_beta=target_beta,affine_V_beta=a['beta'],affine_target_drift=a['beta']-target_beta,
                target_transfer_failed=abs(a['beta']-target_beta)>tau+1e-12,mechanism=A,
                operational=dict(selected=None if best is None else best['id'],fallback=native_id if best is None else None,eligible=len(feasible)),audit=out)


def canonical_json_hash(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def validate_bank(manifest, metas):
    """Check exact retrospective run contract; caller independently hashes actual sources/files.
    Manifest fields run_id, origin, seed, protocol_sha256, data_sha256, code_sha256,
    feature_sha256, config_sha256, block_counts, alignment_sha256, direct_rho,surrogate_rho.
    Each meta must carry same common fields + task/family/rho/technical_smoke/pred_sha256.
    """
    common=('run_id','origin','seed','protocol_sha256','data_sha256','code_sha256','feature_sha256','config_sha256','block_counts','alignment_sha256')
    hashes=('protocol_sha256','data_sha256','code_sha256','feature_sha256','config_sha256','alignment_sha256')
    def ishash(h): return isinstance(h,str) and len(h)==64 and all(c in '0123456789abcdef' for c in h)
    if any(k not in manifest for k in common) or any(not ishash(manifest[k]) for k in hashes): raise ValueError('incomplete manifest')
    if set(manifest['block_counts'])!=set('TCMVE') or any(type(v) is not int or v<=0 for v in manifest['block_counts'].values()): raise ValueError('invalid block counts')
    d,s=manifest['direct_rho'],manifest['surrogate_rho']
    if len(d)!=8 or len(s)!=8 or len(set(d))!=8 or len(set(s))!=8 or any(not np.isfinite(x) or x<=0 for x in d+s): raise ValueError('invalid strength grids')
    expected=[('native',0.),('custom_zero',0.)]+[('direct',r) for r in d]+[('surrogate',r) for r in s]
    if len(metas)!=18 or {m.get('task') for m in metas}!=set(range(18)): raise ValueError('incomplete/duplicate task set')
    for m in metas:
        if any(m.get(k)!=manifest[k] for k in common) or m.get('technical_smoke') is not False or not ishash(m.get('pred_sha256')): raise ValueError('stale/mixed/smoke task')
        if (m.get('family'),m.get('rho'))!=expected[m['task']]: raise ValueError('wrong task configuration')
    return True


def write_once(path,obj):
    """Exclusive create; a restart must use a new run directory."""
    with Path(path).open('x',encoding='utf-8') as f: json.dump(obj,f,sort_keys=True,indent=2,allow_nan=False)


def paired_cluster(y, candidate, reference, cluster, vei_func, *, reps=999, seed=2025):
    """Paired whole-cluster percentile intervals, fixed predictions; clusters sampled with replacement.
    Recompute ratios/medians/proxies/group memberships each replicate. Not official Step 6 or refit inference.
    """
    y,c=arrays(y,candidate); _,r=arrays(y,reference); cluster=np.asarray(cluster)
    if cluster.shape!=y.shape or reps<1: raise ValueError('invalid clusters or reps')
    _,inv=np.unique(cluster,return_inverse=True); K=int(inv.max()+1)
    if K<2: raise ValueError('need >=2 clusters')
    order=np.argsort(inv,kind='stable'); groups=np.split(order,np.cumsum(np.bincount(inv))[:-1]); rng=np.random.default_rng(seed)
    def difference(idx):
        a,b=metrics(y[idx],c[idx],vei_func),metrics(y[idx],r[idx],vei_func)
        return np.array([a['mse']-b['mse'],a['rmse']/b['rmse']-1,a['beta']-b['beta'],abs(a['prb'])-abs(b['prb']),abs(a['vei'])-abs(b['vei']),a['cod']-b['cod']])
    names=['mse_diff','relative_rmse','beta_diff','abs_prb_diff','abs_vei_diff_pp','cod_diff_pp']; point=difference(np.arange(len(y))); samples=[]; failures=0
    for _ in range(reps):
        idx=np.concatenate([groups[j] for j in rng.integers(K,size=K)])
        try: samples.append(difference(idx))
        except ValueError: failures+=1
    if failures: raise ValueError(f'{failures} invalid bootstrap replicates; investigate, do not silently drop')
    lo,hi=np.quantile(samples,[.05,.95],axis=0); hi95=np.quantile(samples,.95,axis=0)
    return dict(clusters=K,reps=reps,seed=seed,largest_cluster=int(max(map(len,groups))),intervals={k:dict(point=float(p),lo90=float(l),hi90=float(h),upper_one_sided95=float(u)) for k,p,l,h,u in zip(names,point,lo,hi,hi95)})


def direction_diagnostics(y,f):
    """Exact retrospective squared-risk decomposition into best affine direction, spread and level.
    Positive covariance required for the affine oracle to preserve ordering.
    """
    y,f=arrays(y,f); B=float(y.var()); W=float(f.var()); k=cov(f,y)
    if min(B,W,k)<=0: raise ValueError('nonpositive variance/covariance')
    A=k*k/W; e=f-y; best=B-A; spread=(k-A)**2/A; level=float(e.mean()**2)
    return dict(mse=float(np.mean(e**2)),direction_floor=best,spread_cost=spread,level_cost=level,
                corr2=A/B,oracle_slope=k/W,oracle_intercept=float(y.mean()-k/W*f.mean()))


def vei_membership_decomposition(y, f, reference, vei_func):
    """Symmetric descriptive decomposition of VEI difference: ratio changes vs proxy regrouping.
    Recompute both groups using approved method, keep each ratio vector's own median denominator.
    Not official VEI for mixed-membership cells, not causal.
    """
    y,f=arrays(y,f); _,r=arrays(y,reference); P=np.exp(y); A=np.exp(f); R=np.exp(r)
    vg=vei_func(P,A,method='R7',return_groups=True); vr=vei_func(P,R,method='R7',return_groups=True)
    def mixed(a,groups):
        ratio=a/P; return 100*float(np.median(ratio[groups[-1]])-np.median(ratio[groups[0]]))/np.median(ratio)
    x00=mixed(R,vr['group_index']); x10=mixed(A,vr['group_index']); x01=mixed(R,vg['group_index']); x11=mixed(A,vg['group_index'])
    return dict(reference=x00,candidate=x11,ratio_fixed_reference=x10,reference_moving_group=x01,
                ratio_component=.5*((x10-x00)+(x11-x01)),membership_component=.5*((x01-x00)+(x11-x10)),
                delta=x11-x00,low_membership_overlap=float(len(np.intersect1d(vr['group_index'][0],vg['group_index'][0]))/len(vr['group_index'][0])),
                high_membership_overlap=float(len(np.intersect1d(vr['group_index'][-1],vg['group_index'][-1]))/len(vr['group_index'][-1])))
