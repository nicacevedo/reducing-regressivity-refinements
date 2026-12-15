export function audit(csv) {
  const lines=csv.trim().split(/\r?\n/);
  if(lines.shift()!=="evaluation,config,township,n,rmse,sd_e,median_ratio,COD,PRD,PRB") throw Error("schema");
  const rows=lines.map(s=>{const [cohort,config,township,n,rmse,sd,median,COD,PRD,PRB]=s.split(",");
    const r={cohort,config,township,n:+n,rmse:+rmse,median:+median,COD:+COD,PRB:+PRB};
    if(![r.n,r.rmse,r.median,r.COD,r.PRB].every(Number.isFinite))throw Error("nonfinite");
    return r;});
  if(new Set(rows.map(r=>JSON.stringify([r.cohort,r.config,r.township]))).size!==rows.length)throw Error("duplicate");
  const out=[];
  for(const cohort of [...new Set(rows.map(r=>r.cohort))]){
    const all=rows.filter(r=>r.cohort===cohort&&r.n>=100);
    const base=new Map(all.filter(r=>r.config==="custom-zero").map(r=>[r.township,r]));
    for(const config of [...new Set(all.map(r=>r.config))].filter(c=>c!=="custom-zero")){
      const pairs=all.filter(r=>r.config===config).map(r=>[r,base.get(r.township)]);
      if(pairs.length!==base.size||pairs.some(([a,b])=>!b||a.n!==b.n))throw Error("bad pairing");
      const count=fn=>pairs.filter(([a,b])=>fn(a,b)).length;
      const prb=(a,b)=>Math.abs(a.PRB)<Math.abs(b.PRB),cod=(a,b)=>a.COD<=b.COD,rmse=(a,b)=>a.rmse<=b.rmse;
      out.push({cohort,config,n:pairs.length,prb_improved:count(prb),prb_and_cod:count((a,b)=>prb(a,b)&&cod(a,b)),prb_and_rmse:count((a,b)=>prb(a,b)&&rmse(a,b)),all_three:count((a,b)=>prb(a,b)&&cod(a,b)&&rmse(a,b)),prb_improved_with_cod_up:count((a,b)=>prb(a,b)&&a.COD>b.COD),joint_local_research_guards:count((a,b)=>Math.abs(a.PRB)<=.05&&a.COD<=b.COD+1&&a.rmse<=1.02*b.rmse&&a.median>=.9&&a.median<=1.1)});
    }
  }
  return out;
}

import {readFileSync} from "node:fs";
import {pathToFileURL} from "node:url";
if(process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href) console.log(JSON.stringify(audit(readFileSync(process.argv[2],"utf8")),null,2));
