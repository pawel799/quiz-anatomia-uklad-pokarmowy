import * as THREE from 'three';
import { OrbitControls } from './vendor/jsm/controls/OrbitControls.js';
import { GLTFLoader } from './vendor/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from './vendor/jsm/libs/meshopt_decoder.module.js';
import { normalize, checkAnswer, buildIndex } from './answer.js';
import { COUNTS } from './liczby.js';

const $ = (s) => document.querySelector(s);
const FRONT = [0, 0.12, 1], BACK = [0, 0.12, -1];
const SYSTEMS = {
  pokarmowy: {
    title: 'Układ pokarmowy', json: 'data/pokarmowy.json', glb: 'models/pokarmowy.glb', layers: false,
    regions: [['all', 'Cały układ'], ['usta', 'Jama ustna'], ['gardlo', 'Gardło i przełyk'], ['brzuch', 'Żołądek i jelita'], ['watroba', 'Wątroba, trzustka, drogi żółciowe']],
    presets: [['Przód', FRONT], ['Tył', BACK]],
  },
  watroba: {
    title: 'Wątroba', json: 'data/watroba.json', glb: 'models/watroba.glb', initDir: [0, 0.2, 1],
    regions: [['all', 'Wszystko'], ['platy', 'Płaty / segmenty'], ['wiezadla', 'Więzadła'], ['naczynia', 'Naczynia'], ['drogi', 'Drogi żółciowe']],
    views: [['lobe', 'Płaty'], ['seg', 'Segmenty I–VIII (Couinaud)']],
    presets: [['Powierzchnia przeponowa (przód)', [0, 0.25, 1]], ['Powierzchnia trzewna (od dołu)', [0, -1, -0.35]], ['Tył', [0, 0.1, -1]], ['Z prawej', [-1, 0.1, 0.2]]],
  },
  trzustka: {
    title: 'Trzustka', json: 'data/trzustka.json', glb: 'models/trzustka.glb',
    regions: [['all', 'Wszystko'], ['trzustka', 'Części trzustki'], ['przewody', 'Przewody i brodawki'], ['dwunastnica', 'Dwunastnica i śledziona']],
    presets: [['Przód', FRONT], ['Tył', BACK], ['Od dołu', [0, -1, 0.3]]],
  },
  jama: {
    title: 'Jama ustna i język', json: 'data/jama.json', glb: 'models/jama.glb', ctx: 'models/jama_ctx.glb', initDir: [0.35, 0.1, 1],
    regions: [['all', 'Wszystko'], ['jama', 'Jama ustna'], ['slinianki', 'Ślinianki i dno'], ['jezyk', 'Język']],
    opts: [['musc', 'mięśnie języka i mięsień bródkowo-gnykowy', false]],
    presets: [['Przód', FRONT], ['Z lewej', [1, 0.1, 0.25]], ['Od dołu', [0, -1, 0.35]], ['Od góry', [0, 1, 0.3]]],
  },
  sciana: {
    title: 'Ściana przewodu pokarmowego (model K23)', json: 'data/sciana.json', glb: 'models/sciana.glb', ctx: 'models/sciana_ctx.glb', regionBySide: true, initDir: [0.25, 0.2, 1],
    regions: [['all', 'Cały model'], ['A', 'A – Przełyk'], ['B', 'B – Dno żołądka'], ['C', 'C – Jelito czcze'], ['D', 'D – Okrężnica']],
    presets: [['Przód (warstwy)', [0.25, 0.2, 1]], ['Tył (komórki)', [0, 0.1, -1]]],
  },
  pierscien: {
    title: 'Pierścień limfatyczny gardła', json: 'data/pierscien.json', glb: 'models/pierscien.glb', ctx: 'models/pierscien_ctx.glb', initDir: [0, 0.05, 1],
    regions: [['all', 'Wszystko']], presets: [['Przód', [0, 0.05, 1]], ['Z boku', [1, 0.1, 0.35]], ['Z góry', [0, 1, 0.4]]],
  },
  grzbiet: {
    title: 'Grzbiet języka i brodawki', json: 'data/grzbiet.json', glb: 'models/grzbiet.glb', ctx: 'models/grzbiet_ctx.glb', initDir: [0, 1, 0.75],
    regions: [['all', 'Wszystko']], presets: [['Z góry', [0, 1, 0.75]], ['Z przodu', [0, 0.35, 1]], ['Z boku', [1, 0.4, 0]], ['Od tyłu', [0, 0.6, -1]]],
  },
  moczowy: {
    title: 'Układ moczowy – topografia', json: 'data/moczowy.json', glb: 'models/moczowy.glb', ctx: 'models/moczowy_ctx.glb',
    regions: [['all', 'Wszystko'], ['nerki', 'Nerki i nadnercza'], ['drogi', 'Drogi moczowe'], ['naczynia', 'Naczynia']],
    presets: [['Przód', FRONT], ['Tył', BACK], ['Z prawej', [-1, 0.1, 0.2]]],
  },
  nerka: {
    title: 'Nerka – przekrój', json: 'data/nerka.json', glb: 'models/nerka.glb', initDir: [0, 0, 1],
    regions: [['all', 'Wszystko'], ['miazsz', 'Miąższ nerki'], ['drogi', 'Kielichy, miedniczka, zatoka'], ['naczynia', 'Naczynia']],
    presets: [['Przekrój (przód)', [0, 0, 1]], ['Skos', [0.6, 0.3, 0.8]], ['Tył', [0, 0, -1]]],
  },
  nefron: {
    title: 'Nefron i ciałko nerkowe (model K13)', json: 'data/nefron.json', glb: 'models/nefron.glb', ctx: 'models/nefron_ctx.glb', regionBySide: true, initDir: [0, 0.15, 1],
    regions: [['all', 'Cały model'], ['A', 'A – Nerka'], ['B', 'B – Kora i rdzeń'], ['C', 'C – Płat nerki i nefrony'], ['D', 'D – Nefron'], ['E', 'E – Ciałko i kanaliki'], ['F', 'F – Ciałko nerkowe']],
    presets: [['Przód', [0, 0.15, 1]], ['Skos', [0.6, 0.3, 0.8]], ['Z góry', [0, 1, 0.4]]],
  },
  pecherz: {
    title: 'Pęcherz moczowy', json: 'data/pecherz.json', glb: 'models/pecherz.glb', ctx: 'models/pecherz_ctx.glb', initDir: [0.15, 0.2, 1],
    views: [['wnetrze', 'Otwarty (wnętrze)'], ['czesci', 'Części pęcherza']],
    regions: [['all', 'Wszystko'], ['pecherz', 'Pęcherz'], ['okolica', 'Narządy sąsiednie']],
    presets: [['Przód', [0.15, 0.2, 1]], ['Z boku', [-1, 0.2, 0.1]], ['Tył', [0, 0.3, -1]], ['Od góry', [0, 1, 0.3]]],
  },
  zenski: {
    title: 'Układ rozrodczy żeński', json: 'data/zenski.json', glb: 'models/zenski.glb', ctx: 'models/zenski_ctx.glb', initDir: [-1, 0.1, 0.05],
    regions: [['all', 'Wszystko'], ['wewn', 'Narządy wewnętrzne'], ['zewn', 'Narządy zewnętrzne'], ['sasiednie', 'Narządy sąsiednie']],
    presets: [['Przekrój (z prawej)', [-1, 0.1, 0.05]], ['Przód', [-0.3, 0.1, 1]], ['Z lewej', [1, 0.1, 0.05]], ['Od góry', [-0.2, 1, 0.3]]],
  },
  meski: {
    title: 'Układ rozrodczy męski', json: 'data/meski.json', glb: 'models/meski.glb', ctx: 'models/meski_ctx.glb', initDir: [-1, 0.1, 0.05],
    regions: [['all', 'Wszystko'], ['gonada', 'Jądro, drogi nasienne, gruczoły'], ['pracie', 'Prącie i moszna'], ['sasiednie', 'Narządy sąsiednie']],
    presets: [['Przekrój (z prawej)', [-1, 0.1, 0.05]], ['Przód', [-0.3, 0.1, 1]], ['Z lewej', [1, 0.1, 0.05]]],
  },
  oddechowy: {
    title: 'Układ oddechowy', json: 'data/oddechowy.json', glb: 'models/oddechowy.glb', ctx: 'models/oddechowy_ctx.glb', initDir: [0.1, 0.05, 1],
    views: [['pluca', 'Płuca'], ['platy', 'Płaty'], ['seg', 'Segmenty']],
    regions: [['all', 'Wszystko'], ['krtan', 'Krtań'], ['drogi', 'Tchawica i oskrzela'], ['pluca', 'Płuca'], ['naczynia', 'Naczynia']],
    presets: [['Przód', [0.1, 0.05, 1]], ['Z prawej', [-1, 0.05, 0.1]], ['Z lewej', [1, 0.05, 0.1]], ['Tył', [0, 0.05, -1]]],
  },
  zaplodnienie: {
    title: 'Zapłodnienie i pierwsze dni ciąży', json: 'data/zaplodnienie.json', glb: 'models/zaplodnienie.glb', ctx: 'models/zaplodnienie_ctx.glb', initDir: [0, 0, 1],
    regions: [['all', 'Wszystko'], ['droga', 'Droga: jajnik → macica'], ['plemnik', 'Plemnik'], ['oocyt', 'Komórka jajowa']],
    presets: [['Przód', [0, 0, 1]], ['Skos', [0.4, 0.3, 0.9]]],
  },
  hormony: {
    title: 'Gruczoły dokrewne i hormony', json: 'data/hormony.json', glb: 'models/hormony.glb', ctx: 'models/hormony_ctx.glb', initDir: [0.15, 0.05, 1],
    views: [['f', 'Kobieta'], ['m', 'Mężczyzna']],
    regions: [['all', 'Całe ciało'], ['glowa', 'Głowa'], ['szyja', 'Szyja'], ['tulow', 'Klatka piersiowa'], ['brzuch', 'Jama brzuszna'], ['miednica', 'Miednica']],
    presets: [['Przód', [0.15, 0.05, 1]], ['Z boku', [1, 0.05, 0.1]], ['Tył', [0, 0.05, -1]]],
  },
  pecherzyki: {
    title: 'Pęcherzyki płucne', json: 'data/pecherzyki.json', glb: 'models/pecherzyki.glb', ctx: 'models/pecherzyki_ctx.glb', initDir: [0, 0.05, 1],
    regions: [['all', 'Wszystko'], ['drogi', 'Oskrzeliki'], ['pecherzyki', 'Pęcherzyki i woreczki'], ['naczynia', 'Naczynia'], ['sciana', 'Mięśnie, włókna, sploty']],
    presets: [['Przód', [0, 0.05, 1]], ['Skos', [0.6, 0.3, 0.8]], ['Tył', [0, 0.05, -1]]],
  },
  serce: {
    title: 'Serce', json: 'data/serce.json', glb: 'models/serce.glb', ctx: 'models/serce_ctx.glb', initDir: [0.1, 0.1, 1],
    regions: [['all', 'Wszystko'], ['jamy', 'Przedsionki, komory, przegroda'], ['wnetrze', 'Zastawki i aparat podzastawkowy'], ['naczynia', 'Naczynia']],
    presets: [['Przód', [0.1, 0.1, 1]], ['Tył', [0, 0.1, -1]], ['Z lewej', [1, 0.2, 0.2]], ['Od góry', [0, 1, 0.3]]],
  },
  miesniowy: {
    title: 'Układ mięśniowy', json: 'data/miesniowy.json', glb: 'models/miesniowy.glb', skeleton: 'models/szkielet.glb', layers: true,
    regions: [['all', 'Całe ciało'], ['glowa', 'Głowa'], ['szyja', 'Szyja'], ['tulow', 'Klatka piersiowa i brzuch'], ['grzbiet', 'Grzbiet'], ['kg', 'Kończyna górna'], ['kd', 'Kończyna dolna']],
    presets: [['Przód', FRONT], ['Tył', BACK]],
  },
};
// Działy na stronie głównej: [id, tytuł, systemy (podwidoki), grupa, krótki opis]
const GROUPS = [['pokarmowy', 'Układ pokarmowy'], ['moczowy', 'Układ moczowy'], ['rozrodczy', 'Układ rozrodczy'], ['hormonalny', 'Układ hormonalny'],
  ['oddechowy', 'Układ oddechowy'], ['krazenia', 'Układ krążenia'], ['miesniowy', 'Układ mięśniowy'], ['zdjecia', 'Zdjęcia z zajęć'], ['genetyka', 'Genetyka']];
