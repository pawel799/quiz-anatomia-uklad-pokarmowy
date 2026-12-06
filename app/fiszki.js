// Fiszki: baza pojęć z genetyki (200 haseł). Bez 3D – osobny moduł ładowany dopiero po otwarciu zakładki.
import { normalize, checkAnswer, buildIndex } from './answer.js';

const KEY = 'fiszki-genetyka-v1';
const $ = (s, r = document) => r.querySelector(s);
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const reduced = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const letterOf = t => t.trim()[0].toLocaleUpperCase('pl');

let H = [], byId = {}, index = null, root = null, active = false;
let st = null;               // zapisany stan
let flipped = false, busy = false, typed = null;

function defaults() { return { known: [], hard: [], dir: 'td', view: 'card', onlyHard: false, order: null, pos: 0, again: [] }; }
function load() { try { return Object.assign(defaults(), JSON.parse(localStorage.getItem(KEY)) || {}); } catch { return defaults(); } }
function save() { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch { /* tryb prywatny */ } }

// synonimy do trybu „Wpisz hasło”: bez nawiasu, sam nawias, warianty z ukośnikiem
function synonyms(t) {
  const out = new Set(); const m = t.match(/^(.*?)\s*\((.+)\)\s*$/);
  if (!m) return [];
  const base = m[1].trim(), par = m[2].trim(); out.add(base);
  const alts = par.includes('/') ? (() => { const [a, rest] = par.split('/'); const tail = rest.split(' '); return [a + ' ' + tail.slice(1).join(' '), rest]; })() : [par];
  for (const a of alts) {
    if (a.replace(/\s/g, '').length > 2) out.add(a.trim());
    const bw = base.split(' ');
    if (bw.length > 1 && !a.includes(' ') && a.length > 3) out.add(bw.slice(0, -1).join(' ') + ' ' + a);
  }
  return [...out];
}

function deckIds() {
  const base = st.order && st.order.length === H.length ? st.order : H.map(h => h.id);
  return st.onlyHard ? base.filter(id => st.hard.includes(id)) : base;
}
// kolejka sesji = talia + karty „Jeszcze nie” wstawione kilka pozycji dalej
let queue = [];
function rebuild(keepId) {
  queue = deckIds().slice();
  for (const a of st.again) if (a.at <= queue.length) queue.splice(a.at, 0, a.id);
  if (keepId != null) { const i = queue.indexOf(keepId); if (i >= 0) st.pos = i; }
  st.pos = Math.max(0, Math.min(st.pos, queue.length - 1));
}

const html = `
<div class="fz-wrap">
  <div class="fz-bar">
    <div class="seg" id="fzView"><button data-v="card">Fiszki</button><button data-v="type">Wpisz hasło</button><button data-v="list">Lista haseł</button></div>
    <div class="seg" id="fzDir"><button data-d="td">Termin → definicja</button><button data-d="dt">Definicja → termin</button></div>
    <label class="fz-check"><input type="checkbox" id="fzHard"> Tylko trudne <small id="fzHardN"></small></label>
  </div>
  <div class="fz-bar">
    <div class="fz-search"><input id="fzSearch" type="search" placeholder="Szukaj hasła…" autocomplete="off"><ul id="fzHits" class="hidden"></ul></div>
    <div id="fzLetters" class="fz-letters"></div>
  </div>
  <div id="fzMain">
    <div class="fz-prog"><span id="fzCount"></span><span id="fzKnown"></span></div>
    <div class="fz-track"><div id="fzFill"></div></div>
    <div id="fzEmpty" class="fz-empty hidden"></div>
    <div class="fz-stage" id="fzStage">
      <div class="fz-card" id="fzCard" tabindex="0" aria-live="polite">
        <div class="fz-inner">
          <div class="fz-face fz-front"><small id="fzFrontLbl"></small><div id="fzFront"></div><span class="fz-tip">kliknij lub spacja – odwróć</span></div>
          <div class="fz-face fz-back"><small id="fzBackLbl"></small><div id="fzBack"></div></div>
        </div>
      </div>
      <div class="fz-badge" id="fzBadge"></div>
    </div>
    <form id="fzType" class="fz-type hidden" autocomplete="off">
      <input id="fzInput" type="text" placeholder="Wpisz termin…" autocapitalize="off" autocorrect="off" spellcheck="false">
      <button type="submit" class="primary">Sprawdź</button><button type="button" id="fzReveal">Nie wiem</button>
      <div id="fzFb" class="fz-fb"></div>
    </form>
    <div class="fz-row">
      <button id="fzPrev" title="Strzałka w lewo">← Poprzednia</button>
      <button id="fzFlip" title="Spacja">Odwróć</button>
      <button id="fzNext" title="Strzałka w prawo">Następna →</button>
      <button id="fzShuffle">Tasuj</button>
    </div>
    <div class="fz-row">
      <button id="fzNo" class="fz-no" title="Klawisz 2">Jeszcze nie <kbd>2</kbd></button>
      <button id="fzYes" class="fz-yes" title="Klawisz 1">Umiem <kbd>1</kbd></button>
    </div>
    <div class="fz-row fz-small">
      <button id="fzOrder" class="small">Kolejność alfabetyczna</button>
      <button id="fzReset" class="small">Wyzeruj postęp</button>
    </div>
    <p class="fz-help">← / → poprzednia / następna · spacja odwraca · 1 umiem · 2 jeszcze nie · na telefonie: przesuń palcem w lewo / w prawo, stuknij kartę, aby odwrócić</p>
  </div>
  <div id="fzList" class="fz-list hidden"></div>
  <p class="fz-src">Źródło: „<span id="fzSrc"></span>” – <span id="fzTotal"></span> haseł.</p>
</div>`;

