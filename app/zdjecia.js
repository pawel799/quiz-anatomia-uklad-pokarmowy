// Test na zdjęciach: zdjęcia i ryciny z zajęć z zasłoniętymi podpisami; znacznik na zdjęciu, wpisujesz nazwę.
// Bez 3D – osobny moduł ładowany dopiero po otwarciu zakładki (jak fiszki).
import { checkAnswer, buildIndex } from './answer.js';

const $ = (s, r = document) => r.querySelector(s);
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const reduced = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

let D = null, index = null, root = null, active = false;
let sec = 'all', mode = 'quiz', count = '20';
let photo = null;                 // bieżące zdjęcie
let Q = [], qi = 0, score = 0, wrong = [], answered = false, results = {};
let view = { s: 1, tx: 0, ty: 0, fit: 1 };
let learnSel = -1, showNames = false;

const html = `
<div class="zd-wrap">
  <div class="zd-bar">
    <label class="zd-lab">Dział <select id="zdSec"></select></label>
    <div class="seg" id="zdMode"><button data-m="learn">Nauka</button><button data-m="quiz">Quiz losowy</button><button data-m="seq">Po kolei</button></div>
    <label class="zd-lab" id="zdCountL">Pytań <select id="zdCount"><option>10</option><option selected>20</option><option>40</option><option value="all">wszystkie</option></select></label>
    <button id="zdNew" class="primary">Nowy test</button>
  </div>
  <div class="zd-main">
    <div class="zd-view" id="zdView" tabindex="-1">
      <div class="zd-pan" id="zdPan"><img id="zdImg" alt="" draggable="false"><div id="zdMarks"></div></div>
      <div class="zd-cap" id="zdCap"></div>
      <div class="zd-zoom"><button id="zdIn" aria-label="Przybliż">+</button><button id="zdOut" aria-label="Oddal">−</button><button id="zdFit" aria-label="Całe zdjęcie" title="Całe zdjęcie">⤢</button></div>
    </div>
    <div class="zd-panel" id="zdPanel">
      <div id="zdQuiz">
        <div class="qhead"><span id="zdProg"></span><span id="zdScore"></span></div>
        <div class="bar"><div id="zdBar"></div></div>
        <div id="zdPrompt" class="zd-prompt"></div>
        <form id="zdForm" autocomplete="off">
          <input id="zdInput" type="text" placeholder="Wpisz nazwę struktury…" autocapitalize="off" autocorrect="off" spellcheck="false" enterkeyhint="go">
          <button type="submit" class="primary" id="zdCheck">Sprawdź</button>
        </form>
        <div id="zdFb" class="zd-fb"></div>
        <div class="row"><button id="zdNext" class="primary hidden">Dalej ➜</button><button id="zdSkip">Nie wiem – pokaż</button><button id="zdHint">Podpowiedź</button><button id="zdFocus">Przybliż znacznik</button></div>
      </div>
      <div id="zdLearn" class="hidden">
        <div class="zd-lnav"><button id="zdPrev" aria-label="Poprzednie zdjęcie">‹</button><span id="zdPhotoN"></span><button id="zdNextP" aria-label="Następne zdjęcie">›</button></div>
        <label class="fz-check"><input type="checkbox" id="zdNames"> pokaż nazwy na zdjęciu</label>
        <ol id="zdLegend" class="zd-legend"></ol>
      </div>
      <div id="zdSum" class="hidden"></div>
      <p class="zd-help">Przeciągnij, żeby przesunąć · kółko myszy lub dwa palce: zoom · dwuklik: przybliż. Podpisy na zdjęciach są zasłonięte.</p>
    </div>
  </div>
</div>`;

function photosOf(s) { return D.photos.filter(p => s === 'all' || p.section === s); }
function imgSrc(p) { const e = window.__EMBED && window.__EMBED.zdjecia_img; return (e && e[p.id]) || p.src; }

