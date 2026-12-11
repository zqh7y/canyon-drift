import asyncio, json, sys
from playwright.async_api import async_playwright
async def run(url, seed):
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
        await pg.add_init_script("{ let a = (" + seed + " * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
        await pg.goto(f"http://localhost:8765/{url}?seed={seed}")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.wait_for_timeout(25000)
        r = await pg.evaluate("(() => { const D = window.__drift; return { bakes: D.bakes, fps: D.fps }; })()")
        await b.close()
        return r, errs
async def main():
    for url in ['_before.html', 'index.html']:
        r, e = await run(url, sys.argv[1])
        b = r['bakes']
        print(url, 'bakes', b[0], 'total ms', b[1], 'ms/bake %.1f' % (b[1] / max(1, b[0])), 'worst slice ms', b[2], 'fps', r['fps'], e[:2])
asyncio.run(main())
