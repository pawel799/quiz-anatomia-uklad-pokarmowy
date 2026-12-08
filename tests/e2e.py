"""Test end-to-end wszystkich zakładek w headless Chrome (Playwright). Użycie: python tests/e2e.py URL KATALOG_ZRZUTÓW/"""
import sys, json
from playwright.sync_api import sync_playwright
URL = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8765/'
OUT = (sys.argv[2] if len(sys.argv) > 2 else 'screens/').rstrip('/') + '/'
res, errors = {}, []
EXPECT = dict(pokarmowy=136, watroba=29, trzustka=18, jama=27, sciana=26, pierscien=4, grzbiet=11, miesniowy=79)

def ok(name, cond, extra=''):
    res[name] = bool(cond); print(('OK  ' if cond else 'FAIL'), name, extra, flush=True)

def go(p, s):
    p.evaluate(f"__app.setSystem('{s}')"); p.wait_for_function(f"__app.sys === '{s}'", timeout=120000); p.wait_for_timeout(900)

def peel(p, target, side='C', max_steps=25, preset=None):
    """Dwuklik (prawdziwe zdarzenia myszy) na punkt celu, aż kliknięcie trafi w cel."""
    p.evaluate("__app.showAllDefault()"); p.wait_for_timeout(700)
    if preset is not None: p.evaluate(f"__app.preset({preset})")
    p.evaluate(f"__app.frame(['{target}'], false)"); p.wait_for_timeout(200)
    hidden = []
    for _ in range(max_steps):
        pt = p.evaluate(f"__app.screenOf('{target}', '{side}')")
        hit = p.evaluate(f"__app.pickAt({pt['x']}, {pt['y']})")
        if hit == target:
            p.mouse.click(pt['x'], pt['y']); p.wait_for_timeout(250)
            return hidden, p.evaluate("__app.selected") == target
        if hit is None: return hidden, False
        p.mouse.dblclick(pt['x'], pt['y']); p.wait_for_timeout(380); hidden.append(hit)
    return hidden, False

