import asyncio, json, sys
from playwright.async_api import async_playwright
URL = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8765/'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'screens/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1400,'height':860})
        errs = []
        pg.on('console', lambda m: errs.append(m.text) if m.type in ('error','warning') else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(URL)
        await pg.wait_for_function('window.__ready === true', timeout=90000)
        await pg.wait_for_timeout(1500)
        n = await pg.evaluate('Object.keys(window.__app.byId).length')
        print('structures loaded:', n)
        await pg.screenshot(path=OUT+'01_caly_uklad.png')
        # learn mode: click on the centre of a structure via projection
        async def click_struct(id):
            # find a visible pixel of the structure: project its vertices and test with the app's own raycaster
            pos = await pg.evaluate('''(id)=>{const a=window.__app; const o=a.byId[id]; const g=o.mesh.geometry.attributes.position; const r=document.querySelector('#c').getBoundingClientRect();
                const v=new o.center.constructor(); let first=null;
                for(let i=0;i<g.count;i+=Math.max(1,Math.floor(g.count/400))){ v.fromBufferAttribute(g,i).applyMatrix4(o.mesh.matrixWorld).project(a.camera);
                  const x=r.left+(v.x+1)/2*r.width, y=r.top+(1-v.y)/2*r.height; if(x<r.left||y<r.top||x>r.right||y>r.bottom) continue;
                  for (const [dx,dy] of [[0,0],[2,2],[-2,-2],[3,-3],[-3,3]]) { if(a.pickAt(x+dx,y+dy)===id) return [x+dx,y+dy]; } if(!first) first=[x,y]; }
                const c=o.center.clone().project(a.camera); return first || [r.left+(c.x+1)/2*r.width, r.top+(1-c.y)/2*r.height];}''', id)
            hit = await pg.evaluate('([x,y])=>window.__app.pickAt(x,y)', pos)
            await pg.mouse.click(pos[0], pos[1])
            return hit
        await pg.click('#regions button[data-region="brzuch"]'); await pg.wait_for_timeout(900)
        hit = await click_struct('okreznica_poprzeczna'); await pg.wait_for_timeout(800)
        info = await pg.inner_text('#info')
        print('learn click hit:', hit, '| info:', info.splitlines()[0] if info else None)
        await pg.screenshot(path=OUT+'02_nauka_klik.png')
        await pg.click('#regions button[data-region="usta"]'); await pg.wait_for_timeout(900)
        await pg.evaluate("window.__app.select('jezyk_trzon')"); await pg.wait_for_timeout(700)
        await pg.screenshot(path=OUT+'03_jama_ustna.png')
        await pg.click('#regions button[data-region="watroba"]'); await pg.wait_for_timeout(900)
        await pg.evaluate("window.__app.select('trzustka_glowa')"); await pg.wait_for_timeout(700)
        await pg.screenshot(path=OUT+'04_watroba_trzustka.png')
        await pg.click('#regions button[data-region="gardlo"]'); await pg.wait_for_timeout(900)
        await pg.evaluate("window.__app.select(null)"); await pg.wait_for_timeout(500)
        await pg.screenshot(path=OUT+'05_gardlo_przelyk.png')
        # quiz type
        await pg.click('#regions button[data-region="all"]'); await pg.wait_for_timeout(500)
        await pg.click('#modes button[data-mode="type"]'); await pg.wait_for_timeout(1200)
        cur = await pg.evaluate('window.__app.quiz.current')
        name = await pg.evaluate('(id)=>window.__app.byId[id].meta.name', cur)
        await pg.screenshot(path=OUT+'06_quiz_wpisz_pytanie.png')
        # type with typo and without diacritics
        import unicodedata
        typed = unicodedata.normalize('NFD', name.lower()).encode('ascii','ignore').decode().replace('l','l')
        if len(typed) > 6: typed = typed[:3] + typed[4] + typed[3] + typed[5:]   # transpose two letters
        await pg.fill('#qinput', typed); await pg.press('#qinput', 'Enter'); await pg.wait_for_timeout(500)
        fb = await pg.inner_text('#qfeedback'); print('quiz-type target:', name, '| typed:', typed, '| feedback:', fb)
        await pg.screenshot(path=OUT+'07_quiz_wpisz_dobrze.png')
        await pg.click('#qnext'); await pg.wait_for_timeout(900)
        await pg.fill('#qinput', 'zupełnie zła odpowiedź'); await pg.press('#qinput', 'Enter'); await pg.wait_for_timeout(400)
        fb = await pg.inner_text('#qfeedback'); print('wrong answer feedback:', fb)
        await pg.screenshot(path=OUT+'08_quiz_wpisz_zle.png')
        # point quiz
        await pg.click('#modes button[data-mode="point"]'); await pg.wait_for_timeout(1500)
        cur = await pg.evaluate('window.__app.quiz.current')
        prompt = await pg.inner_text('#qprompt')
        hit = await click_struct(cur); await pg.wait_for_timeout(600)
        fb = await pg.inner_text('#qfeedback'); print('point quiz:', prompt, '| picked:', hit, '| feedback:', fb)
        await pg.screenshot(path=OUT+'09_quiz_wskaz.png')
        await pg.click('#qnext'); await pg.wait_for_timeout(900)
        # deliberately wrong click
        cur = await pg.evaluate('window.__app.quiz.current')
        other = await pg.evaluate('(c)=>window.__app.S.find(m=>m.id!==c && window.__app.byId[m.id].mesh.visible && !m.muscle && m.group!=="Zęby").id', cur)
        hit = await click_struct(other); await pg.wait_for_timeout(700)
        fb = await pg.inner_text('#qfeedback'); print('point quiz wrong:', hit, '| feedback:', fb)
        await pg.screenshot(path=OUT+'10_quiz_wskaz_zle.png')
        # finish quickly: answer remaining with skip
        while True:
            more = await pg.evaluate('window.__app.quiz && window.__app.quiz.current !== null')
            if not more: break
            if await pg.is_visible('#qnext'): await pg.click('#qnext')
            else: await pg.click('#qskip')
            await pg.wait_for_timeout(60)
        await pg.wait_for_timeout(500)
        await pg.screenshot(path=OUT+'11_podsumowanie.png')
        print('summary:', (await pg.inner_text('#summary'))[:200].replace('\n',' | '))
        # mobile
        m = await b.new_page(viewport={'width':390,'height':780}, is_mobile=True, has_touch=True, device_scale_factor=2)
        await m.goto(URL); await m.wait_for_function('window.__ready === true', timeout=90000); await m.wait_for_timeout(1200)
        await m.screenshot(path=OUT+'12_mobile.png')
        await m.click('#menuBtn'); await m.wait_for_timeout(400); await m.screenshot(path=OUT+'13_mobile_menu.png')
        print('console errors:', [e for e in errs if 'GPU stall' not in e][:10])
        await b.close()
asyncio.run(main())
