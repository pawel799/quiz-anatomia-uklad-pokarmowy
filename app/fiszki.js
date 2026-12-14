// Fiszki: baza pojęć z genetyki (200 haseł). Bez 3D – osobny moduł ładowany dopiero po otwarciu zakładki.
import { normalize, checkAnswer, buildIndex } from './answer.js';

const KEY = 'fiszki-genetyka-v1';
const $ = (s, r = document) => r.querySelector(s);
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const reduced = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const letterOf = t => t.trim()[0].toLocaleUpperCase('pl');

let H = [], byId = {}, index = null, root = null, active = false;
let KATS = [], DAYS = [];   // kategorie i dni nauki z data/genetyka.json
let st = null;               // zapisany stan
let flipped = false, busy = false, typed = null;

function defaults() { return { known: [], hard: [], dir: 'td', view: 'card', onlyHard: false, order: null, pos: 0, again: [], simple: true, typeDir: 'dt', tm: {}, posm: {}, day: 0, kat: '', fpos: {} }; }
// postęp osobno dla każdego trybu: fiszki (known/hard) oraz dwa tryby wpisywania (tm.dt, tm.td)
function modeKey() { return st.view === 'type' ? 'type_' + st.typeDir : st.view; }
function K() {
  if (st.view !== 'type') return st;
  const t = st.tm[st.typeDir] || (st.tm[st.typeDir] = { known: [], hard: [], tries: 0, good: 0 });
  return t;
}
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

// filtr dnia / kategorii
function inFilter(id) { const h = byId[id]; return h && (!st.day || h.dzien === st.day) && (!st.kat || h.kat === st.kat); }
function fkey() { return (st.day || 0) + '|' + (st.kat || ''); }
function deckIds() {
  let base;
  if (st.order && st.order.length === H.length) base = st.order;
  else if (st.day || st.kat) {   // w obrębie dnia: kolejność kategorii (od podstaw), w kategorii alfabetycznie
    const ko = Object.fromEntries(KATS.map((k, i) => [k.id, i]));
    base = H.slice().sort((a, b) => ko[a.kat] - ko[b.kat] || a.termin.localeCompare(b.termin, 'pl')).map(h => h.id);
  } else base = H.map(h => h.id);
  base = base.filter(inFilter);
  return st.onlyHard ? base.filter(id => K().hard.includes(id)) : base;
}
function filterLabel() {
  const parts = [];
  if (st.day) parts.push('Dzień ' + st.day);
  if (st.kat) parts.push((KATS.find(k => k.id === st.kat) || {}).nazwa || '');
  return parts.join(' · ');
}
function setFilter(day, kat) {
  st.fpos = st.fpos || {}; st.fpos[modeKey() + '|' + fkey()] = st.pos;
  st.day = day; if (kat && day && (KATS.find(k => k.id === kat) || {}).dzien !== day) kat = '';
  st.kat = kat; st.again = []; st.letter = null;
  rebuild(); st.pos = st.fpos[modeKey() + '|' + fkey()] || 0; rebuild();
  clearTyped(); setFlip(false, false); renderLetters(); render(); save();
}
function renderFilters() {
  const db = $('#fzDay');
  if (!db.children.length) {
    db.innerHTML = `<button data-day="0">Wszystkie <small>${H.length}</small></button>` + [1, 2, 3, 4].map(d => `<button data-day="${d}">Dzień ${d} <small>${H.filter(h => h.dzien === d).length}</small></button>`).join('');
    db.querySelectorAll('button').forEach(b => b.onclick = () => setFilter(+b.dataset.day, st.kat));
  }
  db.querySelectorAll('button').forEach(b => b.classList.toggle('active', +b.dataset.day === (st.day || 0)));
  const ks = $('#fzKat');
  const avail = KATS.filter(k => !st.day || k.dzien === st.day);
  const sig = avail.map(k => k.id).join(',');
  if (ks.dataset.sig !== sig) {
    ks.innerHTML = `<option value="">Wszystkie kategorie (${avail.reduce((n, k) => n + H.filter(h => h.kat === k.id).length, 0)})</option>` +
      avail.map(k => `<option value="${k.id}">${st.day ? '' : 'D' + k.dzien + ' · '}${esc(k.nazwa)} (${H.filter(h => h.kat === k.id).length})</option>`).join('');
    ks.dataset.sig = sig;
  }
  ks.value = st.kat || '';
  // postęp „Umiem” w każdym dniu (w bieżącym trybie)
  const kn = new Set(K().known), hd = new Set(K().hard);
  $('#fzDays').innerHTML = [1, 2, 3, 4].map(d => {
    const ids = H.filter(h => h.dzien === d), k = ids.filter(h => kn.has(h.id)).length, nh = ids.filter(h => hd.has(h.id)).length;
    return `<button class="fz-day${st.day === d ? ' active' : ''}" data-day="${d}" title="Ucz się: Dzień ${d}"><span>Dzień ${d}</span> <b>umiem ${k} / ${ids.length}</b><small>jeszcze nie ${nh}</small><i style="width:${Math.round(100 * k / ids.length)}%"></i></button>`;
  }).join('');
  $('#fzDays').querySelectorAll('button').forEach(b => b.onclick = () => setFilter(st.day === +b.dataset.day ? 0 : +b.dataset.day, st.kat));
}
// kolejka sesji = talia + karty „Jeszcze nie” wstawione kilka pozycji dalej
let queue = [];
function rebuild(keepId) {
  queue = deckIds().slice();
  st.rep = {};
  const rp = st.rep = st.rep || {};
  for (const a of st.again) {
    // powtórka tylko wtedy, gdy karta jest nadal w talii i nadal oznaczona „Jeszcze nie” (bez duplikatów dalej w kolejce)
    if (!a || !byId[a.id] || !queue.includes(a.id) || !K().hard.includes(a.id)) continue;
    if (queue.slice(Math.max(0, a.at)).includes(a.id) && a.at > 0) continue;
    rp[a.at] = (rp[a.at] || 0) + 1;
    queue.splice(Math.min(a.at, queue.length), 0, a.id);
  }
  if (keepId != null) { const i = queue.indexOf(keepId); if (i >= 0) st.pos = i; }
  st.pos = Math.max(0, Math.min(st.pos, queue.length - 1));
}

