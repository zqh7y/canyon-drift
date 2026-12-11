# the night shift card still takes its Collect; the lab starts and stops in the middle of a race (bet back)
import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.add_init_script("{ let a = (9 * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
        await pg.add_init_script("try { localStorage.clear(); localStorage.setItem('canyonDriftSave', JSON.stringify({ v: 1, cash: 30000, lv: {}, own: [true], car: 2, reb: 0, rate: 900, earned: 0, rn: 3, t: Date.now() - 3600 * 1000 })); } catch (e) {}")
        await pg.goto("http://localhost:8765/index.html?seed=9")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.evaluate("window.__drift.TEST.hold = true; window.__drift.LAB.newsT = 0")
        await pg.evaluate("(() => { const D = window.__drift; for (let i = 0; i < 60; i++) D.advance(1 / 60); })()")
        print('away', await pg.evaluate("(() => { const D = window.__drift; return [!!D.ECON.away, [...document.querySelectorAll('[role=dialog]')].map(d => d.getAttribute('aria-label') + ':' + d.style.display)]; })()"))
        cash0 = await pg.evaluate("Math.round(window.__drift.SCORE.total)")
        await pg.evaluate("[...document.querySelectorAll('[role=dialog] button')].find(b => (b.getAttribute('aria-label') || '').startsWith('Collect')).click()")
        await pg.evaluate("(() => { const D = window.__drift; for (let i = 0; i < 60; i++) D.advance(1 / 60); })()")
        print('collected', cash0, '->', await pg.evaluate("Math.round(window.__drift.SCORE.total)"), 'own', await pg.evaluate("window.__drift.ECON.own"), 'car', await pg.evaluate("window.__drift.carIdx"), 'rivalN', await pg.evaluate("window.__drift.ECON.rivalN"))
        st = await pg.evaluate("(() => { const D = window.__drift; for (let i = 0; i < 9000; i++) { D.advance(1 / 60); if (D.CP.state === 'wait') return 'wait'; } return 'none'; })()")
        print('lot', st, await pg.evaluate("(() => { const D = window.__drift; return D.CP.pd && D.CP.pd.rv.map(e => D.RIVALS[e.i].name + ' ' + D.RIVALS[e.i].bet); })()"))
        before = await pg.evaluate("Math.round(window.__drift.SCORE.total)")
        print('race', await pg.evaluate("(() => { const D = window.__drift; D.RACE.pick = 0; return D.raceStart(); })()"), 'cash', before, '->', await pg.evaluate("Math.round(window.__drift.SCORE.total)"))
        await pg.evaluate("(() => { const D = window.__drift; for (let i = 0; i < 700; i++) D.advance(1 / 60); })()")
        print('mid race', await pg.evaluate("[window.__drift.RACE.state, window.__drift.CP.state]"))
        await pg.evaluate("window.__drift.labStart()")
        await pg.evaluate("(() => { const D = window.__drift; for (let i = 0; i < 120; i++) D.labUpdate(1 / 60); })()")
        print('lab on', await pg.evaluate("[window.__drift.LAB.on, window.__drift.RACE.state, window.__drift.CP.state, Math.round(window.__drift.SCORE.total)]"))
        await pg.evaluate("window.__drift.labStop()")
        await pg.evaluate("(() => { const D = window.__drift; for (let i = 0; i < 600; i++) D.advance(1 / 60); })()")
        print('lab off, driving', await pg.evaluate("[window.__drift.LAB.on, window.__drift.RACE.state, window.__drift.CP.state, Math.round(window.__drift.car.speed)]"))
        print('errors', errs)
        await b.close()
asyncio.run(main())
