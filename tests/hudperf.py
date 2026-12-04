import asyncio, json, sys
from playwright.async_api import async_playwright
async def run(page_name):
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)
        pg = await ctx.new_page()
        await pg.add_init_script("{ let a = (5 * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
        await pg.goto(f"http://localhost:8765/{page_name}?seed=5")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.wait_for_timeout(1500)
        await pg.evaluate("window.__drift.TEST.hold = true")
        for k in range(400):
            st = await pg.evaluate("(() => { const D = window.__drift; for (let i = 0; i < 6; i++) D.advance(1 / 60); return [D.SCORE.chain, D.SCORE.combo]; })()")
            if st[0] > 2000 and st[1] >= 4: break
        await pg.evaluate("(() => { const D = window.__drift; D.LAB.newsT = 0; D.offence(); D.addStar(); D.addStar(); D.COP.seen = true; D.COP.sightNow = true; D.COP.bust = 0.3; D.COP.showT = 1; D.SCORE.pops.push({ text: 'Near miss +4,500', kind: 'good', col: '#5ff2d4', big: false, t: 0.3, x: 0 }); })()")
        res = []
        for r in range(3):
            res.append(await pg.evaluate("window.__drift.profile(120)"))
        await b.close()
        return res
async def main():
    for name in ['index_old.html', 'index.html']:
        res = await run(name)
        print(name, [ {k: v for k, v in r.items() if k in ('live', 'overlay', 'renderTotal')} for r in res])
asyncio.run(main())
