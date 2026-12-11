# the same drift moments, old smoke vs new smoke
import asyncio, sys
from playwright.async_api import async_playwright
async def run(p, page, tag):
    b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
    pg = await (await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)).new_page()
    await pg.goto(f"http://localhost:8765/{page}?seed=3")
    await pg.wait_for_function("window.__drift !== undefined", timeout=30000)
    await pg.wait_for_timeout(2500)
    shots = []
    for k, t in enumerate([4, 3, 4, 5]):
        await pg.evaluate(f"window.__drift.advance({t})")
        # find a moment with plenty of smoke
        for _ in range(40):
            n = await pg.evaluate("window.__drift.smoke.length")
            if n >= (40 if 'old' in tag else 16): break
            await pg.evaluate("window.__drift.advance(0.1)")
        await pg.wait_for_timeout(200)
        f = f'/tmp/phys/smk_{tag}_{k}.png'; await pg.screenshot(path=f); shots.append(f)
    await b.close()
async def main():
    async with async_playwright() as p:
        await run(p, 'prof_old.html', 'old'); await run(p, 'index.html', 'new')
asyncio.run(main())
