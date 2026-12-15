"""Reference implementation, IAAO Standard on Ratio Studies (approved Sept 2026), E.3/E.5/E.7.
No trimming, no qualification or time adjustment: inputs must already be qualified.
Tie order is a declared implementation convention, not a claim about the standard.
"""
from statistics import NormalDist
import numpy as np

def group_counts(n, method='R7'):
    if not isinstance(n,(int,np.integer)) or n<0: raise ValueError('invalid n')
    if method not in ('R6','R7'): raise ValueError('R6 or R7 required')
    if n<20: return []
    q=2 if n<=50 else 4 if n<=500 else 10
    # integer arithmetic avoids flooring errors at rational boundaries
    cuts=[0]+[(j*(n+1))//q if method=='R6' else (q+j*(n-1))//q for j in range(1,q)]+[n]
    return np.diff(cuts).tolist()

def decision(point, lo, hi, band=10.):
    if not np.isfinite([point,lo,hi,band]).all() or lo>point or point>hi or band<=0: raise ValueError('invalid interval')
    if abs(point)<=band: return 'within_band'
    if hi < -band: return 'outside_regressive'
    if lo > band: return 'outside_progressive'
    return 'outside_point_interval_overlaps_band'

def interval(median, low_median, high_median, low_sd_log, high_sd_log, nlow, nhigh, confidence=.90):
    if not np.isfinite([median,low_median,high_median,low_sd_log,high_sd_log,confidence]).all() or min(median,low_median,high_median)<=0 or min(low_sd_log,high_sd_log)<0 or min(nlow,nhigh)<10 or not 0<confidence<1: raise ValueError('invalid interval inputs')
    se_low=np.sqrt(np.pi/2)*low_sd_log/np.sqrt(nlow)*low_median
    se_high=np.sqrt(np.pi/2)*high_sd_log/np.sqrt(nhigh)*high_median
    se=np.hypot(se_low,se_high)
    point=100*(high_median-low_median)/median
    half=100*NormalDist().inv_cdf((1+confidence)/2)*se/median
    return dict(point=float(point),lo=float(point-half),hi=float(point+half),se_diff=float(se),se_low=float(se_low),se_high=float(se_high))

def vei(price, assessed, *, method='R7', stable_id=None, confidence=.90, tie='stable', return_groups=False):
    p,a=np.asarray(price,dtype=float),np.asarray(assessed,dtype=float)
    if p.ndim!=1 or a.shape!=p.shape or not np.isfinite(p).all() or not np.isfinite(a).all() or (p<=0).any() or (a<=0).any(): raise ValueError('positive aligned finite prices and assessments required')
    n=len(p); counts=group_counts(n,method)
    if not counts: return dict(n=n,method=method,status='insufficient_sample')
    if not 0<confidence<1: raise ValueError('invalid confidence')
    if stable_id is None: ids=np.arange(n); id_policy='input_position'
    else:
        ids=np.asarray(stable_id)
        if ids.shape!=p.shape or len(np.unique(ids))!=n: raise ValueError('unique aligned stable IDs required')
        id_policy='supplied_stable_id'
    r=a/p; m=np.median(r); proxy=.5*p+.5*(a/m)
    if not np.isfinite(r).all() or not np.isfinite(proxy).all() or (r<=0).any(): raise ValueError('ratio/proxy numerical overflow or underflow')
    if tie=='stable': order=np.lexsort((ids,proxy))
    elif tie=='ratio_ascending': order=np.lexsort((ids,r,proxy))
    elif tie=='ratio_descending': order=np.lexsort((ids,-r,proxy))
    else: raise ValueError('unknown tie convention')
    cuts=np.cumsum(counts); groups=np.split(order,cuts[:-1]); med=np.array([np.median(r[g]) for g in groups]); sds=np.array([np.std(np.log(r[g]),ddof=1) for g in groups]); cod=[float(100*np.mean(np.abs(r[g]-mm))/mm) for g,mm in zip(groups,med)]
    # Always compute CI for reporting; E.3 requires it only if the point is outside band.
    z=interval(m,med[0],med[-1],sds[0],sds[-1],counts[0],counts[-1],confidence)
    out=dict(n=n,method=method,tie=tie,id_policy=id_policy,confidence=confidence,counts=counts,median_ratio=float(m),group_medians=med.tolist(),group_cod=cod,group_proxy_median=[float(np.median(proxy[g])) for g in groups],boundary_ties=int(sum(proxy[order[c-1]]==proxy[order[c]] for c in cuts[:-1])),status=decision(z['point'],z['lo'],z['hi']),step6_required=bool(abs(z['point'])>10),inner_extremum=bool(len(med)>2 and (np.min(med[1:-1])<min(med[0],med[-1]) or np.max(med[1:-1])>max(med[0],med[-1]))),**z)
    if return_groups: out['group_index']=groups # private use only
    return out
