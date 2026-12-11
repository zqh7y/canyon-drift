import asyncio, json, sys
from playwright.async_api import async_playwright
PAGE = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
TAG = sys.argv[2] if len(sys.argv) > 2 else 'new'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto(f"http://localhost:8765/{PAGE}?seed=5")
        await pg.wait_for_timeout(5000)
        for bt in await pg.query_selector_all("button"):
            if "AI LAB" in ((await bt.inner_text()) or ""): await bt.click(); break
        await pg.wait_for_timeout(1500)
        g0 = await pg.evaluate("window.__drift.LAB.gen"); await pg.evaluate("window.__drift.jsTimes()")
        rows = []
        for k in range(4):
            await pg.wait_for_timeout(7000)
            r = await pg.evaluate("(() => { const D = window.__drift, j = D.jsTimes(); return { T: +D.T.toFixed(0), gen: D.LAB.gen, fps: D.fps, upd: j[0], ren: j[1], bakes: D.bakes[0] }; })()")
            rows.append(r)
            if k == 1: await pg.screenshot(path=f"/tmp/phys/lab_{TAG}.png")
        print(json.dumps({"page": PAGE, "errs": errs[:3], "gen0": g0, "rows": rows}))
        await b.close()
asyncio.run(main())
