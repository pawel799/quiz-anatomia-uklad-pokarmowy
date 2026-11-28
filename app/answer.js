// Sprawdzanie odpowiedzi: tylko polskie nazwy (z synonimami), odporne na wielkość liter,
// brak polskich znaków, nadmiarowe spacje/łączniki, kolejność słów i drobne literówki.
export function normalize(s) {
  return String(s).toLowerCase().replace(/ł/g, 'l').normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .replace(/[-–—_.,;:()\/'"!?]+/g, ' ').replace(/\s+/g, ' ').trim()
    .replace(/\b(prawa|prawe)\b/g, 'prawy').replace(/\b(lewa|lewe)\b/g, 'lewy')
    .replace(/\b(gorna|gorne)\b/g, 'gorny').replace(/\b(dolna|dolne)\b/g, 'dolny');
}
const SIDE = /\b(prawy|prawa|prawe|prawego|prawej|lewy|lewa|lewe|lewego|lewej)\b/g;
const FILLER = /\b(miesien|m)\b/g;   // "mięsień" / "m." opcjonalne
function variants(name) {
  const n = normalize(name); const out = new Set([n]);
  const noSide = n.replace(SIDE, ' ').replace(/\s+/g, ' ').trim();
  if (noSide !== n) out.add(noSide + ' §noside');
  for (const v of [...out]) { const f = v.replace(FILLER, ' ').replace(/\s+/g, ' ').trim(); if (f !== v) out.add(f); }
  return [...out];
}
export function lev(a, b) {
  // odległość Damerau-Levenshteina (OSA): wstawienie, usunięcie, zamiana, przestawienie sąsiednich liter
  if (a === b) return 0; const m = a.length, n = b.length; if (!m) return n; if (!n) return m;
  let pp = new Array(n + 1).fill(0), p = Array.from({ length: n + 1 }, (_, j) => j), c = new Array(n + 1);
  for (let i = 1; i <= m; i++) {
    c[0] = i;
    for (let j = 1; j <= n; j++) {
      const cost = a[i - 1] === b[j - 1] ? 0 : 1;
      c[j] = Math.min(p[j] + 1, c[j - 1] + 1, p[j - 1] + cost);
      if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) c[j] = Math.min(c[j], pp[j - 2] + 1);
    }
    [pp, p, c] = [p, c, pp];
  }
  return p[n];
}
const sortTok = s => s.split(' ').sort().join(' ');
function dist(ans, v) { return Math.min(lev(ans, v), lev(sortTok(ans), sortTok(v))); }
export function allowed(len) { return len <= 4 ? 0 : len <= 8 ? 1 : len <= 16 ? 2 : len <= 26 ? 3 : 4; }

function mk(names) {
  const vs = new Set();
  for (const nm of names) for (const v of variants(nm)) vs.add(v);
  return [...vs].map(v => ({ text: v.replace(' §noside', ''), noside: v.endsWith('§noside') }));
}
export function buildIndex(S) {
  return S.map(m => ({ id: m.id, variants: mk([m.name, ...m.syn]), parents: (m.parents || []).map(p => ({ name: p, variants: mk([p]) })) }));
}

export function checkAnswer(text, targetId, index) {
  const a = normalize(text).replace(FILLER, ' ').replace(/\s+/g, ' ').trim();
  const aFull = normalize(text);
  // strona w odpowiedzi jest opcjonalna (np. „mięsień czworoboczny lewy”) – dopasowanie bez strony kosztuje 0.5,
  // więc struktury różniące się stroną (więzadło trójkątne prawe/lewe) nadal się rozróżniają
  const aNs = a.replace(SIDE, ' ').replace(/\s+/g, ' ').trim();
  if (!a) return { correct: false };
  let best = Infinity, bestIds = [], tgt = { d: Infinity, v: null };
  for (const e of index) {
    let dmin = Infinity, vmin = null;
    for (const v of e.variants) {
      let d = Math.min(dist(a, v.text), dist(aFull, v.text));
      if (aNs !== a && aNs) d = Math.min(d, dist(aNs, v.text) + 0.5);
      if (d < dmin) { dmin = d; vmin = v; }
    }
    if (dmin < best) { best = dmin; bestIds = [e.id]; } else if (dmin === best) bestIds.push(e.id);
    if (e.id === targetId) tgt = { d: dmin, v: vmin };
  }
  const exact = tgt.d < 1 && !tgt.v.noside;
  if (tgt.v && tgt.d <= allowed(tgt.v.text.length) && bestIds.includes(targetId)) {
    const note = tgt.v.noside ? 'pamiętaj o stronie' : (tgt.d >= 1 ? 'drobna literówka' : '');
    return { correct: true, exact, note };
  }
  // nazwa nadrzędna (np. „mięsień trójgłowy ramienia” dla jego głowy) – zaliczamy z dopiskiem
  const te = index.find(e => e.id === targetId);
  for (const p of (te && te.parents) || []) {
    let dp = Infinity;
    for (const v of p.variants) dp = Math.min(dp, dist(a, v.text), dist(aFull, v.text), aNs !== a && aNs ? dist(aNs, v.text) + 0.5 : Infinity);
    if (dp <= allowed(normalize(p.name).length) && dp <= best) return { correct: true, exact: false, note: 'to nazwa ogólna – zapamiętaj dokładną', parent: p.name };
  }
  const other = bestIds.find(id => id !== targetId);
  const otherOk = other && best <= allowed(a.length);
  return { correct: false, other: otherOk ? other : null };
}
