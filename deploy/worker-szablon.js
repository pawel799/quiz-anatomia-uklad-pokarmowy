import f0 from "./f0.bin";
import f1 from "./f1.bin";
import f2 from "./f2.bin";
import f3 from "./f3.bin";
import f4 from "./f4.bin";
import f5 from "./f5.bin";
import f6 from "./f6.bin";
import f7 from "./f7.bin";
import f8 from "./f8.bin";
import f9 from "./f9.bin";
import f10 from "./f10.bin";
import f11 from "./f11.bin";
import f12 from "./f12.bin";
import f13 from "./f13.bin";
const FILES = {"/CZYTAJ_MNIE.txt": [f0, "text/plain; charset=utf-8"],
"/answer.js": [f1, "text/javascript; charset=utf-8"],
"/app.js": [f2, "text/javascript; charset=utf-8"],
"/credits.html": [f3, "text/html; charset=utf-8"],
"/index.html": [f4, "text/html; charset=utf-8"],
"/style.css": [f5, "text/css; charset=utf-8"],
"/data/structures.json": [f6, "application/json; charset=utf-8"],
"/vendor/THREE_LICENSE.txt": [f7, "text/plain; charset=utf-8"],
"/vendor/three.module.min.js": [f8, "text/javascript; charset=utf-8"],
"/vendor/jsm/loaders/GLTFLoader.js": [f9, "text/javascript; charset=utf-8"],
"/vendor/jsm/libs/meshopt_decoder.module.js": [f10, "text/javascript; charset=utf-8"],
"/vendor/jsm/utils/BufferGeometryUtils.js": [f11, "text/javascript; charset=utf-8"],
"/vendor/jsm/controls/OrbitControls.js": [f12, "text/javascript; charset=utf-8"],
"/models/uklad_pokarmowy.glb": [f13, "model/gltf-binary"]};
const OFFLINE = "https://github.com/pawel799/quiz-anatomia-uklad-pokarmowy/raw/main/app/uklad_pokarmowy_offline.html";
export default {
  async fetch(req) {
    const url = new URL(req.url);
    let p = decodeURIComponent(url.pathname);
    if (p === '/' ) p = '/index.html';
    if (p === '/uklad_pokarmowy_offline.html') return Response.redirect(OFFLINE, 302);
    const f = FILES[p];
    if (!f) return new Response('Nie znaleziono', {status: 404, headers: {'content-type': 'text/plain; charset=utf-8'}});
    const long = p.startsWith('/vendor/');
    return new Response(f[0], {headers: {'content-type': f[1], 'cache-control': long ? 'public, max-age=86400' : 'public, max-age=300', 'x-content-type-options': 'nosniff'}});
  }
};
