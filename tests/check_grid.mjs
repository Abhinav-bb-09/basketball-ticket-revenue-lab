// Run from repo root after build.py and dashboard/tableau/extracts.py. No external modules.
import fs from 'node:fs';
import vm from 'node:vm';
import { createInterface } from 'node:readline';
import assert from 'node:assert/strict';
const html=fs.readFileSync('outputs/Ticketing_Lab.html','utf8');
const source=html.slice(html.indexOf('function compare('),html.indexOf('rows.forEach('));
const compare=vm.runInNewContext(source+';compare');
const lines=fs.readFileSync('outputs/section_replay.csv','utf8').trim().split(/\r?\n/);
const cols=lines.shift().split(',');
const cases=new Map(lines.map(line=>{
  const values=line.split(',');
  const r=Object.fromEntries(cols.map((c,i)=>[c,Number(values[i])]));
  return [r.game_id+'-'+r.section,r]
}));
const input=createInterface({input:fs.createReadStream('outputs/tableau/offers.csv'),crlfDelay:Infinity});
let n=0,prev='',pick,seen=new Set();
for await (const line of input) {
 if(line.startsWith('game_id')) continue;
 const [g,s,d,r,a,ask,cost,gross,remaining,need,orders,net,gain,down,up,policy,chosen]=line.split(',');
 const id=[g,s,d,r].join('-');
 if(prev!==id){
  if(prev) assert.equal(seen.size,3);
  pick=compare(cases.get(g+'-'+s),+d,+r);
  prev=id;seen.clear();
 }
 assert(!seen.has(a));seen.add(a);
 const v=pick.q.find(x=>x.action===a);
 for(const [left,right] of [[ask,v.ask],[need,v.need],[orders,v.orders],[net,v.net],[gain,v.base],[down,v.low],[up,v.high]]){
   if(Math.abs(+left-right)>1e-5 || !Number.isFinite(+left-right)) throw Error(id+' '+a+' '+left+' '+right)
 }
 assert.equal(chosen,String(pick.best.action===a),id);
 assert.equal(policy,v.reason!=='Eligible'?v.reason:v.low<0?'Downside':'Allowed',id);
 n++;
}
assert.equal(n,672*3*21*41);
console.log(n,'pricing rows agree across browser logic and Tableau CSV');
