# real-time play for a while, screenshots every few seconds (score HUD, popups, trails, pops)
import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)).new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto(f"http://localhost:8765/index.html?seed={seed}")
        await pg.wait_for_function("window.__drift !== undefined", timeout=30000)
        await pg.wait_for_timeout(2000)
        for k in range(6):
            await pg.wait_for_timeout(2600)
            await pg.screenshot(path=f'/tmp/phys/fx_{k}.png')
        sc = await pg.evaluate("[window.__drift.SCORE.total, Math.round(window.__drift.SCORE.chain), window.__drift.SCORE.combo, window.__drift.fps]")
        print('score', sc, 'errors', errs[:3])
        await b.close()
asyncio.run(main())
