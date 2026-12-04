import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto("http://localhost:8765/index.html?seed=3")
        await pg.wait_for_timeout(26000)            # into the sakura stage first
        async def click(txt):
            for bt in await pg.query_selector_all("button"):
                if txt in ((await bt.inner_text()) or ""): await bt.click(); return True
            return False
        await click("AI LAB"); await pg.wait_for_timeout(8000)
        a = await pg.evaluate("[window.__drift.LAB.on, window.__drift.bakes[0], window.__drift.PET.air.length]")
        await click("BACK TO DRIVING"); await pg.wait_for_timeout(6000)
        c = await pg.evaluate("(() => { const D = window.__drift, p = D.road.pts[D.car.hint] || {}; return [D.LAB.on, D.bakes[0], D.PET.air.length, +(p.sk || 0).toFixed(2), D.fps]; })()")
        await pg.screenshot(path="/tmp/phys/lab_back.png")
        print(json.dumps({"errs": errs[:3], "inLab": a, "after": c}))
        await b.close()
asyncio.run(main())
