import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868})).new_page()
        res = {}
        for seed in [5, 11, 23]:
            await pg.goto(f"http://localhost:8765/index.html?seed={seed}")
            for k in range(60):
                await pg.wait_for_timeout(500)
                if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
            await pg.evaluate("window.__drift.TEST.hold = true")
            # build the road a long way ahead and look at every puddle on it against every parking lot
            r = await pg.evaluate("""(() => { const D = window.__drift, R = D.road; D.ensure(R.pts[R.fin - 1].y - 60000);
              let n = 0, bad = 0, lotsOnDirt = 0;
              for (const pd of R.pads) { const i = R.pts.findIndex(p => Math.abs(p.s - pd.s) < 4); if (i >= 0 && (R.pts[i].dirt || 0) > 0.5) lotsOnDirt++; }
              for (let i = (R.trimmed || 0); i < R.fin - 5; i += 7) { const q = D.puddleAt(i); if (!q) continue; n++;
                const s = R.pts[i].s; for (const pd of R.pads) if (Math.abs(s - pd.s) < pd.hl + 30) bad++; }
              return { puddles: n, inLots: bad, lots: R.pads.length, lotsOnDirt }; })()""")
            res[seed] = r
        print(json.dumps(res))
        await b.close()
asyncio.run(main())
