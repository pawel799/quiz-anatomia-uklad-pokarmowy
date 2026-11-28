import * as THREE from 'three';
import { OrbitControls } from './vendor/jsm/controls/OrbitControls.js';
import { GLTFLoader } from './vendor/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from './vendor/jsm/libs/meshopt_decoder.module.js';
import { normalize, checkAnswer, buildIndex } from './answer.js';

const $ = (s) => document.querySelector(s);
const REGION_NAMES = { usta: 'Jama ustna', gardlo: 'Gardło i przełyk', brzuch: 'Żołądek i jelita', watroba: 'Wątroba, trzustka, drogi żółciowe' };

// ---------- three.js setup ----------
const canvas = $('#c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x1a2029);
const camera = new THREE.PerspectiveCamera(35, 1, 0.005, 20);
const controls = new OrbitControls(camera, canvas);
controls.enableDamping = true; controls.dampingFactor = 0.12; controls.screenSpacePanning = true;
scene.add(new THREE.HemisphereLight(0xffffff, 0x445566, 1.4));
const key = new THREE.DirectionalLight(0xffffff, 1.6); key.position.set(0.6, 1, 1.2); camera.add(key);
const fill = new THREE.DirectionalLight(0xffffff, 0.6); fill.position.set(-1, -0.3, -0.5); camera.add(fill);
scene.add(camera);

function resize() {
  const r = canvas.parentElement.getBoundingClientRect();
  renderer.setSize(r.width, r.height, false);
  camera.aspect = r.width / Math.max(1, r.height); camera.updateProjectionMatrix();
}
window.addEventListener('resize', resize);

// ---------- state ----------
let S = [];             // structures metadata
const byId = {};        // id -> {meta, mesh, mat, center, radius, visible, semi}
let mode = 'learn';
let region = 'all';
let selected = null;    // id
let quiz = null;
let nameIndex = null;
const fadeEl = $('#fade');

function matFor(meta) {
  return new THREE.MeshStandardMaterial({ color: new THREE.Color(meta.color), roughness: 0.55, metalness: 0.0, side: THREE.DoubleSide });
}

async function load() {
  S = window.__EMBED ? window.__EMBED.structures : await (await fetch('data/structures.json')).json();
  nameIndex = buildIndex(S);
  const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder);
  const gltf = await new Promise((res, rej) => loader.load(window.__EMBED ? window.__EMBED.glb : 'models/uklad_pokarmowy.glb', res,
    (e) => { if (e.total) $('#lp').textContent = Math.round(100 * e.loaded / e.total) + '%'; }, rej));
  const meshes = {};
  gltf.scene.traverse((o) => { if (o.isMesh) { const id = (o.name || o.parent?.name); meshes[o.name] = o; } });
  gltf.scene.updateMatrixWorld(true);
  for (const meta of S) {
    let mesh = meshes[meta.id] || gltf.scene.getObjectByName(meta.id);
    if (mesh && !mesh.isMesh) { let m2 = null; mesh.traverse(o => { if (o.isMesh && !m2) m2 = o; }); mesh = m2; }
    if (!mesh) { console.warn('brak siatki', meta.id); continue; }
    mesh.geometry.computeVertexNormals();
    const mat = matFor(meta); mesh.material = mat; mesh.userData.id = meta.id;
    const box = new THREE.Box3().setFromObject(mesh); const sph = box.getBoundingSphere(new THREE.Sphere());
    byId[meta.id] = { meta, mesh, mat, center: sph.center.clone(), radius: sph.radius, visible: !meta.hidden, semi: false };
  }
  scene.add(gltf.scene);
  S = S.filter(m => byId[m.id]);
  buildTree(); applyVisuals(); resize(); frame(visibleIds()); $('#loading').classList.add('hidden');
  window.__app = { byId, S, setMode, startQuiz, get quiz() { return quiz; }, pickAt, camera, controls, render: () => renderer.render(scene, camera), select, setRegion, nameIndex, checkAnswer, submitAnswer, clickStructure };
  window.__ready = true;
}

