# python3 racelook.py <seed> <out-prefix> [cash]: the racers' cards at the first lot, then a race to the end
import asyncio, json, base64, io, sys
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw
SEED, OUT = sys.argv[1], sys.argv[2]
CASH = sys.argv[3] if len(sys.argv) > 3 else '60000'
VW, VH = 412, 868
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
        print('fonts', await pg.evaluate("['12px HudDela','12px HudYuji'].map(f => document.fonts.check(f))"), 'rivals in', await pg.evaluate("window.__drift.rivalsIn"))
        await pg.evaluate("window.__drift.TEST.hold = true; window.__drift.LAB.newsT = 0; window.__drift.SCORE.total = window.__drift.SCORE.odo = " + CASH)
        sheet = await pg.evaluate("window.__drift.rivalSheet(220)")
        Image.open(io.BytesIO(base64.b64decode(sheet.split(',')[1]))).save(f"{OUT}_sheet.png")
        async def shot(name, js="", rects=False):
            await pg.evaluate("(() => { const D = window.__drift; " + js + "; D.advance(0); })()")
            url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
            im = Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB')
            if rects:
                info = await pg.evaluate("(() => { const cv = document.getElementById('game').getBoundingClientRect(); return [...document.querySelectorAll('button, [role=img]')].filter(b => b.offsetParent && getComputedStyle(b).display !== 'none' && b.getAttribute('aria-label')).map(b => { const r = b.getBoundingClientRect(); return [Math.round(r.left - cv.left), Math.round(r.top - cv.top), Math.round(r.width), Math.round(r.height), b.getAttribute('aria-label'), b.getAttribute('role') || '', b.getAttribute('aria-selected') || '', b.getAttribute('aria-disabled') || '']; }); })()")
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
        ok = await step("D.CP.state === 'park'")
        print('parking', ok, await pg.evaluate("(() => { const D = window.__drift, pd = D.CP.pd; return pd && pd.rv ? pd.rv.map(e => [e.i, D.RIVALS[e.i].name, e.sp.u, e.sp.side]) : null; })()"))
        await step("D.CP.state === 'wait'")
        for tries in range(4):
            n = await pg.evaluate("window.__drift.CP.pd.rv.length")
            if n >= 3: break
            await pg.evaluate("window.__drift.cpGo()"); await step("D.CP.state === ''", 600); await step("D.CP.state === 'wait'")
        print('lot racers', await pg.evaluate("window.__drift.CP.pd.rv.map(e => window.__drift.RIVALS[e.i].name)"))
        await step("D.CP.open >= 1 && D.CP.cam > 0.99", 400); await step("false", 20)
        await shot('cards', "", True)
        await pg.evaluate("document.querySelector('[aria-label=\"Next racer\"]').click()"); await step("false", 6); await shot('cards2')
        await pg.evaluate("document.querySelector('[aria-label=\"Next racer\"]').click()"); await step("false", 6); await shot('cards3', "", True)
        # race the first one with a real click on Race
        print('race click', await pg.evaluate("(() => { const b = [...document.querySelectorAll('[role=dialog] button')].find(b => (b.getAttribute('aria-label') || '').startsWith('Race ')); if (!b) return 'no button'; b.click(); return window.__drift.RACE.state + ' ' + b.getAttribute('aria-label'); })()"))
        print("ends", await pg.evaluate("(() => { const R = window.__drift.RACE; return [Math.round(R.s0), R.st0, R.ends && R.ends.map(e => Math.round(e - R.s0))]; })()"))
        await step("false", 30); await shot('line1')
        await step("D.RACE.state === 'count'", 900); await shot('count3')
        await step("D.RACE.t > 1.1", 200); await shot('count2')
        await step("D.RACE.state === 'launch'", 300); await step("D.RACE.t > 0.3", 60); await shot('launch')
        await step("D.RACE.state === 'go'", 300); await step("D.RACE.t > 2.5", 400); await shot('go1')
        for f in range(5):
            mid = False
            for k in range(60):
                ok = await step(f"D.RACE.done > {f} || D.RACE.state === 'done'", 100)
                if not mid:
                    lead = await pg.evaluate("(() => { const R = window.__drift.RACE; return R.sMe && R.sMe.fi; })()")
                    if lead == f and k > 8: await shot(f'in{f + 1}'); mid = True
                if ok: break
            await step("false", 10)
            info = await pg.evaluate("(() => { const D = window.__drift, R = D.RACE; return [R.state, R.done, R.wins, R.res, R.sMe && R.sMe.pts.map(Math.round), R.sOp && R.sOp.pts.map(Math.round), R.bnr && R.bnr.title + ' / ' + R.bnr.sub, R.ends.map(e => Math.round(e - R.s0)), Math.round(D.T), D.stats.carHits, D.opp && 0]; })()")
            print('area', f + 1, ok, json.dumps(info, ensure_ascii=False))
            await shot(f'area{f + 1}')
            if info[0] == 'done': break
        await step("D.RACE.t > 1.5", 200); await shot('result')
        print('cash', await pg.evaluate("Math.round(window.__drift.SCORE.total)"), 'rivalN', await pg.evaluate("window.__drift.ECON.rivalN"))
        ok = await step("!D.RACE.state", 3000)
        print('race over, cleared', ok, await pg.evaluate("[window.__drift.RACE.state, window.__drift.CP.state, window.__drift.trafCars().length]"))
        print('errors', errs)
        await b.close()
asyncio.run(main())