// ---------- widok: przesuwanie i zoom ----------
function vsize() { const r = $('#zdView', root).getBoundingClientRect(); return { w: r.width, h: r.height }; }
let lblRaf = 0, gesture = false;
function apply(anim) {
  const pan = $('#zdPan', root);
  pan.style.transition = anim && !reduced() ? 'transform .3s ease' : 'none';
  pan.style.transform = `translate(${view.tx}px,${view.ty}px) scale(${view.s})`;
  pan.style.setProperty('--inv', 1 / view.s);
  // etykiety układamy raz na klatkę (i dopiero po zakończeniu gestu), żeby pinch/przesuwanie było płynne
  if (photo && !gesture && !lblRaf) lblRaf = requestAnimationFrame(() => { lblRaf = 0; if (photo) placeLabels(); });
}
function clamp() {   // zdjęcie nie ucieka poza krawędzie widoku
  if (!photo) return;
  const { w, h } = vsize(), iw = photo.w * view.s, ih = photo.h * view.s;
  view.tx = iw <= w ? (w - iw) / 2 : Math.min(0, Math.max(w - iw, view.tx));
  view.ty = ih <= h ? (h - ih) / 2 : Math.min(0, Math.max(h - ih, view.ty));
}
function fit(anim) {
  if (!photo) return;
  const { w, h } = vsize(); view.fit = Math.min(w / photo.w, h / photo.h) * 0.98; view.s = view.fit;
  view.tx = (w - photo.w * view.s) / 2; view.ty = (h - photo.h * view.s) / 2; apply(anim);
}
const smax = () => view.fit * 8;
function zoomAt(f, cx, cy, anim) {
  const s = Math.max(view.fit, Math.min(smax(), view.s * f)); const k = s / view.s;
  view.tx = cx - (cx - view.tx) * k; view.ty = cy - (cy - view.ty) * k; view.s = s; clamp(); apply(anim);
}
function zoomTo(x, y, s) {   // x,y – ułamki szerokości/wysokości zdjęcia
  const { w, h } = vsize(); view.s = Math.max(view.fit, Math.min(smax(), s));
  view.tx = w / 2 - x * photo.w * view.s; view.ty = h / 2 - y * photo.h * view.s; clamp(); apply(true);
}
function toggleZoom(cx, cy) {   // dwuklik / podwójne stuknięcie: przybliż, a gdy już przybliżone – całe zdjęcie
  if (view.s > view.fit * 1.05) fit(true); else zoomAt(2.5, cx, cy, true);
}
function bindView() {
  const v = $('#zdView', root), P = new Map(); let last = null, moved = 0, pinch = null, tap = null, ptype = 'mouse';
  const rel = e => { const r = v.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; };
  const startPinch = () => {
    const [a, b] = [...P.values()];
    pinch = { d: Math.max(10, Math.hypot(a.x - b.x, a.y - b.y)), s: view.s, tx: view.tx, ty: view.ty, mx: (a.x + b.x) / 2, my: (a.y + b.y) / 2 };
  };
  v.addEventListener('pointerdown', e => {
    ptype = e.pointerType;
    if (e.target.closest('.zd-zoom')) return;
    if (e.pointerType !== 'mouse') e.preventDefault();
    try { v.setPointerCapture(e.pointerId); } catch (_) {}
    P.set(e.pointerId, rel(e)); if (P.size === 1) moved = 0;
    gesture = true;
    if (P.size === 2) startPinch();
    last = rel(e);
  });
  v.addEventListener('pointermove', e => {
    if (!P.has(e.pointerId)) return; const p = rel(e); P.set(e.pointerId, p);
    if (P.size >= 2 && pinch) {   // pinch: zoom wokół punktu między palcami + przesuwanie razem z palcami
      const [a, b] = [...P.values()], d = Math.hypot(a.x - b.x, a.y - b.y), mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2;
      const s = Math.max(view.fit, Math.min(smax(), pinch.s * d / pinch.d)), k = s / pinch.s;
      view.s = s; view.tx = mx - (pinch.mx - pinch.tx) * k; view.ty = my - (pinch.my - pinch.ty) * k;
      clamp(); apply(false); moved = 99; return;
    }
    if (!last) { last = p; return; }
    const dx = p.x - last.x, dy = p.y - last.y; last = p;
    moved += Math.abs(dx) + Math.abs(dy);
    if (view.s > view.fit * 1.001) { view.tx += dx; view.ty += dy; clamp(); apply(false); }
  });
  const up = e => {
    if (!P.has(e.pointerId)) return;
    const p = rel(e); P.delete(e.pointerId);
    if (P.size >= 2) startPinch(); else pinch = null;
    if (P.size === 1) last = [...P.values()][0];
    v.dataset.moved = moved > 6 ? '1' : '0';
    if (!P.size) {
      gesture = false; apply(false);
      // podwójne stuknięcie palcem (dblclick na dotyku bywa zawodny)
      if (e.type === 'pointerup' && e.pointerType !== 'mouse' && moved <= 6 && !e.target.closest('.zd-m')) {
        const t = performance.now();
        if (tap && t - tap.t < 320 && Math.hypot(p.x - tap.x, p.y - tap.y) < 30) { tap = null; toggleZoom(p.x, p.y); }
        else tap = { t, x: p.x, y: p.y };
      }
    }
  };
  v.addEventListener('pointerup', up); v.addEventListener('pointercancel', up);
  v.addEventListener('wheel', e => { e.preventDefault(); const r = v.getBoundingClientRect(); zoomAt(Math.exp(-e.deltaY * 0.0015), e.clientX - r.left, e.clientY - r.top, false); }, { passive: false });
  v.addEventListener('dblclick', e => { if (ptype !== 'mouse' || e.target.closest('.zd-zoom')) return; const r = v.getBoundingClientRect(); toggleZoom(e.clientX - r.left, e.clientY - r.top); });
  // Safari (iOS): bez tego gest dwoma palcami potrafi powiększać całą stronę
  ['gesturestart', 'gesturechange'].forEach(t => v.addEventListener(t, e => e.preventDefault(), { passive: false }));
  v.addEventListener('touchmove', e => { if (e.touches.length > 1) e.preventDefault(); }, { passive: false });
  $('#zdIn', root).onclick = () => { const { w, h } = vsize(); zoomAt(1.6, w / 2, h / 2, true); };
  $('#zdOut', root).onclick = () => { const { w, h } = vsize(); zoomAt(1 / 1.6, w / 2, h / 2, true); };
  $('#zdFit', root).onclick = () => fit(true);
  new ResizeObserver(() => { if (photo && active) { const keep = view.s <= view.fit * 1.001; if (keep) fit(false); else { clamp(); apply(false); } } }).observe(v);
}

