import asyncio, sys
PAGE = sys.argv[1]
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True)).new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(f"http://localhost:8765/{PAGE}?seed=3")
        await pg.wait_for_function("window.__drift !== undefined", timeout=20000)
        await pg.evaluate("window.__drift.advance(4)")
        cdp = await pg.context.new_cdp_session(pg)
        for thr in [1, 4]:
            await cdp.send("Emulation.setCPUThrottlingRate", {"rate": thr})
            r = await pg.evaluate("window.__drift.profile(120)")
            print('cpu x%d' % thr, r)
        print('errors', errs)
        await b.close()
asyncio.run(main())
