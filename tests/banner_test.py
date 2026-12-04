import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto("http://localhost:8765/index.html?seed=4")
        await pg.wait_for_timeout(9000)
        await pg.evaluate("(() => { const C = window.__drift.COP; Object.assign(C, { res: 'BUSTED', resSub: '−2,000  ·  combo lost', resCol: '#ff5a4e', resT: 2.8, chase: true, meter: -0.6 }); })()")
        await pg.wait_for_timeout(500)
        await pg.screenshot(path="/tmp/phys/banner_busted.png", clip={"x": 0, "y": 0, "width": 412, "height": 300})
        await pg.evaluate("(() => { const C = window.__drift.COP; Object.assign(C, { res: 'ESCAPED', resSub: '+3,000', resCol: '#5dff9a', resT: 2.8, chase: false }); })()")
        await pg.wait_for_timeout(500)
        await pg.screenshot(path="/tmp/phys/banner_escaped.png", clip={"x": 0, "y": 0, "width": 412, "height": 300})
        print(errs)
        await b.close()
asyncio.run(main())
