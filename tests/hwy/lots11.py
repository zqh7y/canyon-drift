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
        last = None
        for i in range(400):
            r = await pg.evaluate("(() => { const D = window.__drift; D.advance(0.25); const s = D.road.pts[D.car.hint].s; return [Math.round(D.T), Math.round(s), D.CP.state, D.road.pads.filter(pd => pd.s > s - 600 && pd.s < s + 1600).map(pd => [Math.round(pd.s), pd.rv ? pd.rv.length : -1, !!pd.cpDone, !!pd.aiDone, D.hwyAt(pd.s) > 0.5 ? 'hwy' : 'land']), D.COP.chase]; })()")
            key = json.dumps(r[2:])
            if key != last: print(json.dumps(r)); last = key
            if r[2] == 'wait': break
        await b.close()
asyncio.run(main())
