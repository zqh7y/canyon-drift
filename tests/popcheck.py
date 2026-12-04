import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)
        pg = await ctx.new_page()
        await pg.goto("http://localhost:8765/index.html?seed=5")
        await pg.wait_for_function("window.__drift !== undefined", timeout=30000)
        await pg.wait_for_function("window.__drift.LAB.cloudNews === false", timeout=30000)
        for k in range(4):
            await pg.wait_for_timeout(600)
            await pg.screenshot(path=f'/tmp/phys/pop_{k}.png', clip={'x': 0, 'y': 0, 'width': 412, 'height': 430})
        await b.close()
asyncio.run(main())
