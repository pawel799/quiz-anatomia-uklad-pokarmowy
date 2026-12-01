// Test nazw: każda struktura przyjmuje własną nazwę i synonimy, nie przyjmuje nazw innych struktur; nazwy nadrzędne działają.
import { normalize, checkAnswer, buildIndex } from '../app/answer.js';
import fs from 'fs';
let bad = 0;
const ALL = ['pokarmowy', 'watroba', 'trzustka', 'jama', 'sciana', 'pierscien', 'grzbiet', 'miesniowy'];
for (const f of (process.argv.length > 2 ? process.argv.slice(2) : ALL)) {
  const S = JSON.parse(fs.readFileSync(new URL(`../app/data/${f}.json`, import.meta.url)));
  const I = buildIndex(S); const seen = {};
  for (const m of S) for (const n of [m.name, ...m.syn]) { const k = normalize(n); (seen[k] = seen[k] || new Set()).add(m.id); }
  for (const [k, v] of Object.entries(seen)) if (v.size > 1) { bad++; console.log(f, 'DUPLIKAT', k, [...v]); }
  const names = new Set(Object.keys(seen));
  for (const m of S) for (const p of m.parents || []) if (names.has(normalize(p)) && ![m.name, ...m.syn].some(n => normalize(n) === normalize(p))) console.log(f, 'uwaga: nazwa nadrzędna = nazwa innej struktury', p, m.id);
  for (const m of S) {
    for (const n of [m.name, ...m.syn]) { const r = checkAnswer(n, m.id, I); if (!r.correct) { bad++; console.log(f, 'ODRZUCA własną', m.id, n, JSON.stringify(r)); } }
    for (const p of m.parents || []) { const r = checkAnswer(p, m.id, I); if (!r.correct) { bad++; console.log(f, 'ODRZUCA nadrzędną', m.id, p); } }
  }
  for (const m of S) for (const o of S) {
    if (o.id === m.id) continue;
    const r = checkAnswer(o.name, m.id, I);
    if (r.correct && !(m.parents || []).some(p => normalize(p) === normalize(o.name))) { bad++; console.log(f, 'PRZYJMUJE cudzą', m.id, '<-', o.name, JSON.stringify(r)); }
  }
  console.log(f, 'struktur', S.length);
}
console.log('bad', bad);