function cur() { return byId[queue[st.pos]]; }
function sides(h) { return st.dir === 'td' ? [['Termin', h.termin, true], ['Definicja', h.definicja, false]] : [['Definicja', h.definicja, false], ['Termin', h.termin, true]]; }
function fill(h) {
  const [f, b] = sides(h);
  $('#fzFrontLbl').textContent = f[0]; $('#fzFront').textContent = f[1]; $('#fzFront').className = f[2] ? 'fz-term' : 'fz-def';
  $('#fzBackLbl').textContent = b[0]; $('#fzBack').textContent = b[1]; $('#fzBack').className = b[2] ? 'fz-term' : 'fz-def';
  const k = st.known.includes(h.id), d = st.hard.includes(h.id);
  $('#fzBadge').textContent = k ? 'umiem' : d ? 'trudne' : ''; $('#fzBadge').className = 'fz-badge' + (k ? ' ok' : d ? ' no' : '');
}
function setFlip(v, animate = true) {
  flipped = v; const c = $('#fzCard');
  if (!animate) { c.classList.add('fz-noanim'); c.classList.toggle('flipped', v); void c.offsetWidth; c.classList.remove('fz-noanim'); }
  else c.classList.toggle('flipped', v);
}
function render() {
  document.querySelectorAll('#fzView button').forEach(b => b.classList.toggle('active', b.dataset.v === st.view));
  document.querySelectorAll('#fzDir button').forEach(b => b.classList.toggle('active', b.dataset.d === st.dir));
  $('#fzDir').classList.toggle('hidden', st.view !== 'card');
  $('#fzHard').checked = st.onlyHard; $('#fzHardN').textContent = `(${st.hard.length})`;
  $('#fzOrder').classList.toggle('hidden', !st.order);
  const list = st.view === 'list';
  $('#fzMain').classList.toggle('hidden', list); $('#fzList').classList.toggle('hidden', !list);
  if (list) return renderList();
  const n = queue.length, empty = !n;
  $('#fzEmpty').classList.toggle('hidden', !empty);
  $('#fzEmpty').textContent = st.onlyHard ? 'Brak trudnych kart – oznacz karty przyciskiem „Jeszcze nie” albo wyłącz „Tylko trudne”.' : 'Brak kart.';
  $('#fzStage').classList.toggle('hidden', empty);
  document.querySelectorAll('#fzMain .fz-row button').forEach(b => { if (b.id !== 'fzReset' && b.id !== 'fzOrder') b.disabled = empty; });
  const typing = st.view === 'type';
  $('#fzType').classList.toggle('hidden', !typing || empty);
  $('#fzFlip').classList.toggle('hidden', typing);
  $('#fzCount').textContent = empty ? '0 / 0' : `${st.pos + 1} / ${n}`;
  $('#fzKnown').textContent = `umiem: ${st.known.length} / ${H.length}`;
  $('#fzFill').style.width = (empty ? 0 : 100 * (st.pos + 1) / n) + '%';
  if (empty) return;
  if (typing) { // w trybie wpisywania: definicja na przodzie, termin z tyłu
    const h = cur();
    $('#fzFrontLbl').textContent = 'Definicja – wpisz termin'; $('#fzFront').textContent = h.definicja; $('#fzFront').className = 'fz-def';
    $('#fzBackLbl').textContent = 'Termin'; $('#fzBack').textContent = h.termin; $('#fzBack').className = 'fz-term';
  } else fill(cur());
}
function renderList() {
  const q = normalize($('#fzSearch').value), L = st.letter;
  const items = H.filter(h => (!L || letterOf(h.termin) === L) && (!q || normalize(h.termin + ' ' + h.definicja).includes(q)));
  $('#fzList').innerHTML = items.length ? '<dl>' + items.map(h => `<div class="fz-li${st.known.includes(h.id) ? ' ok' : st.hard.includes(h.id) ? ' no' : ''}" data-id="${h.id}"><dt>${esc(h.termin)}</dt><dd>${esc(h.definicja)}</dd></div>`).join('') + '</dl>' : '<p class="fz-empty">Brak haseł.</p>';
  $('#fzList').querySelectorAll('.fz-li').forEach(el => el.onclick = () => { st.view = 'card'; jumpTo(+el.dataset.id); });
}

