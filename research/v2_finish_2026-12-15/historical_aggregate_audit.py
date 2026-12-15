"""Read public aggregate tables only. No model fitting or selection.
Usage: python historical_aggregate_audit.py REPO_ROOT OUT_DIR (new directory)
All cohorts exposed. Operational *necessary* guards are not full R7 feasibility.
"""
import argparse,csv,json,math
from pathlib import Path

def run(root):
    root=Path(root); d=root/'research/closure_stage2_execution_2026-12-15'; old=root/'research/canonical_data_map_2026-12-14'
    def read(p):
        with p.open(newline='') as f: return list(csv.DictReader(f))
    lev=read(d/'level_slope_transfer.csv'); ve=[r for r in read(d/'w01_vei_approved_audit.csv') if r['method']=='R7' and r['tie']=='stable']; B={r['stage']:float(r['var_log_price']) for r in read(old/'v1_table6_recomputation_cohort_moments.csv')}
    def unique(rows,key):
        out={}
        for row in rows:
            k=key(row)
            if k in out: raise ValueError(f'duplicate key {k}')
            out[k]=row
        return out
    vi=unique(ve,lambda x:(x['cohort'],x['root'],x['config_id'])); li=unique(lev,lambda x:(x['evaluation'],x['root'],x['config_id']))
    if len(li)!=332 or len(vi)!=336: raise ValueError('unexpected historical coverage')
    rows=[];summary=[]
    for (ev,rt,cid),r in li.items():
        v=vi[ev,rt,cid]; fam=r['family']; rho=float(r['rho'])
        if fam!=v['family'] or rho!=float(v['rho']): raise ValueError('join mismatch')
        b=B[ev]; k=b*(1+float(r['beta_test'])); W=float(r['sd_e'])**2-b+2*k; A=k*k/W
        floor=b-A; spread=(k-A)**2/A; level=float(r['mean_e'])**2; mse=float(r['rmse'])**2
        if min(b,k,W,A)<=0 or abs(mse-floor-spread-level)>1e-12: raise ValueError('identity or nondegeneracy failure')
        rows.append(dict(cohort=ev,family=fam,rho=rho,config_id=cid,root=rt,mse=mse,rmse=float(r['rmse']),direction_floor=floor,spread_cost=spread,level_cost=level,corr2=A/b,vei=float(v['point']),median_ratio=float(v['median_ratio']),status=v['status']))
    for ev in sorted(B):
        base=[r for r in rows if r['cohort']==ev and r['family']=='Direct' and r['rho']==0]
        if len(base)!=1: raise ValueError('ambiguous baseline')
        base=base[0]['rmse']
        for fam in ('Direct','Surrogate'):
            a=[r for r in rows if r['cohort']==ev and r['family']==fam and r['rho']>0]; point=[r for r in a if abs(r['vei'])<=10]; accepted=[r for r in a if r['status'] in ('within_band','outside_point_interval_overlaps_band')]
            guard=lambda r:r['rmse']<=1.02*base and .9<=r['median_ratio']<=1.1
            f=[r for r in point if guard(r)]; ci=[r for r in accepted if guard(r)]; best=min(point,key=lambda r:r['rmse']) if point else None
            summary.append(dict(cohort=ev,family=fam,n=len(a),point_n=len(point),step6_n=len(accepted),point_budget_level_n=len(f),step6_budget_level_n=len(ci),strengths=sorted(r['rho'] for r in f),min_point_rmse_increase_pct=None if best is None else 100*(best['rmse']/base-1),min_point_rmse_rho=None if best is None else best['rho']))
    return rows,summary

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('repo');p.add_argument('out');a=p.parse_args(); rows,summary=run(a.repo); out=Path(a.out);out.mkdir(parents=True,exist_ok=False)
    with (out/'direction_path.csv').open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (out/'necessary_guards.json').write_text(json.dumps(summary,indent=2)+'\n'); print(json.dumps(summary,indent=2))
