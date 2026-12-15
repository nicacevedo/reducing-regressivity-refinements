"""Aggregate-only sensitivity calculation from v1 Appendix G Tables 22–23 (pp54–55).
Values transcribed from exact published PDF; slope reduction is absolute and corrected sign unavailable in table.
No latent noise estimate. No refitting. Rounded published inputs imply approximate outputs.
"""
import pandas as pd,pathlib
source=[('Wayne',.206,32.7,39.5,27.0),('Philadelphia',.308,26.5,26.1,25.1),('St. Louis County',.125,35.4,34.9,28.4),('Allegheny',.217,29.2,34.1,26.1),('Maricopa',.140,19.3,23.6,18.4),('King',.157,31.2,27.8,27.0),('Miami-Dade',.147,22.1,18.9,22.1),('Middlesex',.172,36.1,51.8,37.8),('Cook ATTOM reference',.184,19.9,22.5,20.8)]
rows=[]
for county,b,*red in source:
 for method,r in zip(['Direct','Surrogate','Post-hoc'],red):
  q=r/100;mag=b*(1-q);rows.append(dict(county=county,method=method,baseline_beta=-b,absolute_reduction_pct=r,corrected_beta_magnitude=mag,noise_share_break_even_if_negative_pct=100*(b+mag)/2,noise_share_break_even_if_positive_pct=100*(b-mag)/2,noise_share_no_progressivity_if_negative_pct=100*mag))
out=pd.DataFrame(rows);out.to_csv(pathlib.Path(__file__).parent/'published_latent_sensitivity.csv',index=False);print(out.round(3).to_string(index=False))
print(out[out.county!='Cook ATTOM reference'].groupby('method').agg({'noise_share_break_even_if_negative_pct':['min','median','max'],'noise_share_break_even_if_positive_pct':['min','median','max']}).round(2))