// ---------- visuals ----------
function inRegion(meta) { return region === 'all' || meta.region === region; }
function visibleIds() { return S.filter(m => byId[m.id].visible && inRegion(m)).map(m => m.id); }
function applyVisuals() {
  const fade = parseFloat(fadeEl.value);
  const focusIds = new Set();
  if (quiz && quiz.current && mode === 'type') focusIds.add(quiz.current);
  if (quiz && quiz.reveal) focusIds.add(quiz.reveal);
  if (selected) focusIds.add(selected);
  const fadeOthers = (mode === 'learn' && selected) || (mode === 'type' && quiz && $('#optFade').checked) || (quiz && quiz.reveal);
  for (const m of S) {
    const o = byId[m.id];
    o.mesh.visible = o.visible && inRegion(m);
    let opacity = o.semi ? 0.3 : 1;
    let emissive = 0x000000, ei = 0;
    if (focusIds.has(m.id)) {
      opacity = 1;
      if (quiz && quiz.current === m.id && mode === 'type') { emissive = 0xffc400; ei = 0.55; }
      else if (quiz && quiz.reveal === m.id) { emissive = 0x22ff66; ei = 0.5; }
      else if (quiz && quiz.wrongClick === m.id) { emissive = 0xff2222; ei = 0.5; }
      else { emissive = 0x3399ff; ei = 0.45; }
    } else if (quiz && quiz.wrongClick === m.id) { emissive = 0xff2222; ei = 0.5; }
    else if (fadeOthers && focusIds.size) opacity = Math.min(opacity, 1 - fade);
    o.mat.emissive.setHex(emissive); o.mat.emissiveIntensity = ei;
    o.mat.opacity = opacity; o.mat.transparent = opacity < 1; o.mat.depthWrite = opacity >= 1;
    o.mesh.renderOrder = opacity < 1 ? 2 : 0;
  }
  updateTreeState();
}
fadeEl.addEventListener('input', applyVisuals);

function frame(ids, anim = true) {
  if (!ids.length) return;
  const box = new THREE.Box3();
  ids.forEach(id => box.expandByObject(byId[id].mesh));
  const center = box.getCenter(new THREE.Vector3());
  const dir = new THREE.Vector3().subVectors(camera.position, controls.target);
  if (dir.lengthSq() < 1e-8) dir.set(0, 0, 1);
  dir.normalize();
  // fit the box corners in the current view direction
  const up = camera.up.clone(), right = new THREE.Vector3().crossVectors(up, dir).normalize(); const u2 = new THREE.Vector3().crossVectors(dir, right).normalize();
  let w = 0, h = 0, d = 0;
  for (let k = 0; k < 8; k++) {
    const p = new THREE.Vector3(k & 1 ? box.max.x : box.min.x, k & 2 ? box.max.y : box.min.y, k & 4 ? box.max.z : box.min.z).sub(center);
    w = Math.max(w, Math.abs(p.dot(right))); h = Math.max(h, Math.abs(p.dot(u2))); d = Math.max(d, Math.abs(p.dot(dir)));
  }
  const pad = ids.length === 1 ? 2.2 : 1.12;
  w = Math.max(w, 0.02) * pad; h = Math.max(h, 0.02) * pad;
  const vf = THREE.MathUtils.degToRad(camera.fov / 2), hf = Math.atan(Math.tan(vf) * camera.aspect);
  const dist = Math.max(h / Math.tan(vf), w / Math.tan(hf)) + d;
  flyTo(center, center.clone().add(dir.multiplyScalar(dist)), anim);
}
let fly = null;
function flyTo(target, pos, anim = true) {
  if (!anim) { controls.target.copy(target); camera.position.copy(pos); controls.update(); return; }
  fly = { t0: performance.now(), dur: 550, fromT: controls.target.clone(), toT: target.clone(), fromP: camera.position.clone(), toP: pos.clone() };
}
function focusOn(id) { frame([id]); }

