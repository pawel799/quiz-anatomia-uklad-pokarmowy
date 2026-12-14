// Buduje jeden plik HTML działający bez serwera (podwójne kliknięcie).
import { build } from 'esbuild';
import fs from 'fs';
import { fileURLToPath } from 'url';
const APP = fileURLToPath(new URL('../app/', import.meta.url));
const res = await build({ entryPoints: [APP + 'app.js'], bundle: true, format: 'esm', minify: true, write: false,
  alias: { three: APP + 'vendor/three.module.min.js' } });
const js = res.outputFiles[0].text;
const uri = f => '"data:model/gltf-binary;base64,' + fs.readFileSync(APP + 'models/' + f).toString('base64') + '"';
const json = f => fs.readFileSync(APP + 'data/' + f, 'utf8');
const SYS = ['pokarmowy', 'watroba', 'trzustka', 'jama', 'sciana', 'pierscien', 'grzbiet', 'miesniowy',
  'moczowy', 'nerka', 'nefron', 'pecherz', 'zenski', 'meski', 'zaplodnienie', 'hormony', 'oddechowy', 'pecherzyki', 'serce'];
const parts = SYS.map(k => `${k}:{json:${json(k + '.json')},glb:${uri(k + '.glb')}}`);
for (const k of SYS) if (fs.existsSync(APP + 'models/' + k + '_ctx.glb')) parts.push(`${k}_ctx:${uri(k + '_ctx.glb')}`);
parts.push(`szkielet:${uri('szkielet.glb')}`);
parts.push(`genetyka:${json('genetyka.json')}`);
parts.push(`zdjecia:${json('zdjecia.json')}`);
const zi = fs.readdirSync(APP + 'zdjecia').filter(f => f.endsWith('.webp'))
  .map(f => `${JSON.stringify(f.slice(0, -5))}:"data:image/webp;base64,${fs.readFileSync(APP + 'zdjecia/' + f).toString('base64')}"`);
parts.push(`zdjecia_img:{${zi.join(',')}}`);
const th = fs.readdirSync(APP + 'thumbs').filter(f => f.endsWith('.jpg'))
  .map(f => `${JSON.stringify(f.slice(0, -4))}:"data:image/jpeg;base64,${fs.readFileSync(APP + 'thumbs/' + f).toString('base64')}"`);
parts.push(`thumbs:{${th.join(',')}}`);
const embed = `{${parts.join(',')}}`;
let html = fs.readFileSync(APP + 'index.html', 'utf8');
const css = fs.readFileSync(APP + 'style.css', 'utf8');
html = html.replace(/<link rel="stylesheet" href="style\.css(\?[^"]*)?">/, () => `<style>${css}</style>`)
  .replace(/<script type="importmap">.*?<\/script>/s, () => '')
  .replace(/<script type="module" src="app\.js(\?[^"]*)?"><\/script>/, () =>
    `<script>window.__EMBED=${embed};</script>\n<script type="module">${js.replace(/<\/script/g, '<\\/script')}</script>`)
;
fs.writeFileSync(process.argv[2], html);
console.log('ok', (html.length / 1e6).toFixed(2), 'MB');
