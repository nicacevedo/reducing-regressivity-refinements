// Public aggregate arithmetic only. No fits, no restricted arrays.
// Run from any directory: node audit.mjs /path/to/refinements > result.json
// Inputs are pinned in README.md; use a clean checkout of the stated commit.
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
const paths=[
  "research/closure_stage2_execution_2026-12-15/level_slope_transfer.csv",
  "research/closure_stage2_execution_2026-12-15/w01_vei_approved_audit.csv",
  "research/closure_stage2_execution_2026-12-15/shape_polarization.csv",
  "research/canonical_data_map_2026-12-14/v1_table6_recomputation.csv"
];
function parseCSV(c){
 const rows=[];let row=[],v="",quoted=false;
 for(let i=0;i<c.length;i++){let ch=c[i];if(ch==='"'){if(quoted&&c[i+1]==='"'){v+='"';i++;}else quoted=!quoted;}else if(ch===","&&!quoted){row.push(v);v="";}else if((ch==="\n"||ch==="\r")&&!quoted){if(ch==="\r"&&c[i+1]==="\n")i++;row.push(v);if(row.length>1||row[0]!=="")rows.push(row);row=[];v="";}else v+=ch;}
 if(quoted)throw Error("unterminated quote");if(v!==""||row.length){row.push(v);rows.push(row);}
 const k=rows.shift();if(!k||new Set(k).size!==k.length)throw Error("invalid header");return rows.map(a=>{if(a.length!==k.length)throw Error("wrong number of fields");return Object.fromEntries(k.map((x,i)=>[x,a[i]]))});
}
function analyze(lev,vei,shape,t6){
const ck=(x,m)=>{if(!x)throw Error(m)};
const key=(x,ev=x.evaluation)=>[ev,x.root,x.family,x.config_id].join("|");
const lookup=new Map();for(const v of vei.filter(x=>x.method==="R7"&&x.tie==="stable")){let k=key(v,v.cohort);ck(!lookup.has(k),"duplicate VEI key");lookup.set(k,v);}
ck(lev.length===332&&lookup.size===336&&new Set(lev.map(x=>key(x))).size===332,"path/VEI coverage");
let joined=lev.map(x=>{const v=lookup.get(key(x));ck(v&&Math.abs(+x.rho-+v.rho)<1e-12,"unmatched/mismatched key");const d=+x.mean_e,s=+x.sd_e,m=+v.median_ratio;ck([d,s,m,+x.rmse,+v.point].every(Number.isFinite)&&m>0&&s>0&&Math.abs((+x.rmse)**2-s*s-d*d)<1e-12,"risk identity");return {...x,vei:+v.point,median:m,native:+x.rmse,center:s,median_oracle:Math.hypot(s,d-Math.log(m)),centered_median:m*Math.exp(-d)}}); 
const results=[],selected=[],interaction=[];
for(const ev of ["heldout","forward_2025"]){let b=joined.find(x=>x.evaluation===ev&&x.family==="Direct"&&+x.rho===0);let sb=joined.find(x=>x.evaluation===ev&&x.family==="Surrogate"&&+x.rho===0);ck(b&&sb&&Math.abs(b.native-sb.native)<1e-12&&Math.abs(b.center-sb.center)<1e-12&&Math.abs(b.median-sb.median)<1e-12,"zero parity");
for(const fam of ["Direct","Surrogate"]){let a=joined.filter(x=>x.evaluation===ev&&x.family===fam&&+x.rho>0);ck(a.length===82&&new Set(a.map(x=>x.rho)).size===82,"path coverage");let eligible=a.filter(x=>Math.abs(x.vei)<=10);let shapeRows=shape.filter(x=>x.evaluation===ev&&x.family===fam&&+x.rho>0);ck(shapeRows.length===82&&new Set(shapeRows.map(keySafe)).size===82,"shape coverage");
function keySafe(x){return key(x)}
const it=shapeRows.map(x=>+x.cross_term/+x.G0_affine_preserving);ck(it.every(Number.isFinite),"shape terms");interaction.push({evaluation:ev,family:fam,n:it.length,positive:it.filter(x=>x>0).length,negative:it.filter(x=>x<0).length,zero:it.filter(x=>x===0).length,min:Math.min(...it),max:Math.max(...it)});
for(const convention of ["native","center","median_oracle"]){const med=x=>convention==="native"?x.median:convention==="center"?x.centered_median:1;const pct=x=>100*(x[convention]/b[convention]-1);const ok=eligible.filter(x=>pct(x)<=2&&med(x)>=.9&&med(x)<=1.1);const best=eligible.reduce((u,v)=>pct(u)<pct(v)?u:v);
results.push({evaluation:ev,family:fam,convention,n_positive:a.length,n_vei_point:eligible.length,n_three_guards:ok.length,best_rho:+best.rho,best_vei:best.vei,best_relative_rmse_pct:pct(best),best_median:med(best),eligible_rhos:ok.map(x=>+x.rho).sort((a,b)=>a-b)});}
for(const rho of fam==="Direct"?[1.6768329368110082,2.2229964825261943]:[.4094915062380425,.954095476349994]){const x=a.find(x=>Math.abs(+x.rho-rho)<1e-12);const row=t6.find(t=>t.stage===ev&&Math.abs(+t.rho_exact-rho)<1e-12&&t.metric==="PRB");const br=t6.find(t=>t.stage===ev&&+t.rho_exact===0&&t.metric==="PRB");const rm=t6.find(t=>t.stage===ev&&Math.abs(+t.rho_exact-rho)<1e-12&&t.metric==="RMSE_log");ck(x&&row&&br&&rm&&Math.abs(+rm.recomputed-x.native)<1e-12,"selected row");selected.push({evaluation:ev,family:fam,rho,prb_reduction_pct:100*(1-Math.abs(+row.recomputed/+br.recomputed)),native_relative_rmse_pct:100*(x.native/b.native-1),center_relative_rmse_pct:100*(x.center/b.center-1),median_oracle_relative_rmse_pct:100*(x.median_oracle/b.median_oracle-1),change_mean_squared:(+x.mean_e)**2-(+b.mean_e)**2,change_centered_mse:x.center**2-b.center**2,vei:x.vei});}
}}
ck(results.length===12&&selected.length===8,"result coverage");
return {results,selected,interaction};}
const root=process.argv[2]||'.';
console.log(JSON.stringify(analyze(...paths.map(p=>parseCSV(readFileSync(resolve(root,p),'utf8')))),null,2));