const TABS = [
  ['pokarmowy', 'Układ pokarmowy', ['pokarmowy'], 'pokarmowy', 'Cały przewód pokarmowy z gruczołami'],
  ['watroba', 'Wątroba', ['watroba'], 'pokarmowy', 'Płaty, segmenty, więzadła, naczynia, drogi żółciowe'],
  ['trzustka', 'Trzustka', ['trzustka'], 'pokarmowy', 'Części trzustki, przewody, dwunastnica'],
  ['jama', 'Jama ustna i język', ['jama'], 'pokarmowy', 'Podniebienie, ślinianki, język'],
  ['karta', 'Karta pracy (pokarmowy)', ['sciana', 'pierscien', 'grzbiet'], 'pokarmowy', 'Ściana przewodu K23, pierścień Waldeyera, grzbiet języka'],
  ['moczowy', 'Układ moczowy – topografia', ['moczowy'], 'moczowy', 'Nerki, nadnercza, moczowody, pęcherz, naczynia'],
  ['nerka', 'Nerka – przekrój', ['nerka'], 'moczowy', 'Kora, rdzeń, kielichy, miedniczka'],
  ['nefron', 'Nefron i ciałko nerkowe', ['nefron'], 'moczowy', 'Model K13: strefy A–F'],
  ['pecherz', 'Pęcherz moczowy', ['pecherz'], 'moczowy', 'Trójkąt pęcherza, ujścia, gruczoł krokowy'],
  ['zenski', 'Układ rozrodczy żeński', ['zenski'], 'rozrodczy', 'Miednica żeńska – przekrój pośrodkowy'],
  ['meski', 'Układ rozrodczy męski', ['meski'], 'rozrodczy', 'Miednica męska – przekrój pośrodkowy'],
  ['zaplodnienie', 'Zapłodnienie i pierwsze dni ciąży', ['zaplodnienie'], 'rozrodczy', 'Od owulacji do zagnieżdżenia; plemnik i komórka jajowa'],
  ['hormony', 'Gruczoły i hormony', ['hormony'], 'hormonalny', 'Gruczoły dokrewne i ich hormony'],
  ['oddechowy', 'Układ oddechowy', ['oddechowy'], 'oddechowy', 'Krtań, tchawica, oskrzela, płuca i segmenty'],
  ['pecherzyki', 'Pęcherzyki płucne', ['pecherzyki'], 'oddechowy', 'Oskrzeliki, pęcherzyki, naczynia'],
  ['serce', 'Serce', ['serce'], 'krazenia', 'Jamy serca, zastawki, naczynia'],
  ['miesniowy', 'Układ mięśniowy', ['miesniowy'], 'miesniowy', 'Mięśnie opisane na rycinach'],
  ['zdjecia', 'Test na zdjęciach', [], 'zdjecia', 'Zdjęcia i ryciny z zajęć – podpisy zasłonięte, wpisz nazwę'],
  ['genetyka', 'Genetyka – fiszki', [], 'genetyka', '200 pojęć z genetyki'],
];
const SUBNAMES = { sciana: 'Ściana przewodu (4 odcinki)', pierscien: 'Pierścień limfatyczny gardła', grzbiet: 'Grzbiet języka i brodawki' };
const viewState = {}, optState = {};
for (const [k, c] of Object.entries(SYSTEMS)) { if (c.views) viewState[k] = c.views[0][0]; optState[k] = {}; for (const o of c.opts || []) optState[k][o[0]] = o[2]; }
const LAYER_NAMES = { 1: 'warstwa powierzchowna', 2: 'warstwa środkowa', 3: 'warstwa głęboka' };

