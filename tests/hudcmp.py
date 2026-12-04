# python3 hudcmp.py <seed> <out-prefix> <style> [scale]
import asyncio, json, base64, io, sys
from playwright.async_api import async_playwright
from PIL import Image
SEED, OUT, STYLE = sys.argv[1], sys.argv[2], sys.argv[3]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text[:200]))
        await pg.add_init_script("{ let a = (" + SEED + " * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}&hud={STYLE}")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.wait_for_timeout(1500)
        fonts = await pg.evaluate("['italic 900 12px HudKanit','italic 800 12px HudBarlow','12px HudDela','12px HudYuji'].map(f => document.fonts.check(f))")
        await pg.evaluate("window.__drift.TEST.hold = true")
        async def shot(name, js):
            await pg.evaluate("(() => { const D = window.__drift; " + js + "; D.advance(0); })()")
            url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
            im = Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB')
            im.save(f"{OUT}_{name}.png"); return im
        for k in range(400):
            st = await pg.evaluate("(() => { const D = window.__drift; for (let i = 0; i < 6; i++) D.advance(1 / 60); return [D.SCORE.chain, D.SCORE.combo]; })()")
            if st[0] > 2000 and st[1] >= 4: break
        await pg.evaluate("(() => { const D = window.__drift; D.SCORE.total = Math.max(D.SCORE.total, 48217); D.SCORE.odo = D.SCORE.total; })()")
        await pg.evaluate("window.__drift.LAB.newsT = 0"); await shot("drift", "D.SCORE.pops.push({ text: 'Near miss +4,500', col: '#5ff2d4', big: false, t: 0.5, x: 0 })")
        await shot('chase', "D.SCORE.pops.length = 0; D.offence(); D.addStar(); D.addStar(); D.COP.starPop = 0; D.COP.seen = true; D.COP.sightNow = true; D.COP.bust = 0.35; D.COP.esc = 0; D.COP.showT = 1; D.SCORE.pops.length = 0")
        await shot('lose', "D.COP.sightNow = false; D.COP.bust = 0; D.COP.esc = 0.62")
        await shot('busted', "D.COP.chase = false; D.COP.res = 'Busted'; D.COP.resSub = 'Fined 7,700, combo lost'; D.COP.resCol = '#ff3a2e'; D.COP.resWin = false; D.COP.resT = 1.6; D.DIRT.toastT = 0")
        await shot('escaped', "D.COP.res = 'Escaped'; D.COP.resSub = 'Bonus +15,000'; D.COP.resWin = true; D.COP.resT = 1.6")
        await shot('stage', "D.COP.resT = 0; D.COP.stars = 0; D.DIRT.seen = 2; D.DIRT.toastT = 1.4")
        print(json.dumps({"style": STYLE, "errs": errs[:4], "fonts": fonts}))
        await b.close()
asyncio.run(main())
