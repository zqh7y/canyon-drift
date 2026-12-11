import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        for page in sys.argv[1].split(','):
            pg = await (await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True)).new_page()
            await pg.goto(f"http://localhost:8765/{page}?seed=21")
            await pg.wait_for_function("window.__drift !== undefined", timeout=20000)
            await pg.evaluate("window.__drift.advance(3)")
            n0 = await pg.evaluate("window.__drift.skidN || 0")
            r = await pg.evaluate("window.__drift.profile(600)")
            n1 = await pg.evaluate("window.__drift.skidN || 0")
            print(page, 'skid lines per second:', round((n1 - n0) / 10), r)
            await pg.close()
        await b.close()
asyncio.run(main())
