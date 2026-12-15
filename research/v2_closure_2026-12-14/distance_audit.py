"""Independent O(n log n) biased univariate distance correlation (unit exponent).
Matches the v1 estimator definition, not an unbiased U-statistic. NumPy + optional
Numba; pure Python fallback. No data access or writes. Validate against dcor pinned
historical version and small O(n^2) direct sums before the canonical run.
"""
import numpy as np
try:
    from numba import njit
except ImportError:
    def njit(f):return f


def _row_sums(x):
    order=np.argsort(x,kind='stable'); s=x[order]; n=len(s)
    pref=np.cumsum(s)-s; i=np.arange(n,dtype=float)
    result=np.empty(n); result[order]=2*i*s-n*s-2*pref+s.sum()
    return result


@njit
def _pair_product_sorted(xs,ys,ranks,levels):
    """Sum over i>j in ascending x order of (xi-xj)|yi-yj|.
    Four prefix aggregates indexed by y rank: count, x, y, xy.
    """
    bit=np.zeros((levels+1,4)); total=np.zeros(4); out=0.
    for i in range(len(xs)):
        x=xs[i]; y=ys[i]; k=ranks[i]+1; j=k
        lo=np.zeros(4)
        while j>0:
            lo+=bit[j];j-=j&-j
        hi=total-lo
        out+=x*y*lo[0]-x*lo[2]-y*lo[1]+lo[3]
        out+=-x*y*hi[0]+x*hi[2]+y*hi[1]-hi[3]
        v=np.array([1.,x,y,x*y]); total+=v; j=k
        while j<=levels:
            bit[j]+=v;j+=j&-j
    return 2*out


def _dcov2(x,y):
    n=len(x); o=np.argsort(x,kind='stable'); _,r=np.unique(y,return_inverse=True)
    p=_pair_product_sorted(x[o],y[o],r[o],int(r.max()+1))
    a,b=_row_sums(x),_row_sums(y)
    return p/n**2-2*np.dot(a,b)/n**3+a.mean()*b.mean()/n**2


def distance_correlation(x,y):
    x,y=np.asarray(x,float),np.asarray(y,float)
    if x.ndim!=1 or y.shape!=x.shape or len(x)<2 or not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError('finite paired univariate arrays required')
    sx,sy=x.std(),y.std()
    if sx==0 or sy==0:return 0.
    x,y=(x-x.mean())/sx,(y-y.mean())/sy
    xx,yy,xy=_dcov2(x,x),_dcov2(y,y),_dcov2(x,y)
    if min(xx,yy)<=0:raise ArithmeticError('nonpositive nonconstant distance variance')
    v=xy/np.sqrt(xx*yy)
    if not -1e-10<=v<=1+1e-10:raise ArithmeticError('unexpected numerical distance correlation')
    return float(np.sqrt(np.clip(v,0,1)))


def direct_reference(x,y):
    x,y=np.asarray(x,float),np.asarray(y,float)
    def center(v):
        d=np.abs(v[:,None]-v);return d-d.mean(0)[None,:]-d.mean(1)[:,None]+d.mean()
    a,b=center(x),center(y);den=np.sqrt(np.mean(a*a)*np.mean(b*b))
    return float(np.sqrt(max(0.,np.mean(a*b)/den))) if den>0 else 0.