const html = `
<div class="fz-wrap">
  <div class="fz-bar">
    <div class="seg" id="fzView"><button data-v="card">Fiszki</button><button data-v="type">Wpisz hasło</button><button data-v="list">Lista haseł</button></div>
    <div class="seg" id="fzDir"><button data-d="td">Termin → definicja</button><button data-d="dt">Definicja → termin</button></div>
    <div class="seg hidden" id="fzTDir"><button data-t="dt">Definicja → pojęcie</button><button data-t="td">Pojęcie → definicja</button></div>
    <label class="fz-check"><input type="checkbox" id="fzSimple"> Prościej</label>
    <label class="fz-check"><input type="checkbox" id="fzHard"> Tylko trudne <small id="fzHardN"></small></label>
  </div>
  <div class="fz-bar fz-filters">
    <span class="fz-flbl">Dzień:</span><div class="seg" id="fzDay"></div>
    <label class="fz-flbl" for="fzKat">Kategoria:</label><select id="fzKat"></select>
  </div>
  <div id="fzDays" class="fz-days" aria-label="Postęp w dniach nauki (umiem)"></div>
  <div class="fz-bar">
    <div class="fz-search"><input id="fzSearch" type="search" placeholder="Szukaj hasła…" autocomplete="off"><ul id="fzHits" class="hidden"></ul></div>
    <div id="fzLetters" class="fz-letters"></div>
  </div>
  <div id="fzMain">
    <div id="fzScope" class="fz-scope"></div>
    <div class="fz-prog"><span id="fzCount"></span><span id="fzKnown"></span></div>
    <div class="fz-track"><div id="fzFill"></div></div>
    <div id="fzEmpty" class="fz-empty hidden"></div>
    <div class="fz-stage" id="fzStage">
      <div class="fz-card" id="fzCard" tabindex="0" aria-live="polite">
        <div class="fz-inner">
          <div class="fz-face fz-front"><small id="fzFrontLbl"></small><em id="fzFrontKat" class="fz-kat"></em><div id="fzFront"></div><div id="fzSimpleF" class="fz-simple"></div><span class="fz-tip">kliknij lub spacja – odwróć</span></div>
          <div class="fz-face fz-back"><small id="fzBackLbl"></small><em id="fzBackKat" class="fz-kat"></em><div id="fzBack"></div><div id="fzSimpleB" class="fz-simple"></div></div>
        </div>
      </div>
      <div class="fz-badge" id="fzBadge"></div>
    </div>
    <form id="fzType" class="fz-type hidden" autocomplete="off">
      <input id="fzInput" type="text" placeholder="Wpisz termin…" autocapitalize="off" autocorrect="off" spellcheck="false">
      <textarea id="fzArea" class="hidden" rows="3" placeholder="Wpisz definicję własnymi słowami… (Ctrl+Enter – sprawdź)" spellcheck="false"></textarea>
      <button type="submit" class="primary">Sprawdź</button><button type="button" id="fzReveal">Nie wiem</button>
      <div id="fzFb" class="fz-fb"></div>
      <div id="fzModel" class="fz-model hidden"></div>
      <div id="fzOverride" class="fz-override hidden"><button type="button" id="fzPass" class="fz-yes">Zaliczam</button><button type="button" id="fzFail" class="fz-no">Nie zaliczam</button></div>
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
// ile powtórek „Jeszcze nie” wstawiono przed pozycją i (do licznika „karta X / N”)
function repsBefore(i) { const rp = st.rep || {}; let c = 0; for (const k in rp) if (+k <= i) c += rp[k]; return c; }
function sides(h) { return st.dir === 'td' ? [['Termin', h.termin, true], ['Definicja', h.definicja, false]] : [['Definicja', h.definicja, false], ['Termin', h.termin, true]]; }
function simpleHTML(h) { return h.prosto ? `<span class="fz-slbl">Prościej:</span> ${esc(h.prosto)}` : ''; }
function setSimple(el, h, on) { el.innerHTML = on && st.simple ? simpleHTML(h) : ''; el.classList.toggle('hidden', !(on && st.simple && h.prosto)); }
function fill(h) {
  const [f, b] = sides(h);
  $('#fzFrontLbl').textContent = f[0]; $('#fzFront').textContent = f[1]; $('#fzFront').className = f[2] ? 'fz-term' : 'fz-def';
  $('#fzBackLbl').textContent = b[0]; $('#fzBack').textContent = b[1]; $('#fzBack').className = b[2] ? 'fz-term' : 'fz-def';
  setSimple($('#fzSimpleF'), h, !f[2]); setSimple($('#fzSimpleB'), h, !b[2]);
  const kt = h.kategoria ? `Dzień ${h.dzien} · ${h.kategoria}` : '';
  $('#fzFrontKat').textContent = kt; $('#fzBackKat').textContent = kt;
  const k = K().known.includes(h.id), d = K().hard.includes(h.id);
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
  $('#fzTDir').classList.toggle('hidden', st.view !== 'type');
  document.querySelectorAll('#fzTDir button').forEach(b => b.classList.toggle('active', b.dataset.t === st.typeDir));
  $('#fzSimple').checked = st.simple;
  $('#fzHard').checked = st.onlyHard; $('#fzHardN').textContent = `(${H.filter(h => inFilter(h.id) && K().hard.includes(h.id)).length})`;
  $('#fzOrder').classList.toggle('hidden', !st.order);
  const list = st.view === 'list';
  $('#fzMain').classList.toggle('hidden', list); $('#fzList').classList.toggle('hidden', !list);
  if (list) return renderList();
  const empty = !queue.length, fl = filterLabel();
  const n = deckIds().length;                                   // liczba kart w talii (bez powtórek „Jeszcze nie”)
  const shown = Math.min(n, Math.max(0, st.pos - repsBefore(st.pos)) + 1);
  $('#fzEmpty').classList.toggle('hidden', !empty);
  $('#fzEmpty').textContent = st.onlyHard ? (fl ? `Brak trudnych kart w wyborze „${fl}” – wyłącz „Tylko trudne” albo zmień dzień / kategorię.` : 'Brak trudnych kart – oznacz karty przyciskiem „Jeszcze nie” albo wyłącz „Tylko trudne”.') : 'Brak kart.';
  $('#fzStage').classList.toggle('hidden', empty);
  document.querySelectorAll('#fzMain .fz-row button').forEach(b => { if (b.id !== 'fzReset' && b.id !== 'fzOrder') b.disabled = empty; });
  const typing = st.view === 'type';
  $('#fzType').classList.toggle('hidden', !typing || empty);
  $('#fzFlip').classList.toggle('hidden', typing);
  const isRep = !empty && queue.slice(0, st.pos).includes(queue[st.pos]);
  $('#fzCount').textContent = empty ? '0 / 0' : `${shown} / ${n}` + (isRep ? ' · powtórka' : '');
  const dn = deckIds().length, kn = dn % 10, kh = dn % 100;
  $('#fzScope').textContent = fl ? `${fl} · ${dn} ${dn === 1 ? 'karta' : (kn >= 2 && kn <= 4 && (kh < 12 || kh > 14)) ? 'karty' : 'kart'}` : '';
  renderFilters();
  const kk = K();
  const sel = H.filter(h => inFilter(h.id)), N = sel.length;
  const nK = sel.filter(h => kk.known.includes(h.id)).length, nH = sel.filter(h => kk.hard.includes(h.id)).length;
  const where = fl ? ` (${fl})` : '';
  $('#fzKnown').textContent = st.view === 'type'
    ? `${st.typeDir === 'dt' ? 'Definicja → pojęcie' : 'Pojęcie → definicja'}: zaliczone ${nK} / ${N}${where} · jeszcze nie: ${nH} / ${N} · trafienia ${kk.good || 0} / ${kk.tries || 0}`
    : `umiem: ${nK} / ${N}${where} · jeszcze nie: ${nH} / ${N}`;
  $('#fzFill').style.width = (empty ? 0 : 100 * shown / n) + '%';
  if (empty) return;
  const tdm = typing && st.typeDir === 'td';
  $('#fzInput').classList.toggle('hidden', tdm); $('#fzArea').classList.toggle('hidden', !tdm);
  if (typing) {
    const h = cur(), k = K().known.includes(h.id), d = K().hard.includes(h.id);
    $('#fzBadge').textContent = k ? 'zaliczone' : d ? 'trudne' : ''; $('#fzBadge').className = 'fz-badge' + (k ? ' ok' : d ? ' no' : '');
    if (!tdm) { // definicja na przodzie, termin z tyłu
      $('#fzFrontLbl').textContent = 'Definicja – wpisz pojęcie'; $('#fzFront').textContent = h.definicja; $('#fzFront').className = 'fz-def';
      $('#fzBackLbl').textContent = 'Pojęcie'; $('#fzBack').textContent = h.termin; $('#fzBack').className = 'fz-term';
      setSimple($('#fzSimpleF'), h, true); setSimple($('#fzSimpleB'), h, false);
    } else {      // pojęcie na przodzie, definicja z tyłu
      $('#fzFrontLbl').textContent = 'Pojęcie – wpisz definicję'; $('#fzFront').textContent = h.termin; $('#fzFront').className = 'fz-term';
      $('#fzBackLbl').textContent = 'Definicja'; $('#fzBack').textContent = h.definicja; $('#fzBack').className = 'fz-def';
      setSimple($('#fzSimpleF'), h, false); setSimple($('#fzSimpleB'), h, true);
    }
  } else fill(cur());
}
function renderList() {
  const q = normalize($('#fzSearch').value), L = st.letter;
  const items = H.filter(h => inFilter(h.id) && (!L || letterOf(h.termin) === L) && (!q || normalize(h.termin + ' ' + h.definicja).includes(q)));
  const fl = filterLabel();
  $('#fzList').innerHTML = (fl ? `<p class="fz-lhead">${esc(fl)} · ${items.length} haseł</p>` : '') + (items.length ? '<dl>' + items.map(h => `<div class="fz-li${st.known.includes(h.id) ? ' ok' : st.hard.includes(h.id) ? ' no' : ''}" data-id="${h.id}"><dt>${esc(h.termin)}${h.kategoria ? `<small class="fz-lkat">Dzień ${h.dzien} · ${esc(h.kategoria)}</small>` : ''}</dt><dd>${esc(h.definicja)}${st.simple && h.prosto ? `<span class="fz-simple">${simpleHTML(h)}</span>` : ''}</dd></div>`).join('') + '</dl>' : '<p class="fz-empty">Brak haseł.</p>');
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
  const done = () => { change(); clearTyped(); setFlip(false, false); render(); save(); };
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
function clearTyped() { typed = null; $('#fzFb').textContent = ''; $('#fzFb').className = 'fz-fb'; $('#fzInput').value = ''; $('#fzArea').value = ''; $('#fzModel').classList.add('hidden'); $('#fzOverride').classList.add('hidden'); }
function mark(ok) {
  if (!queue.length || busy) return;
  const id = queue[st.pos];
  const M = K(), k = new Set(M.known), d = new Set(M.hard);
  if (ok) { k.add(id); d.delete(id); } else { d.add(id); k.delete(id); }
  M.known = [...k]; M.hard = [...d];
  // „Jeszcze nie”: karta wraca za kilka kart w tej samej sesji
  if (!ok) {
    let at = st.pos + 6;
    // nie wstawiaj drugiej powtórki tej samej karty, jeśli już czeka dalej w kolejce
    if (!queue.slice(st.pos + 1).includes(id)) {
      at = Math.min(at, queue.length);
      queue.splice(at, 0, id); st.again.push({ id, at });
      const rp = st.rep = st.rep || {}; rp[at] = (rp[at] || 0) + 1;
    }
  } else {
    // „Umiem” na powtórce: usuń ewentualne dalsze powtórki tej karty z kolejki
    for (let j = queue.length - 1; j > st.pos; j--) if (queue[j] === id && queue.slice(0, j).includes(id)) { queue.splice(j, 1); }
    st.again = st.again.filter(a => a.id !== id);
  }
  if (st.pos >= queue.length - 1) { save(); render(); toast(ok ? 'Koniec talii – „Tasuj” zaczyna od nowa' : 'Oznaczono jako trudne'); return; }
  slide(1, () => { st.pos += 1; });
}
function shuffleDeck() {
  const ids = H.map(h => h.id);
  for (let i = ids.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [ids[i], ids[j]] = [ids[j], ids[i]]; }
  st.order = ids; for (const k in (st.fpos || {})) st.fpos[k] = 0; st.again = []; st.pos = 0; rebuild(); slide(1, () => {}); toast('Potasowano');
}
function jumpTo(id) {
  if (!inFilter(id)) { st.day = 0; st.kat = ''; st.again = []; }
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
  const ls = [...new Set(H.filter(h => st.view === 'list' ? inFilter(h.id) : queue.includes(h.id)).map(h => letterOf(h.termin)))].sort((a, b) => a.localeCompare(b, 'pl'));
  $('#fzLetters').innerHTML = ls.map(l => `<button data-l="${l}" class="${st.view === 'list' && st.letter === l ? 'active' : ''}">${l}</button>`).join('');
  $('#fzLetters').querySelectorAll('button').forEach(b => b.onclick = () => jumpLetter(b.dataset.l));
}
function search() {
  const q = normalize($('#fzSearch').value), ul = $('#fzHits');
  if (st.view === 'list') { ul.classList.add('hidden'); renderList(); return; }
  if (!q) { ul.classList.add('hidden'); return; }
  const S = H.filter(h => inFilter(h.id));
  const hits = S.filter(h => normalize(h.termin).includes(q)).concat(S.filter(h => !normalize(h.termin).includes(q) && normalize(h.definicja).includes(q))).slice(0, 8);
  ul.innerHTML = hits.length ? hits.map(h => `<li data-id="${h.id}">${esc(h.termin)}</li>`).join('') : '<li class="none">Brak wyników</li>';
  ul.classList.remove('hidden');
  ul.querySelectorAll('li[data-id]').forEach(li => li.onclick = () => { ul.classList.add('hidden'); $('#fzSearch').value = ''; jumpTo(+li.dataset.id); });
}
function checkTyped(e) {
  e && e.preventDefault();
  if (!queue.length) return;
  const h = cur(), fb = $('#fzFb');
  if (typed) { mark(typed.ok); return; }           // drugi Enter = dalej
  if (st.typeDir === 'td') return checkDef(h);
  const v = $('#fzInput').value; if (!v.trim()) return;
  const r = checkAnswer(v, h.id, index);
  typed = { ok: r.correct }; tally(r.correct);
  setFlip(true);
  fb.className = 'fz-fb ' + (r.correct ? 'ok' : 'no');
  fb.textContent = r.correct ? (r.exact ? 'Dobrze!' : `Dobrze (${r.note || 'drobna różnica'}) – poprawnie: ${h.termin}`) : `Źle. Poprawnie: ${h.termin}` + (r.other ? ` (wpisano: ${byId[r.other].termin})` : '');
  fb.textContent += ' · Enter – dalej';
}
function reveal() {
  if (!queue.length) return; const h = cur(); typed = { ok: false }; tally(false); setFlip(true); $('#fzFb').className = 'fz-fb no';
  if (st.typeDir === 'td' && st.view === 'type') { $('#fzFb').textContent = 'Wzorcowa odpowiedź poniżej · Enter – dalej'; showModel(h, new Set()); }
  else $('#fzFb').textContent = `Poprawnie: ${h.termin} · Enter – dalej`;
  render(); setFlip(true, false);
}
function tally(ok) { const M = K(); M.tries = (M.tries || 0) + 1; if (ok) M.good = (M.good || 0) + 1; }

// ---- Pojęcie → definicja: ocena po słowach kluczowych (bez polskich znaków, z tolerancją końcówek) ----
const STOP = new Set(('a aby albo ale bez bo by co czy dla do gdy go i ich im jak jako jej jego jest juz ku lub m in ma maja miedzy moga moze na nad nie np o od oraz po pod podczas przez przed przy sa sie sobie ta tak takze tam te tego tej ten tez to tu tych tym tymi u w we wiec z za ze zwykle ktory ktora ktore ktorych ktorym ktorej ktorego ktora ' +
  'jeden jedna jedno jednego jednej dwa dwie danego danej dany dana dane czyli tylko taki taka takie inny inna inne innego innej wszystkie wszystkich kazdy kazda czesc razem bardzo moze sam sama samo tego swoj swoja swoje mamy mozna').split(' '));
const fold = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/ł/g, 'l');
const words = s => fold(s).split(/[^a-z0-9]+/).filter(w => w.length >= 3 && !STOP.has(w));
const stem = w => w.length <= 4 ? w : w.slice(0, Math.max(4, w.length - (w.length > 7 ? 3 : 2)));
function wmatch(a, b) { const sa = stem(a), sb = stem(b); return sa === sb || a.startsWith(sb) || b.startsWith(sa); }
export function gradeDef(text, h) {
  const U = [...new Set(words(text))];
  const score = src => { const keys = [...new Set(words(src).map(stem))]; const hit = keys.filter(k => U.some(u => wmatch(u, k))); return { keys, hit, r: keys.length ? hit.length / keys.length : 0 }; };
  const a = score(h.definicja), b = h.prosto ? score(h.prosto) : { keys: [], hit: [], r: 0 };
  const r = Math.max(a.r, b.r);
  return { ok: r >= 0.5, ratio: r, hits: new Set([...a.hit, ...b.hit]), orig: a, simple: b };
}
function hl(src, hits) { return src.split(/(\s+)/).map(t => { const w = words(t)[0]; return w && [...hits].some(k => wmatch(w, k)) ? `<mark>${esc(t)}</mark>` : esc(t); }).join(''); }
function showModel(h, hits) {
  const m = $('#fzModel'); m.classList.remove('hidden');
  m.innerHTML = `<div><small>Definicja</small> ${hl(h.definicja, hits)}</div>` + (h.prosto ? `<div><small>Prościej</small> ${hl(h.prosto, hits)}</div>` : '');
  $('#fzOverride').classList.remove('hidden');
}
function checkDef(h) {
  const v = $('#fzArea').value; if (!v.trim()) return;
  const g = gradeDef(v, h); typed = { ok: g.ok, auto: g.ok, g }; tally(g.ok);
  setFlip(true);
  const fb = $('#fzFb'); fb.className = 'fz-fb ' + (g.ok ? 'ok' : 'no');
  const pct = Math.round(100 * g.ratio);
  fb.textContent = (g.ok ? `Zaliczone – trafione słowa kluczowe: ${pct}%` : `Za mało słów kluczowych (${pct}%, potrzeba 50%)`) + ' · możesz zmienić ocenę · Enter – dalej';
  showModel(h, g.hits); render(); setFlip(true, false);
}
function override(ok) {
  if (!typed) return; const M = K();
  if (typed.ok !== ok) { if (ok) M.good = (M.good || 0) + 1; else M.good = Math.max(0, (M.good || 0) - 1); }
  typed.ok = ok; const fb = $('#fzFb'); fb.className = 'fz-fb ' + (ok ? 'ok' : 'no');
  fb.textContent = (ok ? 'Zaliczone (ręcznie)' : 'Niezaliczone (ręcznie)') + ' · Enter – dalej';
  mark(ok);
}
let resetArmed = null;
function reset() {
  const b = $('#fzReset');
  if (!resetArmed) { b.textContent = 'Na pewno? Kliknij ponownie'; resetArmed = setTimeout(() => { resetArmed = null; b.textContent = 'Wyzeruj postęp'; }, 3000); return; }
  clearTimeout(resetArmed); resetArmed = null; b.textContent = 'Wyzeruj postęp';
  const v = st.view, d = st.dir, t = st.typeDir, sm = st.simple, dy = st.day, kt = st.kat; st = defaults(); st.view = v; st.dir = d; st.typeDir = t; st.simple = sm; st.day = dy; st.kat = kt; rebuild(); setFlip(false, false); render(); save(); toast('Postęp wyzerowany');
}
function toast(t) { const el = $('#fzToast'); el.textContent = t; el.classList.remove('hidden'); clearTimeout(toast.t); toast.t = setTimeout(() => el.classList.add('hidden'), 1600); }

function keys(e) {
  if (!active) return;
  const inInput = e.target && ['INPUT', 'TEXTAREA', 'SELECT'].includes(e.target.tagName) && e.target.type !== 'checkbox';
  if (e.target && e.target.id === 'fzArea') {
    if (e.key === 'Escape') e.target.blur();
    else if (e.key === 'Enter' && (e.ctrlKey || e.metaKey || typed)) { e.preventDefault(); checkTyped(); }
    return;
  }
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
  H = data.hasla; KATS = data.kategorie || []; DAYS = data.dni || []; byId = Object.fromEntries(H.map(h => [h.id, h]));
  index = buildIndex(H.map(h => ({ id: h.id, name: h.termin, syn: synonyms(h.termin) })));
  root = container; root.innerHTML = html + '<div id="fzToast" class="toast hidden"></div>';
  $('#fzSrc').textContent = data.zrodlo; $('#fzTotal').textContent = H.length;
  st = load(); st.fpos = st.fpos || {}; if (!(st.day >= 1 && st.day <= 4)) st.day = 0; if (!KATS.some(k => k.id === st.kat)) st.kat = ''; st.known = st.known.filter(id => byId[id]); st.hard = st.hard.filter(id => byId[id]); st.tm = st.tm || {}; st.posm = st.posm || {}; st.again = (Array.isArray(st.again) ? st.again : []).filter(a => a && typeof a === 'object' && byId[a.id] && Number.isFinite(+a.at)).map(a => ({ id: a.id, at: +a.at }));
  for (const k of ['known', 'hard']) if (!Array.isArray(st[k])) st[k] = [];
  st.known = st.known.filter(id => byId[id]); st.hard = st.hard.filter(id => byId[id]);
  if (typeof st.fpos !== 'object' || !st.fpos) st.fpos = {}; if (typeof st.posm !== 'object' || !st.posm) st.posm = {};
  if (!Number.isFinite(st.pos)) st.pos = 0;
  rebuild(); renderLetters();
  $('#fzKat').onchange = () => setFilter(st.day, $('#fzKat').value);
  const switchMode = fn => { st.posm[modeKey()] = st.pos; fn(); st.pos = st.posm[modeKey()] || 0; st.again = []; rebuild(); st.letter = null; clearTyped(); setFlip(false, false); renderLetters(); render(); save(); };
  document.querySelectorAll('#fzView button').forEach(b => b.onclick = () => { switchMode(() => { st.view = b.dataset.v; }); if (st.view === 'type') (st.typeDir === 'td' ? $('#fzArea') : $('#fzInput')).focus(); });
  document.querySelectorAll('#fzTDir button').forEach(b => b.onclick = () => { switchMode(() => { st.typeDir = b.dataset.t; }); (st.typeDir === 'td' ? $('#fzArea') : $('#fzInput')).focus(); });
  $('#fzSimple').onchange = () => { st.simple = $('#fzSimple').checked; render(); save(); };
  $('#fzPass').onclick = () => override(true); $('#fzFail').onclick = () => override(false);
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
  get count() { return H.length; }, get filter() { return { day: st.day, kat: st.kat, deck: deckIds() }; }, setFilter, get busy() { return busy; }, synonyms, checkTyped, gradeDef, get typed() { return typed; }, mode: () => modeKey(), stats: () => K(),
};
export { api };
