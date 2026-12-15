// Descriptive historical audit. node vei_acceptance.mjs /path/to/refinements
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {createHash} from 'node:crypto';
const specs=[
  {
    "path": "research/closure_stage2_execution_2026-12-15/level_slope_transfer.csv",
    "blob": "521e4c9b4a26a6e1e2cff0fe3e5495b5fd85fa51"
  },
  {
    "path": "research/closure_stage2_execution_2026-12-15/w01_vei_approved_audit.csv",
    "blob": "b48993d36a9e566586c6c089112b2ab730d2e4f1"
  }
];
function parse(c){let rows=[],v="",row=[],q=false;for(let i=0;i<c.length;i++){let ch=c[i];if(ch==='"'){if(q&&c[i+1]==='"'){v+='"';i++;}else q=!q;}else if(ch===","&&!q){row.push(v);v="";}else if((ch==="\n"||ch==="\r")&&!q){if(ch==="\r"&&c[i+1]==="\n")i++;row.push(v);v="";if(row.length>1||row[0])rows.push(row);row=[];}else v+=ch;}if(q)throw Error("unterminated CSV");if(row.length||v){row.push(v);rows.push(row);}let h=rows.shift();if(new Set(h).size!==h.length)throw Error("duplicate header");return rows.map(a=>{if(a.length!==h.length)throw Error("wrong fields");return Object.fromEntries(h.map((k,i)=>[k,a[i]]));});}
function audit(l,v){const ck=(x,m)=>{if(!x)throw Error(m)};const key=(x,e=x.evaluation)=>[e,x.root,x.family,x.config_id].join("|");ck(l.length===332&&new Set(l.map(x=>key(x))).size===332,"coverage");let out=[];for(const method of ["R7","R6"]){let vv=v.filter(x=>x.method===method&&x.tie==="stable");let map=new Map(vv.map(x=>[key(x,x.cohort),x]));ck(vv.length===336&&map.size===336,"VEI coverage");for(const e of ["heldout","forward_2025"]){let b=l.find(x=>x.evaluation===e&&x.family==="Direct"&&+x.rho===0),sb=l.find(x=>x.evaluation===e&&x.family==="Surrogate"&&+x.rho===0),bv=map.get(key(b)),sv=map.get(key(sb));const rm=(x,y)=>[+x.rmse,+x.sd_e,Math.hypot(+x.sd_e,+x.mean_e-Math.log(+y.median_ratio))];let br=rm(b,bv);ck(br.every((x,i)=>x>0&&Math.abs(x-rm(sb,sv)[i])<1e-12),"zero parity");for(const fam of ["Direct","Surrogate"]){let a=l.filter(x=>x.evaluation===e&&x.family===fam&&+x.rho>0).map(x=>{let y=map.get(key(x));ck(y&&+y.rho===+x.rho,"join");let point=+y.point,lo=+y.lo,hi=+y.hi;ck([point,lo,hi,...rm(x,y)].every(Number.isFinite)&&lo<=point&&point<=hi,"ordered finite");let status=Math.abs(point)<=10?"within_band":hi< -10?"outside_regressive":lo>10?"outside_progressive":"outside_point_interval_overlaps_band";ck(status===y.status,"decision parity");return {rho:+x.rho,config_id:x.config_id,point,lo,hi,status,rmse_change_pct:rm(x,y).map((z,i)=>100*(z/br[i]-1))}});ck(a.length===82&&new Set(a.map(x=>x.rho)).size===82,"grid");let z=a.filter(x=>Math.abs(x.point)<=10),w=a.filter(x=>x.lo<=10&&x.hi>=-10);const minima=arr=>[0,1,2].map(i=>{let b=arr.reduce((a,b)=>a.rmse_change_pct[i]<b.rmse_change_pct[i]?a:b);return {rho:b.rho,config_id:b.config_id,rmse_change_pct:b.rmse_change_pct[i],point:b.point,lo:b.lo,hi:b.hi,status:b.status}});out.push({method,cohort:e,family:fam,n:a.length,point_band:z.length,accepted:w.length,accepted_outside:w.length-z.length,point_min:minima(z),accept_min:minima(w)})}}}return {conventions:["native","mean_oracle","median_oracle"],groups:out};}
const root=process.argv[2]||'.';
console.log(JSON.stringify(audit(...specs.map(x=>{const b=readFileSync(resolve(root,x.path));const h=createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex');if(h!==x.blob)throw Error('source blob mismatch');return parse(b.toString('utf8'));})),null,2));