// ---------- three.js ----------
const canvas = $('#c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x1a2029);
const camera = new THREE.PerspectiveCamera(35, 1, 0.005, 30);
const controls = new OrbitControls(camera, canvas);
controls.enableDamping = true; controls.dampingFactor = 0.12; controls.screenSpacePanning = true;
scene.add(new THREE.HemisphereLight(0xffffff, 0x445566, 1.4));
const key = new THREE.DirectionalLight(0xffffff, 1.6); key.position.set(0.6, 1, 1.2); camera.add(key);
const fill = new THREE.DirectionalLight(0xffffff, 0.6); fill.position.set(-1, -0.3, -0.5); camera.add(fill);
scene.add(camera);
const clipZ = new THREE.Plane(new THREE.Vector3(0, 0, -1), 1e3), clipX = new THREE.Plane(new THREE.Vector3(-1, 0, 0), 1e3);
renderer.clippingPlanes = [clipZ, clipX];
function resize() {
  const r = canvas.parentElement.getBoundingClientRect();
  renderer.setSize(r.width, r.height, false);
  camera.aspect = r.width / Math.max(1, r.height); camera.updateProjectionMatrix();
}
window.addEventListener('resize', resize);

// ---------- state ----------
const loaded = {};        // sys -> { S, byId, root, nameIndex, skel, box }
let sys = null, S = [], byId = {}, nameIndex = null;
let mode = 'learn', region = 'all', layerMin = 1;
let selected = null, quiz = null;
const undoStack = [];
const fadeEl = $('#fade');

function makeMat(color) { return new THREE.MeshStandardMaterial({ color: new THREE.Color(color), roughness: 0.55, metalness: 0, side: THREE.DoubleSide }); }
function gltfLoad(url, onProg) {
  const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder);
  return new Promise((res, rej) => loader.load(url, res, onProg, rej));
}
function embedded(key) { return window.__EMBED && window.__EMBED[key]; }

async function loadSystem(name) {
  if (loaded[name]) return loaded[name];
  const cfg = SYSTEMS[name];
  $('#loading').classList.remove('hidden'); $('#lp').textContent = '';
  const meta = embedded(name) ? embedded(name).json : await (await fetch(cfg.json)).json();
  const gltf = await gltfLoad(embedded(name) ? embedded(name).glb : cfg.glb, e => { if (e.total) $('#lp').textContent = Math.round(100 * e.loaded / e.total) + '%'; });
  const root = gltf.scene; root.updateMatrixWorld(true);
  const meshesByName = {};
  root.traverse(o => { if (o.isMesh) meshesByName[o.name] = o; else if (o.children.length === 1 && o.children[0].isMesh) meshesByName[o.name] = o.children[0]; });
  const bid = {};
  for (const m of meta) {
    const meshes = [];
    for (const s of (m.sides || ['C'])) {
      const mesh = meshesByName[s === 'C' ? m.id : `${m.id}__${s}`];
      if (mesh) { mesh.userData = { id: m.id, side: s, on: !m.hidden }; meshes.push(mesh); }
    }
    if (!meshes.length) { console.warn('brak siatki', m.id); continue; }
    const mat = makeMat(m.color);
    for (const mesh of meshes) { mesh.geometry.computeVertexNormals(); mesh.material = mat; }
    bid[m.id] = { meta: m, meshes, mat, semi: false };
  }
  const L = { S: meta.filter(m => bid[m.id]), byId: bid, root, nameIndex: null, skel: null };
  L.nameIndex = buildIndex(L.S);
  scene.add(root);
  L.ctx = [];
  if (cfg.ctx) {
    try {
      const cx = await gltfLoad(embedded(name + '_ctx') || cfg.ctx);
      cx.scene.traverse(o => { if (o.isMesh) {
        const glass = /glass/.test(o.name) || /glass/.test(o.parent && o.parent.name || '');
        const vc = !!o.geometry.attributes.color;
        o.material = new THREE.MeshStandardMaterial({ color: vc ? 0xffffff : 0xd8c8c0, vertexColors: vc, roughness: 0.7, side: THREE.DoubleSide,
          transparent: glass, opacity: glass ? 0.28 : 1, depthWrite: !glass });
        o.renderOrder = glass ? 3 : 0; o.geometry.computeVertexNormals();
        const vm = /__v_(\w+)/.exec(o.name) || /__v_(\w+)/.exec(o.parent && o.parent.name || ''); if (vm) o.userData.ctxView = vm[1]; } });
      cx.scene.updateMatrixWorld(true); L.ctx.push(cx.scene); scene.add(cx.scene);
    } catch (e) { console.warn('kontekst', e); }
  }
  if (cfg.skeleton) {
    try {
      const sk = await gltfLoad(embedded('szkielet') || cfg.skeleton);
      sk.scene.traverse(o => { if (o.isMesh) { o.material = new THREE.MeshStandardMaterial({ color: 0xe9e2cf, roughness: 0.8, transparent: true, opacity: 0.35, depthWrite: false, side: THREE.DoubleSide }); o.renderOrder = 1; o.geometry.computeVertexNormals(); } });
      L.skel = sk.scene; scene.add(sk.scene);
    } catch (e) { console.warn('szkielet', e); }
  }
  L.box = new THREE.Box3().setFromObject(root); for (const c of L.ctx) L.box.expandByObject(c);
  loaded[name] = L;
  $('#loading').classList.add('hidden');
  return L;
}

async function setSystem(name) {
  if (name === sys) return;
  const L = await loadSystem(name);
  sys = name; S = L.S; byId = L.byId; nameIndex = L.nameIndex;
  for (const [k, v] of Object.entries(loaded)) { v.root.visible = k === name; if (v.skel) v.skel.visible = k === name && $('#optSkel').checked; for (const c of v.ctx || []) c.visible = k === name; }
  const cfg = SYSTEMS[name];
  const tab = TABS.find(t => t[2].includes(name));
  $('#secTitle').textContent = tab[1];
  $('#subtabs').classList.toggle('hidden', tab[2].length < 2);
  $('#subtabs').innerHTML = tab[2].length < 2 ? '' : tab[2].map(k => `<button data-sys="${k}" class="${k === name ? 'active' : ''}">${SUBNAMES[k]}</button>`).join('');
  $('#subtabs').querySelectorAll('button').forEach(b => b.onclick = () => setSystem(b.dataset.sys).catch(err));
  $('#viewBox').innerHTML = (cfg.views ? `<div class="seg small">${cfg.views.map(([k, t]) => `<button data-view="${k}" class="${viewState[name] === k ? 'active' : ''}">${t}</button>`).join('')}</div>` : '') +
    (cfg.opts || []).map(([k, t]) => `<label><input type="checkbox" data-opt="${k}" ${optState[name][k] ? 'checked' : ''}> ${t}</label>`).join('') +
    `<div class="row presets">${(cfg.presets || []).map((p, i) => `<button data-preset="${i}">${p[0]}</button>`).join('')}</div>`;
  $('#viewBox').querySelectorAll('[data-view]').forEach(b => b.onclick = () => setView(b.dataset.view));
  $('#viewBox').querySelectorAll('[data-opt]').forEach(c => c.onchange = () => setOpt(c.dataset.opt, c.checked));
  $('#viewBox').querySelectorAll('[data-preset]').forEach(b => b.onclick = () => preset(+b.dataset.preset));
  $('#regions').innerHTML = cfg.regions.map(([k, t]) => `<button data-region="${k}"${k === 'all' ? ' class="active"' : ''}>${t}</button>`).join('');
  document.querySelectorAll('#regions button').forEach(b => b.onclick = () => { setRegion(b.dataset.region); if (mode !== 'learn') startQuiz(); });
  region = 'all'; layerMin = 1; $('#layer').value = '1';
  $('#layerBox').classList.toggle('hidden', !cfg.layers);
  $('#optPok').classList.toggle('hidden', name !== 'pokarmowy');
  $('#clipZ').value = 0; $('#clipX').value = 0; updateClip();
  undoStack.length = 0; selected = null; $('#info').classList.add('hidden');
  document.title = `${cfg.title} 3D – quiz anatomiczny`;
  buildTree(); applyVisuals(); resize();
  { const c = L.box.getCenter(new THREE.Vector3()); controls.target.copy(c); camera.position.copy(c).add(new THREE.Vector3(...(cfg.initDir || [0, 0, 1])).normalize()); }
  frame(visibleIds(), false);
  if (location.hash.slice(1) !== name) history.replaceState(null, '', '#' + name);
  if (mode !== 'learn') startQuiz(); else { quiz = null; $('#quiz').classList.add('hidden'); $('#summary').classList.add('hidden'); }
}

