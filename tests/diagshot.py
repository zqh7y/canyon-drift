import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 1280, "height": 860}, device_scale_factor=1)).new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
        await pg.goto("http://localhost:8765/index.html?seed=5")
        await pg.wait_for_function("window.__drift !== undefined", timeout=20000)
        await pg.wait_for_timeout(12000)
        await pg.screenshot(path='/tmp/phys/diag_mid.png')
        await pg.wait_for_timeout(24000)
        await pg.screenshot(path='/tmp/phys/diag_done.png')
        print('errors', errs)
        await b.close()
asyncio.run(main())
