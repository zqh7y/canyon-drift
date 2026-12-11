# from the start: on into the highway (its stage banner), then a few looks along the bridge
import asyncio, json, base64, io, sys
from playwright.async_api import async_playwright
from PIL import Image
SEED = sys.argv[1] if len(sys.argv) > 1 else '7'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:400]))
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text[:300]))
        await pg.add_init_script("{ let a = (" + SEED + " * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
        await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.evaluate("window.__drift.LAB.newsT = 0")
        async def shot(name):
            url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
            Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB').save(f"/tmp/phys/hwy/tour_{name}.png")
        got = set()
        for i in range(2400):
            r = await pg.evaluate("(() => { const D = window.__drift; D.advance(1 / 15); const p = D.road.pts[D.car.hint]; return [Math.round(D.T), Math.round(p.s), +(p.hwy || 0).toFixed(2), D.DIRT.toastT, D.CP.state, D.trafCars().length]; })()")
            if r[3] > 1.6 and r[3] < 2.0 and 'toast' not in got and r[2] > 0: got.add('toast'); await shot('toast'); print('toast', r)
            if r[2] > 0.99 and r[1] > 7504 + 5200 and 'bridge' not in got: got.add('bridge'); await shot('bridge'); print('bridge', r)
            if r[4] == 'wait' and 'pa' not in got: got.add('pa'); await pg.evaluate("window.__drift.advance(1.2)"); await shot('pa'); print('pa', r); await pg.evaluate("window.__drift.cpGo()")
            if r[2] > 0.99 and r[1] > 21000 and 'late' not in got: got.add('late'); await shot('late'); print('late', r)
            if r[1] > 27900 and 'off' not in got: got.add('off'); await shot('off'); print('off', r); break
        print('stats', await pg.evaluate("JSON.stringify(window.__drift.stats)"))
        print('errors', errs)
        await b.close()
asyncio.run(main())