// ---------- visibility ----------
function inRegion(meta) { return region === 'all' || (SYSTEMS[sys].regionBySide ? meta.sides.some(s => s[0] === region) : meta.region === region); }
function viewOk(meta) { return !meta.view || !SYSTEMS[sys].views || meta.view === viewState[sys]; }
function optOk(meta) { return !meta.opt || !!optState[sys][meta.opt]; }
function layerOk(meta) { return !SYSTEMS[sys].layers || !meta.layer || meta.layer >= layerMin; }
function shown(meta) { return inRegion(meta) && layerOk(meta) && viewOk(meta) && optOk(meta); }
function entryOn(id) { return byId[id].meshes.some(m => m.userData.on); }
function visibleIds() { return S.filter(m => entryOn(m.id) && shown(m)).map(m => m.id); }
function meshShown(mesh) { const o = byId[mesh.userData.id]; return mesh.userData.on && shown(o.meta) && (!SYSTEMS[sys].regionBySide || region === 'all' || mesh.userData.side[0] === region); }
function applyVisuals() {
  const fade = parseFloat(fadeEl.value);
  const focusIds = new Set();
  if (quiz && quiz.current && mode === 'type') focusIds.add(quiz.current);
  if (quiz && quiz.reveal) focusIds.add(quiz.reveal);
  if (selected) focusIds.add(selected);
  const fadeOthers = (mode === 'learn' && selected && $('#optDim').checked) || (mode === 'type' && quiz && quiz.current && $('#optFade').checked) || (quiz && quiz.reveal && mode === 'type');
  for (const m of S) {
    const o = byId[m.id];
    for (const mesh of o.meshes) mesh.visible = meshShown(mesh);
    let opacity = o.semi ? 0.3 : 1, emissive = 0, ei = 0;
    if (quiz && quiz.wrongClick === m.id) { emissive = 0xff2222; ei = 0.5; }
    else if (focusIds.has(m.id)) {
      opacity = 1;
      if (quiz && quiz.current === m.id && mode === 'type') { emissive = 0xffc400; ei = 0.55; }
      else if (quiz && quiz.reveal === m.id) { emissive = 0x22ff66; ei = 0.5; }
      else { emissive = 0x3399ff; ei = 0.5; }
    } else if (fadeOthers && focusIds.size) opacity = Math.min(opacity, 1 - fade);
    o.mat.emissive.setHex(emissive); o.mat.emissiveIntensity = ei;
    o.mat.opacity = opacity; o.mat.transparent = opacity < 1; o.mat.depthWrite = opacity >= 1;
    for (const mesh of o.meshes) mesh.renderOrder = opacity < 1 ? 2 : 0;
  }
  const L = loaded[sys]; if (L && L.skel) L.skel.visible = $('#optSkel').checked;
  if (L) for (const c of L.ctx) c.traverse(o => { if (o.isMesh && o.userData.ctxView) o.visible = o.userData.ctxView === viewState[sys]; });
  updateTreeState(); updateHiddenList();
}
fadeEl.addEventListener('input', applyVisuals);
$('#optDim').addEventListener('change', applyVisuals);
$('#optSkel').addEventListener('change', applyVisuals);
$('#layer').addEventListener('change', e => { layerMin = parseInt(e.target.value); if (selected && !shown(byId[selected].meta)) select(null); applyVisuals(); if (mode !== 'learn') startQuiz(); });

// ---------- undo-able visibility changes ----------
function setOn(meshes, val, label) {
  const changes = [];
  for (const mesh of meshes) if (mesh.userData.on !== val) { changes.push([mesh, mesh.userData.on]); mesh.userData.on = val; }
  if (changes.length) { undoStack.push({ changes, label }); if (undoStack.length > 200) undoStack.shift(); }
  $('#undoBtn').disabled = !undoStack.length;
  return changes.length;
}
function undo() {
  const u = undoStack.pop(); if (!u) return;
  for (const [mesh, prev] of u.changes) mesh.userData.on = prev;
  $('#undoBtn').disabled = !undoStack.length;
  toast('Cofnięto: ' + u.label); applyVisuals();
}
function allMeshes() { return S.flatMap(m => byId[m.id].meshes); }
function hideEntry(id) {
  if (!id) return;
  setOn(byId[id].meshes, false, 'ukrycie – ' + byId[id].meta.name);
  if (selected === id) select(null); else applyVisuals();
  toast('Ukryto: ' + byId[id].meta.name + ' (Ctrl+Z – cofnij)');
}
function hideMesh(mesh) {
  const o = byId[mesh.userData.id];
  setOn([mesh], false, 'ukrycie – ' + o.meta.name);
  if (selected === o.meta.id && !entryOn(o.meta.id)) select(null); else applyVisuals();
  toast('Ukryto: ' + o.meta.name + sideLabel(mesh) + ' (Ctrl+Z – cofnij)');
}
function sideLabel(mesh) { const sn = byId[mesh.userData.id].meta.sideNames; if (sn && sn[mesh.userData.side]) return ` (${sn[mesh.userData.side]})`; return mesh.userData.side === 'L' ? ' (lewy)' : mesh.userData.side === 'R' ? ' (prawy)' : ''; }
function setView(v) {
  viewState[sys] = v; document.querySelectorAll('#viewBox [data-view]').forEach(b => b.classList.toggle('active', b.dataset.view === v));
  if (selected && !shown(byId[selected].meta)) select(null);
  applyVisuals(); if (mode !== 'learn') startQuiz();
}
function setOpt(k, val) { optState[sys][k] = val; const c = document.querySelector(`#viewBox [data-opt="${k}"]`); if (c) c.checked = val; if (selected && !shown(byId[selected].meta)) select(null); applyVisuals(); if (mode !== 'learn') startQuiz(); }
function preset(i) {
  const p = SYSTEMS[sys].presets[i]; if (!p) return;
  const d = new THREE.Vector3(...p[1]).normalize(), dist = camera.position.distanceTo(controls.target);
  camera.position.copy(controls.target).addScaledVector(d, dist); controls.update(); frame(visibleIds(), false);
}
function showOnly(id) {
  const keep = new Set(byId[id].meshes);
  const changes = [];
  for (const mesh of allMeshes()) { const v = keep.has(mesh); if (mesh.userData.on !== v) { changes.push([mesh, mesh.userData.on]); mesh.userData.on = v; } }
  if (changes.length) undoStack.push({ changes, label: 'pokaż tylko – ' + byId[id].meta.name });
  $('#undoBtn').disabled = !undoStack.length;
  if (!shown(byId[id].meta)) { const mm = byId[id].meta; if (!inRegion(mm)) { region = 'all'; markRegion(); } if (!layerOk(mm)) { layerMin = 1; $('#layer').value = '1'; } if (!viewOk(mm)) viewState[sys] = mm.view; if (!optOk(mm)) optState[sys][mm.opt] = true; }
  applyVisuals(); focusOn(id);
}
function showAllDefault() {
  const changes = [];
  for (const m of S) for (const mesh of byId[m.id].meshes) { const v = !m.hidden; if (mesh.userData.on !== v) { changes.push([mesh, mesh.userData.on]); mesh.userData.on = v; } byId[m.id].semi = false; }
  if (changes.length) undoStack.push({ changes, label: 'pokaż wszystko' });
  $('#undoBtn').disabled = !undoStack.length;
  layerMin = 1; $('#layer').value = '1'; $('#clipZ').value = 0; $('#clipX').value = 0; updateClip();
  applyVisuals(); frame(visibleIds());
}
let toastT = null;
function toast(t) { const el = $('#toast'); el.textContent = t; el.classList.remove('hidden'); clearTimeout(toastT); toastT = setTimeout(() => el.classList.add('hidden'), 2200); }

function updateHiddenList() {
  const items = S.filter(m => !m.hidden && byId[m.id].meshes.some(x => !x.userData.on));
  $('#hiddenCount').textContent = `(${items.length})`; $('#restoreAll').disabled = !items.length;
  const ul = $('#hiddenList');
  ul.innerHTML = items.map(m => `<li data-id="${m.id}"><span>${mode === 'learn' ? m.name : '•••'}${byId[m.id].meshes.some(x => x.userData.on) ? ' <small>(jedna strona)</small>' : ''}</span><button class="small" title="Przywróć">↺</button></li>`).join('');
  ul.querySelectorAll('li').forEach(li => li.querySelector('button').onclick = () => { const id = li.dataset.id; setOn(byId[id].meshes, true, 'przywrócenie – ' + byId[id].meta.name); applyVisuals(); });
}
$('#restoreAll').onclick = () => { setOn(S.filter(m => !m.hidden).flatMap(m => byId[m.id].meshes), true, 'przywrócenie wszystkich'); applyVisuals(); };
$('#undoBtn').onclick = undo;
$('#showAll').onclick = showAllDefault;
$('#resetCam').onclick = () => frame(visibleIds());