// ---------- zdjęcie i znaczniki ----------
function setPhoto(p) {
  if (photo === p) return Promise.resolve();
  photo = p; const img = $('#zdImg', root), pan = $('#zdPan', root);
  pan.style.width = p.w + 'px'; pan.style.height = p.h + 'px';
  $('#zdCap', root).textContent = p.title;
  return new Promise(res => { img.onload = img.onerror = () => { res(); }; img.src = imgSrc(p); fit(false); });
}
function marks(list) {   // list: [{i, n, cls, label}]
  $('#zdMarks', root).innerHTML = list.map(m => {
    const it = photo.items[m.i];
    return `<button class="zd-m ${m.cls || ''}" data-i="${m.i}" style="left:${it.x * 100}%;top:${it.y * 100}%" aria-label="${m.n ? 'Znacznik ' + m.n : 'Znacznik'}">` +
      `<span class="zd-dot">${m.n || ''}</span>${m.label ? `<span class="zd-lbl">${esc(m.label)}</span>` : ''}</button>`;
  }).join('');
  $('#zdMarks', root).querySelectorAll('.zd-m').forEach(b => {
    b.onclick = e => { if ($('#zdView', root).dataset.moved === '1') return; e.stopPropagation(); onMark(+b.dataset.i); };
    // mysz nad znacznikiem: etykieta ukryta z powodu braku miejsca pojawia się na wierzchu
    b.onpointerenter = e => { if (e.pointerType === 'mouse') { b.classList.add('zd-hover'); placeLabels(); } };
    b.onpointerleave = e => { if (e.pointerType === 'mouse') { b.classList.remove('zd-hover'); placeLabels(); } };
  });
  placeLabels();
}
// Etykiety nazw: każda szuka wolnego miejsca wokół swojego znacznika (po prawej, lewej, nad, pod, ukośnie);
// gdy nie ma miejsca – etykieta chowa się i pojawia po stuknięciu / kliknięciu znacznika (albo najechaniu myszą).
const LPOS = [['r', 16, 0, 0, -50], ['l', -16, 0, -100, -50], ['b', 0, 16, -50, 0], ['t', 0, -16, -50, -100],
  ['rb', 14, 14, 0, 0], ['rt', 14, -14, 0, -100], ['lb', -14, 14, -100, 0], ['lt', -14, -14, -100, -100]];
