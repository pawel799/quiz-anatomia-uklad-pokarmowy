# Test trybu „Test na zdjęciach”. Użycie: e2e_zdjecia.py URL
import sys
from playwright.sync_api import sync_playwright
URL = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8765/'
fails = 0
def ok(n, c, extra=''):
    global fails
    print(('OK  ' if c else 'FAIL'), n, extra if not c else ''); fails += 0 if c else 1
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    p = b.new_page(viewport={'width': 1280, 'height': 800}); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.goto(URL); p.wait_for_function('window.__homeReady === true', timeout=60000)
    ok('kafelek „Test na zdjęciach” na stronie głównej', p.locator('.tile[data-tab="zdjecia"]').count() == 1)
    p.click('.tile[data-tab="zdjecia"]'); p.wait_for_function('window.__zdjecia && __zdjecia.Q.length > 0', timeout=30000)
    ok('klik kafelka otwiera #zdjecia', p.evaluate('location.hash') == '#zdjecia' and p.is_visible('#zdjecia'))
    p.wait_for_function("document.querySelector('#zdImg').complete && document.querySelector('#zdImg').naturalWidth > 0")
    ok('zdjęcie wczytane', p.evaluate("document.querySelector('#zdImg').naturalWidth > 0"))
    ok('jeden migający znacznik w quizie', p.locator('.zd-m.cur').count() == 1)
    cur = p.evaluate('__zdjecia.current()')
    p.fill('#zdInput', cur['name'].lower().replace('ł', 'l')); p.click('#zdCheck')
    ok('poprawna odpowiedź (bez polskich znaków) zaliczona', p.evaluate('__zdjecia.score') == 1, p.inner_text('#zdFb'))
    p.click('#zdNext'); p.fill('#zdInput', 'xyzxyz'); p.press('#zdInput', 'Enter')
    ok('zła odpowiedź pokazuje nazwę', 'Nie' in p.inner_text('#zdFb'))
    v0 = p.evaluate('__zdjecia.view.s'); p.click('#zdIn'); p.wait_for_timeout(400)
    ok('zoom przyciskiem', p.evaluate('__zdjecia.view.s') > v0 * 1.3)
    p.mouse.move(500, 400); p.mouse.wheel(0, -400); p.wait_for_timeout(200)
    t0 = p.evaluate('__zdjecia.view'); p.mouse.move(500, 400); p.mouse.down(); p.mouse.move(400, 330, steps=5); p.mouse.up()
    t1 = p.evaluate('__zdjecia.view'); ok('przesuwanie myszą', abs(t1['tx'] - t0['tx']) > 20 or abs(t1['ty'] - t0['ty']) > 20)
    p.select_option('#zdSec', 'oddechowy'); p.wait_for_timeout(300)
    ok('wybór działu zmienia hash i pytania', p.evaluate('location.hash') == '#zdjecia/oddechowy' and p.evaluate("__zdjecia.Q.every(q => q.p.section === 'oddechowy')"))
    p.evaluate("__zdjecia.setMode('seq')"); p.wait_for_timeout(300)
    ok('tryb „Po kolei”: numerowane znaczniki', p.locator('.zd-m .zd-dot').first.inner_text() == '1' and p.locator('.zd-m').count() > 3)
    p.evaluate("__zdjecia.setMode('learn')"); p.wait_for_timeout(300)
    ok('nauka: legenda = znaczniki', p.locator('#zdLegend li').count() == p.locator('.zd-m').count() > 0)
    p.goto(URL + '#zdjecia/serce'); p.wait_for_timeout(1500)
    ok('link bezpośredni #zdjecia/serce', p.evaluate("__zdjecia.sec") == 'serce')
    m = b.new_page(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
    m.goto(URL + '#zdjecia'); m.wait_for_function('window.__zdjecia && __zdjecia.Q.length > 0', timeout=30000); m.wait_for_timeout(500)
    r = m.evaluate("(() => { const v = document.querySelector('#zdView').getBoundingClientRect(); return [v.width, v.height]; })()")
    ok('telefon: widok zdjęcia mieści się', r[0] <= 390 and r[1] > 250, r)
    ok('brak błędów JS', not errs, errs)
    b.close()
print('FAILS', fails); sys.exit(1 if fails else 0)
