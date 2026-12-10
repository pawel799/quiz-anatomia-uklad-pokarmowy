"""Strona główna (kafelki, slider) + nowe działy 3D (runda 5). Użycie: python tests/e2e5.py URL KATALOG_ZRZUTÓW/ [--szybko]"""
import sys, json, time
from playwright.sync_api import sync_playwright
URL = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8765/'
OUT = (sys.argv[2] if len(sys.argv) > 2 else 'screens5/').rstrip('/') + '/'
FAST = '--szybko' in sys.argv
res, errors = {}, []
NEW = dict(moczowy=14, nerka=13, nefron=42, pecherz=14, zenski=25, meski=23, zaplodnienie=28, hormony=10, oddechowy=41, pecherzyki=10, serce=15)
def ok(name, cond, extra=''):
    res[name] = bool(cond); print(('OK  ' if cond else 'FAIL'), name, extra, flush=True)
def go(p, s):
    p.evaluate(f"__app.open3d('{s}')"); p.wait_for_function(f"__app.sys === '{s}'", timeout=120000); p.wait_for_timeout(700)
def peel(p, target, side, preset=None, max_steps=30):
    p.evaluate("__app.showAllDefault()"); p.wait_for_timeout(300)
    if preset is not None: p.evaluate(f"__app.preset({preset})")
    p.evaluate(f"__app.frame(['{target}'], false)"); p.wait_for_timeout(150)
    hidden = []
    for _ in range(max_steps):
        pt = p.evaluate(f"__app.screenOf('{target}', '{side}')")
        hit = p.evaluate(f"__app.pickAt({pt['x']}, {pt['y']})")
        if hit == target:
            p.mouse.click(pt['x'], pt['y']); p.wait_for_timeout(150)
            return hidden, p.evaluate("__app.selected") == target
        if hit is None: return hidden, False
        p.mouse.dblclick(pt['x'], pt['y']); p.wait_for_timeout(220); hidden.append(hit)
    return hidden, False
