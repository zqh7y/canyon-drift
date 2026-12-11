import asyncio, sys
from playwright.async_api import async_playwright
SEED = sys.argv[1]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)
        pg = await ctx.new_page()
        await pg.add_init_script("{ let a = (" + SEED + " * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
        await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.evaluate("window.__drift.TEST.hold = true; window.__drift.LAB.newsT = 0; window.__drift.SCORE.total = 60000")
        for lot in range(3):
            ok = await pg.evaluate("(() => { const D = window.__drift; for (let i = 0; i < 20000; i++) { D.advance(1 / 60); if (D.CP.state === 'wait') return true; } return false; })()")
            print('lot', lot, ok, await pg.evaluate("(() => { const D = window.__drift, pd = D.CP.pd; return pd.spots.map(s => [s.u, s.side, !s.car ? 'free' : s.car === D.CP ? 'YOU' : s.car.res ? 'res' : s.car.sp ? 'racer ' + s.car.i : s.car.cop ? 'cop' : 'traffic ' + (s.car.state || '')]); })()"))
            await pg.evaluate("window.__drift.cpGo()")
            await pg.evaluate("(() => { const D = window.__drift; for (let i = 0; i < 400; i++) D.advance(1 / 60); })()")
        await b.close()
asyncio.run(main())
