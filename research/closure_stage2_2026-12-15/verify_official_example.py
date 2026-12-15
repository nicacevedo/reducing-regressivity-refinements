"""Run on authorized local transcription of IAAO 2026 Table 10.1, not redistributed.
Input CSV columns assessed,price, in printed observation order. Reports aggregate validation only.
"""
import argparse,json
import pandas as pd
from vei_approved import vei
p=argparse.ArgumentParser();p.add_argument('csv');a=p.parse_args();d=pd.read_csv(a.csv)
assert len(d)==54
expected={'R6':(51.43,30.98,71.88),'R7':(48.53,29.52,67.54)}
for m,t in expected.items():
    r=vei(d.price,d.assessed,method=m);actual=tuple(r[k] for k in ('point','lo','hi'));assert max(abs(a-b) for a,b in zip(actual,t))<=.0051;assert r['status']=='outside_progressive';print(json.dumps(dict(method=m,actual=actual,expected=t,counts=r['counts'])))
