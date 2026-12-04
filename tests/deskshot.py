import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 1280, "height": 760}, device_scale_factor=1.25)).new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto("http://localhost:8765/index.html?seed=" + sys.argv[1])
        await pg.wait_for_function("window.__drift !== undefined", timeout=30000)
        for k in range(4):
            await pg.wait_for_timeout(6000)
            await pg.screenshot(path=f'/tmp/phys/desk_{k}.png')
        print('errors', errs[:3], await pg.evaluate("[window.__drift.fps, window.__drift.bakes]"))
        await b.close()
asyncio.run(main())
