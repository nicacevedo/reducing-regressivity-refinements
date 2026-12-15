"""Research reference implementation, IAAO 2026 Appendix E (R6/R7).
This is not a full standards-compliance determination. Require qualified sales,
verified valuation dates, jurisdiction-specific rules and independent review.
Tie policy: stable sort by proxy, then caller's row order; use stable parcel IDs
before calling if equal proxies occur. Report boundary ties for sensitivity.
"""
import numpy as np
from statistics import NormalDist


def quantile_groups(n, method='R7'):
    if n < 20:
        raise ValueError('VEI requires at least 20 sales')
    k = 2 if n <= 50 else 4 if n <= 500 else 10
    if method not in ('R6','R7'):
        raise ValueError('method must be R6 or R7')
    j = np.arange(1,k,dtype=np.int64)
    ends = ((n+1)*j)//k if method=='R6' else ((n-1)*j)//k+1
    return np.r_[0,ends,n]


def vei(av, sp, method='R7', confidence=.90):
    av,sp = np.asarray(av,float),np.asarray(sp,float)
    if av.ndim!=1 or av.shape!=sp.shape or not np.all(np.isfinite(av)) or not np.all(np.isfinite(sp)) or np.any(av<=0) or np.any(sp<=0):
        raise ValueError('require matching finite positive AV and SP arrays')
    if not 0<confidence<1:
        raise ValueError('confidence must be in (0,1)')
    bounds=quantile_groups(len(av),method)
    ratio=av/sp; median=np.median(ratio); proxy=.5*sp+.5*av/median
    order=np.argsort(proxy,kind='stable'); sorted_proxy=proxy[order]
    groups=np.split(ratio[order],bounds[1:-1]); med=np.array([np.median(g) for g in groups]); lo,hi=groups[0],groups[-1]
    estimate=100*(med[-1]-med[0])/median
    # Appendix E: normal approximation on log ratios, delta method to raw scale.
    se=np.sqrt(np.pi/2)*np.array([np.std(np.log(lo),ddof=1)/np.sqrt(len(lo)),np.std(np.log(hi),ddof=1)/np.sqrt(len(hi))])*med[[0,-1]]
    half=NormalDist().inv_cdf((1+confidence)/2)*np.linalg.norm(se)*100/median
    interval=[float(estimate-half),float(estimate+half)]
    outcome='outside_band_regressive' if interval[1]<-10 and estimate<-10 else 'outside_band_progressive' if interval[0]>10 and estimate>10 else 'not_rejected'
    ties=[int(i) for i in bounds[1:-1] if sorted_proxy[i-1]==sorted_proxy[i]]
    return dict(method=method,n=len(av),counts=np.diff(bounds).tolist(),median=float(median),group_medians=med.tolist(),vei_pct=float(estimate),approx_interval_pct=interval,point_within_band=bool(abs(estimate)<=10),illustrative_test_outcome=outcome,boundary_ties=ties)


if __name__=='__main__':
    assert np.diff(quantile_groups(54,'R6')).tolist()==[13,14,14,13]
    assert np.diff(quantile_groups(54,'R7')).tolist()==[14,13,13,14]
    for n in [20,21,50,51,301,500,501,778,4024]:
        for method in ['R6','R7']:
            bounds=quantile_groups(n,method)
            assert bounds[0]==0 and bounds[-1]==n and (np.diff(bounds)>=10).all()
    rng=np.random.default_rng(729); p=np.exp(rng.normal(12,.5,778)); a=p*np.exp(rng.normal(0,.2,778))
    for method in ['R6','R7']:
        x=vei(a,p,method); y=vei(2*a,p,method)
        assert np.isclose(x['vei_pct'],y['vei_pct']) and np.allclose(x['approx_interval_pct'],y['approx_interval_pct'])
        assert abs(vei(p,p,method)['vei_pct'])<1e-12
    print('Boundary and invariance tests passed.')
