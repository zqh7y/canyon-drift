# perf with the shop open, keys, the night shift's card after a reload, a short window
import asyncio, json, sys, time
from playwright.async_api import async_playwright
SEED = sys.argv[1]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        out = {}
        for (vw, vh, tag) in [(412, 868, 'phone'), (1280, 720, 'desk')]:
            ctx = await b.new_context(viewport={"width": vw, "height": vh}, device_scale_factor=2 if tag == 'phone' else 1)
            pg = await ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
            await pg.add_init_script("{ let a = (" + SEED + " * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
            # a save from three hours ago: some cash, a usual rate
            await pg.add_init_script("if (!sessionStorage.getItem('seeded')) { sessionStorage.setItem('seeded', '1'); localStorage.setItem('canyonDriftSave', JSON.stringify({ v: 1, cash: 700000, lv: { eng: 2, grip: 1, style: 3, combo: 1, shadow: 0, night: 1 }, own: [true, false, false], car: 0, reb: 0, rate: 1200, earned: 1e6, t: Date.now() - 3 * 3600 * 1000 })); }")
            await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
            for k in range(60):
                await pg.wait_for_timeout(500)
                if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
            await pg.wait_for_timeout(1200)
            r = {}
            r['away'] = await pg.evaluate("(() => { const w = window.__drift.ECON.away; return w && [w.amt, Math.round(w.sec), w.capped]; })()")
            r['cash0'] = await pg.evaluate("window.__drift.SCORE.total")
            await pg.wait_for_timeout(900)
            await pg.keyboard.press('Enter')                       # Enter collects
            await pg.wait_for_timeout(600)
            r['cashAfterCollect'] = await pg.evaluate("Math.round(window.__drift.SCORE.total)")
            r['awayGone'] = await pg.evaluate("!window.__drift.ECON.away")
            # drive on in real time until it parks (the cash makes something affordable)
            t0 = time.time(); parked = False
            while time.time() - t0 < 90:
                await pg.wait_for_timeout(500)
                st = await pg.evaluate("[window.__drift.CP.state, window.__drift.CP.open]")
                if st[0] == 'wait' and st[1] >= 1: parked = True; break
            r['parkedAfter'] = round(time.time() - t0, 1); r['parked'] = parked
            if parked:
                await pg.wait_for_timeout(300)
                r['perfShop'] = await pg.evaluate("(() => { const D = window.__drift; D.TEST.hold = true; const o = D.profile(40); D.TEST.hold = false; return o; })()")
                # keys: Tab to the first tab, right through to a row, Space buys, Enter on the canvas goes
                await pg.keyboard.press('Tab'); await pg.keyboard.press('Tab'); await pg.keyboard.press('Tab'); await pg.keyboard.press('Tab')
                r['focused'] = await pg.evaluate("document.activeElement && document.activeElement.getAttribute('aria-label')")
                lv0 = await pg.evaluate("JSON.stringify(window.__drift.ECON.lv)")
                await pg.keyboard.press('Space'); await pg.wait_for_timeout(200)
                r['spaceBought'] = lv0 != await pg.evaluate("JSON.stringify(window.__drift.ECON.lv)")
                r['holdAfterSpace'] = await pg.evaluate("window.__drift.car.hold")
                await pg.evaluate("document.activeElement.blur()")
                await pg.keyboard.press('Enter'); await pg.wait_for_timeout(300)
                r['afterEnter'] = await pg.evaluate("window.__drift.CP.state")
                await pg.wait_for_timeout(4000)
                r['later'] = await pg.evaluate("[window.__drift.CP.state, Math.round(window.__drift.car.speed)]")
                r['perfDrive'] = await pg.evaluate("(() => { const D = window.__drift; D.TEST.hold = true; const o = D.profile(40); D.TEST.hold = false; return o; })()")
            r['errs'] = errs[:5]
            out[tag] = r
            await ctx.close()
        print(json.dumps(out, indent=1))
        await b.close()
asyncio.run(main())