function hit(a, b) { return a[0] < b[2] - 1 && a[2] > b[0] + 1 && a[1] < b[3] - 1 && a[3] > b[1] + 1; }
function placeLabels() {
  const all = [...$('#zdMarks', root).querySelectorAll('.zd-m')];
  const dots = all.map(b => { const r = b.querySelector('.zd-dot').getBoundingClientRect(), m = 4; return [r.left - m, r.top - m, r.right + m, r.bottom + m]; });
  const vr = $('#zdView', root).getBoundingClientRect(), cap = $('#zdCap', root).getBoundingClientRect();
  const vb = [vr.left + 2, Math.max(vr.top, cap.bottom) + 2, vr.right - 2, vr.bottom - 2];
  const inView = r => r[0] >= vb[0] && r[1] >= vb[1] && r[2] <= vb[2] && r[3] <= vb[3];
  const taken = [];
  // najpierw znacznik wybrany / bieżący / pod myszą, potem kolejność numerów
  const pri = b => (b.classList.contains('zd-hover') ? 0 : 2) + (b.classList.contains('cur') ? -1 : 0) + (b.classList.contains('sel') ? -1 : 0);
  const labelled = all.filter(b => b.querySelector('.zd-lbl')).sort((a, b) => pri(a) - pri(b));
  for (const b of labelled) {
    const lbl = b.querySelector('.zd-lbl'), dot = b.querySelector('.zd-dot').getBoundingClientRect();
    const cx = (dot.left + dot.right) / 2, cy = (dot.top + dot.bottom) / 2;
    lbl.classList.remove('zd-hide');
    let placed = null;
    for (const [k, dx, dy, tx, ty] of LPOS) {
      lbl.style.transform = `scale(var(--inv)) translate(${dx}px,${dy}px) translate(${tx}%,${ty}%)`;
      const r = lbl.getBoundingClientRect(), box = [r.left, r.top, r.right, r.bottom];
      const otherDots = dots.filter(d => !(d[0] <= cx && cx <= d[2] && d[1] <= cy && cy <= d[3]));
      if (inView(box) && !otherDots.some(d => hit(box, d)) && !taken.some(t => hit(box, t))) { placed = box; break; }
    }
    if (placed) taken.push(placed);
    else {
      lbl.style.transform = 'scale(var(--inv)) translate(16px,0) translate(0,-50%)';
      const must = b.classList.contains('sel') || b.classList.contains('zd-hover') || (mode !== 'learn' && b.classList.contains('cur'));
      lbl.classList.toggle('zd-hide', !must);
      if (must) { const r = lbl.getBoundingClientRect(); taken.push([r.left, r.top, r.right, r.bottom]); }
    }
  }
  for (const b of all) { if (!b.querySelector('.zd-lbl')) { b.classList.remove('zd-more'); continue; } b.classList.toggle('zd-more', b.querySelector('.zd-lbl').classList.contains('zd-hide')); }
}

