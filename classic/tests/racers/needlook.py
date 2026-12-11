import asyncio, sys, base64, io
from playwright.async_api import async_playwright
from PIL import Image
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.add_init_script("{ let a = (7 * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
        await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
        await pg.goto("http://localhost:8765/index.html?seed=7")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.wait_for_timeout(1000)
        await pg.evaluate("window.__drift.TEST.hold = true; window.__drift.LAB.newsT = 0; window.__drift.SCORE.total = 60000")
        for lot in range(2):
            await pg.evaluate("(() => { const D = window.__drift; for (let i = 0; i < 20000; i++) { D.advance(1 / 60); if (D.CP.state === 'wait') return true; } return false; })()")
            if lot == 0: await pg.evaluate("window.__drift.cpGo()"); await pg.evaluate("(() => { const D = window.__drift; for (let i = 0; i < 400; i++) D.advance(1 / 60); })()")
        await pg.evaluate("(() => { const D = window.__drift; D.SCORE.total = D.SCORE.odo = 9000; for (let i = 0; i < 90; i++) D.advance(1 / 60); D.RACE.pick = 1; D.advance(0); })()")
        url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
        Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).save('/tmp/phys/racers/need.png')
        print(await pg.evaluate("(() => { const D = window.__drift; return D.CP.pd.rv.map(e => [D.RIVALS[e.i].name, D.RIVALS[e.i].bet]); })()"), await pg.evaluate("[...document.querySelectorAll('[role=dialog] button')].map(b => b.getAttribute('aria-label') + ' ' + b.getAttribute('aria-disabled')).filter(s => s.startsWith('Race'))"), errs)
        await b.close()
asyncio.run(main())
