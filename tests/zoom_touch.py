# Test zoomu na telefonie (390x844, dotyk przez CDP Input.dispatchTouchEvent). Użycie: zoom_touch.py URL [out.png]
import sys, math
from playwright.sync_api import sync_playwright
URL = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8765/'
OUT = sys.argv[2] if len(sys.argv) > 2 else None
fails = 0
def ok(n, c, extra=''):
    global fails
    print(('OK  ' if c else 'FAIL'), n, '' if c else extra); fails += 0 if c else 1
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    p = ctx.new_page(); errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
    p.goto(URL + '#zdjecia/nefron'); p.wait_for_function('window.__zdjecia && __zdjecia.Q.length > 0', timeout=60000)
    p.wait_for_function("document.querySelector('#zdImg').complete && document.querySelector('#zdImg').naturalWidth > 0")
    p.click('#zdMode button[data-m="learn"]'); p.wait_for_timeout(500)
    cdp = ctx.new_cdp_session(p)
    def touch(t, pts):
        cdp.send('Input.dispatchTouchEvent', {'type': t, 'touchPoints': [{'x': x, 'y': y, 'id': i} for i, (x, y) in enumerate(pts)]})
    V = lambda: p.evaluate('({...__zdjecia.view})')
    R = p.evaluate("(()=>{const r=document.querySelector('#zdView').getBoundingClientRect();return {l:r.left,t:r.top,w:r.width,h:r.height}})()")
    PH = p.evaluate("(()=>{const i=document.querySelector('#zdPan');return {w:parseFloat(i.style.width),h:parseFloat(i.style.height)}})()")
    cx, cy = R['l'] + R['w'] * 0.55, R['t'] + R['h'] * 0.45
    v0 = V(); vv0 = p.evaluate('visualViewport.scale'); sy0 = p.evaluate('scrollY')
    # punkt zdjęcia pod środkiem szczypania przed gestem
    img0 = ((cx - R['l'] - v0['tx']) / v0['s'], (cy - R['t'] - v0['ty']) / v0['s'])
    touch('touchStart', [(cx - 30, cy), (cx + 30, cy)])
    for k in range(1, 13):
        d = 30 + k * 8; touch('touchMove', [(cx - d, cy), (cx + d, cy)])
    v1 = V()
    img1 = ((cx - R['l'] - v1['tx']) / v1['s'], (cy - R['t'] - v1['ty']) / v1['s'])
    touch('touchEnd', []); p.wait_for_timeout(150)
    ratio = v1['s'] / v0['s']
    ok('pinch powiększa zdjęcie (~4x)', 3.2 < ratio < 4.8, f'ratio {ratio:.2f}')
    ok('pinch: punkt między palcami zostaje pod palcami', math.hypot(img1[0] - img0[0], img1[1] - img0[1]) < 3, f'{img0} -> {img1}')
    ok('strona się nie powiększa ani nie przewija', p.evaluate('visualViewport.scale') == vv0 and p.evaluate('scrollY') == sy0)
    # jeden palec: przesuwanie
    v2 = V(); touch('touchStart', [(cx, cy)])
    for k in range(1, 9): touch('touchMove', [(cx - k * 10, cy - k * 6)])
    touch('touchEnd', []); v3 = V()
    ok('jeden palec przesuwa przybliżone zdjęcie', abs((v3['tx'] - v2['tx']) + 80) < 2 and abs((v3['ty'] - v2['ty']) + 48) < 2, f"{v3['tx']-v2['tx']:.1f},{v3['ty']-v2['ty']:.1f}")
    # przeciągnięcie daleko – zdjęcie zostaje przy krawędziach
    touch('touchStart', [(cx, cy)])
    for k in range(1, 21): touch('touchMove', [(cx + k * 60, cy + k * 60)])
    touch('touchEnd', []); v4 = V()
    ok('przesuwanie ograniczone do krawędzi (lewa/górna)', abs(v4['tx']) < 0.5 and abs(v4['ty']) < 0.5, f"{v4['tx']:.1f},{v4['ty']:.1f}")
    touch('touchStart', [(cx, cy)])
    for k in range(1, 41): touch('touchMove', [(cx - k * 80, cy - k * 80)])
    touch('touchEnd', []); v5 = V()
    ok('przesuwanie ograniczone do krawędzi (prawa/dolna)', abs(v5['tx'] - (R['w'] - PH['w'] * v5['s'])) < 0.5 and abs(v5['ty'] - (R['h'] - PH['h'] * v5['s'])) < 0.5)
    # znaczniki w dobrych miejscach przy tym powiększeniu
    def marker_err():
        return p.evaluate("""(()=>{const v=__zdjecia.view, r=document.querySelector('#zdView').getBoundingClientRect(), pan=document.querySelector('#zdPan');
          const W=parseFloat(pan.style.width), H=parseFloat(pan.style.height); let mx=0, n=0;
          document.querySelectorAll('.zd-m').forEach(b=>{const d=b.querySelector('.zd-dot').getBoundingClientRect();
            const x=parseFloat(b.style.left)/100, y=parseFloat(b.style.top)/100;
            const ex=r.left+v.tx+x*W*v.s, ey=r.top+v.ty+y*H*v.s; mx=Math.max(mx, Math.hypot((d.left+d.right)/2-ex,(d.top+d.bottom)/2-ey)); n++;});
          return [mx,n]})()""")
    e, n = marker_err(); ok(f'znaczniki na swoich miejscach po zoomie ({n})', e < 1.5, f'max err {e:.2f}px')
    p.wait_for_timeout(200)
    lab = p.evaluate("(()=>{const r=document.querySelector('#zdView').getBoundingClientRect();let bad=0;document.querySelectorAll('.zd-lbl:not(.zd-hide)').forEach(l=>{const b=l.getBoundingClientRect(); if(b.width&&(b.left<r.left-1||b.right>r.right+1||b.bottom>r.bottom+1)) { const d=l.parentElement.querySelector('.zd-dot').getBoundingClientRect(); if(d.left>r.left&&d.right<r.right&&d.top>r.top&&d.bottom<r.bottom) bad++; }});return bad})()")
    ok('etykiety widocznych znaczników mieszczą się w widoku', lab == 0, f'{lab} poza')
    # dwukrotne stuknięcie: oddala do całego zdjęcia, drugie przybliża
    def dtap(x, y):
        for _ in range(2):
            touch('touchStart', [(x, y)]); touch('touchEnd', []); p.wait_for_timeout(90)
        p.wait_for_timeout(450)
    tx, ty = R['l'] + 20, R['t'] + R['h'] - 20
    dtap(tx, ty); v6 = V(); ok('podwójne stuknięcie przy powiększeniu = całe zdjęcie', abs(v6['s'] - v6['fit']) < 1e-3, f"{v6['s']} vs {v6['fit']}")
    dtap(R['l'] + R['w'] / 2, R['t'] + R['h'] / 2); v7 = V(); ok('podwójne stuknięcie = przybliżenie', v7['s'] > v7['fit'] * 2)
    e, n = marker_err(); ok('znaczniki na miejscach po podwójnym stuknięciu', e < 1.5, f'{e:.2f}')
    if OUT: p.screenshot(path=OUT)
    sz = p.evaluate("[...document.querySelectorAll('.zd-zoom button')].map(b=>{const r=b.getBoundingClientRect();return Math.min(r.width,r.height)})")
    ok('przyciski +/−/⤢ co najmniej 44 px', min(sz) >= 44, str(sz))
    s0 = V()['s']; p.tap('#zdOut'); p.wait_for_timeout(400); ok('przycisk − oddala', V()['s'] < s0)
    s1 = V()['s']; p.tap('#zdIn'); p.wait_for_timeout(400); ok('przycisk + przybliża', V()['s'] > s1)
    ok('brak błędów JS', not errs, str(errs))
    b.close()
print('FAILS', fails)
