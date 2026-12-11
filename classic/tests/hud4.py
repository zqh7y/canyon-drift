# python3 hud4.py <seed> <out-prefix>: the HUD in every state (and part-way through its animations)
import asyncio, json, base64, io, sys
from playwright.async_api import async_playwright
from PIL import Image
SEED, OUT = sys.argv[1], sys.argv[2]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text[:200]))
        await pg.add_init_script("{ let a = (" + SEED + " * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.wait_for_timeout(1500)
        fonts = await pg.evaluate("['12px HudDela','12px HudYuji'].map(f => document.fonts.check(f))")
        await pg.evaluate("window.__drift.TEST.hold = true; window.__drift.LAB.newsT = 0")
        names = []
        async def shot(name, js):
            await pg.evaluate("(() => { const D = window.__drift; " + ("" if name == "news" else "D.LAB.newsT = 0; ") + js + "; D.advance(0); })()")
            url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
            Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB').save(f"{OUT}_{name}.png"); names.append(name)
        for k in range(400):
            st = await pg.evaluate("(() => { const D = window.__drift; for (let i = 0; i < 6; i++) D.advance(1 / 60); return [D.SCORE.chain, D.SCORE.combo]; })()")
            if st[0] > 2000 and st[1] >= 4: break
        await pg.evaluate("(() => { const D = window.__drift; D.SCORE.total = Math.max(D.SCORE.total, 48217); D.SCORE.odo = D.SCORE.total; })()")
        await shot('drift', "D.SCORE.pops.push({ text: 'Near miss +4,500', kind: 'good', big: false, t: 0.5, x: 0 })")
        await shot('seal', "D.SCORE.pops.length = 0; D.SCORE.pulse = 0.5")
        await shot('reveal', "D.SCORE.pulse = 0; D.SCORE.liveT = 0.1")
        await shot('chase', "D.SCORE.liveT = 5; D.offence(); D.addStar(); D.addStar(); D.SCORE.pops.length = 0; D.COP.starPop = 0; D.COP.seen = true; D.COP.sightNow = true; D.COP.bust = 0.35; D.COP.esc = 0; D.COP.showT = 1")
        await shot('newstar', "D.COP.starPop = 0.55")
        await shot('onway', "D.COP.starPop = 0; D.COP.seen = false; D.COP.sightNow = false; D.COP.bust = 0")
        await shot('pull', "D.COP.seen = true; D.COP.sightNow = true; D.COP.bust = 0.62")
        await shot('lose', "D.COP.sightNow = false; D.COP.bust = 0; D.COP.esc = 0.62")
        await shot('busted0', "D.COP.chase = false; D.COP.res = 'Busted'; D.COP.resSub = 'Fined 7,700, combo lost'; D.COP.resWin = false; D.COP.resT = 2.72")
        await shot('busted1', "D.COP.resT = 2.5")
        await shot('busted', "D.COP.resT = 1.6")
        await shot('escaped', "D.COP.res = 'Escaped'; D.COP.resSub = 'Bonus +15,000'; D.COP.resWin = true; D.COP.resT = 1.6")
        await shot('fly', "D.COP.resT = 0; D.COP.stars = 0; D.SCORE.chain = 0; D.SCORE.fly = { v: 12480, t: 0.15 }")
        await shot('lost', "D.SCORE.fly = null; D.SCORE.lost = { v: 8120, t: 0.2 }")
        await shot('stage', "D.SCORE.lost = null; D.DIRT.seen = 2; D.DIRT.toastT = 1.4")
        await shot('stage0', "D.DIRT.toastT = 2.74")
        await shot('news', "D.DIRT.toastT = 0; D.LAB.newsT = 2.5")
        print(json.dumps({"errs": errs[:4], "fonts": fonts, "stage": await pg.evaluate("window.__drift.DIRT ? [window.__drift.DIRT.seen] : null")}))
        await b.close()
        W, CH = 446, 330
        for part, ns in [('a', names[:9]), ('b', names[9:])]:
            sheet = Image.new('RGB', (W * 3 + 12, (CH + 6) * ((len(ns) + 2) // 3)), (255, 255, 255))
            for i, n in enumerate(ns): sheet.paste(Image.open(f"{OUT}_{n}.png").crop((0, 0, W, CH)), ((i % 3) * (W + 6), (i // 3) * (CH + 6)))
            sheet.save(f"{OUT}_sheet_{part}.png")
asyncio.run(main())