// ---------- przekrój ----------
function updateClip() {
  const L = loaded[sys]; if (!L) return;
  const b = L.box, tz = parseInt($('#clipZ').value) / 100, tx = parseInt($('#clipX').value) / 100;
  clipZ.normal.set(0, 0, -1); clipZ.constant = tz <= 0 ? 1e3 : b.max.z - tz * (b.max.z - b.min.z);
  if (tx === 0) { clipX.normal.set(-1, 0, 0); clipX.constant = 1e3; }
  else if (tx > 0) { clipX.normal.set(-1, 0, 0); clipX.constant = b.max.x - tx * (b.max.x - b.min.x); }      // od lewej strony ciała (+X)
  else { clipX.normal.set(1, 0, 0); clipX.constant = -(b.min.x - tx * (b.max.x - b.min.x)); }              // od prawej strony ciała (−X)
}
$('#clipZ').addEventListener('input', updateClip);
$('#clipX').addEventListener('input', updateClip);
function unclipped(p) { return clipZ.distanceToPoint(p) >= 0 && clipX.distanceToPoint(p) >= 0; }

// ---------- camera ----------
function boxOf(ids) {
  const box = new THREE.Box3();
  for (const id of ids) for (const mesh of byId[id].meshes) if (mesh.visible || ids.length === 1) box.expandByObject(mesh);
  return box;
}
function frame(ids, anim = true) {
  if (!ids.length) return;
  const box = boxOf(ids); if (box.isEmpty()) return;
  const center = box.getCenter(new THREE.Vector3());
  const dir = new THREE.Vector3().subVectors(camera.position, controls.target);
  if (dir.lengthSq() < 1e-8) dir.set(0, 0, 1);
  dir.normalize();
  const up = camera.up.clone(), right = new THREE.Vector3().crossVectors(up, dir).normalize(); const u2 = new THREE.Vector3().crossVectors(dir, right).normalize();
  let w = 0, h = 0, d = 0;
  for (let k = 0; k < 8; k++) {
    const p = new THREE.Vector3(k & 1 ? box.max.x : box.min.x, k & 2 ? box.max.y : box.min.y, k & 4 ? box.max.z : box.min.z).sub(center);
    w = Math.max(w, Math.abs(p.dot(right))); h = Math.max(h, Math.abs(p.dot(u2))); d = Math.max(d, Math.abs(p.dot(dir)));
  }
  const pad = ids.length === 1 ? 1.9 : 1.1;
  w = Math.max(w, 0.02) * pad; h = Math.max(h, 0.02) * pad;
  const vf = THREE.MathUtils.degToRad(camera.fov / 2), hf = Math.atan(Math.tan(vf) * camera.aspect);
  const dist = Math.max(h / Math.tan(vf), w / Math.tan(hf)) + d;
  flyTo(center, center.clone().add(dir.multiplyScalar(dist)), anim);
}
let fly = null;
function flyTo(target, pos, anim = true) {
  if (!anim) { fly = null; controls.target.copy(target); camera.position.copy(pos); controls.update(); return; }
  fly = { t0: performance.now(), dur: 550, fromT: controls.target.clone(), toT: target.clone(), fromP: camera.position.clone(), toP: pos.clone() };
}
function focusOn(id) { frame([id]); }

// ---------- picking: tylko widoczne, nieprzezroczyste, nieprzecięte; szkielet tła nigdy ----------
const ray = new THREE.Raycaster();
function pickMeshAt(clientX, clientY) {
  const r = canvas.getBoundingClientRect();
  const p = new THREE.Vector2(((clientX - r.left) / r.width) * 2 - 1, -((clientY - r.top) / r.height) * 2 + 1);
  ray.setFromCamera(p, camera);
  const cands = [];
  for (const m of S) { const o = byId[m.id]; if (o.mat.opacity < 0.5) continue; for (const mesh of o.meshes) if (mesh.visible) cands.push(mesh); }
  const hits = ray.intersectObjects(cands, false).filter(h => unclipped(h.point));
  return hits.length ? hits[0].object : null;
}
function pickAt(x, y) { const m = pickMeshAt(x, y); return m ? m.userData.id : null; }

// klik / dwuklik / przytrzymanie
let down = null, clickTimer = null, lastUp = null, pressTimer = null;
canvas.addEventListener('pointerdown', e => {
  down = { x: e.clientX, y: e.clientY, t: performance.now(), type: e.pointerType };
  clearTimeout(pressTimer);
  if (e.pointerType !== 'mouse') pressTimer = setTimeout(() => {
    if (!down) return; const mesh = pickMeshAt(down.x, down.y); down = null;
    if (mesh) { hideMesh(mesh); if (navigator.vibrate) navigator.vibrate(30); }
  }, 600);
});
canvas.addEventListener('pointermove', e => {
  if (down && Math.hypot(e.clientX - down.x, e.clientY - down.y) > 8) clearTimeout(pressTimer);
  const tip = $('#hover');
  if (e.pointerType !== 'mouse' || mode !== 'learn' || down) { tip.classList.add('hidden'); return; }
  const id = pickAt(e.clientX, e.clientY);
  if (!id) { tip.classList.add('hidden'); return; }
  const r = canvas.getBoundingClientRect();
  tip.textContent = byId[id].meta.name; tip.style.left = (e.clientX - r.left + 14) + 'px'; tip.style.top = (e.clientY - r.top + 10) + 'px';
  tip.classList.remove('hidden');
});
canvas.addEventListener('pointerup', e => {
  clearTimeout(pressTimer);
  if (!down) return; const moved = Math.hypot(e.clientX - down.x, e.clientY - down.y); down = null;
  if (moved > 6) return;
  const now = performance.now(), x = e.clientX, y = e.clientY;
  if (lastUp && now - lastUp.t < 320 && Math.hypot(x - lastUp.x, y - lastUp.y) < 12) {  // dwuklik = ukryj
    clearTimeout(clickTimer); lastUp = null;
    const mesh = pickMeshAt(x, y); if (mesh) hideMesh(mesh);
    return;
  }
  lastUp = { t: now, x, y };
  if (e.shiftKey) { const mesh = pickMeshAt(x, y); if (mesh) hideMesh(mesh); return; }
  const id = pickAt(x, y);
  // w nauce zaznaczamy od razu; w quizie „wskaż” czekamy, czy to nie dwuklik
  if (mode === 'point' && quiz && quiz.current && !quiz.answered) { clearTimeout(clickTimer); clickTimer = setTimeout(() => clickStructure(id), 330); }
  else clickStructure(id);
});
canvas.addEventListener('pointerleave', () => $('#hover').classList.add('hidden'));
canvas.addEventListener('contextmenu', e => e.preventDefault());

function clickStructure(id) {
  if (mode === 'learn') select(id);
  else if (mode === 'point' && quiz && quiz.current && !quiz.answered) answerPoint(id);
  else if (id && quiz && quiz.answered) showInfo(id);
}