// ---------- quiz ----------
function startQuiz() {
  const ps = photosOf(sec); results = {}; score = 0; wrong = []; qi = 0;
  if (mode === 'seq') Q = ps.flatMap(p => p.items.map((it, i) => ({ p, i })));
  else { Q = shuffle(ps.flatMap(p => p.items.map((it, i) => ({ p, i })))); if (count !== 'all') Q = Q.slice(0, +count); }
  show();
}
function retryWrong() { Q = wrong.map(w => w); wrong = []; score = 0; qi = 0; results = {}; if (mode !== 'seq') shuffle(Q); show(); }
function cur() { return Q[qi]; }
function key(q) { return q.p.id + ':' + q.i; }
function seqMarks() {
  const q = cur();
  return q.p.items.map((it, i) => {
    const r = results[q.p.id + ':' + i], inQ = Q.some(x => x.p === q.p && x.i === i);
    if (!inQ) return null;
    return { i, n: i + 1, cls: (i === q.i ? 'cur ' : '') + (r ? (r.ok ? 'ok' : 'bad') : ''), label: r ? q.p.items[i].name : '' };
  }).filter(Boolean);
}
async function show() {
  $('#zdSum', root).classList.add('hidden'); $('#zdQuiz', root).classList.remove('hidden'); $('#zdLearn', root).classList.add('hidden');
  if (!Q.length) { $('#zdPrompt', root).textContent = 'Brak znaczników w tym dziale.'; return; }
  const q = cur(); answered = false;
  const same = photo === q.p; await setPhoto(q.p); if (same && mode === 'quiz') fit(true);
  if (mode === 'seq') marks(seqMarks()); else marks([{ i: q.i, cls: 'cur' }]);
  $('#zdProg', root).textContent = mode === 'seq'
    ? `Znacznik ${qi + 1}/${Q.length} · zdjęcie ${photosOf(sec).indexOf(q.p) + 1}/${photosOf(sec).length}`
    : `Pytanie ${qi + 1}/${Q.length}`;
  $('#zdScore', root).textContent = `Wynik: ${score}`;
  $('#zdBar', root).style.width = (qi / Q.length * 100) + '%';
  $('#zdPrompt', root).innerHTML = mode === 'seq' ? `Co oznacza znacznik <b>${q.i + 1}</b>?` : 'Co wskazuje <b>migający znacznik</b>?';
  $('#zdFb', root).textContent = ''; $('#zdFb', root).className = 'zd-fb';
  const inp = $('#zdInput', root); inp.value = ''; inp.disabled = false; $('#zdCheck', root).disabled = false;
  $('#zdNext', root).classList.add('hidden'); $('#zdSkip', root).disabled = false; $('#zdHint', root).disabled = false; hintN = 0;
  if (!matchMedia('(pointer: coarse)').matches) inp.focus({ preventScroll: true });
}
let hintN = 0;
function hint() {
  const n = cur().p.items[cur().i].name; hintN = Math.min(n.length, hintN + 2);
  $('#zdFb', root).className = 'zd-fb mid'; $('#zdFb', root).textContent = `Podpowiedź: ${n.slice(0, hintN)}${hintN < n.length ? '…' : ''} (${n.length} znaków)`;
}
function finish(ok, text, html) {
  const q = cur(); answered = true; results[key(q)] = { ok }; if (ok) score++; else wrong.push(q);
  $('#zdFb', root).className = 'zd-fb ' + (ok ? 'ok' : 'bad'); $('#zdFb', root).innerHTML = html;
  $('#zdInput', root).disabled = true; $('#zdCheck', root).disabled = true; $('#zdSkip', root).disabled = true; $('#zdHint', root).disabled = true;
  $('#zdNext', root).classList.remove('hidden'); $('#zdNext', root).focus({ preventScroll: true });
  $('#zdScore', root).textContent = `Wynik: ${score}`;
  const name = q.p.items[q.i].name;
  if (mode === 'seq') marks(seqMarks()); else marks([{ i: q.i, cls: ok ? 'ok' : 'bad', label: name }]);
}
function submit(text) {
  if (answered || !Q.length) return;
  if (!text.trim()) { $('#zdFb', root).className = 'zd-fb mid'; $('#zdFb', root).textContent = 'Wpisz nazwę albo kliknij „Nie wiem”.'; return; }
  const q = cur(), name = q.p.items[q.i].name, r = checkAnswer(text, name, index);
  if (r.correct) finish(true, text, `Dobrze! <b>${esc(name)}</b>${r.note ? ` <small>(${esc(r.note)})</small>` : ''}`);
  else finish(false, text, `Nie. To jest: <b>${esc(name)}</b>${r.other ? `<br><small>Wpisana nazwa to inna struktura: ${esc(r.other)}</small>` : ''}`);
  return r;
}
function next() {
  if (!answered) return;
  if (qi + 1 >= Q.length) return summary();
  qi++; show();
}
function summary() {
  $('#zdBar', root).style.width = '100%';
  $('#zdQuiz', root).classList.add('hidden'); const s = $('#zdSum', root); s.classList.remove('hidden');
  const pct = Math.round(score / Q.length * 100);
  s.innerHTML = `<h3>Wynik: ${score}/${Q.length} (${pct}%)</h3>` +
    (wrong.length ? `<p>Do powtórki:</p><ul>${wrong.map(w => `<li>${esc(w.p.items[w.i].name)} <small>– ${esc(w.p.title)}</small></li>`).join('')}</ul>` : '<p>Bez błędów.</p>') +
    `<div class="row">${wrong.length ? '<button id="zdRetry" class="primary">Powtórz błędne</button>' : ''}<button id="zdAgain">Nowy test</button><button id="zdToLearn">Nauka</button></div>`;
  if (wrong.length) $('#zdRetry', root).onclick = retryWrong;
  $('#zdAgain', root).onclick = startQuiz; $('#zdToLearn', root).onclick = () => setMode('learn');
}

