import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2, is_mobile=True, has_touch=True)).new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        pg.on("console", lambda m: errs.append('console: ' + m.text[:200]) if m.type == 'error' else None)
        await pg.goto(f"http://localhost:8765/index.html?seed={seed}")
        await pg.wait_for_function("window.__drift !== undefined", timeout=30000)
        await pg.wait_for_timeout(3000)
        for k, t in enumerate([0, 4, 6]):
            if t: await pg.evaluate(f"window.__drift.advance({t})")
            await pg.wait_for_timeout(600)
            await pg.screenshot(path=f'/tmp/phys/night_{k}.png')
        print('errors', errs[:5])
        await b.close()
asyncio.run(main())