// ---------- learn ----------
function select(id) {
  selected = id || null;
  if (selected) showInfo(selected); else $('#info').classList.add('hidden');
  applyVisuals();
}
function regionName(m) { return (SYSTEMS[sys].regions.find(r => r[0] === m.region) || [0, ''])[1]; }
function showInfo(id) {
  const o = byId[id], m = o.meta, info = $('#info');
  const syn = m.syn.filter(s => normalize(s) !== normalize(m.name)).slice(0, 4);
  const extra = [m.group, regionName(m)];
  if (m.layer && SYSTEMS[sys].layers) extra.push(LAYER_NAMES[m.layer]);
  info.innerHTML = `<h3>${m.name}</h3>
    <div class="meta">${extra.filter(Boolean).join(' · ')}${m.approx ? ' <span class="badge" title="Granice wyznaczone lub zamodelowane geometrycznie – przybliżone">granice przybliżone</span>' : ''}</div>
    ${syn.length ? `<div style="margin-top:6px;font-size:13px">Też: ${syn.join(', ')}</div>` : ''}
    ${(m.parents || []).length ? `<div style="font-size:13px;color:#9fb0c4">Część: ${m.parents.join(', ')}</div>` : ''}
    ${m.sideNames ? `<div style="font-size:13px;color:#9fb0c4">Na modelu: ${[...new Set(m.sides.map(s => m.sideNames[s] || s))].join(', ')}</div>` : ''}
    ${m.info ? `<div style="font-size:13px;color:#9fb0c4">${m.info}</div>` : ''}
    <div class="row" style="margin-top:8px">
      <button id="iHide" title="H">Ukryj (H)</button><button id="iOnly">Pokaż tylko to</button><button id="iUndo" ${undoStack.length ? '' : 'disabled'} title="Ctrl+Z">↶ Cofnij</button><button id="iAll">Pokaż wszystko</button>
    </div>
    <div class="row"><button id="iFocus">Przybliż</button><button id="iSemi">${o.semi ? 'Nieprzezroczysta' : 'Półprzezroczysta'}</button><button id="iClose">✕</button></div>`;
  info.classList.remove('hidden');
  $('#iHide').onclick = () => hideEntry(id);
  $('#iOnly').onclick = () => showOnly(id);
  $('#iUndo').onclick = () => { undo(); if (selected) showInfo(selected); };
  $('#iAll').onclick = () => { showAllDefault(); if (selected) showInfo(selected); };
  $('#iFocus').onclick = () => focusOn(id);
  $('#iSemi').onclick = () => { o.semi = !o.semi; showInfo(id); applyVisuals(); };
  $('#iClose').onclick = () => { if (mode === 'learn') select(null); else info.classList.add('hidden'); };
}
document.addEventListener('keydown', e => {
  if (fzOn || homeOn || zdOn) return;
  const typing = document.activeElement && ['INPUT', 'SELECT', 'TEXTAREA'].includes(document.activeElement.tagName) && document.activeElement.type !== 'range' && document.activeElement.type !== 'checkbox';
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'z' && !typing) { e.preventDefault(); undo(); if (selected && mode === 'learn') showInfo(selected); return; }
  if (typing) return;
  if ((e.key === 'h' || e.key === 'H') && selected) { e.preventDefault(); hideEntry(selected); }
  if (e.key === 'Escape' && mode === 'learn') select(null);
  if (e.key === 'Enter' && quiz && quiz.answered && !$('#qnext').classList.contains('hidden')) { e.preventDefault(); nextQuestion(); }
});

// ---------- tree ----------
function buildTree() {
  const tree = $('#tree'); tree.innerHTML = '';
  const groups = [];
  for (const m of S) { let g = groups.find(g => g.name === m.group); if (!g) groups.push(g = { name: m.group, items: [] }); g.items.push(m); }
  for (const g of groups) {
    const div = document.createElement('div'); div.className = 'grp';
    div.innerHTML = `<div class="gh"><span class="caret">▸</span> ${g.name} <small>(${g.items.length})</small><span class="tog"><button data-a="vis" title="Pokaż/ukryj grupę">👁</button><button data-a="semi" title="Półprzezroczysta grupa">◐</button></span></div><ul class="hidden"></ul>`;
    const ul = div.querySelector('ul');
    for (const m of g.items) {
      const li = document.createElement('li'); li.dataset.id = m.id;
      li.innerHTML = `<input type="checkbox"><span class="sw" style="background:${m.color}"></span><span class="nm">${m.name}</span>`;
      li.querySelector('input').addEventListener('click', e => { e.stopPropagation(); setOn(byId[m.id].meshes, e.target.checked, (e.target.checked ? 'pokazanie – ' : 'ukrycie – ') + m.name); applyVisuals(); });
      li.addEventListener('click', () => {
        if (mode !== 'learn') return;
        if (!entryOn(m.id)) setOn(byId[m.id].meshes, true, 'pokazanie – ' + m.name);
        if (!inRegion(m)) { region = 'all'; markRegion(); }
        if (!layerOk(m)) { layerMin = 1; $('#layer').value = '1'; }
        if (!viewOk(m)) setView(m.view);
        if (!optOk(m)) setOpt(m.opt, true);
        select(m.id); focusOn(m.id); closeSide();
      });
      ul.appendChild(li);
    }
    div.querySelector('.gh').addEventListener('click', e => {
      const a = e.target.dataset.a;
      if (a === 'vis') { const any = g.items.some(m => entryOn(m.id)); setOn(g.items.flatMap(m => byId[m.id].meshes), !any, (any ? 'ukrycie grupy – ' : 'pokazanie grupy – ') + g.name); applyVisuals(); return; }
      if (a === 'semi') { const any = g.items.some(m => byId[m.id].semi); g.items.forEach(m => byId[m.id].semi = !any); applyVisuals(); return; }
      ul.classList.toggle('hidden'); div.querySelector('.caret').textContent = ul.classList.contains('hidden') ? '▸' : '▾';
    });
    tree.appendChild(div);
  }
}
function updateTreeState() {
  const learn = mode === 'learn';
  document.querySelectorAll('#tree li').forEach(li => {
    const o = byId[li.dataset.id]; if (!o) return;
    li.querySelector('input').checked = entryOn(li.dataset.id);
    li.classList.toggle('off', !shown(o.meta));
    li.classList.toggle('sel', li.dataset.id === selected);
    li.querySelector('.nm').style.visibility = learn ? 'visible' : 'hidden';
  });
  $('#count').textContent = `(${S.length})`;
}
$('#search').addEventListener('input', e => {
  const q = normalize(e.target.value);
  document.querySelectorAll('#tree .grp').forEach(g => {
    let any = false;
    g.querySelectorAll('li').forEach(li => { const m = byId[li.dataset.id].meta; const hit = !q || normalize(m.name).includes(q) || m.syn.some(s => normalize(s).includes(q)); li.classList.toggle('hidden', !hit); any = any || hit; });
    g.classList.toggle('hidden', !any); if (q) g.querySelector('ul').classList.remove('hidden');
  });
});

// ---------- regions, systems, modes ----------
function markRegion() { document.querySelectorAll('#regions button').forEach(b => b.classList.toggle('active', b.dataset.region === region)); }
function setRegion(r) {
  region = r; markRegion();
  if (selected && !shown(byId[selected].meta)) select(null);
  applyVisuals(); frame(visibleIds());
}
window.addEventListener('hashchange', () => route());
function route() {
  const h = decodeURIComponent(location.hash.slice(1));
  if (!h) return openHome();
  if (h === 'genetyka') return openFiszki();
  if (h === 'zdjecia' || h.startsWith('zdjecia/')) return openZdjecia(h.split('/')[1] || '');
  if (SYSTEMS[h]) return (h !== sys || fzOn || homeOn || zdOn || !init3d.p) ? open3d(h) : null;
  const t = TABS.find(t => t[0] === h);
  if (t && t[2].length) return open3d(t[2][0]);
  return openHome();
}
function openTab(id) {
  if (id === 'zdjecia') { location.hash = 'zdjecia'; return; }
  const t = TABS.find(t => t[0] === id); if (!t) return;
  location.hash = t[2].length ? (t[2].includes(sys) ? sys : t[2][0]) : id;
}

