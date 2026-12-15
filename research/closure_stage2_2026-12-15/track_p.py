"""Small fail-closed helpers for the local Track P runner (not a trainer)."""
import numpy as np
import hashlib
from datetime import date

def chronological_masks(dates,cutoffs):
    """Five blocks T,C,M,V,E, half-open [start,end); six ISO dates fixed before labels."""
    if len(cutoffs)!=6: raise ValueError('six boundaries required')
    b=np.array([np.datetime64(date.fromisoformat(x),'D') for x in cutoffs]); d=np.asarray(dates,dtype='datetime64[D]')
    if d.ndim!=1 or np.isnat(d).any() or np.any(b[1:]<=b[:-1]): raise ValueError('invalid dates/boundaries')
    masks={k:(d>=l)&(d<r) for k,l,r in zip('TCMVE',b[:-1],b[1:])}
    if any(not x.any() for x in masks.values()): raise ValueError('empty block')
    return masks

def alignment_digest(stable_ids,dates,y):
    """Private canonical ordering digest; compare against independently rebuilt source.
    Hash not proof of correct mapping unless anchor is independently verified.
    """
    ids=np.asarray(stable_ids); d=np.asarray(dates,dtype='datetime64[D]'); y=np.asarray(y,dtype='<f8')
    if ids.ndim!=1 or d.shape!=ids.shape or y.shape!=ids.shape or np.isnat(d).any() or not np.isfinite(y).all() or len(np.unique(ids))!=len(ids): raise ValueError('nonunique or invalid sale records')
    h=hashlib.sha256()
    for i,t,z in zip(ids,d,y):
        key=str(i).encode('utf8'); h.update(len(key).to_bytes(8,'little'));h.update(key);h.update(np.asarray(t.astype('int64'),dtype='<i8').tobytes());h.update(np.asarray(z,dtype='<f8').tobytes())
    return h.hexdigest()

def match(y,s,target_beta):
    y,s=np.asarray(y,float),np.asarray(s,float)
    if y.ndim!=1 or s.shape!=y.shape or not np.isfinite(y).all() or not np.isfinite(s).all() or not np.isfinite(target_beta): raise ValueError('invalid arrays')
    B=np.var(y); k=np.mean((s-s.mean())*(y-y.mean())); target=(1+target_beta)*B
    if min(B,k,target)<=0: raise ValueError('nonpositive variance/covariance/target; fallback required')
    b=target/k; a=y.mean()-b*s.mean()
    return float(a),float(b)

def select_mechanism(rows,*,affine_rmse,target_beta,transfer_tolerance,rmse_budget=.02):
    """Only V scores from maps frozen on M; no E values accepted in caller contract.
    Returns policy, qualifying candidates, fallback status; no rematching on V.
    """
    if affine_rmse<=0 or transfer_tolerance<0 or rmse_budget<0 or not np.isfinite([affine_rmse,target_beta,transfer_tolerance,rmse_budget]).all(): raise ValueError('invalid selection parameters')
    ids=[r['id'] for r in rows]
    if len(set(ids))!=len(ids): raise ValueError('duplicate candidates')
    ok=[r for r in rows if np.isfinite([r['rmse'],r['beta']]).all() and r['rmse']>=0 and r['rmse']<=affine_rmse*(1+rmse_budget) and abs(r['beta']-target_beta)<=transfer_tolerance]
    if not ok: return dict(selected='affine',fallback=True,eligible=[])
    best=min(ok,key=lambda r:(r['rmse'],abs(r['beta']-target_beta),str(r['id'])))
    return dict(selected=best['id'],fallback=False,eligible=[r['id'] for r in ok])
