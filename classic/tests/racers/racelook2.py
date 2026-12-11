# python3 racelook2.py <seed> <out> <w> <h> <rivalN> <cash>: the cards on another screen size, then race the last one in the lot
import asyncio, json, base64, io, sys
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw
SEED, OUT, VW, VH, RN, CASH = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": VW, "height": VH}, device_scale_factor=2)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text[:200]))
        await pg.add_init_script("{ let a = (" + SEED + " * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
        await pg.add_init_script("try { localStorage.clear(); localStorage.setItem('canyonDriftSave', JSON.stringify({ v: 1, cash: " + CASH + ", lv: {}, own: [true,false,false], car: 1, reb: 0, rate: 0, earned: 0, rn: " + RN + ", t: Date.now() })); } catch (e) {}")
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.wait_for_timeout(1500)
        await pg.evaluate("window.__drift.TEST.hold = true; window.__drift.LAB.newsT = 0")
        print('start', await pg.evaluate("[window.__drift.ECON.rivalN, Math.round(window.__drift.SCORE.total), window.__drift.carIdx, window.__drift.ECON.own]"))
        async def shot(name, rects=False):
            await pg.evaluate("window.__drift.advance(0)")
            url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
            im = Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB')
            if rects:
                info = await pg.evaluate("(() => { const cv = document.getElementById('game').getBoundingClientRect(); return [...document.querySelectorAll('button, [role=img]')].filter(b => b.offsetParent && getComputedStyle(b).display !== 'none' && b.getAttribute('aria-label')).map(b => { const r = b.getBoundingClientRect(); return [Math.round(r.left - cv.left), Math.round(r.top - cv.top), Math.round(r.width), Math.round(r.height), b.getAttribute('aria-label'), b.getAttribute('aria-disabled') || '']; }); })()")
                sx = im.width / await pg.evaluate("document.getElementById('game').getBoundingClientRect().width")
                d = ImageDraw.Draw(im)
                for x, y, w, h, *_ in info: d.rectangle([x * sx, y * sx, (x + w) * sx, (y + h) * sx], outline=(0, 255, 120), width=2)
                for r in info: print(name, json.dumps(r, ensure_ascii=False))
            im.save(f"{OUT}_{name}.png")
        async def step(cond, maxN=3000):
            for k in range(maxN):
                ok = await pg.evaluate("(() => { const D = window.__drift; for (let i = 0; i < 4; i++) { D.advance(1 / 60); if (" + cond + ") return true; } return false; })()")
                if ok: return True
            return False
        ok = await step("D.CP.state === 'wait'")
        print('parked', ok, await pg.evaluate("(() => { const D = window.__drift, pd = D.CP.pd; return pd && pd.rv ? pd.rv.map(e => [e.i, D.RIVALS[e.i].name, D.RIVALS[e.i].bet]) : null; })()"))
        await step("D.CP.open >= 1 && D.CP.cam > 0.99", 400); await step("false", 20)
        await shot('cards', True)
        # a swipe on the picture (real pointer events) and the arrow key
        box = await pg.evaluate("(() => { const e = document.querySelector('[role=img]'); const r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()")
        await pg.mouse.move(box[0] + box[2] * 0.7, box[1] + box[3] / 2); await pg.mouse.down(); await pg.mouse.move(box[0] + box[2] * 0.2, box[1] + box[3] / 2, steps=5); await pg.mouse.up()
        print('after swipe pick', await pg.evaluate("window.__drift.RACE.pick"))
        await pg.keyboard.press('ArrowRight')
        print('after arrow pick', await pg.evaluate("window.__drift.RACE.pick"))
        await step("false", 6); await shot('cards_b', True)
        await pg.evaluate("window.__drift.RACE.pick = window.__drift.CP.pd.rv.length - 1")
        await step("false", 6); await shot('cards_last', True)
        r = await pg.evaluate("window.__drift.raceStart()") if len(sys.argv) < 8 else False
        print('raceStart', r)
        if r:
            ok = await step("D.RACE.state === 'done'", 9000)
            info = await pg.evaluate("(() => { const R = window.__drift.RACE; return [R.state, R.wins, R.res, R.sMe.pts.map(Math.round), R.sOp.pts.map(Math.round), R.bnr && R.bnr.title + ' / ' + R.bnr.sub]; })()")
            print('result', ok, json.dumps(info, ensure_ascii=False))
            await step("D.RACE.t > 1.2", 200); await shot('result')
        print('errors', errs)
        await b.close()
asyncio.run(main())
