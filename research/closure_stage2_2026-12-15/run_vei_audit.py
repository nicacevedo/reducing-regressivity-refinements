"""Private canonical input manifest: CSV columns cohort,config_id,pred_file,sha256,n.
Each parquet has row_id,y_true_log,y_pred_log. No paths or row IDs in aggregate output.
Must run after local authorized access and manifest construction; refuses unverified hashes.
"""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
import pandas as pd
from vei_approved import vei

def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for x in iter(lambda:f.read(1024*1024),b''):h.update(x)
    return h.hexdigest()
def run(manifest,output,expected_count=None):
    if Path(output).exists():raise FileExistsError("refuse to overwrite existing output")
    m=pd.read_csv(manifest,dtype={'config_id':str,'sha256':str}); req={'cohort','config_id','pred_file','sha256','n'}
    if not req<=set(m) or m.duplicated(['cohort','config_id']).any():raise ValueError('invalid manifest')
    if m.empty or (expected_count is not None and len(m)!=expected_count):raise ValueError('unexpected manifest count')
    out=[]; ref={}
    for item in m.itertuples():
        if sha(item.pred_file)!=item.sha256:raise ValueError('prediction hash mismatch')
        d=pd.read_parquet(item.pred_file,columns=['row_id','y_true_log','y_pred_log']);d=d.sort_values('row_id',kind='stable')
        if len(d)!=item.n or d.row_id.isna().any() or d.row_id.duplicated().any():raise ValueError('invalid row alignment')
        i=d.row_id.to_numpy(); y=d.y_true_log.to_numpy(float); f=d.y_pred_log.to_numpy(float)
        if item.cohort in ref:
            j,z=ref[item.cohort]
            if not np.array_equal(i,j) or not np.array_equal(y,z):raise ValueError('cross-candidate misalignment')
        else:ref[item.cohort]=(i.copy(),y.copy())
        p,a=np.exp(y),np.exp(f);r=a/p; med=np.median(r);proxy=.5*p+.5*a/med
        old_groups=np.array_split(np.argsort(proxy,kind='stable'),10);old=float(100*(np.median(r[old_groups[-1]])-np.median(r[old_groups[0]]))/med) if len(p)>=20 else None
        for method in ('R6','R7'):
            for tie in ('stable','ratio_ascending','ratio_descending'):
                v=vei(p,a,method=method,stable_id=i,tie=tie); row=dict(cohort=item.cohort,config_id=item.config_id,sha256=item.sha256,historical_array_split_point=old,**v)
                for k in ('counts','group_medians','group_cod','group_proxy_median'):
                    if k in row:row[k]=json.dumps(row[k])
                out.append(row)
    pd.DataFrame(out).to_csv(output,index=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('manifest');p.add_argument('output');p.add_argument('--expected-count',type=int);a=p.parse_args();
    if Path(a.output).exists():raise FileExistsError('refuse to overwrite existing output')
    run(a.manifest,a.output,a.expected_count)
