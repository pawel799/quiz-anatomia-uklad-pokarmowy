# Podgląd: python tools/shot.py <sys|home> <plik.png> [preset] [region] [view]
import sys
from playwright.sync_api import sync_playwright
name, out = sys.argv[1], sys.argv[2]; pre = sys.argv[3] if len(sys.argv) > 3 else ''; reg = sys.argv[4] if len(sys.argv) > 4 else ''; view = sys.argv[5] if len(sys.argv) > 5 else ''
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    p = b.new_page(viewport={'width': 1280, 'height': 800}); errs = []
    p.on('pageerror', lambda e: errs.append(str(e))); p.on('console', lambda m: m.type in ('error', 'warning') and errs.append(m.text))
    if name == 'home':
        p.goto('http://localhost:8765/?v=%d#' % id(p)); p.wait_for_function('window.__homeReady', timeout=30000); p.wait_for_timeout(800)
    else:
        p.goto('http://localhost:8765/?v=%d#%s' % (id(p), name)); p.wait_for_function('window.__ready === true', timeout=120000)
        if view: p.evaluate(f"__app.setView('{view}')")
        if reg: p.evaluate(f"__app.setRegion('{reg}')")
        if pre: p.evaluate(f'__app.preset({pre})')
        p.wait_for_timeout(1200)
    p.screenshot(path=out); print('errors', errs[:5]); b.close()
