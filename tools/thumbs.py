# Miniatury kafelków strony głównej: app/thumbs/<id>.jpg (320x200). Wymaga serwera na :8765.
import sys, io
from playwright.sync_api import sync_playwright
from PIL import Image
SHOTS = {  # id: (system, region, view, preset)
 'pokarmowy': ('pokarmowy', '', '', ''), 'watroba': ('watroba', '', '', ''), 'trzustka': ('trzustka', '', '', ''), 'jama': ('jama', '', '', ''),
 'karta': ('sciana', '', '', ''), 'moczowy': ('moczowy', '', '', ''), 'nerka': ('nerka', '', '', ''), 'nefron': ('nefron', 'F', '', ''),
 'pecherz': ('pecherz', 'pecherz', '', ''), 'zenski': ('zenski', 'wewn', '', ''), 'meski': ('meski', '', '', ''), 'zaplodnienie': ('zaplodnienie', '', '', ''),
 'hormony': ('hormony', '', '', ''), 'oddechowy': ('oddechowy', '', 'seg', ''), 'pecherzyki': ('pecherzyki', '', '', ''), 'serce': ('serce', '', '', ''),
 'miesniowy': ('miesniowy', '', '', ''),
}
only = sys.argv[1:]
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    p = b.new_page(viewport={'width': 1000, 'height': 760})
    for tid, (sysn, reg, view, pre) in SHOTS.items():
        if only and tid not in only: continue
        p.goto(f'http://localhost:8765/?t={tid}#{sysn}'); p.wait_for_function('window.__ready === true', timeout=120000)
        if view: p.evaluate(f"__app.setView('{view}')")
        if reg: p.evaluate(f"__app.setRegion('{reg}')")
        p.wait_for_timeout(1500)
        png = p.locator('#c').screenshot()
        im = Image.open(io.BytesIO(png)).convert('RGB'); w, h = im.size
        tw = min(w, int(h * 1.6)); th = int(tw / 1.6); x0 = (w - tw) // 2; y0 = (h - th) // 2
        im.crop((x0, y0, x0 + tw, y0 + th)).resize((320, 200), Image.LANCZOS).save(f'app/thumbs/{tid}.jpg', quality=82)
        print('ok', tid)
    # genetyka: karta fiszki
    p.goto('http://localhost:8765/?t=g#genetyka'); p.wait_for_timeout(2500)
    el = p.locator('#fiszki')
    png = el.screenshot() if el.count() else p.screenshot()
    im = Image.open(io.BytesIO(png)).convert('RGB'); w, h = im.size
    tw = min(w, int(h * 1.6)); th = int(tw / 1.6); x0 = (w - tw) // 2
    im.crop((x0, 0, x0 + tw, th)).resize((320, 200), Image.LANCZOS).save('app/thumbs/genetyka.jpg', quality=82); print('ok genetyka')
    b.close()