// ---------- picking ----------
const ray = new THREE.Raycaster();
function pickAt(clientX, clientY) {
  const r = canvas.getBoundingClientRect();
  const p = new THREE.Vector2(((clientX - r.left) / r.width) * 2 - 1, -((clientY - r.top) / r.height) * 2 + 1);
  ray.setFromCamera(p, camera);
  const cands = S.filter(m => byId[m.id].mesh.visible).map(m => byId[m.id].mesh);
  const hits = ray.intersectObjects(cands, false);
  // prefer opaque hits; skip strongly faded ones unless nothing else
  const h = hits.find(h => h.object.material.opacity > 0.35) || hits[0];
  return h ? h.object.userData.id : null;
}
let down = null;
canvas.addEventListener('pointerdown', e => { down = { x: e.clientX, y: e.clientY, t: performance.now() }; });
canvas.addEventListener('pointerup', e => {
  if (!down) return; const moved = Math.hypot(e.clientX - down.x, e.clientY - down.y); down = null;
  if (moved > 6) return;
  const id = pickAt(e.clientX, e.clientY);
  clickStructure(id);
});
canvas.addEventListener('pointermove', e => {
  const tip = $('#hover');
  if (e.pointerType !== 'mouse' || mode !== 'learn' || down) { tip.classList.add('hidden'); return; }
  const id = pickAt(e.clientX, e.clientY);
  if (!id) { tip.classList.add('hidden'); return; }
  const r = canvas.getBoundingClientRect();
  tip.textContent = byId[id].meta.name; tip.style.left = (e.clientX - r.left + 14) + 'px'; tip.style.top = (e.clientY - r.top + 10) + 'px';
  tip.classList.remove('hidden');
});
canvas.addEventListener('pointerleave', () => $('#hover').classList.add('hidden'));

function clickStructure(id) {
  if (mode === 'learn') { select(id); }
  else if (mode === 'point' && quiz && quiz.current && !quiz.answered) { answerPoint(id); }
  else if (mode === 'type' && id && quiz && quiz.answered) { /* after answer allow inspect */ showInfo(id); }
}

// ---------- learn mode ----------
function select(id) {
  selected = id || null;
  $('#isolateBtn').disabled = $('#hideBtn').disabled = !selected;
  if (selected) showInfo(selected); else $('#info').classList.add('hidden');
  applyVisuals();
}
function showInfo(id) {
  const m = byId[id].meta;
  const info = $('#info');
  const syn = m.syn.filter(s => normalize(s) !== normalize(m.name)).slice(0, 4);
  info.innerHTML = `<h3>${m.name}</h3>
    <div class="meta">${m.group} · ${REGION_NAMES[m.region]}${m.approx ? ' <span class="badge" title="Granice tej części wyznaczono algorytmicznie na podstawie punktów orientacyjnych – są przybliżone">granice przybliżone</span>' : ''}</div>
    ${syn.length ? `<div style="margin-top:6px;font-size:13px">Też: ${syn.join(', ')}</div>` : ''}
    <div class="row" style="margin-top:8px"><button id="iFocus">Przybliż</button><button id="iSemi">${byId[id].semi ? 'Nieprzezroczysta' : 'Półprzezroczysta'}</button><button id="iHide">Ukryj</button><button id="iClose">✕</button></div>`;
  info.classList.remove('hidden');
  $('#iFocus').onclick = () => focusOn(id);
  $('#iSemi').onclick = () => { byId[id].semi = !byId[id].semi; showInfo(id); applyVisuals(); };
  $('#iHide').onclick = () => { byId[id].visible = false; select(null); };
  $('#iClose').onclick = () => { if (mode === 'learn') select(null); else info.classList.add('hidden'); };
}
$('#isolateBtn').onclick = () => { if (!selected) return; for (const m of S) byId[m.id].visible = m.id === selected; applyVisuals(); focusOn(selected); };
$('#hideBtn').onclick = () => { if (!selected) return; byId[selected].visible = false; select(null); };
$('#showAll').onclick = () => { for (const m of S) { byId[m.id].visible = !m.hidden; byId[m.id].semi = false; } applyVisuals(); frame(visibleIds()); };
$('#resetCam').onclick = () => frame(visibleIds());

