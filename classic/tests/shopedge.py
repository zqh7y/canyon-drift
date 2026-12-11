import asyncio, json, sys, time
from playwright.async_api import async_playwright
SEED = sys.argv[1]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.wait_for_timeout(1000)
        r = {}
        await pg.evaluate("window.__drift.SCORE.total = 2500000")
        async def until(cond, secs):
            t0 = time.time()
            while time.time() - t0 < secs:
                await pg.wait_for_timeout(250)
                if await pg.evaluate("(() => { const D = window.__drift; return " + cond + "; })()"): return round(time.time() - t0, 1)
            return None
        r['park1'] = await until("D.CP.state === 'wait' && D.CP.open >= 1", 90)
        # rebirth with two real taps on its button
        await pg.evaluate("document.querySelectorAll('[role=tab]')[2].click()"); await pg.wait_for_timeout(300)
        reb = "[...document.querySelectorAll('[role=dialog] button')].find(b => (b.getAttribute('aria-label') || '').startsWith('Rebirth') || b.getAttribute('aria-label') === 'Tap again to rebirth')"
        await pg.evaluate(reb + ".click()"); await pg.wait_for_timeout(300)
        r['armedLabel'] = await pg.evaluate(reb + ".getAttribute('aria-label')")
        await pg.evaluate(reb + ".click()"); await pg.wait_for_timeout(300)
        r['afterRebirth'] = await pg.evaluate("[window.__drift.ECON.reb, Math.round(window.__drift.SCORE.total), JSON.stringify(window.__drift.ECON.lv)]")
        # the lab while parked, and back
        await pg.keyboard.press('KeyL'); await pg.wait_for_timeout(1500)
        r['labOn'] = await pg.evaluate("[window.__drift.LAB.on, window.__drift.CP.state, getComputedStyle(document.querySelector('[aria-label=\"Checkpoint shop\"]')).display]")
        await pg.keyboard.press('KeyL'); await pg.wait_for_timeout(2500)
        r['labOff'] = await pg.evaluate("[window.__drift.LAB.on, window.__drift.CP.state, Math.round(window.__drift.car.speed), window.__drift.PH.power]")
        # drive on a while in real time, money for a stop now and then
        await pg.evaluate("window.__drift.SCORE.total = 30000")
        t0 = time.time(); stops = 0; last = ''
        while time.time() - t0 < 60:
            await pg.wait_for_timeout(400)
            st = await pg.evaluate("window.__drift.CP.state")
            if st == 'wait' and last != 'wait':
                stops += 1
                await pg.wait_for_timeout(800)
                await pg.evaluate("[...document.querySelectorAll('[role=dialog] button')].find(b => b.getAttribute('aria-label') === 'Go').click()")
            last = st
        r['stops60s'] = stops
        r['save'] = await pg.evaluate("JSON.parse(localStorage.getItem('canyonDriftSave'))")
        r['errs'] = errs[:5]
        print(json.dumps(r))
        await b.close()
asyncio.run(main())
