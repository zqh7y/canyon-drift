import asyncio, base64, io
from playwright.async_api import async_playwright
from PIL import Image
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)
        pg = await ctx.new_page()
        await pg.add_init_script("{ let a = (5 * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
        await pg.goto("http://localhost:8765/index.html?seed=5")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.wait_for_timeout(1500)
        await pg.evaluate("window.__drift.TEST.hold = true")
        for k in range(400):
            st = await pg.evaluate("(() => { const D = window.__drift; for (let i = 0; i < 6; i++) D.advance(1 / 60); return [D.SCORE.chain, D.SCORE.combo]; })()")
            if st[0] > 2000 and st[1] >= 4: break
        await pg.evaluate("(() => { const D = window.__drift; D.LAB.newsT = 0; D.SCORE.total = 48217; D.SCORE.odo = 48217; D.offence(); D.addStar(); D.COP.seen = true; D.COP.sightNow = false; D.COP.esc = 0.3; D.COP.showT = 1; })()")
        async def grab(js, box):
            await pg.evaluate("(() => { const D = window.__drift; D.LAB.newsT = 0; " + js + "; D.advance(0); })()")
            url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
            return Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB').crop(box)
        rows = []
        # the combo seal stamped in (pulse runs 1 → 0 over a third of a second)
        rows.append([await grab(f"D.SCORE.pulse = {pv}; D.SCORE.liveT = 5", (230, 70, 400, 160)) for pv in (1, 0.85, 0.7, 0.55, 0.4, 0.2, 0)])
        # a new star stamped on (starPop runs 1 → 0 over 0.4 s)
        rows.append([await grab(f"D.SCORE.pulse = 0; D.COP.starPop = {sp}", (260, 0, 446, 80)) for sp in (1, 0.85, 0.7, 0.55, 0.4, 0.2, 0)])
        # the drift's stroke painted on as it starts
        rows.append([await grab(f"D.COP.starPop = 0; D.SCORE.liveT = {lt}", (100, 70, 400, 160)) for lt in (0.02, 0.06, 0.1, 0.14, 0.18, 0.22, 0.3)])
        # the verdict: the seal slammed down
        rows.append([await grab(f"D.SCORE.liveT = 5; D.COP.chase = false; D.COP.res = 'Busted'; D.COP.resSub = 'Fined 7,700, combo lost'; D.COP.resWin = false; D.COP.resT = 2.8 - {t}", (40, 160, 420, 270)) for t in (0.02, 0.06, 0.1, 0.14, 0.2, 0.3, 0.6)])
        await b.close()
        for i, r in enumerate(rows):
            W = sum(c.width for c in r) + 4 * (len(r) - 1); H = r[0].height
            sh = Image.new('RGB', (W, H), (255, 255, 255)); x = 0
            for c in r: sh.paste(c, (x, 0)); x += c.width + 4
            sh.save(f'/tmp/phys/anim_{i}.png'); print(i, sh.size)
asyncio.run(main())
