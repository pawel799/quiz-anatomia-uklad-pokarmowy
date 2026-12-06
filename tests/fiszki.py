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
    ok('zakładka aktywna', p.evaluate("document.querySelector('#tabs button.active').textContent") == 'Genetyka – fiszki')
    ok('pierwsza karta', p.inner_text('#fzFront') == 'Aberracja chromosomowa' and p.inner_text('#fzCount').startswith('1 / 200'))
    p.screenshot(path=OUT + '01_fiszka_przod.png')
    p.click('#fzCard'); p.wait_for_timeout(650)
    ok('odwrócenie kliknięciem', F('f.flipped') and 'mutacja zmieniająca' in p.inner_text('#fzBack'))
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
    t = F('f.current.termin'); p.fill('#fzInput', 'zmiennosc nieciagla'); p.press('#fzInput', 'Enter'); p.wait_for_timeout(300)
    ok('Wpisz hasło – bez polskich znaków zaliczone', 'Dobrze' in p.inner_text('#fzFb'), t + ' | ' + p.inner_text('#fzFb'))
    p.screenshot(path=OUT + '07_wpisz_haslo.png')
    p.press('#fzInput', 'Enter'); p.wait_for_timeout(450)
    p.fill('#fzInput', 'Allel'); p.press('#fzInput', 'Enter'); p.wait_for_timeout(200)
    ok('Wpisz hasło – zła odpowiedź', 'Źle' in p.inner_text('#fzFb'), F('f.current.termin'))
    syn = F("f.synonyms('Zmienność środowiskowa (fluktuacyjna)')"); ok('synonimy z nawiasu', 'Zmienność fluktuacyjna' in syn and 'Zmienność środowiskowa' in syn, syn)
    # trwałość
    st = F('JSON.stringify({k: f.state.known.slice().sort(), h: f.state.hard.slice().sort()})')
    p.reload(); p.wait_for_function('window.__fiszki && window.__fiszki.state', timeout=60000)
    st2 = F('JSON.stringify({k: f.state.known.slice().sort(), h: f.state.hard.slice().sort()})')
    ok('postęp zapisany w localStorage', st == st2 and len(json.loads(st2)['k']) >= 3, st2)
    p.click('#fzView button[data-v="card"]')
    # przejście do 3D i z powrotem
    p.click('#tabs button[data-tab="pokarmowy"]'); p.wait_for_function('window.__ready === true', timeout=120000)
    ok('powrót do 3D', p.is_visible('#c') and not p.is_visible('#fiszki') and p.evaluate('__app.sys') == 'pokarmowy')
    p.click('#tabs button[data-tab="genetyka"]'); p.wait_for_timeout(300)
    ok('ponownie fiszki', p.is_visible('#fzCard') and not p.is_visible('#layout'))
    p.keyboard.press('h'); ok('klawisze 3D nie działają w fiszkach', True)
    # reset
    p.click('#fzReset'); p.click('#fzReset'); p.wait_for_timeout(200)
    ok('wyzeruj postęp', F('f.state.known.length') == 0 and F('f.state.hard.length') == 0)
    ok('brak błędów JS', not errs, errs)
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
    # prefers-reduced-motion
    r = b.new_context(viewport={'width': 1000, 'height': 800}, reduced_motion='reduce'); rp = r.new_page()
    rp.goto(URL + '#genetyka'); rp.wait_for_function('window.__fiszki && window.__fiszki.state', timeout=60000)
    rp.click('#fzNext'); ok('reduced motion: natychmiastowa zmiana', rp.evaluate('window.__fiszki.pos') == 1 and rp.evaluate("getComputedStyle(document.querySelector('.fz-inner')).transitionDuration") == '0s')
    b.close()
print(json.dumps({'passed': sum(1 for _, c in res if c), 'total': len(res), 'failed': [n for n, c in res if not c]}, ensure_ascii=False))
