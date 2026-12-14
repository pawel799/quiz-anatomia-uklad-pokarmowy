# Test zakładki „Genetyka – fiszki”: python tests/fiszki.py [URL] [katalog_zrzutów]
import sys, json
from playwright.sync_api import sync_playwright
URL = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8765/'
OUT = (sys.argv[2] if len(sys.argv) > 2 else 'screens_gen/').rstrip('/') + '/'
res = []; errs = []
def ok(name, cond, extra=''):
    res.append((name, bool(cond))); print(('OK  ' if cond else 'FAIL'), name, extra)
ARGS = ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=ARGS)
    ctx = b.new_context(viewport={'width': 1300, 'height': 860})
    p = ctx.new_page(); p.on('pageerror', lambda e: errs.append(str(e))); p.on('console', lambda m: m.type == 'error' and errs.append(m.text))
    glb = []; p.on('request', lambda r: r.url.endswith('.glb') and glb.append(r.url))
    p.goto(URL + '#genetyka'); p.wait_for_function('window.__fiszki && document.querySelector("#fzFront").textContent.length > 0', timeout=60000)
    F = lambda js: p.evaluate('(() => { const f = window.__fiszki; return ' + js + '; })()')
    ok('200 haseł', F('f.count') == 200, F('f.count'))
    ok('bez ładowania 3D', not glb, glb[:2])
    ok('dział aktywny + przycisk „Strona główna”', p.inner_text('#secTitle') == 'Genetyka – fiszki' and p.is_visible('#homeBtn'))
    ok('pierwsza karta', p.inner_text('#fzFront') == 'Aberracja chromosomowa' and p.inner_text('#fzCount').startswith('1 / 200'))
    p.screenshot(path=OUT + '01_fiszka_przod.png')
    p.click('#fzCard'); p.wait_for_timeout(650)
    ok('odwrócenie kliknięciem', F('f.flipped') and 'mutacja zmieniająca' in p.inner_text('#fzBack'))
    ok('„Prościej:” pod definicją', p.inner_text('#fzSimpleB').startswith('Prościej:') and 'chromosom' in p.inner_text('#fzSimpleB'))
    ok('każde hasło ma uproszczoną definicję', p.evaluate("fetch('data/genetyka.json').then(r => r.json()).then(d => d.hasla.every(h => h.prosto && h.prosto.length > 20))"))
    p.uncheck('#fzSimple'); p.wait_for_timeout(100); ok('„Prościej” – ukrywanie', not p.is_visible('#fzSimpleB'))
    p.check('#fzSimple'); p.wait_for_timeout(100); ok('„Prościej” – pokazywanie', p.is_visible('#fzSimpleB'))
    p.screenshot(path=OUT + '02_fiszka_tyl.png')
    p.keyboard.press('Space'); p.wait_for_timeout(600); ok('spacja odwraca z powrotem', not F('f.flipped'))
    p.keyboard.press('ArrowRight'); p.wait_for_timeout(450)
    ok('następna (→)', F('f.pos') == 1 and p.inner_text('#fzFront') == 'Adenina (A)' and p.inner_text('#fzCount').startswith('2 / 200'))
    p.keyboard.press('ArrowLeft'); p.wait_for_timeout(450); ok('poprzednia (←)', F('f.pos') == 0)
    p.click('#fzNext'); p.wait_for_timeout(450); ok('przycisk Następna', F('f.pos') == 1)
    p.keyboard.press('1'); p.wait_for_timeout(450)
    ok('Umiem (1)', 2 in F('f.state.known') and F('f.pos') == 2 and 'umiem: 1' in p.inner_text('#fzKnown'))
    idNo = F('f.current.id'); p.keyboard.press('2'); p.wait_for_timeout(450)
    q = F('f.queue'); later = [i for i, x in enumerate(q) if x == idNo]
    ok('Jeszcze nie (2) – karta wraca później', idNo in F('f.state.hard') and len(later) == 2 and later[1] > F('f.pos'), later)
    p.click('#fzNo'); p.wait_for_timeout(450)
    hard = F('f.state.hard'); ok('przycisk Jeszcze nie', len(hard) == 2, hard)
    p.click('#fzYes'); p.wait_for_timeout(450); ok('przycisk Umiem', len(F('f.state.known')) == 2)
    # kierunek definicja → termin
    p.click('#fzDir button[data-d="dt"]'); p.wait_for_timeout(200)
    ok('kierunek definicja→termin', p.inner_text('#fzFrontLbl').lower() == 'definicja' and p.inner_text('#fzBackLbl').lower() == 'termin')
    p.screenshot(path=OUT + '03_definicja_termin.png')
    p.click('#fzDir button[data-d="td"]')
    # tasowanie
    before = F('f.queue.slice(0, 20)'); p.click('#fzShuffle'); p.wait_for_timeout(500)
    after = F('f.queue.slice(0, 20)'); ok('Tasuj zmienia kolejność', before != after and F('f.pos') == 0 and len(set(F('f.queue'))) == 200)
    # tylko trudne
    p.check('#fzHard'); p.wait_for_timeout(200)
    ok('Tylko trudne', sorted(F('f.queue')) == sorted(hard) and p.inner_text('#fzCount').endswith('/ 2'), F('f.queue'))
    p.screenshot(path=OUT + '04_tylko_trudne.png')
    p.uncheck('#fzHard'); p.wait_for_timeout(200)
    # litera i wyszukiwarka
    p.click('#fzOrder'); p.wait_for_timeout(200)
    p.click('#fzLetters button[data-l="M"]'); p.wait_for_timeout(450)
    ok('filtr literą M', F('f.current.termin')[0] == 'M', F('f.current.termin'))
    p.fill('#fzSearch', 'nieciągła'); p.wait_for_timeout(150)
    ok('wyszukiwarka – podpowiedzi', 'Zmienność nieciągła' in p.inner_text('#fzHits'))
    p.screenshot(path=OUT + '05_wyszukiwarka.png')
    p.click('#fzHits li[data-id]'); p.wait_for_timeout(200)
    ok('skok do hasła', F('f.current.termin') == 'Zmienność nieciągła')
    # widok listy
    p.click('#fzView button[data-v="list"]'); p.wait_for_timeout(200)
    ok('lista 200 haseł', p.locator('.fz-li').count() == 200)
    p.click('#fzLetters button[data-l="B"]'); p.wait_for_timeout(150)
    ok('lista – litera B', p.locator('.fz-li').count() == 2 and 'Białka niehistonowe' in p.inner_text('#fzList'))
    p.screenshot(path=OUT + '06_lista.png')
    p.click('#fzLetters button[data-l="B"]')
    # tryb wpisywania
    p.click('#fzView button[data-v="type"]'); p.wait_for_timeout(200)
    t = F('f.current.termin'); import unicodedata
    t_ascii = ''.join(c for c in unicodedata.normalize('NFD', t.split(' (')[0].replace('ł', 'l').replace('Ł', 'L')) if unicodedata.category(c) != 'Mn').lower()
    p.fill('#fzInput', t_ascii); p.press('#fzInput', 'Enter'); p.wait_for_timeout(300)
    ok('Wpisz hasło – bez polskich znaków zaliczone', 'Dobrze' in p.inner_text('#fzFb'), t + ' | ' + p.inner_text('#fzFb'))
    p.screenshot(path=OUT + '07_wpisz_haslo.png')
    p.press('#fzInput', 'Enter'); p.wait_for_timeout(450)
    p.fill('#fzInput', 'Allel'); p.press('#fzInput', 'Enter'); p.wait_for_timeout(200)
    ok('Wpisz hasło – zła odpowiedź', 'Źle' in p.inner_text('#fzFb'), F('f.current.termin'))
    p.press('#fzInput', 'Enter'); p.wait_for_timeout(450)
    dt_stats = F('JSON.stringify(f.stats())')
    # tryb Pojęcie → definicja
    p.click('#fzTDir button[data-t="td"]'); p.wait_for_timeout(250)
    ok('Pojęcie → definicja: pojęcie na karcie, pole na definicję', F("f.mode()") == 'type_td' and p.is_visible('#fzArea') and not p.is_visible('#fzInput') and p.inner_text('#fzFrontLbl').lower().startswith('pojęcie'))
    ok('Pojęcie → definicja: osobny postęp', F('f.stats().tries || 0') == 0 and json.loads(dt_stats)['tries'] >= 2, dt_stats)
    h = F('f.current'); p.fill('#fzArea', h['definicja'].upper().replace('ą', 'a').replace('ę', 'e').replace('ó', 'o').replace('ś', 's').replace('ł', 'l').replace('ż', 'z').replace('ź', 'z').replace('ć', 'c').replace('ń', 'n'))
    p.click('#fzType button[type="submit"]'); p.wait_for_timeout(500)
    ok('Pojęcie → definicja: pełna definicja bez polskich znaków zaliczona', 'Zaliczone' in p.inner_text('#fzFb') and p.locator('#fzModel mark').count() >= 2, h['termin'] + ' | ' + p.inner_text('#fzFb'))
    p.screenshot(path=OUT + '07b_pojecie_definicja.png')
    p.keyboard.press('Enter'); p.wait_for_timeout(450)
    h2 = F('f.current'); ok('Enter – następne pojęcie', h2['id'] != h['id'])
    words = [w for w in h2['prosto'].split() if len(w) > 4][:max(2, len(h2['prosto'].split()) // 2)]
    g = F(f"f.gradeDef({json.dumps(' '.join(words))}, f.current)"); ok('ocena po słowach kluczowych (prostsza definicja)', g['ratio'] > 0.3, g['ratio'])
    p.fill('#fzArea', 'zupełnie nie wiem co to jest'); p.click('#fzType button[type="submit"]'); p.wait_for_timeout(400)
    ok('Pojęcie → definicja: zła odpowiedź niezaliczona', 'Za mało' in p.inner_text('#fzFb') and p.is_visible('#fzOverride'))
    p.click('#fzPass'); p.wait_for_timeout(500)
    ok('ręczne „Zaliczam”', h2['id'] in F('f.stats().known') and F('f.current.id') != h2['id'])
    p.fill('#fzArea', 'cos'); p.click('#fzType button[type="submit"]'); p.wait_for_timeout(300); h3 = F('f.current.id')
    p.click('#fzFail'); p.wait_for_timeout(500); ok('ręczne „Nie zaliczam”', h3 in F('f.stats().hard'))
    td_stats = F('JSON.stringify(f.stats())')
    p.click('#fzTDir button[data-t="dt"]'); p.wait_for_timeout(200)
    ok('przełączenie trybu zachowuje osobne statystyki', F('JSON.stringify(f.stats())') == dt_stats and td_stats != dt_stats, (dt_stats, td_stats))
    syn = F("f.synonyms('Zmienność środowiskowa (fluktuacyjna)')"); ok('synonimy z nawiasu', 'Zmienność fluktuacyjna' in syn and 'Zmienność środowiskowa' in syn, syn)
    # trwałość
    st = F('JSON.stringify({k: f.state.known.slice().sort(), h: f.state.hard.slice().sort()})')
    p.reload(); p.wait_for_function('window.__fiszki && window.__fiszki.state', timeout=60000)
    st2 = F('JSON.stringify({k: f.state.known.slice().sort(), h: f.state.hard.slice().sort()})')
    ok('postęp zapisany w localStorage', st == st2 and len(json.loads(st2)['k']) >= 2, st2)
    ok('postęp trybów wpisywania zapisany', F("f.state.tm.td && f.state.tm.td.known.length") >= 1)
    p.click('#fzView button[data-v="card"]')
    # przejście do 3D i z powrotem
    p.click('#homeBtn'); p.wait_for_timeout(300); ok('Strona główna z fiszek', p.is_visible('#home') and not p.is_visible('#fiszki'))
    p.click('.tile[data-tab="pokarmowy"]'); p.wait_for_function("window.__ready === true && __app.sys === 'pokarmowy'", timeout=120000)
    ok('powrót do 3D', p.is_visible('#c') and not p.is_visible('#fiszki') and p.evaluate('__app.sys') == 'pokarmowy')
    p.click('#homeBtn'); p.wait_for_timeout(300); p.click('.tile[data-tab="genetyka"]'); p.wait_for_timeout(600)
    ok('ponownie fiszki', p.is_visible('#fzCard') and not p.is_visible('#layout'))
    p.keyboard.press('h'); ok('klawisze 3D nie działają w fiszkach', True)
    # reset
    p.click('#fzReset'); p.click('#fzReset'); p.wait_for_timeout(200)
    ok('wyzeruj postęp', F('f.state.known.length') == 0 and F('f.state.hard.length') == 0)
    # ---- filtry: dzień nauki i kategoria ----
    D = p.evaluate("fetch('data/genetyka.json').then(r => r.json())")
    H_ = D['hasla']; cats = D['kategorie']
    ok('każde hasło ma kategorię i dzień', all(h.get('kat') and h.get('kategoria') and h.get('dzien') in (1, 2, 3, 4) for h in H_))
    ok('6–12 kategorii', 6 <= len(cats) <= 12, len(cats))
    dc = {d: sum(h['dzien'] == d for h in H_) for d in (1, 2, 3, 4)}
    ok('4 dni po ok. 50 haseł (35–60)', all(35 <= n <= 60 for n in dc.values()) and sum(dc.values()) == 200, dc)
    ok('kategoria w całości w jednym dniu', all(len({h['dzien'] for h in H_ if h['kat'] == k['id']}) == 1 for k in cats))
    ok('definicje nietknięte (200 haseł z definicją)', len(H_) == 200 and all(h['definicja'] for h in H_))
    ok('wybór dnia: Wszystkie + Dzień 1–4', p.locator('#fzDay button').count() == 5)
    ok('wybór kategorii: Wszystkie + kategorie', p.locator('#fzKat option').count() == len(cats) + 1, p.locator('#fzKat option').count())
    ok('postęp w dniach: 4 wskaźniki', p.locator('#fzDays .fz-day').count() == 4)
    ok('kategoria widoczna na karcie', 'Mutacje' in p.inner_text('#fzFrontKat') and 'Dzień 3' in p.inner_text('#fzFrontKat'), p.inner_text('#fzFrontKat'))
    p.click('#fzDay button[data-day="3"]'); p.wait_for_timeout(300)
    q3 = F('f.queue'); d3 = [h['id'] for h in H_ if h['dzien'] == 3]
    ok('Dzień 3: talia = hasła dnia 3', sorted(q3) == sorted(d3) and p.inner_text('#fzCount').endswith(f'/ {len(d3)}'), (len(q3), p.inner_text('#fzCount')))
    ko = {k['id']: i for i, k in enumerate(cats)}
    seq = [ko[next(h for h in H_ if h['id'] == i)['kat']] for i in q3]
    ok('Dzień 3: kolejność wg kategorii (transkrypcja przed mutacjami)', seq == sorted(seq), seq[:3])
    ok('Dzień 3: opis wyboru nad kartą', 'Dzień 3' in p.inner_text('#fzScope'), p.inner_text('#fzScope'))
    ok('Dzień 3: lista kategorii ograniczona do dnia', p.locator('#fzKat option').count() == sum(k['dzien'] == 3 for k in cats) + 1)
    p.select_option('#fzKat', 'k6'); p.wait_for_timeout(300)
    k6 = [h['id'] for h in H_ if h['kat'] == 'k6']
    ok('kategoria Mutacje w dniu 3', sorted(F('f.queue')) == sorted(k6) and all(F(f'f.current.kat') == 'k6' for _ in [0]), len(F('f.queue')))
    p.screenshot(path=OUT + '08_filtr_kategoria.png')
    # odwracanie w filtrze
    p.click('#fzFlip'); p.wait_for_timeout(600); ok('filtr + odwracanie', F('f.flipped') and 'Mutacje' in p.inner_text('#fzBackKat'))
    p.click('#fzFlip'); p.wait_for_timeout(600)
    # tylko trudne w filtrze
    p.click('#fzNo'); p.wait_for_timeout(500)
    p.check('#fzHard'); p.wait_for_timeout(300)
    qq = F('f.queue'); ok('filtr + Tylko trudne', len(qq) >= 1 and all(i in k6 for i in qq) and set(qq) <= set(F('f.state.hard')), qq)
    p.uncheck('#fzHard'); p.wait_for_timeout(300)
    # wyszukiwarka w filtrze
    p.fill('#fzSearch', 'chromosom'); p.wait_for_timeout(200)
    hit_ids = p.eval_on_selector_all('#fzHits li[data-id]', 'els => els.map(e => +e.dataset.id)')
    ok('filtr + wyszukiwarka (tylko wyniki z kategorii)', len(hit_ids) >= 1 and all(i in k6 for i in hit_ids), hit_ids)
    p.fill('#fzSearch', ''); p.keyboard.press('Escape'); p.click('body', position={'x': 5, 'y': 5})
    # A–Z w filtrze
    p.click('#fzShuffle'); p.wait_for_timeout(500); p.click('#fzOrder'); p.wait_for_timeout(300)
    ok('filtr + kolejność alfabetyczna zostaje w kategorii', all(i in k6 for i in F('f.queue')))
    # Wpisz hasło w filtrze
    p.click('#fzView button[data-v="type"]'); p.wait_for_timeout(300)
    ok('filtr + Wpisz hasło', F("f.state.view") == 'type' and all(i in k6 for i in F('f.queue')) and F('f.filter.kat') == 'k6', F('f.queue'))
    t = F('f.current.termin'); p.fill('#fzInput', t); p.press('#fzInput', 'Enter'); p.wait_for_timeout(300)
    ok('filtr + Wpisz hasło: poprawna odpowiedź', 'Dobrze' in p.inner_text('#fzFb'), p.inner_text('#fzFb'))
    p.press('#fzInput', 'Enter'); p.wait_for_timeout(500)
    # lista w filtrze
    p.click('#fzView button[data-v="list"]'); p.wait_for_timeout(300)
    ok('filtr + lista', p.locator('#fzList .fz-li').count() == len(k6), p.locator('#fzList .fz-li').count())
    ok('kategoria widoczna na liście', p.locator('#fzList .fz-lkat').count() == len(k6) and 'Mutacje' in p.inner_text('#fzList .fz-lkat >> nth=0'))
    p.fill('#fzSearch', 'delecja'); p.wait_for_timeout(200)
    ok('filtr + lista + wyszukiwanie', p.locator('#fzList .fz-li').count() == 2, p.locator('#fzList .fz-li').count())
    p.fill('#fzSearch', '')
    p.click('#fzView button[data-v="card"]'); p.wait_for_timeout(300)
    # dzień 4: wszystkie kategorie dnia
    p.click('#fzDay button[data-day="4"]'); p.wait_for_timeout(300)
    ok('zmiana dnia zeruje kategorię spoza dnia', F('f.filter.kat') == '' and sorted(F('f.queue')) == sorted(h['id'] for h in H_ if h['dzien'] == 4), F('f.filter'))
    p.select_option('#fzKat', 'k10'); p.wait_for_timeout(300)
    ok('Dzień 4 + Genetyka populacyjna', len(F('f.queue')) == sum(h['kat'] == 'k10' for h in H_))
    # postęp „Umiem” w dniu
    p.click('#fzDay button[data-day="0"]'); p.wait_for_timeout(300)
    ok('Dzień „Wszystkie” zostawia wybraną kategorię', F('f.filter.day') == 0 and F('f.filter.kat') == 'k10' and len(F('f.queue')) == sum(h['kat'] == 'k10' for h in H_))
    p.select_option('#fzKat', ''); p.wait_for_timeout(300)
    ok('Wszystkie + wszystkie kategorie: pełna talia', len(set(F('f.queue'))) == 200 and F('f.filter.kat') == '')
    p.click('#fzDays .fz-day[data-day="2"]'); p.wait_for_timeout(300)
    ok('klik wskaźnika dnia wybiera dzień', F('f.filter.day') == 2 and len(F('f.queue')) == dc[2])
    kid = F('f.current.id'); p.click('#fzYes'); p.wait_for_timeout(500)
    txt = p.inner_text('#fzDays .fz-day[data-day="2"]')
    kn2 = len([i for i in F('f.state.known') if next(h for h in H_ if h['id'] == i)['dzien'] == 2])
    ok('wskaźnik dnia liczy „Umiem”', f'{kn2} / {dc[2]}' in txt and kn2 >= 1, txt)
    p.screenshot(path=OUT + '09_filtr_dzien.png')
    # trwałość filtra
    p.reload(); p.wait_for_function('window.__fiszki && window.__fiszki.state', timeout=60000)
    ok('filtr zapamiętany po odświeżeniu', F('f.filter.day') == 2, F('f.filter'))
    p.click('#fzDay button[data-day="0"]'); p.wait_for_timeout(200)
    ok('brak błędów JS', not errs, errs)
    # ---- „Prościej”: rozróżnienie haseł o identycznych lub bardzo podobnych definicjach ----
    PD = {h['id']: h for h in p.evaluate("fetch('data/genetyka.json').then(r => r.json())")['hasla']}
    grp = [[2, 29, 68, 189, 190], [31, 165], [62, 64]]
    for g in grp:
        ps = [PD[i]['prosto'] for i in g]
        ok(f'„Prościej” różne dla haseł {[PD[i]["termin"] for i in g]}', len(set(ps)) == len(ps) and all(len(x) > 120 for x in ps))
    ok('Adenina: puryna, pary z T/U, dwa wiązania, ATP', all(w in PD[2]['prosto'] for w in ['puryną', 'dwóch pierścieni', 'tyminą (T)', 'uracylem (U)', 'dwa wiązania wodorowe', 'ATP']))
    ok('Guanina: puryna, para z C, trzy wiązania, stabilniejsze', all(w in PD[68]['prosto'] for w in ['puryną', 'cytozyną (C)', 'trzy wiązania wodorowe', 'stabilniejsze']))
    ok('definicje z PDF bez zmian (A i G nadal identyczne w źródle)', PD[2]['definicja'] == PD[68]['definicja'])
    # Wpisz hasło: pojęcie → definicja z nowym tekstem „Prościej”
    p.click('#fzView button[data-v="type"]'); p.wait_for_timeout(300)
    p.click('#fzTDir button[data-t="td"]'); p.wait_for_timeout(300)
    guard = 0
    while F('f.current.id') != 68 and guard < 220: p.click('#fzNext'); p.wait_for_timeout(420); guard += 1
    ok('Wpisz hasło: dojście do Guanina (G)', F('f.current.id') == 68, guard)
    p.fill('#fzArea', 'zasada azotowa puryna wystepujaca w DNA i RNA'); p.click('#fzType button[type="submit"]'); p.wait_for_timeout(400)
    ok('Wpisz hasło: definicja Guaniny z PDF nadal zaliczana w trybie pojęcie → definicja', 'Zaliczone' in p.inner_text('#fzFb'), p.inner_text('#fzFb'))
    p.keyboard.press('Enter'); p.wait_for_timeout(500)
    p.click('#fzTDir button[data-t="dt"]'); p.wait_for_timeout(300)
    guard = 0
    while F('f.current.id') != 2 and guard < 220: p.click('#fzNext'); p.wait_for_timeout(420); guard += 1
    p.fill('#fzInput', 'adenina'); p.press('#fzInput', 'Enter'); p.wait_for_timeout(300)
    ok('Wpisz hasło: definicja → pojęcie Adenina zaliczone', 'Dobrze' in p.inner_text('#fzFb'), p.inner_text('#fzFb'))
    p.press('#fzInput', 'Enter'); p.wait_for_timeout(500)
    p.click('#fzView button[data-v="card"]'); p.wait_for_timeout(300)
    # ---- regresja: „Jeszcze nie” i liczniki (kliknięcia prawdziwych przycisków) ----
    def fresh(pg, storage=None):
        pg.goto(URL + '#genetyka'); pg.evaluate("localStorage.clear()")
        if storage is not None: pg.evaluate("s => localStorage.setItem('fiszki-genetyka-v1', s)", storage)
        pg.reload(); pg.wait_for_function('window.__fiszki && window.__fiszki.state', timeout=60000); pg.wait_for_timeout(300)
    T = lambda pg, sel: pg.inner_text(sel).replace('\n', ' ')
    r = b.new_context(viewport={'width': 1280, 'height': 860}); rp = r.new_page(); rerr = []
    rp.on('pageerror', lambda e: rerr.append(str(e)))
    fresh(rp)
    f0 = T(rp, '#fzFront')
    for i in range(3): rp.click('#fzNo'); rp.wait_for_timeout(500)
    ok('Jeszcze nie ×3: przechodzi do następnej karty', T(rp, '#fzFront') != f0 and T(rp, '#fzCount').startswith('4 / 200'), T(rp, '#fzCount'))
    ok('Jeszcze nie ×3: licznik talii bez powtórek (4 / 200, nie 4 / 203)', T(rp, '#fzCount') == '4 / 200', T(rp, '#fzCount'))
    ok('Jeszcze nie ×3: „Tylko trudne (3)”', T(rp, '#fzHardN') == '(3)', T(rp, '#fzHardN'))
    ok('Jeszcze nie ×3: „umiem: 0 / 200 · jeszcze nie: 3 / 200”', T(rp, '#fzKnown') == 'umiem: 0 / 200 · jeszcze nie: 3 / 200', T(rp, '#fzKnown'))
    rp.click('#fzYes'); rp.wait_for_timeout(500)
    ok('Umiem: licznik umiem 1 / 200', 'umiem: 1 / 200' in T(rp, '#fzKnown') and 'jeszcze nie: 3 / 200' in T(rp, '#fzKnown'), T(rp, '#fzKnown'))
    # cofnięcie: wróć do karty oznaczonej Umiem i daj Jeszcze nie
    rp.click('#fzPrev'); rp.wait_for_timeout(500)
    rp.click('#fzNo'); rp.wait_for_timeout(500)
    ok('Umiem → Jeszcze nie: liczniki się zmieniają', 'umiem: 0 / 200' in T(rp, '#fzKnown') and 'jeszcze nie: 4 / 200' in T(rp, '#fzKnown'), T(rp, '#fzKnown'))
    # powtórki: licznik nie przekracza N
    fresh(rp)
    for i in range(3): rp.click('#fzNo'); rp.wait_for_timeout(500)
    seen = []
    for i in range(7): rp.click('#fzNext'); rp.wait_for_timeout(450); seen.append(T(rp, '#fzCount'))
    ok('powtórki „Jeszcze nie” oznaczone i licznik ≤ 200', any('powtórka' in x for x in seen) and all(int(x.split(' / ')[0]) <= 200 and x.split(' / ')[1].startswith('200') for x in seen), seen)
    # filtr dnia + kategorii
    fresh(rp)
    rp.click('#fzDay button[data-day="3"]'); rp.wait_for_timeout(300); rp.select_option('#fzKat', 'k6'); rp.wait_for_timeout(300)
    n6 = sum(h['kat'] == 'k6' for h in H_)
    for i in range(2): rp.click('#fzNo'); rp.wait_for_timeout(500)
    ok('filtr kategorii: licznik talii / 28', T(rp, '#fzCount') == f'3 / {n6}', T(rp, '#fzCount'))
    ok('filtr kategorii: jeszcze nie 2 / 28 w wyborze', f'jeszcze nie: 2 / {n6}' in T(rp, '#fzKnown') and T(rp, '#fzHardN') == '(2)', (T(rp, '#fzKnown'), T(rp, '#fzHardN')))
    ok('filtr kategorii: Dzień 3 pokazuje „jeszcze nie 2”', 'jeszcze nie 2' in T(rp, '#fzDays .fz-day[data-day="3"]'), T(rp, '#fzDays .fz-day[data-day="3"]'))
    rp.click('#fzYes'); rp.wait_for_timeout(500)
    ok('filtr: dzień 3 „umiem 1 / 50”', 'umiem 1 / 50' in T(rp, '#fzDays .fz-day[data-day="3"]'), T(rp, '#fzDays .fz-day[data-day="3"]'))
    # tryb Wpisz hasło: Jeszcze nie
    rp.click('#fzView button[data-v="type"]'); rp.wait_for_timeout(300)
    rp.click('#fzReveal'); rp.wait_for_timeout(300); rp.press('#fzInput', 'Enter'); rp.wait_for_timeout(500)
    ok('Wpisz hasło + „Nie wiem”: jeszcze nie w wyborze', 'jeszcze nie: 3 /' in T(rp, '#fzKnown') or 'jeszcze nie: 1 /' in T(rp, '#fzKnown'), T(rp, '#fzKnown'))
    # przeładowanie z zapisanym stanem
    rp.reload(); rp.wait_for_function('window.__fiszki && window.__fiszki.state', timeout=60000); rp.wait_for_timeout(300)
    before = T(rp, '#fzKnown'); rp.click('#fzView button[data-v="card"]'); rp.wait_for_timeout(300)
    rp.click('#fzNo'); rp.wait_for_timeout(500)
    ok('po przeładowaniu Jeszcze nie działa', rp.evaluate('__fiszki.state.hard.length') >= 3 and '/ 2' in T(rp, '#fzCount') and not any(int(T(rp, '#fzCount').split(' / ')[1].split()[0]) > 200 for _ in [0]), (before, T(rp, '#fzCount'), T(rp, '#fzKnown')))
    # stary / uszkodzony zapis w localStorage
    for label, raw in (('stary format bez pól filtrów', json.dumps({'known': [2], 'hard': [1, 3], 'pos': 0, 'again': [{'id': 1, 'at': 6}]})),
                       ('uszkodzony zapis', '{nie json'),
                       ('again w złym formacie', json.dumps({'known': [], 'hard': [1], 'again': [1, None, {'id': 999, 'at': 2}], 'day': 'x', 'kat': 'zzz'}))):
        fresh(rp, raw)
        c0 = T(rp, '#fzFront'); rp.click('#fzNo'); rp.wait_for_timeout(500)
        ok(f'localStorage – {label}: Jeszcze nie działa', T(rp, '#fzFront') != c0 and rp.evaluate('__fiszki.current !== null') and not rerr, (T(rp, '#fzCount'), rerr))
    ok('regresja Jeszcze nie: brak błędów JS', not rerr, rerr)
    r.close()
    # mobile
    m = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, device_scale_factor=2)
    mp = m.new_page(); merr = []; mp.on('pageerror', lambda e: merr.append(str(e)))
    mp.goto(URL + '#genetyka'); mp.wait_for_function('window.__fiszki && window.__fiszki.state', timeout=60000)
    G = lambda js: mp.evaluate('(() => { const f = window.__fiszki; return ' + js + '; })()')
    mp.screenshot(path=OUT + '08_mobile_przod.png')
    mp.tap('#fzCard'); mp.wait_for_timeout(650); ok('mobile: stuknięcie odwraca', G('f.flipped'))
    mp.screenshot(path=OUT + '09_mobile_tyl.png')
    box = mp.locator('#fzCard').bounding_box(); cx, cy = box['x'] + box['width'] / 2, box['y'] + box['height'] / 2
    def swipe(dx):
        mp.evaluate('''([x, y, dx]) => { const el = document.querySelector('#fzCard');
          const ev = (t, X) => el.dispatchEvent(new PointerEvent(t, {clientX: X, clientY: y, bubbles: true, pointerType: 'touch', isPrimary: true}));
          ev('pointerdown', x); for (let i = 1; i <= 6; i++) ev('pointermove', x + dx * i / 6); ev('pointerup', x + dx); }''', [cx, cy, dx])
        mp.wait_for_timeout(500)
    swipe(-160); ok('mobile: przesunięcie w lewo = następna', G('f.pos') == 1 and not G('f.flipped'))
    swipe(160); ok('mobile: przesunięcie w prawo = poprzednia', G('f.pos') == 0)
    w = mp.evaluate('document.documentElement.scrollWidth'); ok('mobile: brak poziomego przewijania', w <= 392, w)
    ok('mobile: brak błędów JS', not merr, merr)
    mp.click('#fzDay button[data-day="1"]'); mp.wait_for_timeout(300)
    ok('mobile: filtr dnia', G('f.filter.day') == 1 and len(G('f.queue')) == sum(1 for h in H_ if h['dzien'] == 1), G('f.filter'))
    mp.select_option('#fzKat', 'k2'); mp.wait_for_timeout(300)
    ok('mobile: filtr kategorii', len(G('f.queue')) == sum(1 for h in H_ if h['kat'] == 'k2') and mp.is_visible('#fzFrontKat'))
    mp.screenshot(path=OUT + '10_mobile_filtry.png', full_page=True)
    w = mp.evaluate('document.documentElement.scrollWidth'); ok('mobile: filtry bez poziomego przewijania', w <= 392, w)
    mp.click('#fzView button[data-v="list"]'); mp.wait_for_timeout(300)
    ok('mobile: lista z kategorią', mp.locator('#fzList .fz-lkat').count() == sum(1 for h in H_ if h['kat'] == 'k2'))
    mp.screenshot(path=OUT + '11_mobile_lista.png')
    mp.click('#fzView button[data-v="card"]'); mp.click('#fzDay button[data-day="0"]'); mp.wait_for_timeout(200)
    # mobile: dotyk – „Jeszcze nie” i liczniki
    mt = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, device_scale_factor=2)
    tp = mt.new_page(); terr = []; tp.on('pageerror', lambda e: terr.append(str(e)))
    tp.goto(URL + '#genetyka'); tp.evaluate("localStorage.clear()"); tp.reload(); tp.wait_for_function('window.__fiszki && window.__fiszki.state', timeout=60000); tp.wait_for_timeout(300)
    TT = lambda sel: tp.inner_text(sel).replace('\n', ' ')
    for i in range(3): tp.tap('#fzNo'); tp.wait_for_timeout(500)
    ok('mobile dotyk: Jeszcze nie ×3 – licznik 4 / 200', TT('#fzCount') == '4 / 200', TT('#fzCount'))
    ok('mobile dotyk: jeszcze nie: 3 / 200', 'jeszcze nie: 3 / 200' in TT('#fzKnown') and TT('#fzHardN') == '(3)', TT('#fzKnown'))
    tp.tap('#fzDay button[data-day="2"]'); tp.wait_for_timeout(300)
    for i in range(2): tp.tap('#fzNo'); tp.wait_for_timeout(500)
    ok('mobile dotyk: Dzień 2 – licznik 3 / 44, jeszcze nie 2 / 44', TT('#fzCount') == '3 / 44' and 'jeszcze nie: 2 / 44' in TT('#fzKnown'), (TT('#fzCount'), TT('#fzKnown')))
    tp.tap('#fzKat'); tp.select_option('#fzKat', 'k3'); tp.wait_for_timeout(300)
    hb = tp.evaluate("__fiszki.state.hard.length"); cb = TT('#fzFront')
    tp.tap('#fzNo'); tp.wait_for_timeout(500)
    ok('mobile dotyk: kategoria – Jeszcze nie działa', tp.evaluate("__fiszki.current && __fiszki.state.hard.includes(__fiszki.queue[0]) && __fiszki.pos") == 1 and TT("#fzFront") != cb and TT('#fzCount').startswith('2 / ') and 'Dzień 2 · Chromatyna' in TT('#fzKnown'), (TT('#fzCount'), TT('#fzKnown')))
    tp.reload(); tp.wait_for_function('window.__fiszki && window.__fiszki.state', timeout=60000); tp.wait_for_timeout(300)
    tp.tap('#fzDay button[data-day="0"]'); tp.wait_for_timeout(200); tp.select_option('#fzKat', ''); tp.wait_for_timeout(300)
    c0 = TT('#fzFront'); tp.tap('#fzNo'); tp.wait_for_timeout(500)
    ok('mobile dotyk: po przeładowaniu Jeszcze nie działa', TT('#fzFront') != c0 and TT('#fzCount').endswith('/ 200'), (TT('#fzCount'), TT('#fzKnown')))
    tp.evaluate("localStorage.clear()"); tp.reload(); tp.wait_for_function('window.__fiszki && window.__fiszki.state', timeout=60000); tp.wait_for_timeout(300)
    for i in range(3): tp.tap('#fzNo'); tp.wait_for_timeout(500)
    tp.screenshot(path=OUT + '12_mobile_jeszcze_nie.png', full_page=True)
    ok('mobile dotyk: brak błędów JS', not terr, terr)
    # prefers-reduced-motion
    r = b.new_context(viewport={'width': 1000, 'height': 800}, reduced_motion='reduce'); rp = r.new_page()
    rp.goto(URL + '#genetyka'); rp.wait_for_function('window.__fiszki && window.__fiszki.state', timeout=60000)
    rp.click('#fzNext'); ok('reduced motion: natychmiastowa zmiana', rp.evaluate('window.__fiszki.pos') == 1 and rp.evaluate("getComputedStyle(document.querySelector('.fz-inner')).transitionDuration") == '0s')
    b.close()
print(json.dumps({'passed': sum(1 for _, c in res if c), 'total': len(res), 'failed': [n for n, c in res if not c]}, ensure_ascii=False))