// ---------- tree ----------
function buildTree() {
  const tree = $('#tree'); tree.innerHTML = '';
  const groups = [];
  for (const m of S) { let g = groups.find(g => g.name === m.group); if (!g) groups.push(g = { name: m.group, items: [] }); g.items.push(m); }
  for (const g of groups) {
    const div = document.createElement('div'); div.className = 'grp'; div.dataset.group = g.name;
    div.innerHTML = `<div class="gh"><span class="caret">▸</span> ${g.name} <small>(${g.items.length})</small><span class="tog"><button data-a="vis" title="Pokaż/ukryj grupę">👁</button><button data-a="semi" title="Półprzezroczysta grupa">◐</button></span></div><ul class="hidden"></ul>`;
    const ul = div.querySelector('ul');
    for (const m of g.items) {
      const li = document.createElement('li'); li.dataset.id = m.id;
      li.innerHTML = `<input type="checkbox"><span class="sw" style="background:${m.color}"></span><span class="nm">${m.name}</span>`;
      li.querySelector('input').addEventListener('click', e => { e.stopPropagation(); byId[m.id].visible = e.target.checked; applyVisuals(); });
      li.addEventListener('click', () => { if (mode !== 'learn') return; if (!byId[m.id].visible) byId[m.id].visible = true; if (!inRegion(m)) setRegion('all'); select(m.id); focusOn(m.id); closeSide(); });
      ul.appendChild(li);
    }
    div.querySelector('.gh').addEventListener('click', e => {
      const a = e.target.dataset.a;
      if (a === 'vis') { const any = g.items.some(m => byId[m.id].visible); g.items.forEach(m => byId[m.id].visible = !any); applyVisuals(); return; }
      if (a === 'semi') { const any = g.items.some(m => byId[m.id].semi); g.items.forEach(m => byId[m.id].semi = !any); applyVisuals(); return; }
      ul.classList.toggle('hidden'); div.querySelector('.caret').textContent = ul.classList.contains('hidden') ? '▸' : '▾';
    });
    tree.appendChild(div);
  }
}
function updateTreeState() {
  const learn = mode === 'learn';
  document.querySelectorAll('#tree li').forEach(li => {
    const o = byId[li.dataset.id];
    li.querySelector('input').checked = o.visible;
    li.classList.toggle('off', !inRegion(o.meta));
    li.classList.toggle('sel', li.dataset.id === selected);
    li.querySelector('.nm').style.visibility = learn ? 'visible' : 'hidden';  // no spoilers during quiz
  });
  $('#count').textContent = `(${S.length})`;
}
$('#search').addEventListener('input', e => {
  const q = normalize(e.target.value);
  document.querySelectorAll('#tree .grp').forEach(g => {
    let any = false;
    g.querySelectorAll('li').forEach(li => { const m = byId[li.dataset.id].meta; const hit = !q || normalize(m.name).includes(q) || m.syn.some(s => normalize(s).includes(q)); li.classList.toggle('hidden', !hit); any = any || hit; });
    g.classList.toggle('hidden', !any); if (q) { g.querySelector('ul').classList.remove('hidden'); }
  });
});

// ---------- regions & modes ----------
function setRegion(r) {
  region = r;
  document.querySelectorAll('#regions button').forEach(b => b.classList.toggle('active', b.dataset.region === r));
  if (selected && !inRegion(byId[selected].meta)) select(null);
  applyVisuals(); frame(visibleIds());
}
document.querySelectorAll('#regions button').forEach(b => b.onclick = () => { setRegion(b.dataset.region); if (mode !== 'learn') startQuiz(); });
function setMode(m) {
  mode = m;
  document.querySelectorAll('#modes button').forEach(b => b.classList.toggle('active', b.dataset.mode === m));
  $('#info').classList.add('hidden'); $('#summary').classList.add('hidden'); $('#hover').classList.add('hidden');
  selected = null;
  if (m === 'learn') { quiz = null; $('#quiz').classList.add('hidden'); applyVisuals(); }
  else startQuiz();
  closeSide();
}
document.querySelectorAll('#modes button').forEach(b => b.onclick = () => setMode(b.dataset.mode));
$('#startQuiz').onclick = () => { if (mode === 'learn') setMode('type'); else startQuiz(); };
$('#menuBtn').onclick = () => $('#side').classList.toggle('open');
function closeSide() { $('#side').classList.remove('open'); }

