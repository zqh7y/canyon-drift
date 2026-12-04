# the HUD on a narrow phone and on a desktop-sized window
import asyncio, base64, io, json
from playwright.async_api import async_playwright
from PIL import Image
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        out = []
        for (w, h, dpr, tag) in [(360, 780, 3, 'narrow'), (540, 960, 1, 'desk')]:
            ctx = await b.new_context(viewport={"width": w, "height": h}, device_scale_factor=dpr)
            pg = await ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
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
            for name, js in [('chase', "D.SCORE.total = 1048217; D.SCORE.odo = D.SCORE.total; D.offence(); D.addStar(); D.addStar(); D.addStar(); D.COP.starPop = 0; D.COP.seen = true; D.COP.sightNow = true; D.COP.bust = 0.5; D.COP.showT = 1; D.SCORE.chain = 123456; D.SCORE.shown = 123456; D.SCORE.combo = 9"),
                             ('busted', "D.COP.chase = false; D.COP.res = 'Busted'; D.COP.resSub = 'Fined 7,700, combo lost'; D.COP.resWin = false; D.COP.resT = 1.6; D.DIRT.seen = 3; D.DIRT.toastT = 1.4")]:
                await pg.evaluate("(() => { const D = window.__drift; D.LAB.newsT = 0; " + js + "; D.advance(0); })()")
                url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
                im = Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB')
                im.save(f'/tmp/phys/size_{tag}_{name}.png'); out.append((tag, name, im.size))
            print(tag, errs[:2], await pg.evaluate("window.__drift.view"))
            await ctx.close()
        await b.close()
        ims = [Image.open(f'/tmp/phys/size_{t}_{n}.png') for t, n, s in out]
        ims = [im.crop((0, 0, im.width, int(im.height * 0.36))) for im in ims]
        H = max(i.height for i in ims); W = sum(i.width for i in ims) + 6 * 3
        sh = Image.new('RGB', (W, H), (255, 255, 255)); x = 0
        for i in ims: sh.paste(i, (x, 0)); x += i.width + 6
        sh.save('/tmp/phys/size_sheet.png'); print(sh.size)
asyncio.run(main())
