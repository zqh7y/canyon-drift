import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868})).new_page()
        await pg.goto("http://localhost:8765/index.html?seed=11")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.evaluate("window.requestAnimationFrame = () => 0")
        print(await pg.evaluate("""(() => { const D = window.__drift, R = D.road; D.advance(20); let n = 0, pos = 0, und = 0; const vals = {};
          for (let i = 0; i < R.fin; i++) { const p = R.pts[i]; n++; if (p.pw === undefined) und++; else if (p.pw > 0) pos++; }
          const live = D.TRAF.cars.filter(t => t.live).map(t => { const p = R.pts[t.i]; return [t.state, Math.round(t.lat), p ? Math.round(p.hw) : null, p ? Math.round(p.pw || 0) : null, t.hwy]; });
          return JSON.stringify({ n, pos, und, live }); })()"""))
        await b.close()
asyncio.run(main())
