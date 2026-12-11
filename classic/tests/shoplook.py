# python3 shoplook.py <seed> <out-prefix> [w h]: the checkpoint from the slide in to the pull out, every tab, the card
import asyncio, json, base64, io, sys
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw
SEED, OUT = sys.argv[1], sys.argv[2]
VW, VH = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (412, 868)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": VW, "height": VH}, device_scale_factor=2)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text[:200]))
        await pg.add_init_script("{ let a = (" + SEED + " * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
        await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.wait_for_timeout(1500)
        fonts = await pg.evaluate("['12px HudDela','12px HudYuji'].map(f => document.fonts.check(f))")
        await pg.evaluate("window.__drift.TEST.hold = true; window.__drift.LAB.newsT = 0; window.__drift.SCORE.total = window.__drift.SCORE.odo = 640000")
        names = []
        async def shot(name, js="", rects=False):
            await pg.evaluate("(() => { const D = window.__drift; " + js + "; D.advance(0); })()")
            url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
            im = Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB')
            if rects:
                info = await pg.evaluate("(() => { const cv = document.getElementById('game').getBoundingClientRect(); return [...document.querySelectorAll('button')].filter(b => b.offsetParent && getComputedStyle(b).display !== 'none' && b.getAttribute('aria-label')).map(b => { const r = b.getBoundingClientRect(); return [r.left - cv.left, r.top - cv.top, r.width, r.height, b.getAttribute('aria-label'), b.getAttribute('role') || '', b.getAttribute('aria-selected') || '', b.getAttribute('aria-disabled') || '']; }); })()")
                sx = im.width / await pg.evaluate("document.getElementById('game').getBoundingClientRect().width")
                d = ImageDraw.Draw(im)
                for x, y, w, h, *_ in info: d.rectangle([x * sx, y * sx, (x + w) * sx, (y + h) * sx], outline=(0, 255, 120), width=2)
                print(name, json.dumps(info))
            im.save(f"{OUT}_{name}.png"); names.append(name)
        async def step(cond, maxN=3000):
            for k in range(maxN):
                ok = await pg.evaluate("(() => { const D = window.__drift; for (let i = 0; i < 4; i++) { D.advance(1 / 60); if (" + cond + ") return true; } return false; })()")
                if ok: return True
            return False
        ok = await step("D.CP.state === 'park'")
        print('parked start', ok, await pg.evaluate("[window.__drift.CP.D, window.__drift.CP.v0, window.__drift.T]"))
        await shot('park0')
        await step("D.CP.t > D.CP.D * 0.45"); await shot('park1')
        await step("D.CP.t > D.CP.D * 0.8"); await shot('park2')
        await step("D.CP.state === 'wait'"); await shot('stopped')
        await step("D.CP.open >= 1 && D.CP.cam > 0.99", 400); await step("false", 30)
        await shot('tune', "", True)
        # buy two things with real clicks on the see-through buttons
        for i in [2, 0]:
            await pg.evaluate(f"document.querySelectorAll('[role=dialog] > button')[{i}].click()")
        await pg.evaluate("(() => { const D = window.__drift; for (let i = 0; i < 9; i++) D.advance(1 / 60); })()")
        await shot('bought')
        await pg.evaluate("document.querySelectorAll('[role=tab]')[1].click()")
        await step("false", 20); await shot('garage', "", True)
        await pg.evaluate("document.querySelectorAll('[role=tab]')[2].click()")
        await step("false", 20); await shot('rebirth', "", True)
        await shot('rebirth_can', "D.SCORE.total = D.SCORE.odo = 2400000; D.ECON.armT = 0")
        await shot('rebirth_armed', "D.ECON.armT = 2.5")
        await shot('garage_rich', "D.ECON.armT = 0; D.CP.tab = 1; D.SCORE.total = D.SCORE.odo = 600000")
        await pg.evaluate("document.querySelectorAll('[role=dialog] > button')[7].click()")   # buy the White Ghost
        await step("false", 10); await shot('garage_bought')
        await shot('tune_rich', "D.CP.tab = 0; D.SCORE.total = D.SCORE.odo = 90000000; D.ECON.lv.eng = 10; D.ECON.lv.combo = 4")
        await pg.evaluate("window.__drift.cpGo()")
        await step("D.CP.state === 'leave' && D.CP.go >= 0 && D.CP.t - D.CP.go > 0.3", 600); await shot('burn')
        await step("D.CP.state === 'leave' && D.CP.t - D.CP.go > 1.2", 600); await shot('out')
        await step("D.CP.state === ''", 600); await step("false", 60); await shot('drive')
        # the night shift's card
        await shot('away0', "D.ECON.away = { amt: 48200, sec: 8000, capped: true, t: 0.25, out: 0 }")
        await shot('away', "D.ECON.away.t = 1.4", True)
        print(json.dumps({"errs": errs[:6], "fonts": fonts, "car": await pg.evaluate("window.__drift.carIdx"), "save": await pg.evaluate("localStorage.getItem('canyonDriftSave')")}))
        await b.close()
        W, CH = 446, 868
        for part in range(0, len(names), 6):
            ns = names[part:part + 6]
            im0 = Image.open(f"{OUT}_{ns[0]}.png"); sc = 300 / im0.width
            tw, th = 300, int(im0.height * sc)
            sheet = Image.new('RGB', (tw * len(ns) + 6 * (len(ns) - 1), th), (255, 255, 255))
            for i, n in enumerate(ns): sheet.paste(Image.open(f"{OUT}_{n}.png").resize((tw, th), Image.LANCZOS), (i * (tw + 6), 0))
            sheet.save(f"{OUT}_sheet{part // 6}.png")
asyncio.run(main())
