"""Test end-to-end w headless Chrome (Playwright). Użycie: python tests/e2e.py URL KATALOG_ZRZUTÓW/"""
import sys, json, time
from playwright.sync_api import sync_playwright
URL = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8765/'
OUT = (sys.argv[2] if len(sys.argv) > 2 else 'screens/').rstrip('/') + '/'
res, errors = {}, []

def ok(name, cond, extra=''):
    res[name] = bool(cond); print(('OK  ' if cond else 'FAIL'), name, extra, flush=True)

def wait_fly(p): p.wait_for_timeout(700)

def peel(p, target, side='L', max_steps=25, az=0.0):
    """Klikaj dwukrotnie w punkt na celu, aż trafimy w cel (przez prawdziwe zdarzenia myszy)."""
    p.evaluate(f"__app.frame(['{target}'], false)"); p.evaluate(f"__app.view({az})"); p.wait_for_timeout(150)
    hidden = []
    for step in range(max_steps):
        pt = p.evaluate(f"__app.screenOf('{target}', '{side}')")
        hit = p.evaluate(f"__app.pickAt({pt['x']}, {pt['y']})")
        if hit == target:
            p.mouse.click(pt['x'], pt['y']); p.wait_for_timeout(200)
            return hidden, p.evaluate("__app.selected") == target
        if hit is None: return hidden, False
        p.mouse.dblclick(pt['x'], pt['y']); p.wait_for_timeout(120)
        hidden.append(hit)
        p.wait_for_timeout(250)  # odstęp, żeby kolejne kliknięcia nie łączyły się w dwuklik
    return hidden, False

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    p = b.new_page(viewport={'width': 1400, 'height': 900})
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and errors.append(m.text))
    p.goto(URL + '#pokarmowy'); p.wait_for_function('window.__ready === true', timeout=120000); p.wait_for_timeout(800)
    n = p.evaluate('__app.S.length'); ok('pokarmowy: wczytano', n == 130, n)
    ok('pokarmowy: brak zębów', p.evaluate("!__app.S.some(m => /ząb|zęb|siekacz|kieł|trzonowy/i.test(m.name + ' ' + (m.group||'')))"))
    p.screenshot(path=OUT + '01_pokarmowy.png')
    # trzustka i drogi żółciowe osiągalne przez zdejmowanie warstw
    for t in ['trzustka_trzon', 'przew_zolciowy_wspolny']:
        p.evaluate("__app.showAllDefault()"); wait_fly(p)
        h, sel = peel(p, t, side='C')
        ok(f'pokarmowy: dotarcie do {t}', sel, f'ukryto: {h}')
    p.screenshot(path=OUT + '02_pokarmowy_drogi_zolciowe.png')
    p.evaluate("__app.hideEntry(__app.visibleIds()[0])"); p.wait_for_timeout(100)
    ok('lista ukrytych', p.evaluate("document.querySelectorAll('#hiddenList li').length") > 0)
    d0 = p.evaluate('__app.undoDepth'); p.keyboard.press('Control+z'); p.wait_for_timeout(100)
    ok('Ctrl+Z cofa', p.evaluate('__app.undoDepth') == d0 - 1)
    p.evaluate("__app.hideEntry(__app.visibleIds()[0])"); p.wait_for_timeout(100)
    p.click('#restoreAll'); ok('przywróć wszystkie', p.evaluate("document.querySelectorAll('#hiddenList li').length") == 0)
    # quiz pisany i wskaż – pokarmowy
    p.evaluate("__app.setMode('type')"); p.wait_for_timeout(300)
    cur = p.evaluate('__app.quiz.current'); name = p.evaluate(f"__app.byId['{cur}'].meta.name")
    p.fill('#qinput', name.lower()); p.keyboard.press('Enter'); p.wait_for_timeout(200)
    ok('pokarmowy: quiz pisany', p.evaluate('__app.quiz.score') >= 1)
    p.screenshot(path=OUT + '03_pokarmowy_quiz.png')
    p.evaluate("__app.setMode('point')"); p.wait_for_timeout(300)
    cur = p.evaluate('__app.quiz.current'); p.evaluate(f"__app.clickStructure('{cur}')"); p.wait_for_timeout(200)
    ok('pokarmowy: quiz wskaż', p.evaluate('__app.quiz.answered') is not None)
    p.evaluate("__app.setMode('learn')")
    # układ mięśniowy
    p.click('[data-sys=miesniowy]'); p.wait_for_function("window.__app.sys === 'miesniowy'", timeout=120000); p.wait_for_timeout(1500)
    n = p.evaluate('__app.S.length'); ok('mięśniowy: wczytano', n == 117, n)
    p.screenshot(path=OUT + '04_miesniowy_cale_cialo.png')
    p.evaluate("__app.view(Math.PI)"); p.wait_for_timeout(200); p.screenshot(path=OUT + '05_miesniowy_tyl.png'); p.evaluate("__app.view(0)")
    # szkielet nie jest klikalny, kość gnykowa tak
    deep = {}
    for t, side, az in [('m_przywodziciel_wielki', 'L', 0.0), ('m_obszerny_posredni', 'L', 0.0), ('m_piersiowy_mniejszy', 'L', 0.0), ('m_podlopatkowy', 'L', 0.0), ('kosc_gnykowa', 'C', 0.0)]:
        p.evaluate("__app.showAllDefault()"); wait_fly(p)
        h, sel = peel(p, t, side, az=az); deep[t] = h
        ok(f'mięśniowy: dotarcie do {t}', sel, f'ukryto {len(h)}: {h}')
        if t == 'm_obszerny_posredni': p.screenshot(path=OUT + '06_glebokie_obszerny_posredni.png')
        if t == 'm_przywodziciel_wielki': p.screenshot(path=OUT + '07_glebokie_przywodziciel_wielki.png')
        if t == 'm_podlopatkowy': p.screenshot(path=OUT + '08_glebokie_podlopatkowy.png')
    p.evaluate("__app.showAllDefault()"); wait_fly(p)
    # warstwa głęboka
    p.evaluate("__app.setLayer(3)"); p.wait_for_timeout(300)
    vis = p.evaluate("__app.visibleIds()")
    ok('warstwa 3 pokazuje tylko głębokie', all(p.evaluate(f"__app.byId['{i}'].meta.layer") in (3, None) for i in vis) and 'm_obszerny_posredni' in vis, len(vis))
    p.screenshot(path=OUT + '09_warstwa_gleboka.png')
    p.evaluate("__app.setLayer(1)")
    # przekrój
    p.evaluate("__app.setClip(50, 0)"); p.wait_for_timeout(300); p.screenshot(path=OUT + '10_przekroj.png')
    p.evaluate("__app.setClip(0, 0)")
    # przyciski panelu: Ukryj / Pokaż tylko to / Cofnij
    p.evaluate("__app.select('m_czworoboczny') || __app.select(__app.S[0].id)"); p.wait_for_timeout(200)
    sel = p.evaluate('__app.selected')
    btns = p.evaluate("[...document.querySelectorAll('#info button')].map(b => b.textContent)"); ok('przyciski w panelu', any('Ukryj' in x for x in btns) and any('tylko' in x for x in btns), btns)
    p.keyboard.press('h'); p.wait_for_timeout(100); ok('klawisz H ukrywa', not p.evaluate(f"__app.entryOn('{sel}')"))
    p.keyboard.press('Control+z'); p.wait_for_timeout(100); ok('cofnięcie przywraca', p.evaluate(f"__app.entryOn('{sel}')"))
    # quizy mięśniowe
    p.evaluate("__app.setMode('type')"); p.wait_for_timeout(300)
    cur = p.evaluate('__app.quiz.current'); name = p.evaluate(f"__app.byId['{cur}'].meta.name")
    p.fill('#qinput', name + ' lewy'); p.keyboard.press('Enter'); p.wait_for_timeout(200)
    fb = p.evaluate("document.querySelector('#quiz').innerText"); ok('mięśniowy: quiz pisany (ze stroną)', 'Dobrze' in fb or 'Poprawnie' in fb, fb[:120].replace('\n', ' | '))
    p.screenshot(path=OUT + '11_miesniowy_quiz.png')
    p.evaluate("__app.setMode('point')"); p.wait_for_timeout(300)
    cur = p.evaluate('__app.quiz.current'); p.evaluate(f"__app.clickStructure('{cur}')"); p.wait_for_timeout(200)
    fb = p.evaluate("document.querySelector('#quiz').innerText"); ok('mięśniowy: quiz wskaż', 'Dobrze' in fb or 'Poprawnie' in fb, fb[:120].replace('\n', ' | '))
    p.evaluate("__app.setMode('learn')")
    ok('brak błędów JS', not errors, errors[:5])
    # mobile
    m = b.new_page(viewport={'width': 390, 'height': 800}, is_mobile=True, has_touch=True)
    m.on('pageerror', lambda e: errors.append('mobile: ' + str(e)))
    m.goto(URL + '#miesniowy'); m.wait_for_function('window.__ready === true', timeout=120000); m.wait_for_timeout(1500)
    m.screenshot(path=OUT + '12_mobile.png'); ok('mobile: wczytano', m.evaluate('__app.S.length') == 117)
    b.close()
print(json.dumps({'passed': sum(res.values()), 'total': len(res), 'errors': errors[:5]}, ensure_ascii=False))
