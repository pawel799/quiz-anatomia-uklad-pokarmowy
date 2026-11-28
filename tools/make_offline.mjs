// Buduje jeden plik HTML działający bez serwera (podwójne kliknięcie).
import { build } from 'esbuild';
import fs from 'fs';
const APP = new URL('../app/', import.meta.url).pathname;
const res = await build({ entryPoints: [APP + 'app.js'], bundle: true, format: 'esm', minify: true, write: false,
  alias: { three: APP + 'vendor/three.module.min.js' } });
const js = res.outputFiles[0].text;
const glb = fs.readFileSync(APP + 'models/uklad_pokarmowy.glb').toString('base64');
const structures = fs.readFileSync(APP + 'data/structures.json', 'utf8');
let html = fs.readFileSync(APP + 'index.html', 'utf8');
const css = fs.readFileSync(APP + 'style.css', 'utf8');
html = html.replace('<link rel="stylesheet" href="style.css">', () => `<style>${css}</style>`)
  .replace(/<script type="importmap">.*?<\/script>/s, () => '')
  .replace('<script type="module" src="app.js"></script>', () =>
    `<script>window.__EMBED={structures:${structures},glb:"data:model/gltf-binary;base64,${glb}"};</script>\n<script type="module">${js.replace(/<\/script/g, '<\\/script')}</script>`)
  .replace('href="credits.html"', 'href="credits.html"');
fs.writeFileSync(process.argv[2], html);
console.log('ok', (html.length / 1e6).toFixed(2), 'MB');