// ---------- nauka: wszystkie znaczniki z legendą ----------
let lp = 0;
async function learn() {
  $('#zdQuiz', root).classList.add('hidden'); $('#zdSum', root).classList.add('hidden'); $('#zdLearn', root).classList.remove('hidden');
  const ps = photosOf(sec); lp = Math.max(0, Math.min(ps.length - 1, lp)); const p = ps[lp];
  await setPhoto(p); learnMarks();
  $('#zdPhotoN', root).textContent = `Zdjęcie ${lp + 1}/${ps.length}`;
  $('#zdPrev', root).disabled = lp === 0; $('#zdNextP', root).disabled = lp >= ps.length - 1;
  $('#zdLegend', root).innerHTML = p.items.map((it, i) => `<li data-i="${i}" class="${i === learnSel ? 'sel' : ''}">${esc(it.name)}</li>`).join('');
  $('#zdLegend', root).querySelectorAll('li').forEach(li => li.onclick = () => onMark(+li.dataset.i, true));
}
function learnMarks() { marks(photo.items.map((it, i) => ({ i, n: i + 1, cls: i === learnSel ? 'cur sel' : '', label: (showNames || i === learnSel) ? it.name : '' }))); }
function onMark(i, zoom) {
  if (mode !== 'learn') return;
  learnSel = learnSel === i && !zoom ? -1 : i; learnMarks();
  $('#zdLegend', root).querySelectorAll('li').forEach(li => li.classList.toggle('sel', +li.dataset.i === learnSel));
  const li = $('#zdLegend', root).querySelector('li.sel'); if (li) li.scrollIntoView({ block: 'nearest' });
  if (zoom && learnSel >= 0) zoomTo(photo.items[i].x, photo.items[i].y, Math.max(view.s, view.fit * 2));
}

