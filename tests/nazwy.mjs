import {normalize,checkAnswer,buildIndex} from '../app/answer.js';
import fs from 'fs';
const S=JSON.parse(fs.readFileSync('../app/data/structures.json'));
const I=buildIndex(S); let bad=0; const seen={};
for (const m of S){ for (const n of [m.name,...m.syn]){ const k=normalize(n); (seen[k]=seen[k]||new Set()).add(m.id);} }
for (const [k,v] of Object.entries(seen)) if (v.size>1) {bad++;console.log('DUP', k, [...v]);}
for (const m of S){ for (const n of [m.name,...m.syn]){ const r=checkAnswer(n,m.id,I); if(!r.correct){bad++;console.log('REJECT own', m.id, n, JSON.stringify(r));} } }
// cross-check only among structures in same group + random sample
for (const m of S){ for (const o of S){ if(o.id===m.id || (o.group!==m.group && Math.random()>0.15)) continue; const r=checkAnswer(o.name,m.id,I); if(r.correct){bad++;console.log('ACCEPT other', m.id,'<-',o.name);} } }
console.log('bad',bad,'structures',S.length);
