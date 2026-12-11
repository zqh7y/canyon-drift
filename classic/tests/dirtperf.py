import asyncio, json, sys
from playwright.async_api import async_playwright
async def run(page):
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)).new_page()
        await pg.add_init_script("{ let a = (11 * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
        await pg.goto(f"http://localhost:8765/{page}?seed=11")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.evaluate("window.__drift.TEST.hold = true")
        for k in range(4000):
            if await pg.evaluate("window.__drift.onDirt > 0.9"): break
            await pg.evaluate("(() => { const D = window.__drift; for (let i = 0; i < 30; i++) D.advance(1 / 60); D.LAB.newsT = 0; D.DIRT.toastT = 0; })()"); await pg.wait_for_timeout(15)
        for k in range(30):
            await pg.evaluate("(() => { const D = window.__drift; for (let i = 0; i < 12; i++) D.advance(1 / 60); D.LAB.newsT = 0; D.DIRT.toastT = 0; })()"); await pg.wait_for_timeout(15)
        res = [await pg.evaluate("window.__drift.profile(150)") for r in range(3)]
        vis = await pg.evaluate("window.__drift.PUD.vis.length")
        await b.close()
        return res, vis
async def main():
    for page in ['index_before_drain.html', 'index.html']:
        res, vis = await run(page)
        print(page, 'puddles in view', vis, [{k: v for k, v in r.items() if k in ('update', 'world', 'live', 'renderTotal')} for r in res])
asyncio.run(main())
