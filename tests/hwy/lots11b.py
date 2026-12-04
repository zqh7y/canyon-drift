import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868})
        pg = await ctx.new_page()
        await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
        await pg.goto("http://localhost:8765/index.html?seed=11")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.evaluate("window.__drift.TEST.hold = true; window.__drift.LAB.newsT = 0; window.__drift.SCORE.total = 20000")
        # to just before the parking area on the bridge
        for i in range(400):
            s = await pg.evaluate("(() => { const D = window.__drift; D.advance(0.25); return D.road.pts[D.car.hint].s; })()")
            if s > 11500: break
        for i in range(600):
            r = await pg.evaluate("""(() => { const D = window.__drift; D.advance(1 / 60); const c = D.car, CP = D.CP, pd = CP.pd;
              if (!pd) return null;
              const sp = CP.sp, d = sp.u - 260 - ((c.x - pd.x) * pd.tx + (c.y - pd.y) * pd.ty);
              const near = D.trafCars().filter(tc => tc.v > 5 && Math.abs(tc.s - (pd.s + sp.u)) < 220).map(tc => [Math.round(tc.lat), Math.round(tc.s - (pd.s + sp.u))]);
              return [Math.round(D.T * 100) / 100, Math.round(d), Math.round(c.speed), Math.round(D.tgtV), +Math.abs(c.slip).toFixed(2), sp.side, CP.state, near, D.AI.straight, c.hold]; })()""")
            if r is None:
                st = await pg.evaluate("[window.__drift.CP.state, Math.round(window.__drift.road.pts[window.__drift.car.hint].s), Math.round(window.__drift.car.speed)]")
                if st[1] > 13300: print('dropped / done', st); break
                continue
            if i % 6 == 0 or r[1] < 30: print(json.dumps(r))
            if r[6]: print('started', r[6]); break
        await b.close()
asyncio.run(main())