// animacja przejścia: karta wyjeżdża w stronę ruchu, nowa wjeżdża z drugiej
function go(delta) {
  if (!queue.length || busy) return;
  const np = st.pos + delta;
  if (np < 0 || np >= queue.length) { bump(delta); return; }
  slide(delta, () => { st.pos = np; });
}
function slide(dir, change) {
  const c = $('#fzCard');
  const done = () => { change(); typed = null; $('#fzFb').textContent = ''; $('#fzFb').className = 'fz-fb'; $('#fzInput').value = ''; setFlip(false, false); render(); save(); };
  if (reduced()) { done(); return; }
  busy = true;
  c.style.transition = 'transform .16s ease-in, opacity .16s ease-in';
  c.style.transform = `translateX(${dir > 0 ? -60 : 60}px)`; c.style.opacity = '0';
  setTimeout(() => {
    done();
    c.style.transition = 'none'; c.style.transform = `translateX(${dir > 0 ? 60 : -60}px)`; void c.offsetWidth;
    c.style.transition = 'transform .2s ease-out, opacity .2s ease-out'; c.style.transform = ''; c.style.opacity = '';
    setTimeout(() => { c.style.transition = ''; busy = false; }, 210);
  }, 160);
}
function bump(dir) {
  if (reduced()) return; const c = $('#fzCard');
  c.animate([{ transform: 'translateX(0)' }, { transform: `translateX(${dir > 0 ? -10 : 10}px)` }, { transform: 'translateX(0)' }], { duration: 220 });
}
function flip() { if (queue.length && st.view === 'card') setFlip(!flipped); }
function mark(ok) {
  if (!queue.length || busy) return;
  const id = queue[st.pos];
  const k = new Set(st.known), d = new Set(st.hard);
  if (ok) { k.add(id); d.delete(id); } else { d.add(id); k.delete(id); }
  st.known = [...k]; st.hard = [...d];
  // „Jeszcze nie”: karta wraca za kilka kart w tej samej sesji
  if (!ok) { const at = Math.min(st.pos + 6, queue.length); queue.splice(at, 0, id); st.again.push({ id, at }); }
  if (st.pos >= queue.length - 1) { save(); render(); toast(ok ? 'Koniec talii – „Tasuj” zaczyna od nowa' : 'Oznaczono jako trudne'); return; }
  slide(1, () => { st.pos += 1; });
}
function shuffleDeck() {
  const ids = H.map(h => h.id);
  for (let i = ids.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [ids[i], ids[j]] = [ids[j], ids[i]]; }
  st.order = ids; st.again = []; st.pos = 0; rebuild(); slide(1, () => {}); toast('Potasowano');
}
function jumpTo(id) {
  if (!queue.includes(id)) { st.onlyHard = false; rebuild(); }
  st.pos = queue.indexOf(id); typed = null; setFlip(false, false); render(); save();
}
function jumpLetter(L) {
  if (st.view === 'list') { st.letter = st.letter === L ? null : L; renderLetters(); renderList(); return; }
  const i = queue.findIndex(id => letterOf(byId[id].termin) === L);
  if (i < 0) { toast(`Brak kart na literę ${L} w tej talii`); return; }
  const d = i >= st.pos ? 1 : -1; slide(d, () => { st.pos = i; });
}
function renderLetters() {
  const ls = [...new Set(H.map(h => letterOf(h.termin)))].sort((a, b) => a.localeCompare(b, 'pl'));
  $('#fzLetters').innerHTML = ls.map(l => `<button data-l="${l}" class="${st.view === 'list' && st.letter === l ? 'active' : ''}">${l}</button>`).join('');
  $('#fzLetters').querySelectorAll('button').forEach(b => b.onclick = () => jumpLetter(b.dataset.l));
}
function search() {
  const q = normalize($('#fzSearch').value), ul = $('#fzHits');
  if (st.view === 'list') { ul.classList.add('hidden'); renderList(); return; }
  if (!q) { ul.classList.add('hidden'); return; }
  const hits = H.filter(h => normalize(h.termin).includes(q)).concat(H.filter(h => !normalize(h.termin).includes(q) && normalize(h.definicja).includes(q))).slice(0, 8);
  ul.innerHTML = hits.length ? hits.map(h => `<li data-id="${h.id}">${esc(h.termin)}</li>`).join('') : '<li class="none">Brak wyników</li>';
  ul.classList.remove('hidden');
  ul.querySelectorAll('li[data-id]').forEach(li => li.onclick = () => { ul.classList.add('hidden'); $('#fzSearch').value = ''; jumpTo(+li.dataset.id); });
}
function checkTyped(e) {
  e && e.preventDefault();
  if (!queue.length) return;
  const h = cur(), fb = $('#fzFb');
  if (typed) { mark(typed.ok); return; }           // drugi Enter = dalej
  const v = $('#fzInput').value; if (!v.trim()) return;
  const r = checkAnswer(v, h.id, index);
  typed = { ok: r.correct };
  setFlip(true);
  fb.className = 'fz-fb ' + (r.correct ? 'ok' : 'no');
  fb.textContent = r.correct ? (r.exact ? 'Dobrze!' : `Dobrze (${r.note || 'drobna różnica'}) – poprawnie: ${h.termin}`) : `Źle. Poprawnie: ${h.termin}` + (r.other ? ` (wpisano: ${byId[r.other].termin})` : '');
  fb.textContent += ' · Enter – dalej';
}
function reveal() { if (!queue.length) return; typed = { ok: false }; setFlip(true); $('#fzFb').className = 'fz-fb no'; $('#fzFb').textContent = `Poprawnie: ${cur().termin} · Enter – dalej`; }
let resetArmed = null;
function reset() {
  const b = $('#fzReset');
  if (!resetArmed) { b.textContent = 'Na pewno? Kliknij ponownie'; resetArmed = setTimeout(() => { resetArmed = null; b.textContent = 'Wyzeruj postęp'; }, 3000); return; }
  clearTimeout(resetArmed); resetArmed = null; b.textContent = 'Wyzeruj postęp';
  const v = st.view, d = st.dir; st = defaults(); st.view = v; st.dir = d; rebuild(); setFlip(false, false); render(); save(); toast('Postęp wyzerowany');
}
function toast(t) { const el = $('#fzToast'); el.textContent = t; el.classList.remove('hidden'); clearTimeout(toast.t); toast.t = setTimeout(() => el.classList.add('hidden'), 1600); }

