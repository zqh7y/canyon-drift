# HUD close-ups: python3 hud.py <seed> <out-prefix>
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
        await pg.add_init_script("{ let a = (" + SEED + " * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.wait_for_timeout(1500)
        font = await pg.evaluate("document.fonts.check('600 12px HudFace')")
        await pg.evaluate("window.__drift.TEST.hold = true")
        step = "(n => { const D = window.__drift; for (let i = 0; i < n; i++) D.advance(1 / 60); })"
        async def shot(name, js):
            await pg.evaluate("(() => { const D = window.__drift; " + js + "; D.advance(0); })()")
            url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
            im = Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB')
            im.save(f"{OUT}_{name}.png"); return im
        # find a good moment: drifting with some combo
        for k in range(400):
            st = await pg.evaluate("(() => { const D = window.__drift; for (let i = 0; i < 6; i++) D.advance(1 / 60); return [D.SCORE.chain, D.SCORE.combo]; })()")
            if st[0] > 2000 and st[1] >= 4: break
        await pg.evaluate("(() => { const D = window.__drift; D.SCORE.total = Math.max(D.SCORE.total, 48217); D.SCORE.odo = D.SCORE.total; })()")
        a = await shot('drift', "")
        await shot('pop', "D.SCORE.pops.push({ text: 'Near miss +4,500', col: '#5ff2d4', big: false, t: 0.35, x: 0 })")
        await shot('fly', "D.SCORE.fly = { v: 12480, t: 0.22 }")
        await shot('chase', "D.offence(); D.addStar(); D.addStar(); D.COP.starPop = 0; D.COP.seen = true; D.COP.sightNow = true; D.COP.bust = 0.35; D.COP.esc = 0; D.COP.showT = 1")
        await shot('lose', "D.COP.sightNow = false; D.COP.bust = 0; D.COP.esc = 0.62")
        await shot('stage', "D.COP.resT = 0; D.DIRT.seen = 2; D.DIRT.toastT = 1.4")
        await shot('busted', "D.COP.chase = false; D.COP.res = 'Busted'; D.COP.resSub = 'Fined 7,700, combo lost'; D.COP.resCol = '#ff3a2e'; D.COP.resWin = false; D.COP.resT = 1.6; D.DIRT.toastT = 0")
        print(json.dumps({"errs": errs[:3], "font": font}))
        await b.close()
asyncio.run(main())