def quizzes(p, s, side_word=''):
    p.evaluate("__app.setMode('type')"); p.wait_for_timeout(300)
    cur = p.evaluate('__app.quiz.current'); name = p.evaluate(f"__app.byId['{cur}'].meta.name")
    p.fill('#qinput', (name + side_word).lower()); p.keyboard.press('Enter'); p.wait_for_timeout(200)
    ok(f'{s}: quiz „wpisz nazwę”', p.evaluate('__app.quiz.score') == 1, name)
    p.screenshot(path=OUT + f'{s}_quiz_wpisz.png')
    p.evaluate("__app.setMode('point')"); p.wait_for_timeout(300)
    cur = p.evaluate('__app.quiz.current'); p.evaluate(f"__app.clickStructure('{cur}')"); p.wait_for_timeout(200)
    ok(f'{s}: quiz „wskaż”', p.evaluate('__app.quiz.score') == 1)
    p.evaluate("__app.setMode('learn')"); p.wait_for_timeout(200)

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    p = b.new_page(viewport={'width': 1400, 'height': 900})
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and errors.append(m.text))
    p.goto(URL + '#pokarmowy'); p.wait_for_function('window.__ready === true', timeout=120000); p.wait_for_timeout(800)
    ok('dział z linku #pokarmowy + przycisk „Strona główna”', p.is_visible('#homeBtn') and p.inner_text('#secTitle') == 'Układ pokarmowy' and not p.is_visible('#home'))
    for s, n in EXPECT.items():
        go(p, s); got = p.evaluate('__app.S.length'); ok(f'{s}: wczytano {n}', got == n, got)

    # --- układ pokarmowy ---
    go(p, 'pokarmowy')
    ok('pokarmowy: brak zębów', p.evaluate("!__app.S.some(m => /ząb|zęb|siekacz|kieł|trzonowy/i.test(m.name + ' ' + (m.group||'')))"))
    p.screenshot(path=OUT + '01_pokarmowy.png')
    h, sel = peel(p, 'trzustka_trzon'); ok('pokarmowy: dotarcie do trzonu trzustki', sel, h)
    p.evaluate("__app.hideEntry(__app.visibleIds()[0])"); p.wait_for_timeout(100)
    ok('lista ukrytych', p.evaluate("document.querySelectorAll('#hiddenList li').length") > 0)
    d0 = p.evaluate('__app.undoDepth'); p.keyboard.press('Control+z'); p.wait_for_timeout(100)
    ok('Ctrl+Z cofa', p.evaluate('__app.undoDepth') == d0 - 1)
    p.evaluate("__app.hideEntry(__app.visibleIds()[0])"); p.wait_for_timeout(100); p.click('#restoreAll')
    ok('przywróć wszystkie', p.evaluate("document.querySelectorAll('#hiddenList li').length") == 0)
    quizzes(p, 'pokarmowy')

    # --- wątroba ---
    go(p, 'watroba'); p.evaluate("__app.showAllDefault()"); p.wait_for_timeout(700)
    p.evaluate("__app.preset(0)"); p.wait_for_timeout(300); p.screenshot(path=OUT + '02_watroba_przod.png')
    p.evaluate("__app.preset(1)"); p.wait_for_timeout(300); p.screenshot(path=OUT + '03_watroba_trzewna.png')
    geo = p.evaluate("""(() => { const c = id => { const b = new __app.THREE.Box3(); __app.byId[id].meshes.forEach(m => b.expandByObject(m)); const v = b.getCenter(new __app.THREE.Vector3()); return [v.x, v.y, v.z]; };
      const o = {}; for (const id of ['watroba_prawy','watroba_lewy','watroba_czworoboczny','watroba_ogoniasty','pecherzyk','zyla_glowna_dolna','zyla_wrotna','t_watrobowa_wlasciwa','przew_pecherzykowy','przew_zolciowy_wspolny','wiezadlo_trojkatne_r','wiezadlo_trojkatne_l','wiezadlo_wiencowe']) o[id] = c(id); return o; })()""")
    chk = {
        'płat prawy po prawej stronie ciała (−X)': geo['watroba_prawy'][0] < geo['watroba_lewy'][0],
        'płat czworoboczny z przodu i dołu, ogoniasty z tyłu': geo['watroba_czworoboczny'][2] > geo['watroba_ogoniasty'][2] and geo['watroba_czworoboczny'][1] < geo['watroba_ogoniasty'][1],
        'płat czworoboczny między pęcherzykiem a więzadłem obłym (na prawo od lewego płata)': geo['pecherzyk'][0] < geo['watroba_czworoboczny'][0] < geo['watroba_lewy'][0],
        'płat ogoniasty przy żyle głównej dolnej (z tyłu)': abs(geo['watroba_ogoniasty'][0] - geo['zyla_glowna_dolna'][0]) < 0.03 and geo['watroba_ogoniasty'][2] < geo['watroba_czworoboczny'][2],
        'więzadło trójkątne prawe po prawej, lewe po lewej': geo['wiezadlo_trojkatne_r'][0] < 0 < geo['wiezadlo_trojkatne_l'][0] or geo['wiezadlo_trojkatne_r'][0] < geo['wiezadlo_trojkatne_l'][0],
        'żyła główna dolna za żyłą wrotną i tętnicą': geo['zyla_glowna_dolna'][2] < geo['t_watrobowa_wlasciwa'][2],
        'przewód pęcherzykowy wyżej niż przewód żółciowy wspólny': geo['przew_pecherzykowy'][1] > geo['przew_zolciowy_wspolny'][1],
        'więzadło wieńcowe na tylno-górnej powierzchni płata prawego': geo['wiezadlo_wiencowe'][2] < geo['watroba_prawy'][2] and geo['wiezadlo_wiencowe'][0] < 0.02,
    }
    for k, v in chk.items(): ok('wątroba (atlas): ' + k, v)
    p.evaluate("__app.setView('seg')"); p.wait_for_timeout(300)
    vis = p.evaluate("__app.visibleIds()")
    ok('wątroba: widok segmentów I–VIII (z IVa/IVb)', sum(1 for i in vis if i.startswith('segment_')) == 9 and not any(i.startswith('watroba_') for i in vis), len(vis))
    p.evaluate("__app.preset(0)"); p.wait_for_timeout(300); p.screenshot(path=OUT + '04_watroba_segmenty.png')
    p.evaluate("__app.setView('lobe')")
    h, sel = peel(p, 'przew_watrobowy_wspolny', preset=1); ok('wątroba: dotarcie do przewodu wątrobowego wspólnego', sel, h)
    quizzes(p, 'watroba')

    # --- trzustka ---
    go(p, 'trzustka'); p.evaluate("__app.showAllDefault()"); p.wait_for_timeout(700)
    p.evaluate("__app.preset(0)"); p.wait_for_timeout(300); p.screenshot(path=OUT + '05_trzustka_przod.png')
    p.evaluate("__app.preset(1)"); p.wait_for_timeout(300); p.screenshot(path=OUT + '06_trzustka_tyl.png')
    g = p.evaluate("""(() => { const o = {}; for (const id of ['trzustka_glowa','trzustka_hak','trzustka_szyjka','trzustka_trzon','trzustka_ogon','dwunastnica_zstepujaca','sledziona','brodawka_wieksza','brodawka_mniejsza','przew_trzustkowy_dod']) { const b = new __app.THREE.Box3(); __app.byId[id].meshes.forEach(m => b.expandByObject(m)); o[id] = b.getCenter(new __app.THREE.Vector3()).toArray(); } return o; })()""")
    xs = [g[k][0] for k in ['trzustka_glowa', 'trzustka_szyjka', 'trzustka_trzon', 'trzustka_ogon']]
    ok('trzustka (atlas): głowa → szyjka → trzon → ogon od prawej (−X) do lewej (+X)', xs == sorted(xs), [round(x, 3) for x in xs])
    ok('trzustka (atlas): głowa w pętli dwunastnicy (część zstępująca bardziej w prawo)', g['dwunastnica_zstepujaca'][0] < g['trzustka_glowa'][0])
    ok('trzustka (atlas): ogon przy śledzionie', abs(g['sledziona'][0] - g['trzustka_ogon'][0]) < abs(g['sledziona'][0] - g['trzustka_glowa'][0]))
    ok('trzustka (atlas): wyrostek haczykowaty poniżej głowy', g['trzustka_hak'][1] < g['trzustka_glowa'][1])
    ok('trzustka (atlas): brodawka mniejsza powyżej większej', g['brodawka_mniejsza'][1] > g['brodawka_wieksza'][1])
    h, sel = peel(p, 'przew_trzustkowy', preset=0); ok('trzustka: dotarcie do przewodu trzustkowego (Wirsunga)', sel, h)
    p.screenshot(path=OUT + '07_trzustka_przewod.png')
    quizzes(p, 'trzustka')

    # --- jama ustna i język ---
    go(p, 'jama'); p.evaluate("__app.showAllDefault()"); p.wait_for_timeout(700); p.screenshot(path=OUT + '08_jama.png')
    p.evaluate("__app.preset(2)"); p.wait_for_timeout(300); p.screenshot(path=OUT + '09_jama_od_dolu.png')
    p.evaluate("__app.setOpt('musc', true)"); p.wait_for_timeout(200)
    ok('jama: przełącznik mięśni języka', 'm_brodkowo_jezykowy' in p.evaluate('__app.visibleIds()'))
    p.evaluate("__app.setOpt('musc', false)")
    h, sel = peel(p, 'wedzidelko_jezyka', preset=2); ok('jama: dotarcie do wędzidełka języka', sel, h)
    quizzes(p, 'jama', ' lewy')

    # --- karta pracy: ściana (K23) ---
    go(p, 'sciana'); p.evaluate("__app.showAllDefault()"); p.wait_for_timeout(700)
    p.evaluate("__app.preset(0)"); p.wait_for_timeout(300); p.screenshot(path=OUT + '10_sciana_przod.png')
    for t in ['blaszka_miesniowa', 'podsluzowa', 'okrezna', 'surowicza', 'kosmki', 'gruczol_przelykowy']:
        h, sel = peel(p, t, side='C' if t == 'x' else ('C' if t == 'kosmki' else ('A' if t in ('gruczol_przelykowy',) else 'B' if t == 'surowicza' else 'A')), preset=0)
        ok(f'ściana: kliknięcie {t}', sel, h)
    p.evaluate("__app.showAllDefault()"); p.wait_for_timeout(600); p.evaluate("__app.preset(1)"); p.wait_for_timeout(400)
    p.screenshot(path=OUT + '11_sciana_tyl_komorki.png')
    for t, sd in [('k_glowna', 'Bt'), ('k_okladzinowa', 'Bt'), ('k_szyjki', 'Bt'), ('k_panetha', 'Ct'), ('k_dokrewna', 'Ct'), ('enterocyt', 'Dt'), ('k_kubkowa', 'Dt'), ('nablonek_plaski', 'At')]:
        h, sel = peel(p, t, side=sd, preset=1); ok(f'ściana (tył): kliknięcie {t}', sel, h)
    p.evaluate("__app.setRegion('C')"); p.wait_for_timeout(300)
    ok('ściana: filtr odcinka C pokazuje tylko jelito czcze', p.evaluate("__app.S.every(m => __app.byId[m.id].meshes.every(x => !x.visible || x.userData.side[0] === 'C'))"))
    p.screenshot(path=OUT + '12_sciana_odcinek_C.png'); p.evaluate("__app.setRegion('all')")
    quizzes(p, 'sciana')

    # --- pierścień Waldeyera ---
    go(p, 'pierscien'); p.evaluate("__app.showAllDefault()"); p.wait_for_timeout(700); p.screenshot(path=OUT + '13_pierscien.png')
    for t, sd in [('m_gardlowe', 'C'), ('m_trabkowe', 'L'), ('m_podniebienne', 'R'), ('m_jezykowe', 'C')]:
        h, sel = peel(p, t, side=sd, preset=0); ok(f'pierścień: kliknięcie {t}', sel, h)
    quizzes(p, 'pierscien')

    # --- grzbiet języka ---
    go(p, 'grzbiet'); p.evaluate("__app.showAllDefault()"); p.wait_for_timeout(700); p.screenshot(path=OUT + '14_grzbiet_jezyka.png')
    for t, sd in [('otwor_slepy', 'C'), ('bruzda_graniczna', 'C'), ('br_okolone', 'C'), ('bruzda_posrodkowa', 'C'), ('naglosnia', 'C'), ('migdalek_jezykowy', 'C'), ('br_lisciaste', 'L')]:
        h, sel = peel(p, t, side=sd, preset=0); ok(f'grzbiet: kliknięcie {t}', sel, h)
    quizzes(p, 'grzbiet')

    # --- układ mięśniowy ---
    go(p, 'miesniowy'); p.evaluate("__app.showAllDefault()"); p.wait_for_timeout(700)
    p.evaluate("__app.preset(0)"); p.wait_for_timeout(300); p.screenshot(path=OUT + '15_miesniowy_przod.png')
    p.evaluate("__app.preset(1)"); p.wait_for_timeout(300); p.screenshot(path=OUT + '16_miesniowy_tyl.png')
    counts = p.evaluate("(() => { const c = {}; __app.S.forEach(m => c[m.region] = (c[m.region]||0) + 1); return c; })()")
    ok('mięśniowy: liczby wg rycin (głowa 15, szyja 10+gnykowa, tułów 6, grzbiet 5, kg 17, kd 25)', counts == dict(glowa=15, szyja=11, tulow=6, grzbiet=5, kg=17, kd=25), counts)
    for t in ['m_przywodziciel_wielki', 'm_obszerny_posredni', 'm_piersiowy_mniejszy', 'm_podlopatkowy', 'kosc_gnykowa']:
        h, sel = peel(p, t, side='C' if t == 'kosc_gnykowa' else 'L', preset=0); ok(f'mięśniowy: dotarcie do {t}', sel, f'ukryto {len(h)}: {h}')
        if t == 'm_obszerny_posredni': p.screenshot(path=OUT + '17_miesniowy_gleboki.png')
    p.evaluate("__app.showAllDefault()"); p.wait_for_timeout(600)
    p.evaluate("__app.setLayer(3)"); p.wait_for_timeout(300)
    vis = p.evaluate("__app.visibleIds()")
    ok('warstwa 3 pokazuje tylko głębokie', all(p.evaluate(f"__app.byId['{i}'].meta.layer") in (3, None) for i in vis) and 'm_obszerny_posredni' in vis, len(vis))
    p.evaluate("__app.setLayer(1)")
    p.evaluate("__app.setClip(50, 0)"); p.wait_for_timeout(300); p.screenshot(path=OUT + '18_przekroj.png'); p.evaluate("__app.setClip(0, 0)")
    p.evaluate("__app.select('m_czworoboczny')"); p.wait_for_timeout(200)
    p.keyboard.press('h'); p.wait_for_timeout(100); ok('klawisz H ukrywa', not p.evaluate("__app.entryOn('m_czworoboczny')"))
    p.keyboard.press('Control+z'); p.wait_for_timeout(100); ok('Ctrl+Z przywraca', p.evaluate("__app.entryOn('m_czworoboczny')"))
    quizzes(p, 'miesniowy', ' lewy')
    ok('brak błędów JS', not errors, errors[:5])
    # mobile
    m = b.new_page(viewport={'width': 390, 'height': 800}, is_mobile=True, has_touch=True)
    m.on('pageerror', lambda e: errors.append('mobile: ' + str(e)))
    for s in ['sciana', 'watroba']:
        m.goto(URL + '#' + s); m.wait_for_function(f"window.__ready === true && __app.sys === '{s}'", timeout=120000); m.wait_for_timeout(1500)
        m.screenshot(path=OUT + f'19_mobile_{s}.png'); ok(f'mobile: {s}', m.evaluate('__app.S.length') == EXPECT[s])
    ok('brak błędów JS (mobile)', not errors, errors[:5])
    b.close()
print(json.dumps({'passed': sum(res.values()), 'total': len(res), 'failed': [k for k, v in res.items() if not v], 'errors': errors[:5]}, ensure_ascii=False))