function keys(e) {
  if (!active) return;
  const inInput = e.target && ['INPUT', 'TEXTAREA', 'SELECT'].includes(e.target.tagName) && e.target.type !== 'checkbox';
  if (inInput) { if (e.key === 'Escape') e.target.blur(); return; }
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  if (st.view === 'list') return;
  if (e.key === 'ArrowRight') { e.preventDefault(); go(1); }
  else if (e.key === 'ArrowLeft') { e.preventDefault(); go(-1); }
  else if (e.key === ' ' || e.key === 'Spacebar') { e.preventDefault(); if (st.view === 'card') flip(); }
  else if (e.key === '1') { e.preventDefault(); mark(true); }
  else if (e.key === '2') { e.preventDefault(); mark(false); }
  else if (e.key === 'Enter' && st.view === 'type' && typed) { e.preventDefault(); mark(typed.ok); }
}
function swipe(el) {
  let x0 = null, y0 = 0, t0 = 0, moved = false;
  el.addEventListener('pointerdown', e => { x0 = e.clientX; y0 = e.clientY; t0 = Date.now(); moved = false; });
  el.addEventListener('pointermove', e => {
    if (x0 == null || busy) return; const dx = e.clientX - x0;
    if (Math.abs(dx) > 8 && Math.abs(dx) > Math.abs(e.clientY - y0)) { moved = true; if (!reduced()) el.style.transform = `translateX(${dx * 0.6}px) rotate(${dx * 0.02}deg)`; }
  });
  const end = e => {
    if (x0 == null) return; const dx = e.clientX - x0; x0 = null; el.style.transform = '';
    if (moved && Math.abs(dx) > 50) go(dx < 0 ? 1 : -1);
    else if (!moved && Date.now() - t0 < 500) flip();
  };
  el.addEventListener('pointerup', end);
  el.addEventListener('pointercancel', () => { x0 = null; el.style.transform = ''; });
}