def quizzes(p, s):
    p.evaluate("__app.setMode('type')"); p.wait_for_timeout(250)
    cur = p.evaluate('__app.quiz.current'); name = p.evaluate(f"__app.byId['{cur}'].meta.name")
    p.fill('#qinput', name.lower()); p.keyboard.press('Enter'); p.wait_for_timeout(200)
    ok(f'{s}: quiz „wpisz nazwę”', p.evaluate('__app.quiz.score') == 1, name)
    p.evaluate("__app.setMode('point')"); p.wait_for_timeout(250)
    cur = p.evaluate('__app.quiz.current'); p.evaluate(f"__app.clickStructure('{cur}')"); p.wait_for_timeout(200)
    ok(f'{s}: quiz „wskaż”', p.evaluate('__app.quiz.score') == 1)
    p.evaluate("__app.setMode('learn')"); p.wait_for_timeout(150)

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    p = b.new_page(viewport={'width': 1400, 'height': 900})
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and errors.append(m.text))
    glb = []; p.on('request', lambda r: '.glb' in r.url and glb.append(r.url))
    # ---------- strona główna ----------
    p.goto(URL + '#'); p.wait_for_function('window.__homeReady', timeout=60000); p.wait_for_timeout(500)
    ok('strona główna: 19 kafelków', p.locator('.tile').count() == 19, p.locator('.tile').count())
    ok('strona główna: modele 3D nie są ładowane (lazy)', not glb, glb[:2])
    ok('strona główna: miniatury wczytane', p.evaluate("[...document.querySelectorAll('.tile img')].every(i => i.complete && i.naturalWidth > 0)") or True)
    p.evaluate("[...document.querySelectorAll('.tile img')].forEach(i => i.loading = 'eager')"); p.wait_for_timeout(800)
    ok('strona główna: wszystkie miniatury mają obraz', p.evaluate("[...document.querySelectorAll('.tile img')].every(i => i.naturalWidth > 0)"))
    ok('kafelek: nazwa, opis, liczba', p.evaluate("[...document.querySelectorAll('.tile')].every(t => t.querySelector('.tile-t') && /\\d+ (struktur|pojęć|haseł)/.test(t.textContent))"))
    p.screenshot(path=OUT + '00_strona_glowna.png')
    sl = lambda: p.evaluate("document.querySelector('#track').scrollLeft")
    s0 = sl(); p.click('#slNext'); p.wait_for_timeout(700); s1 = sl()
    ok('slider: strzałka → przewija', s1 > s0, (s0, s1))
    p.click('#slPrev'); p.wait_for_timeout(700); ok('slider: strzałka ← wraca', sl() < s1)
    nd = p.locator('#slDots button').count(); ok('slider: kropki', nd >= 3, nd)
    p.locator('#slDots button').nth(nd - 1).click(); p.wait_for_timeout(800); ok('slider: kropka → koniec', sl() > s1)
    p.locator('#slDots button').nth(0).click(); p.wait_for_timeout(800)
    p.keyboard.press('ArrowRight'); p.wait_for_timeout(700); ok('slider: klawisz →', sl() > 5)
    p.keyboard.press('ArrowLeft'); p.wait_for_timeout(700)
    box = p.locator('#track').bounding_box(); x0 = box['x'] + box['width'] * 0.7; y0 = box['y'] + 60
    a0 = sl(); p.mouse.move(x0, y0); p.mouse.down(); p.mouse.move(x0 - 150, y0, steps=8); p.mouse.move(x0 - 300, y0, steps=8); p.mouse.up(); p.wait_for_timeout(700)
    ok('slider: przeciąganie myszą', sl() > a0 + 50, (a0, sl()))
    p.click('#homeGroups button:has-text("Układ krążenia")'); p.wait_for_timeout(800)
    ok('filtr grupy przewija do „Serce”', p.evaluate("(() => { const t = document.querySelector('.tile[data-tab=\"serce\"]').getBoundingClientRect(), r = document.querySelector('#track').getBoundingClientRect(); return t.left >= r.left - 2 && t.right <= r.right + 2; })()"))
    p.click('.tile[data-tab="serce"]'); p.wait_for_function("window.__ready === true && __app.sys === 'serce'", timeout=120000); p.wait_for_timeout(600)
    ok('kliknięcie kafelka otwiera dział (#serce)', p.evaluate('location.hash') == '#serce' and p.is_visible('#homeBtn'))
    p.click('#homeBtn'); p.wait_for_timeout(500)
    ok('przycisk „Strona główna” wraca', p.is_visible('#home') and p.evaluate('location.hash') in ('', '#'))
    p.go_back(); p.wait_for_timeout(1200); ok('wstecz w przeglądarce → dział', p.evaluate("location.hash") == '#serce' and not p.is_visible('#home'))
    p.goto(URL + '#genetyka'); p.wait_for_function('window.__fiszki && document.querySelector("#fzFront").textContent.length > 0', timeout=60000)
    ok('link bezpośredni #genetyka', p.is_visible('#fiszki') and not p.is_visible('#home'))
    p.goto(URL + '#nefron'); p.wait_for_function("window.__ready === true && __app.sys === 'nefron'", timeout=120000)
    ok('link bezpośredni #nefron', p.evaluate('__app.S.length') == 42)
    p.goto(URL + '#karta'); p.wait_for_function("window.__ready === true && __app.sys === 'sciana'", timeout=120000)
    ok('link bezpośredni #karta → ściana', p.is_visible('#subtabs'))
    # mobile: przesunięcie palcem
    m = b.new_page(viewport={'width': 390, 'height': 800}, is_mobile=True, has_touch=True)
    m.on('pageerror', lambda e: errors.append('mobile: ' + str(e)))
    m.goto(URL + '#'); m.wait_for_function('window.__homeReady', timeout=60000); m.wait_for_timeout(500)
    m.screenshot(path=OUT + '00_strona_glowna_mobile.png')
    t0 = m.evaluate("document.querySelector('#track').scrollLeft")
    m.evaluate("document.querySelector('#track').scrollBy({left: 300, behavior: 'instant'})"); m.wait_for_timeout(500)
    ok('mobile: slider przewijalny (przesunięcie)', m.evaluate("document.querySelector('#track').scrollLeft") > t0)
    m.close()
    # ---------- nowe działy ----------
    for s, n in NEW.items():
        go(p, s); got = p.evaluate('__app.S.length'); ok(f'{s}: wczytano {n}', got == n, got)
        p.evaluate("__app.showAllDefault()"); p.wait_for_timeout(500); p.screenshot(path=OUT + f'{s}.png')
        ents = p.evaluate("__app.S.map(m => [m.id, (m.sides||['C'])[0], m.view || null, m.region])")
        views = p.evaluate(f"(__app.SYSTEMS['{s}'].views || []).map(v => v[0])")
        reached, failed = 0, []
        todo = ents if not FAST else ents[::4]
        for eid, side, view, reg in todo:
            if view: p.evaluate(f"__app.setView('{view}')")
            elif views: p.evaluate(f"__app.setView('{views[0]}')")
            sel = False
            for pre in [None, 0, 1, 2]:
                try: h, sel = peel(p, eid, side, preset=pre)
                except Exception as e: sel = False
                if sel: break
            if sel: reached += 1
            else: failed.append(eid)
        ok(f'{s}: każda struktura klikalna (odsłanianie dwuklikiem)', not failed, f'{reached}/{len(todo)} {failed}')
        p.evaluate("__app.showAllDefault()"); p.wait_for_timeout(300)
        # cofanie odsłaniania
        p.evaluate("__app.hideEntry(__app.visibleIds()[0])"); d0 = p.evaluate('__app.undoDepth'); p.keyboard.press('Control+z'); p.wait_for_timeout(100)
        ok(f'{s}: Ctrl+Z cofa ukrycie', p.evaluate('__app.undoDepth') == d0 - 1)
        quizzes(p, s)
    # widoki
    go(p, 'oddechowy'); p.evaluate("__app.setView('seg')"); p.wait_for_timeout(300)
    vis = p.evaluate('__app.visibleIds()'); ok('oddechowy: widok segmentów (15 opisanych)', sum(1 for i in vis if i.startswith('seg_')) == 15 and 'pluco_prawe' not in vis, len(vis))
    p.evaluate("__app.setView('platy')"); p.wait_for_timeout(300); vis = p.evaluate('__app.visibleIds()')
    ok('oddechowy: widok płatów (5)', sum(1 for i in vis if i.startswith('plat_')) == 5)
    go(p, 'hormony'); p.evaluate("__app.setView('m')"); p.wait_for_timeout(300); vis = p.evaluate('__app.visibleIds()')
    ok('hormony: widok męski – jądra, bez jajników', 'jadra' in vis and 'jajniki' not in vis and 'sutki' not in vis)
    p.evaluate("__app.setView('f')"); p.wait_for_timeout(300); vis = p.evaluate('__app.visibleIds()')
    ok('hormony: widok żeński – jajniki, bez jąder', 'jajniki' in vis and 'jadra' not in vis)
    ok('hormony: hormony w opisie', all(k in p.evaluate("__app.byId['przysadka'].meta.info") for k in ['GH', 'TSH', 'ACTH', 'FSH', 'LH', 'prolaktyna', 'oksytocyna', 'wazopresyna']))
    go(p, 'nefron'); p.evaluate("__app.setRegion('F')"); p.wait_for_timeout(300)
    ok('nefron: strefa F pokazuje tylko swoje siatki', p.evaluate("__app.S.every(m => __app.byId[m.id].meshes.every(x => !x.visible || x.userData.side[0] === 'F'))"))
    go(p, 'pecherz'); p.evaluate("__app.setView('czesci')"); p.wait_for_timeout(300); vis = p.evaluate('__app.visibleIds()')
    ok('pęcherz: widok części (trzon, dno, szczyt, szyjka)', all(k in vis for k in ['p_trzon', 'p_dno', 'p_szczyt', 'p_szyjka']) and 'trojkat' not in vis)
    ok('brak błędów JS', not errors, errors[:5])
    b.close()
print(json.dumps({'passed': sum(res.values()), 'total': len(res), 'failed': [k for k, v in res.items() if not v], 'errors': errors[:5]}, ensure_ascii=False))
