# python3 hud_stage.py <seed> <out-prefix> <stage number>: drive on to that stage, then the HUD there
import asyncio, json, base64, io, sys
from playwright.async_api import async_playwright
from PIL import Image
SEED, OUT, STG = sys.argv[1], sys.argv[2], int(sys.argv[3])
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
        await pg.wait_for_timeout(1000)
        await pg.evaluate("window.__drift.TEST.hold = true")
        t0 = None
        for k in range(900):
            seen = await pg.evaluate("(() => { const D = window.__drift; D.advance(0.5); D.LAB.newsT = 0; D.DIRT.toastT = 0; return D.DIRT.seen; })()")
            await pg.wait_for_timeout(30)
            if seen >= STG and t0 is None: t0 = k
            if t0 is not None and k - t0 > 16: break
        for k in range(300):
            st = await pg.evaluate("(() => { const D = window.__drift; D.advance(0.1); return [D.SCORE.chain, D.SCORE.combo]; })()")
            await pg.wait_for_timeout(20)
            if st[0] > 2000 and st[1] >= 3: break
        await pg.wait_for_timeout(800)
        async def shot(name, js):
            await pg.evaluate("(() => { const D = window.__drift; D.LAB.newsT = 0; " + js + "; D.advance(0); })()")
            url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
            Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB').save(f"{OUT}_{name}.png")
        await shot('chase', "D.SCORE.total = Math.max(D.SCORE.total, 48217); D.SCORE.odo = D.SCORE.total; D.SCORE.pops.push({ text: 'Near miss +4,500', kind: 'good', big: false, t: 0.5, x: 0 }); D.offence(); D.addStar(); D.COP.starPop = 0; D.COP.seen = true; D.COP.sightNow = false; D.COP.esc = 0.5; D.COP.showT = 1")
        await shot('busted', "D.SCORE.pops.length = 0; D.COP.chase = false; D.COP.res = 'Busted'; D.COP.resSub = 'Fined 7,700, combo lost'; D.COP.resWin = false; D.COP.resT = 1.6")
        await shot('banner', "D.COP.resT = 0; D.DIRT.toastT = 1.4")
        print(json.dumps({"errs": errs[:3], "seen": await pg.evaluate("window.__drift.DIRT.seen")}))
        await b.close()
asyncio.run(main())