function setMode(m) {
  mode = m; $('#zdMode', root).querySelectorAll('button').forEach(b => b.classList.toggle('active', b.dataset.m === m));
  $('#zdCountL', root).classList.toggle('hidden', m !== 'quiz'); $('#zdNew', root).classList.toggle('hidden', m === 'learn');
  learnSel = -1; photo = null;
  if (m === 'learn') { lp = 0; learn(); } else startQuiz();
}
function setSec(s, fromHash) {
  sec = D.sections.some(x => x[0] === s) ? s : 'all'; $('#zdSec', root).value = sec;
  const h = '#zdjecia' + (sec === 'all' ? '' : '/' + sec);
  if (!fromHash && location.hash !== h) history.replaceState(null, '', h);
  setMode(mode);
}

export async function mount(container, s0) {
  root = container; root.innerHTML = html;
  D = window.__EMBED && window.__EMBED.zdjecia ? window.__EMBED.zdjecia : await (await fetch('data/zdjecia.json')).json();
  const names = new Map();
  for (const p of D.photos) for (const it of p.items) { const e = names.get(it.name) || { id: it.name, name: it.name, syn: [] }; e.syn = [...new Set([...e.syn, ...it.syn])]; names.set(it.name, e); }
  index = buildIndex([...names.values()]);
  const n = s => photosOf(s).reduce((a, p) => a + p.items.length, 0);
  $('#zdSec', root).innerHTML = `<option value="all">Wszystkie działy (${n('all')})</option>` +
    D.sections.filter(([id]) => photosOf(id).length).map(([id, t]) => `<option value="${id}">${esc(t)} (${n(id)})</option>`).join('');
  $('#zdSec', root).onchange = e => setSec(e.target.value);
  $('#zdMode', root).querySelectorAll('button').forEach(b => b.onclick = () => setMode(b.dataset.m));
  $('#zdCount', root).onchange = e => { count = e.target.value; if (mode === 'quiz') startQuiz(); };
  $('#zdNew', root).onclick = startQuiz;
  $('#zdForm', root).onsubmit = e => { e.preventDefault(); submit($('#zdInput', root).value); };
  $('#zdNext', root).onclick = next;
  $('#zdSkip', root).onclick = () => { if (!answered && Q.length) finish(false, '', `Odpowiedź: <b>${esc(cur().p.items[cur().i].name)}</b>`); };
  $('#zdHint', root).onclick = hint;
  $('#zdFocus', root).onclick = () => { const q = cur(); if (q) zoomTo(q.p.items[q.i].x, q.p.items[q.i].y, Math.max(view.s * 1.5, view.fit * 2.5)); };
  $('#zdPrev', root).onclick = () => { lp--; learnSel = -1; learn(); };
  $('#zdNextP', root).onclick = () => { lp++; learnSel = -1; learn(); };
  $('#zdNames', root).onchange = e => { showNames = e.target.checked; learnMarks(); };
  document.addEventListener('keydown', e => {
    if (!active) return;
    if (e.key === 'Enter' && answered && mode !== 'learn' && !$('#zdQuiz', root).classList.contains('hidden')) { e.preventDefault(); next(); }
    const tag = document.activeElement && document.activeElement.tagName;
    if (mode === 'learn' && tag !== 'INPUT' && tag !== 'SELECT') {
      if (e.key === 'ArrowRight' && lp < photosOf(sec).length - 1) { lp++; learnSel = -1; learn(); }
      if (e.key === 'ArrowLeft' && lp > 0) { lp--; learnSel = -1; learn(); }
    }
  });
  bindView(); active = true;
  sec = D.sections.some(x => x[0] === s0) ? s0 : 'all'; $('#zdSec', root).value = sec;
  setMode('quiz');
  return api;
}
export function setActive(v) { active = v; if (v && photo) requestAnimationFrame(() => fit(false)); }
export function route(s) { if (D && (s || 'all') !== sec) setSec(s || 'all', true); }
const api = {
  get data() { return D; }, get mode() { return mode; }, get sec() { return sec; }, get Q() { return Q; }, get qi() { return qi; },
  get score() { return score; }, get photo() { return photo; }, get view() { return { ...view }; }, get answered() { return answered; },
  current() { const q = cur(); return q ? { photo: q.p.id, i: q.i, name: q.p.items[q.i].name } : null; },
  submit, next, setMode, setSec, zoomAt, fit,
};
