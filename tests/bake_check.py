import asyncio, json, sys
from playwright.async_api import async_playwright
async def run(p, page):
    b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
    ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)
    pg = await ctx.new_page()
    await pg.goto(f"http://localhost:8765/{page}?seed=5")
    out = []
    for k in range(7):
        await pg.wait_for_timeout(10000)
        out.append(await pg.evaluate("(() => { const D = window.__drift, p = D.road.pts[D.car.hint] || {}; return [Math.round(D.T), D.bakes, +(p.sk || 0).toFixed(1)]; })()"))
    await b.close(); return out
async def main():
    async with async_playwright() as p:
        for page in sys.argv[1].split(','):
            r = await run(p, page); print(page)
            prev = [0, 0]
            for T, bk, sk in r:
                n, ms = bk[0] - prev[0], bk[1] - prev[1]; prev = bk[:2]
                print('  T', T, 'sk', sk, 'bakes', n, 'ms/bake', round(ms / max(1, n), 1), 'worst slice', bk[2])
asyncio.run(main())
