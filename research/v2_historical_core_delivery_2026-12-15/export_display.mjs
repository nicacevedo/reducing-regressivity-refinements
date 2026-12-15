// Regenerate public aggregate displays; verify exact Git blobs before reading.
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {resolve} from 'node:path';
import {createHash} from 'node:crypto';
const specs=[
  {
    "path": "research/closure_stage2_execution_2026-12-15/level_slope_transfer.csv",
    "blob": "521e4c9b4a26a6e1e2cff0fe3e5495b5fd85fa51",
    "repo": 0
  },
  {
    "path": "research/closure_stage2_execution_2026-12-15/w01_vei_approved_audit.csv",
    "blob": "b48993d36a9e566586c6c089112b2ab730d2e4f1",
    "repo": 0
  },
  {
    "path": "analysis/p0_major_revision_validation/tables/matched_beta_ratio_profiles_price_bins.csv",
    "blob": "5bcbbd3988bbccaa21ec9324592bf0dd8b614cd4",
    "repo": 1
  }
];
function parse(c){let rows=[],v="",row=[],q=false;for(let i=0;i<c.length;i++){let ch=c[i];if(ch==='"'){if(q&&c[i+1]==='"'){v+='"';i++;}else q=!q;}else if(ch===","&&!q){row.push(v);v="";}else if((ch==="\n"||ch==="\r")&&!q){if(ch==="\r"&&c[i+1]==="\n")i++;row.push(v);v="";if(row.length>1||row[0])rows.push(row);row=[];}else v+=ch;}if(q)throw Error("unterminated CSV");if(row.length||v){row.push(v);rows.push(row);}let h=rows.shift();if(new Set(h).size!==h.length)throw Error("duplicate header");return rows.map(a=>{if(a.length!==h.length)throw Error("wrong fields");return Object.fromEntries(h.map((k,i)=>[k,a[i]]));});}
function analyze(level,vei,profiles){
 const ck=(x,m)=>{if(!x)throw Error(m)};
 const key=(x,e=x.evaluation)=>[e,x.root,x.family,x.config_id].join("|");
 const vs=vei.filter(x=>x.method==="R7"&&x.tie==="stable");
 const map=new Map(vs.map(x=>[key(x,x.cohort),x]));
 ck(level.length===332&&new Set(level.map(x=>key(x))).size===332&&vs.length===336&&map.size===336,"coverage");
 const paths=[],bins=[],summary=[];
 const ids=["1fb838f7d6bfda88","66c49831fa352361","40412032702e9593","C-posthoc-b=1.027315619576"];
 const names=["custom_zero","direct_1.677","surrogate_0.409","affine_1.027316"];
 for(const ev of ["heldout","forward_2025"]){
   const base=level.find(x=>x.evaluation===ev&&x.family==="Direct"&&+x.rho===0);
   const sb=level.find(x=>x.evaluation===ev&&x.family==="Surrogate"&&+x.rho===0);
   ck(base&&sb&&Math.abs(+base.rmse-+sb.rmse)<1e-12,"zero parity");
   for(const family of ["Direct","Surrogate"]){
    let a=level.filter(x=>x.evaluation===ev&&x.family===family).sort((a,b)=>+a.rho-+b.rho);
    ck(a.length===83&&new Set(a.map(x=>x.rho)).size===83&&+a[0].rho===0,"grid");
    let z=a.map((x,i)=>{let y=map.get(key(x));ck(y&&Math.abs(+x.rho-+y.rho)<1e-12,"join");let v={cohort:ev,family,strength_index:i,rho:+x.rho,config_id:x.config_id,relative_native_log_rmse_pct:100*(+x.rmse/+base.rmse-1),vei_pct:+y.point,lo90_pct:+y.lo,hi90_pct:+y.hi};ck(Object.values(v).filter(x=>typeof x==="number").every(Number.isFinite)&&v.lo90_pct<=v.vei_pct&&v.vei_pct<=v.hi90_pct,"finite ordered interval");return v;});
    paths.push(...z);
    let best=z.filter(x=>x.rho>0&&Math.abs(x.vei_pct)<=10).sort((a,b)=>a.relative_native_log_rmse_pct-b.relative_native_log_rmse_pct)[0];summary.push({cohort:ev,family,point_band_min:best});
   }
   let groups=ids.map(id=>profiles.filter(x=>x.evaluation===ev&&x.config_id===id).sort((a,b)=>+a.bin-+b.bin));
   ck(groups.every(g=>g.length===30),"profile coverage");
   ck(groups[0].reduce((n,x)=>n+ +x.n,0)===(ev==="heldout"?38290:26641),"bin counts");
   for(let i=0;i<30;i++){let p=groups[0][i];ck(groups.every(g=>+g[i].bin===i+1&&+g[i].n===+p.n&&Math.abs(+g[i].price_median-+p.price_median)<1e-6&&Math.abs(+g[i].price_min-+p.price_min)<1e-6&&Math.abs(+g[i].price_max-+p.price_max)<1e-6),"common bins");bins.push({cohort:ev,bin:i+1,n:+p.n,median_sale_price:+p.price_median,...Object.fromEntries(groups.map((g,j)=>[names[j],+g[i].median_ratio]))});}
 }
 return {paths,bins,summary};
}
const roots=process.argv.slice(2,4),output=process.argv[4];if(roots.length!==2||!output)throw Error("usage: node export_display.mjs REFINEMENTS ORIGINAL OUTPUT");
const inputs=specs.map(x=>{const b=readFileSync(resolve(roots[x.repo],x.path));const id=createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex');if(id!==x.blob)throw Error("source blob mismatch "+x.path);return parse(b.toString('utf8'));});
const out=analyze(...inputs);mkdirSync(output,{recursive:true});for(const [name,rows] of Object.entries({historical_paths:out.paths,matched_profiles:out.bins})){const k=Object.keys(rows[0]);writeFileSync(resolve(output,name+'.csv'),k.join(',')+'\n'+rows.map(x=>k.map(y=>x[y]).join(',')).join('\n')+'\n');}writeFileSync(resolve(output,'summary.json'),JSON.stringify(out.summary,null,2)+'\n');console.log('PASS',out.paths.length,out.bins.length);