// ---------- strona główna: kafelki w przewijanym sliderze ----------
let homeOn = false, homeBuilt = false;
function thumb(id) { return (window.__EMBED && window.__EMBED.thumbs && window.__EMBED.thumbs[id]) || `thumbs/${id}.jpg`; }
function plural(n) { return n === 1 ? 'struktura' : (n % 10 >= 2 && n % 10 <= 4 && (n % 100 < 12 || n % 100 > 14)) ? 'struktury' : 'struktur'; }
function buildHome() {
  homeBuilt = true;
  $('#homeGroups').innerHTML = GROUPS.map(([g, t]) => `<button data-g="${g}">${t}</button>`).join('');
  $('#track').innerHTML = TABS.map(([id, title, systems, g, line]) => {
    const n = COUNTS[id] || 0, unit = id === 'genetyka' ? 'pojęć' : plural(n), extra = id === 'zdjecia' && COUNTS.zdjecia_n ? ` · ${COUNTS.zdjecia_n} zdjęć` : '';
    return `<button class="tile" data-tab="${id}" data-g="${g}"><span class="tile-img"><img src="${thumb(id)}" alt="" loading="lazy" draggable="false"></span>` +
      `<span class="tile-g">${GROUPS.find(x => x[0] === g)[1]}</span><span class="tile-t">${title}</span><span class="tile-l">${line}</span>` +
      `<span class="tile-n">${n} ${unit}${systems.length > 1 ? ` · ${systems.length} widoki` : ''}${extra}</span></button>`;
  }).join('');
  const track = $('#track');
  track.querySelectorAll('.tile').forEach(b => b.onclick = e => { if (track.dataset.dragged === '1') { e.preventDefault(); return; } openTab(b.dataset.tab); });
  $('#homeGroups').querySelectorAll('button').forEach(b => b.onclick = () => { const t = track.querySelector(`.tile[data-g="${b.dataset.g}"]`); if (t) track.scrollTo({ left: t.offsetLeft - track.offsetLeft - 4, behavior: smoothB() }); });
  $('#slPrev').onclick = () => page(-1); $('#slNext').onclick = () => page(1);
  // przeciąganie myszą (dotyk przewija natywnie)
  let x0 = null, s0 = 0, moved = 0;
  track.addEventListener('pointerdown', e => { if (e.pointerType !== 'mouse' || e.button !== 0) return; x0 = e.clientX; s0 = track.scrollLeft; moved = 0; track.dataset.dragged = '0'; });
  window.addEventListener('pointermove', e => { if (x0 == null) return; const dx = e.clientX - x0; moved = Math.max(moved, Math.abs(dx)); if (moved > 6) { track.classList.add('dragging'); track.scrollLeft = s0 - dx; } });
  window.addEventListener('pointerup', () => { if (x0 == null) return; x0 = null; if (moved > 6) { track.dataset.dragged = '1'; track.classList.remove('dragging'); snapNearest(); setTimeout(() => { track.dataset.dragged = '0'; }, 50); } });
  track.addEventListener('scroll', () => { clearTimeout(buildHome.t); buildHome.t = setTimeout(updDots, 60); }, { passive: true });
  window.addEventListener('resize', () => { if (homeOn) updDots(); });
}
function smoothB() { return matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'; }
function perPage() { const t = $('#track'), f = t.querySelector('.tile'); if (!f) return 1; const w = f.getBoundingClientRect().width + 14; return Math.max(1, Math.floor((t.clientWidth + 14) / w)); }
function pages() { return Math.max(1, Math.ceil(TABS.length / perPage())); }
function curPage() { const t = $('#track'); if (t.scrollLeft + t.clientWidth >= t.scrollWidth - 4) return pages() - 1; const f = t.querySelector('.tile'); const w = f.getBoundingClientRect().width + 14; return Math.round(t.scrollLeft / (w * perPage())); }
function goPage(p) { const t = $('#track'), f = t.querySelector('.tile'), w = f.getBoundingClientRect().width + 14; p = Math.max(0, Math.min(pages() - 1, p)); t.scrollTo({ left: p * perPage() * w, behavior: smoothB() }); }
function page(d) { goPage(curPage() + d); }
function snapNearest() { const t = $('#track'), f = t.querySelector('.tile'), w = f.getBoundingClientRect().width + 14; t.scrollTo({ left: Math.round(t.scrollLeft / w) * w, behavior: smoothB() }); }
function updDots() {
  const n = pages(), c = curPage(), d = $('#slDots');
  if (d.children.length !== n) { d.innerHTML = Array.from({ length: n }, (_, i) => `<button aria-label="Strona ${i + 1}" data-p="${i}"></button>`).join(''); d.querySelectorAll('button').forEach(b => b.onclick = () => goPage(+b.dataset.p)); }
  [...d.children].forEach((b, i) => b.classList.toggle('active', i === c));
  const t = $('#track'); $('#slPrev').disabled = t.scrollLeft <= 2; $('#slNext').disabled = t.scrollLeft + t.clientWidth >= t.scrollWidth - 2;
  // aktywna grupa = grupa pierwszego widocznego kafelka
  const first = [...t.querySelectorAll('.tile')].find(x => x.offsetLeft - t.offsetLeft + x.offsetWidth / 2 >= t.scrollLeft);
  $('#homeGroups').querySelectorAll('button').forEach(b => b.classList.toggle('active', first && b.dataset.g === first.dataset.g));
}
function openHome() {
  homeOn = true; fzOn = false; if (fzMod) fzMod.setActive(false); leaveZd();
  document.body.classList.add('home-mode'); document.body.classList.remove('fz-mode');
  $('#layout').classList.add('hidden'); $('#fiszki').classList.add('hidden'); $('#home').classList.remove('hidden');
  document.title = 'Anatomia 3D – strona główna';
  if (!homeBuilt) buildHome();
  requestAnimationFrame(updDots);
  window.__homeReady = true;
}
function leaveHome() { homeOn = false; document.body.classList.remove('home-mode'); $('#home').classList.add('hidden'); }
document.addEventListener('keydown', e => {
  if (!homeOn) return;
  const tag = document.activeElement && document.activeElement.tagName;
  if (tag === 'INPUT' || tag === 'TEXTAREA') return;
  if (e.key === 'ArrowRight') { e.preventDefault(); page(1); } else if (e.key === 'ArrowLeft') { e.preventDefault(); page(-1); }
});
$('#homeBtn').onclick = () => { closeSide(); history.pushState(null, '', location.pathname + location.search + '#'); openHome(); };

// ---------- zakładka „Genetyka – fiszki” (bez 3D, moduł ładowany dopiero przy otwarciu) ----------
let fzOn = false, fzMod = null;
async function openFiszki() {
  leaveHome(); leaveZd(); fzOn = true; document.body.classList.add('fz-mode');
  $('#layout').classList.add('hidden'); $('#fiszki').classList.remove('hidden'); $('#subtabs').classList.add('hidden');
  $('#secTitle').textContent = 'Genetyka – fiszki';
  document.title = 'Genetyka – fiszki (200 pojęć)';
  if (location.hash !== '#genetyka') history.replaceState(null, '', '#genetyka');
  try {
    if (!fzMod) { fzMod = await import('./fiszki.js?v=20261214j1'); window.__fiszki = await fzMod.mount($('#fiszki')); }
    fzMod.setActive(fzOn);
  } catch (e) { $('#fiszki').textContent = 'Błąd wczytywania fiszek: ' + e.message; console.error(e); }
}
// ---------- „Test na zdjęciach” (bez 3D, moduł ładowany przy otwarciu) ----------
let zdOn = false, zdMod = null;
function leaveZd() { if (!zdOn) return; zdOn = false; document.body.classList.remove('zd-mode'); $('#zdjecia').classList.add('hidden'); if (zdMod) zdMod.setActive(false); }
async function openZdjecia(s) {
  leaveHome(); fzOn = false; document.body.classList.remove('fz-mode'); if (fzMod) fzMod.setActive(false); $('#fiszki').classList.add('hidden');
  zdOn = true; document.body.classList.add('zd-mode');
  $('#layout').classList.add('hidden'); $('#zdjecia').classList.remove('hidden'); $('#subtabs').classList.add('hidden');
  $('#secTitle').textContent = 'Test na zdjęciach';
  document.title = 'Test na zdjęciach – anatomia (zdjęcia z zajęć)';
  try {
    if (!zdMod) { zdMod = await import('./zdjecia.js?v=20261214j1'); window.__zdjecia = await zdMod.mount($('#zdjecia'), s); }
    else zdMod.route(s);
    zdMod.setActive(zdOn);
  } catch (e) { $('#zdjecia').textContent = 'Błąd wczytywania testu na zdjęciach: ' + e.message; console.error(e); }
}
function open3d(name) {
  const wasFz = fzOn || homeOn || zdOn; leaveHome(); leaveZd();
  fzOn = false; document.body.classList.remove('fz-mode'); if (fzMod) fzMod.setActive(false);
  $('#fiszki').classList.add('hidden'); $('#layout').classList.remove('hidden');
  if (!init3d.p) return init3d(name);
  if (name === sys && wasFz) {
    const tab = TABS.find(t => t[2].includes(name));
    $('#secTitle').textContent = tab[1];
    $('#subtabs').classList.toggle('hidden', tab[2].length < 2);
    document.title = `${SYSTEMS[name].title} 3D – quiz anatomiczny`;
    history.replaceState(null, '', '#' + name); resize(); return Promise.resolve();
  }
  return setSystem(name).then(resize).catch(err);
}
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
  return S.filter(m => shown(m) && (sys !== 'pokarmowy' || (
    ($('#optMuscles').checked || !m.muscle) && ($('#optPeri').checked || m.group !== 'Otrzewna') &&
    ($('#optSeg').checked ? m.alt !== 'lobe' : m.alt !== 'seg'))));
}
function startQuiz(ids) {
  if (mode === 'learn' || !sys) return;
  const poolAll = quizPool();
  let pool = ids ? ids.slice() : shuffle(poolAll.map(m => m.id));
  const n = $('#optCount').value;
  if (!ids && n !== 'all') pool = pool.slice(0, parseInt(n));
  const poolSet = new Set(poolAll.map(m => m.id)); if (ids) ids.forEach(i => poolSet.add(i));
  for (const m of S) {
    const meshes = byId[m.id].meshes;
    if (poolSet.has(m.id)) meshes.forEach(x => x.userData.on = true);
    if (sys === 'pokarmowy' && ((mode === 'point' && m.group === 'Otrzewna') || m.alt) && !poolSet.has(m.id)) meshes.forEach(x => x.userData.on = false);
    byId[m.id].semi = false;
  }
  undoStack.length = 0; $('#undoBtn').disabled = true;
  quiz = { list: pool, i: -1, score: 0, done: 0, mistakes: [], current: null, answered: false, reveal: null, wrongClick: null, hintLevel: 0 };
  $('#summary').classList.add('hidden'); $('#quiz').classList.remove('hidden');
  $('#qform').classList.toggle('hidden', mode !== 'type');
  frame(visibleIds(), false);
  nextQuestion();
}
function nextQuestion() {
  quiz.i++; quiz.answered = false; quiz.reveal = null; quiz.wrongClick = null; quiz.hintLevel = 0;
  $('#info').classList.add('hidden');
  if (quiz.i >= quiz.list.length) return finishQuiz();
  quiz.current = quiz.list[quiz.i];
  const o = byId[quiz.current], m = o.meta;
  if (!entryOn(m.id)) o.meshes.forEach(x => x.userData.on = true);
  $('#qfeedback').innerHTML = ''; $('#qnext').classList.add('hidden'); $('#qskip').classList.remove('hidden');
  if (mode === 'type') {
    $('#qprompt').innerHTML = 'Jak nazywa się <b>podświetlona</b> struktura?';
    $('#qinput').value = ''; $('#qinput').disabled = false; $('#qform').classList.remove('hidden');
    focusOn(quiz.current);
    setTimeout(() => $('#qinput').focus({ preventScroll: true }), 50);
    $('#qfocus').textContent = 'Pokaż strukturę';
  } else {
    $('#qprompt').innerHTML = `Wskaż (kliknij): <b>${m.name}</b> <small class="mid">— zasłonięte? dwuklik ukrywa wierzchnią strukturę</small>`;
    $('#qfocus').textContent = 'Cały widok';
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
  if (!quiz || quiz.answered || mode !== 'type' || !text.trim()) return null;
  const res = checkAnswer(text, quiz.current, nameIndex);
  const m = byId[quiz.current].meta;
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
  $('#qfeedback').innerHTML = `<span class="mid">Podpowiedź: ${nm.slice(0, n)}${nm.slice(n).replace(/[^\s-–]/g, '·')}</span>`;
};
$('#qskip').onclick = () => {
  if (!quiz || quiz.answered || !quiz.current) return;
  quiz.answered = true; quiz.done++; quiz.mistakes.push({ id: quiz.current, given: '(nie wiem)' });
  const m = byId[quiz.current].meta;
  $('#qfeedback').innerHTML = `<span class="mid">To jest: <b>${m.name}</b></span>`;
  if (mode === 'point') { quiz.reveal = quiz.current; byId[quiz.current].meshes.forEach(x => x.userData.on = true); focusOn(quiz.current); }
  applyVisuals();
  $('#qinput').disabled = true; $('#qnext').classList.remove('hidden'); $('#qskip').classList.add('hidden'); updateQuizHead();
};
$('#qnext').onclick = () => nextQuestion();
$('#qfocus').onclick = () => { if (!quiz) return; if (mode === 'type' && quiz.current) focusOn(quiz.current); else frame(visibleIds()); };
function answerPoint(id) {
  if (!id || !quiz || quiz.answered) return;
  quiz.answered = true; quiz.done++;
  const target = quiz.current, m = byId[target].meta;
  if (id === target) { quiz.score++; quiz.reveal = target; $('#qfeedback').innerHTML = `<span class="ok">✔ Dobrze!</span> To jest ${m.name}.`; }
  else {
    quiz.mistakes.push({ id: target, given: byId[id].meta.name });
    quiz.wrongClick = id; quiz.reveal = target; byId[target].meshes.forEach(x => x.userData.on = true);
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

// ---------- loop & start ----------
function tick(now) {
  if (fzOn || homeOn || zdOn) { requestAnimationFrame(tick); return; }
  if (fly) {
    const t = Math.min(1, (now - fly.t0) / fly.dur), k = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
    controls.target.lerpVectors(fly.fromT, fly.toT, k); camera.position.lerpVectors(fly.fromP, fly.toP, k);
    if (t >= 1) fly = null;
  }
  if (quiz && quiz.current && mode === 'type' && !quiz.answered) byId[quiz.current].mat.emissiveIntensity = 0.35 + 0.3 * Math.sin(now / 220);
  controls.update(); renderer.render(scene, camera); requestAnimationFrame(tick);
}
function err(e) { $('#loading').classList.remove('hidden'); $('#loading').textContent = 'Błąd wczytywania: ' + e.message; console.error(e); }
camera.position.set(0, 0, 2.2);
requestAnimationFrame(tick);
resize();
function init3d(name) { if (!init3d.p) init3d.p = setSystem(name).then(hooks3d).catch(err); return init3d.p; }
route();
function hooks3d() {
  window.__app = {
    get byId() { return byId; }, get S() { return S; }, get sys() { return sys; }, get quiz() { return quiz; }, get selected() { return selected; },
    setSystem, setMode, startQuiz, pickAt, pickMeshAt, camera, controls, render: () => renderer.render(scene, camera), select, setRegion,
    get nameIndex() { return nameIndex; }, checkAnswer, submitAnswer, clickStructure, hideEntry, hideMesh, showOnly, showAllDefault, undo, focusOn, frame,
    entryOn, visibleIds, setLayer: v => { $('#layer').value = String(v); $('#layer').dispatchEvent(new Event('change')); },
    setClip: (z, x) => { $('#clipZ').value = z; $('#clipX').value = x; updateClip(); },
    get undoDepth() { return undoStack.length; }, THREE, setView, setOpt, preset, SYSTEMS, TABS,
    screenOf: (id, side) => {   // punkt ekranu na siatce struktury (do testów)
      const o = byId[id]; const mesh = o.meshes.find(m => !side || m.userData.side === side) || o.meshes[0];
      const g = mesh.geometry, pos = g.attributes.position, idx = g.index, c = new THREE.Box3().setFromObject(mesh).getCenter(new THREE.Vector3());
      let best = null, bd = Infinity; const v = new THREE.Vector3(), a = new THREE.Vector3(), toCam = camera.position.clone().sub(c).normalize();
      const nt = idx ? idx.count / 3 : pos.count / 3, at = k => idx ? idx.getX(k) : k;
      for (let t = 0; t < nt; t += 2) {
        v.set(0, 0, 0); for (let k = 0; k < 3; k++) v.add(a.fromBufferAttribute(pos, at(3 * t + k)));
        v.multiplyScalar(1 / 3).applyMatrix4(mesh.matrixWorld);
        const d = v.distanceTo(c) - 0.3 * v.clone().sub(c).dot(toCam); if (d < bd) { bd = d; best = v.clone(); }
      }
      best.project(camera); const r = canvas.getBoundingClientRect();
      return { x: r.left + (best.x + 1) / 2 * r.width, y: r.top + (1 - best.y) / 2 * r.height };
    },
    view: (az) => { const t = controls.target.clone(), d = camera.position.distanceTo(t); camera.position.set(t.x + d * Math.sin(az), t.y, t.z + d * Math.cos(az)); controls.update(); },
  };
  window.__app.openFiszki = openFiszki; window.__app.open3d = open3d; window.__app.openHome = openHome; window.__app.openTab = openTab;
  window.__ready = true;
}