export async function mount(container) {
  if (root) return api;
  const data = window.__EMBED && window.__EMBED.genetyka ? window.__EMBED.genetyka : await (await fetch('data/genetyka.json')).json();
  H = data.hasla; byId = Object.fromEntries(H.map(h => [h.id, h]));
  index = buildIndex(H.map(h => ({ id: h.id, name: h.termin, syn: synonyms(h.termin) })));
  root = container; root.innerHTML = html + '<div id="fzToast" class="toast hidden"></div>';
  $('#fzSrc').textContent = data.zrodlo; $('#fzTotal').textContent = H.length;
  st = load(); st.known = st.known.filter(id => byId[id]); st.hard = st.hard.filter(id => byId[id]); st.again = (st.again || []).filter(a => byId[a.id]);
  rebuild(); renderLetters();
  document.querySelectorAll('#fzView button').forEach(b => b.onclick = () => { st.view = b.dataset.v; st.letter = null; typed = null; $('#fzFb').textContent = ''; $('#fzInput').value = ''; setFlip(false, false); renderLetters(); render(); save(); if (st.view === 'type') $('#fzInput').focus(); });
  document.querySelectorAll('#fzDir button').forEach(b => b.onclick = () => { st.dir = b.dataset.d; setFlip(false, false); render(); save(); });
  $('#fzHard').onchange = () => { st.onlyHard = $('#fzHard').checked; st.pos = 0; st.again = []; rebuild(); setFlip(false, false); render(); save(); };
  $('#fzPrev').onclick = () => go(-1); $('#fzNext').onclick = () => go(1); $('#fzFlip').onclick = flip;
  $('#fzShuffle').onclick = shuffleDeck; $('#fzYes').onclick = () => mark(true); $('#fzNo').onclick = () => mark(false);
  $('#fzOrder').onclick = () => { const id = queue[st.pos]; st.order = null; st.again = []; rebuild(id); render(); save(); toast('Kolejność alfabetyczna'); };
  $('#fzReset').onclick = reset;
  $('#fzType').onsubmit = checkTyped; $('#fzReveal').onclick = reveal;
  $('#fzSearch').oninput = search;
  $('#fzSearch').onkeydown = e => { if (e.key === 'Enter') { e.preventDefault(); const li = $('#fzHits li[data-id]'); if (li) li.click(); } };
  document.addEventListener('click', e => { if (!e.target.closest('.fz-search')) $('#fzHits').classList.add('hidden'); });
  document.addEventListener('keydown', keys);
  swipe($('#fzCard'));
  render();
  return api;
}
export function setActive(v) { active = v; }
const api = {
  get state() { return st; }, get queue() { return queue; }, get pos() { return st.pos; }, get flipped() { return flipped; }, get current() { return cur(); },
  get count() { return H.length; }, get busy() { return busy; }, synonyms, checkTyped,
};
export { api };
