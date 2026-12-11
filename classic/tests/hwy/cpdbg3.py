import asyncio, json, sys
from playwright.async_api import async_playwright
SEED = sys.argv[1]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)).new_page()
        await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.evaluate("window.__drift.TEST.hold = true; window.__drift.LAB.newsT = 0; window.__drift.SCORE.total = 20000")
        ev = await pg.evaluate("""(() => { const D = window.__drift, out = []; let lastPd = null, lastWhy, lastChase = false;
          for (let i = 0; i < 800; i++) { D.advance(0.25); const CP = D.CP, ps = D.playerRoad();
            const pd = CP.pd ? Math.round(CP.pd.s) : null, ch = !!D.COP.chase;
            if (pd !== lastPd || CP.why !== lastWhy || ch !== lastChase) out.push([Math.round(D.T), Math.round(ps.s), pd, CP.pd ? Math.round(CP.pd.off || 0) : '', CP.state, CP.why, ch ? 'CHASE' : '', D.hwyAt(ps.s) > 0.5 ? 'hwy' : '', Math.round(D.SCORE.total)]);
            lastPd = pd; lastWhy = CP.why; lastChase = ch;
            if (CP.state === 'wait') break; }
          return out; })()""")
        for e in ev: print(e)
        await b.close()
asyncio.run(main())
