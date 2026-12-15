// Local CLI for connector-side public reproduction. No data bundled.
import fs from 'node:fs';
import crypto from 'node:crypto';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const here=path.dirname(fileURLToPath(import.meta.url));
const sha=buf=>crypto.createHash('sha1').update('blob '+buf.length+'\0').update(buf).digest('hex');
const script=fs.readFileSync(path.join(here,'../real_data/benchmark.mjs'));
if(sha(script)!=='2d44957042a9a4fd53377149df6d2dd4d4829217')throw Error('unexpected archived script');
let src=script.toString('utf8').split('if(process.argv[2]')[0].replace(/^import .*;\s*$/gm,'');
const original='return {beta,rm,prb,vei,pm,corr,cod,m}';
if(!src.includes(original))throw Error('metric instrumentation mismatch');
src=src.replace(original,'let n=y.length,K=n<=50?2:n<=500?4:10,h6=j=>Math.floor((n+1)*j/K),h7=j=>Math.floor(1+(n-1)*j/K),v=h=>100*(med(ord.slice(h(K-1)).map(i=>r[i]))-med(ord.slice(0,h(1)).map(i=>r[i])))/m;return {beta,rm,prb,vei,pm,corr,cod,m,veiR6:v(h6),veiR7:v(h7)}');
const parse=String.raw`
let lines=raw.trim().split(/\r?\n/),hdr=lines[0].split(','),rows=lines.slice(1).map(l=>l.split(',').map(v=>v.replace(/^"|"$/g,'')));if(rows.some(r=>r.length!==hdr.length))throw Error('CSV width mismatch');
`;
const ames=String.raw`
let ar=rows.filter(r=>r[hdr.indexOf('Sale Condition')].trim()==='Normal'&&+r[hdr.indexOf('SalePrice')]>0),yr=r=>+r[hdr.indexOf('Yr Sold')],id=r=>r[hdr.indexOf('PID')],out=[];for(let test of [2008,2009,2010]){let tr=ar.filter(r=>yr(r)<test-1),va=ar.filter(r=>yr(r)===test-1),te=ar.filter(r=>yr(r)===test),trID=new Set(tr.map(id)),vaID=new Set(va.map(id));if(va.some(r=>trID.has(id(r)))||te.some(r=>trID.has(id(r))||vaID.has(id(r))))throw Error('Repeated property across partitions');out.push(benchmark('Ames '+test,tr,va,te,hdr,false))}return out;
`;
const king=String.raw`
const date=r=>r[1].slice(0,8);let eligible=rows.filter(r=>+r[2]>0&&+r[hdr.indexOf('sqft_living')]>0),alltr=eligible.filter(r=>date(r)<'20150101'),trID=new Set(alltr.map(r=>r[0])),va=eligible.filter(r=>date(r)>='20150101'&&date(r)<'20150301'&&!trID.has(r[0])),vaID=new Set(va.map(r=>r[0])),te=eligible.filter(r=>date(r)>='20150301'&&date(r)<'20150501'&&!trID.has(r[0])&&!vaID.has(r[0])),rand=rng(1931),tr=alltr.map((r,i)=>[rand(),i]).sort((a,b)=>a[0]-b[0]).slice(0,2500).map(a=>a[1]).sort((a,b)=>a-b).map(i=>alltr[i]);return {benchmark:benchmark('King 2015',tr,va,te,hdr,true),repeat:repeatAudit(rows,hdr)};
`;
const [a,k,out]=process.argv.slice(2);if(!a||!k||!out)throw Error('Usage: node rerun_public.mjs AmesHousing.csv kc_house_data.csv NEW_DIRECTORY');
const ab=fs.readFileSync(a),kb=fs.readFileSync(k);
if(sha(ab)!=='68c2eaaa7701bfc5254a47922f89a5a9a55e14a0'||sha(kb)!=='2abd61d2f7a5c8cbb5f793fa30d52cb8f7a8ecd1')throw Error('source snapshot hash mismatch');
fs.mkdirSync(out);
for(const [name,buf,body] of [['ames',ab,ames],['king',kb,king]]){
 const data=new Function('raw',src+parse+body)(buf.toString('utf8'));
 const obj={source_blob:sha(buf),script_blob:sha(script),engine:'local Node counterpart; legacy metrics retained; R6/R7 extreme group contrasts added',...(name==='ames'?{benchmarks:data}:data)};
 fs.writeFileSync(path.join(out,'public_'+name+'_rerun.json'),JSON.stringify(obj,null,2)+'\n');
}