// ---------- quiz ----------
function shuffle(a) { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
function quizPool() {
  return S.filter(m => inRegion(m)
    && ($('#optTeeth').checked || m.group !== 'Zęby')
    && ($('#optMuscles').checked || !m.muscle)
    && ($('#optPeri').checked || m.group !== 'Otrzewna')
    && ($('#optSeg').checked ? m.alt !== 'lobe' : m.alt !== 'seg'));
}
function startQuiz(ids) {
  if (mode === 'learn') return;
  let pool = ids ? ids.slice() : shuffle(quizPool().map(m => m.id));
  const n = $('#optCount').value;
  if (!ids && n !== 'all') pool = pool.slice(0, parseInt(n));
  // make sure everything needed for the quiz is visible
  const poolSet = new Set(quizPool().map(m => m.id));
  for (const m of S) if (poolSet.has(m.id) || (ids && ids.includes(m.id))) byId[m.id].visible = true;
  for (const m of S) if (mode === 'point' && m.group === 'Otrzewna' && !poolSet.has(m.id)) byId[m.id].visible = false;
  for (const m of S) if (m.alt && !poolSet.has(m.id) && !(ids && ids.includes(m.id))) byId[m.id].visible = false;
  quiz = { list: pool, i: -1, score: 0, done: 0, mistakes: [], current: null, answered: false, reveal: null, wrongClick: null, hintLevel: 0 };
  $('#summary').classList.add('hidden'); $('#quiz').classList.remove('hidden');
  $('#qform').classList.toggle('hidden', mode !== 'type');
  $('#qskip').classList.remove('hidden');
  frame(visibleIds(), false);
  nextQuestion();
}
function nextQuestion() {
  quiz.i++; quiz.answered = false; quiz.reveal = null; quiz.wrongClick = null; quiz.hintLevel = 0;
  $('#info').classList.add('hidden');
  if (quiz.i >= quiz.list.length) return finishQuiz();
  quiz.current = quiz.list[quiz.i];
  const m = byId[quiz.current].meta;
  $('#qfeedback').innerHTML = ''; $('#qnext').classList.add('hidden'); $('#qskip').classList.remove('hidden');
  if (mode === 'type') {
    $('#qprompt').innerHTML = 'Jak nazywa się <b>podświetlona</b> struktura?';
    $('#qinput').value = ''; $('#qinput').disabled = false;
    $('#qform').classList.remove('hidden');
    focusOn(quiz.current);
    setTimeout(() => $('#qinput').focus({ preventScroll: true }), 50);
    $('#qfocus').textContent = 'Pokaż strukturę';
  } else {
    $('#qprompt').innerHTML = `Wskaż (kliknij): <b>${m.name}</b>`;
    $('#qfocus').textContent = 'Cały widok';
    $('#qskip').classList.remove('hidden');
    frame(visibleIds());
  }
  $('#qhint').classList.toggle('hidden', mode !== 'type');
  updateQuizHead(); applyVisuals();
}
function updateQuizHead() {
  $('#qprog').textContent = `Pytanie ${Math.min(quiz.i + 1, quiz.list.length)} / ${quiz.list.length}`;
  $('#qscore').textContent = `Wynik: ${quiz.score} / ${quiz.done}`;
  $('#qbar').style.width = (100 * quiz.done / quiz.list.length) + '%';
}
function submitAnswer(text) {
  if (!quiz || quiz.answered || mode !== 'type') return null;
  const res = checkAnswer(text, quiz.current, nameIndex);
  const m = byId[quiz.current].meta;
  if (!text.trim()) return null;
  quiz.answered = true; quiz.done++;
  const fb = $('#qfeedback');
  if (res.correct) {
    quiz.score++;
    fb.innerHTML = `<span class="ok">✔ Dobrze!</span> ${res.exact ? '' : `Poprawna nazwa: <b>${m.name}</b>`}${res.note ? ` <span class="mid">(${res.note})</span>` : ''}`;
  } else {
    quiz.mistakes.push({ id: quiz.current, given: text });
    fb.innerHTML = `<span class="bad">✘ Źle.</span> To jest: <b>${m.name}</b>${res.other ? ` <span class="mid">(wpisana nazwa pasuje do: ${byId[res.other].meta.name})</span>` : ''}`;
  }
  $('#qinput').disabled = true;
  $('#qnext').classList.remove('hidden'); $('#qskip').classList.add('hidden'); $('#qnext').focus();
  updateQuizHead();
  return res;
}
$('#qform').addEventListener('submit', e => { e.preventDefault(); submitAnswer($('#qinput').value); });
$('#qhint').onclick = () => {
  if (!quiz || quiz.answered) return;
  const nm = byId[quiz.current].meta.name; quiz.hintLevel++;
  const n = Math.min(nm.length, quiz.hintLevel * 3);
  $('#qfeedback').innerHTML = `<span class="mid">Podpowiedź: ${nm.slice(0, n)}${nm.slice(n).replace(/[^\s-]/g, '·')}</span>`;
};
$('#qskip').onclick = () => {
  if (!quiz || quiz.answered || !quiz.current) return;
  quiz.answered = true; quiz.done++; quiz.mistakes.push({ id: quiz.current, given: '(nie wiem)' });
  const m = byId[quiz.current].meta;
  $('#qfeedback').innerHTML = `<span class="mid">To jest: <b>${m.name}</b></span>`;
  if (mode === 'point') { quiz.reveal = quiz.current; focusOn(quiz.current); applyVisuals(); }
  $('#qinput').disabled = true; $('#qnext').classList.remove('hidden'); $('#qskip').classList.add('hidden'); updateQuizHead();
};
$('#qnext').onclick = () => nextQuestion();
$('#qfocus').onclick = () => { if (!quiz) return; if (mode === 'type' && quiz.current) focusOn(quiz.current); else frame(visibleIds()); };
document.addEventListener('keydown', e => { if (e.key === 'Enter' && quiz && quiz.answered && !$('#qnext').classList.contains('hidden') && document.activeElement !== $('#qinput')) { e.preventDefault(); nextQuestion(); } });

function answerPoint(id) {
  if (!id) return;
  quiz.answered = true; quiz.done++;
  const target = quiz.current, m = byId[target].meta;
  if (id === target) {
    quiz.score++; quiz.reveal = target;
    $('#qfeedback').innerHTML = `<span class="ok">✔ Dobrze!</span> To jest ${m.name}.`;
  } else {
    quiz.mistakes.push({ id: target, given: byId[id].meta.name });
    quiz.wrongClick = id; quiz.reveal = target;
    $('#qfeedback').innerHTML = `<span class="bad">✘ Źle.</span> Kliknięto: <b>${byId[id].meta.name}</b> (czerwony). Prawidłowo: <b>${m.name}</b> (zielony).`;
    frame([id, target]);
  }
  $('#qnext').classList.remove('hidden'); $('#qskip').classList.add('hidden'); updateQuizHead(); applyVisuals();
}
function finishQuiz() {
  quiz.current = null; applyVisuals(); updateQuizHead();
  $('#quiz').classList.add('hidden');
  const pct = quiz.list.length ? Math.round(100 * quiz.score / quiz.list.length) : 0;
  const uniq = [...new Map(quiz.mistakes.map(x => [x.id, x])).values()];
  $('#summary').innerHTML = `<h3>Koniec quizu – ${quiz.score} / ${quiz.list.length} (${pct}%)</h3>
    ${uniq.length ? `<p>Błędy (${uniq.length}):</p><ul>${uniq.map(x => `<li><b>${byId[x.id].meta.name}</b> – twoja odpowiedź: ${escapeHtml(x.given)}</li>`).join('')}</ul>` : '<p class="ok">Bez błędów! 🎉</p>'}
    <div class="row">${uniq.length ? '<button id="sRepeat" class="primary">Powtórz błędy</button>' : ''}<button id="sNew">Nowy quiz</button><button id="sLearn">Tryb nauki</button></div>`;
  $('#summary').classList.remove('hidden');
  if (uniq.length) $('#sRepeat').onclick = () => startQuiz(shuffle(uniq.map(x => x.id)));
  $('#sNew').onclick = () => startQuiz();
  $('#sLearn').onclick = () => setMode('learn');
}
function escapeHtml(s) { return String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])); }

// ---------- loop ----------
function tick(now) {
  if (fly) {
    const t = Math.min(1, (now - fly.t0) / fly.dur), k = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
    controls.target.lerpVectors(fly.fromT, fly.toT, k); camera.position.lerpVectors(fly.fromP, fly.toP, k);
    if (t >= 1) fly = null;
  }
  if (quiz && quiz.current && mode === 'type' && !quiz.answered) {
    byId[quiz.current].mat.emissiveIntensity = 0.35 + 0.3 * Math.sin(now / 220);
  }
  controls.update(); renderer.render(scene, camera); requestAnimationFrame(tick);
}
camera.position.set(0, 0, 2.2);
requestAnimationFrame(tick);
load().catch(e => { $('#loading').textContent = 'Błąd wczytywania: ' + e.message; console.error(e); });
