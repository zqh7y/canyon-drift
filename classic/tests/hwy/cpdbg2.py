import asyncio, json, sys
from playwright.async_api import async_playwright
URL = sys.argv[1]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)).new_page()
        await pg.add_init_script("{ let a = (9 * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
        await pg.add_init_script("try { localStorage.clear(); localStorage.setItem('canyonDriftSave', JSON.stringify({ v: 1, cash: 30000, lv: {}, own: [true], car: 2, reb: 0, rate: 900, earned: 0, rn: 3, t: Date.now() - 3600 * 1000 })); } catch (e) {}")
        await pg.goto(URL)
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.evaluate("window.requestAnimationFrame = () => 0"); await pg.wait_for_timeout(100)
        await pg.evaluate("window.__drift.TEST.hold = true; window.__drift.LAB.newsT = 0")
        await pg.evaluate("(() => { const D = window.__drift; for (let i = 0; i < 60; i++) D.advance(1 / 60); })()")
        await pg.evaluate("[...document.querySelectorAll('[role=dialog] button')].find(b => (b.getAttribute('aria-label') || '').startsWith('Collect'))?.click()")
        last = None
        for t in range(300):
            r = await pg.evaluate("""(() => { const D = window.__drift; for (let i = 0; i < 30; i++) D.advance(1 / 60); const ps = D.playerRoad(), CP = D.CP;
              return [CP.state, CP.why, CP.pd ? Math.round(CP.pd.s) : null, CP.pd ? Math.round(CP.pd.off || 0) : null, Math.round(ps.s), Math.round(ps.lat), Math.round(D.car.speed), D.hwyAt(ps.s) > 0.5, D.DODGE.on, Math.round(D.DODGE.lo), Math.round(D.DODGE.hi), D.AI.pad ? 'pad' : '']; })()""")
            key = (r[0], r[1])
            if key != last or t % 10 == 0: print(t * 0.5, r)
            last = key
            if r[0] == 'wait': break
        await b.close()
asyncio.run(main())
