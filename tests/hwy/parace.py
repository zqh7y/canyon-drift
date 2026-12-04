# the stop at the parking area on the bridge: racers, the cards, Go, back into the traffic
import asyncio, json, base64, io, sys
from playwright.async_api import async_playwright
from PIL import Image
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:400]))
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text[:300]))
        await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
        await pg.goto("http://localhost:8765/index.html?seed=7")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.evaluate("window.__drift.LAB.newsT = 0; window.__drift.SCORE.total = window.__drift.SCORE.odo = 60000")
        pa = await pg.evaluate("""(() => { const D = window.__drift, R = D.road; D.ensure(-40000); const pd = R.pads.find(q => D.hwyAt(q.s) > 0.5); return pd ? Math.round(pd.s) : -1; })()""")
        print('pa at', pa)
        await pg.evaluate(f"""(() => {{
          const D = window.__drift, R = D.road, P = R.pts; let i = 0; while (i < R.fin - 1 && P[i].s < {pa} - 2600) i++;
          const p = P[i], c = D.car; c.x = p.x; c.y = p.y; c.a = p.a; c.vx = Math.sin(p.a) * 400; c.vy = -Math.cos(p.a) * 400; c.w = 0; c.hint = i; c.hold = false; c.orbit = null;
          D.cam.x = c.x; D.cam.y = c.y - 250;
        }})()""")
        async def shot(name):
            await pg.evaluate("window.__drift.advance(1 / 60)")
            url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
            Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB').save(f"/tmp/phys/hwy/parace_{name}.png")
        async def step(cond, maxN=3000):
            for k in range(maxN):
                ok = await pg.evaluate("(() => { const D = window.__drift; for (let i = 0; i < 4; i++) { D.advance(1 / 60); if (" + cond + ") return true; } return false; })()")
                if ok: return True
            return False
        ok = await step("D.CP.state === 'park' || D.CP.state === 'wait'", 900)
        print('stopping', ok, await pg.evaluate("[window.__drift.CP.state, window.__drift.CP.pd && Math.round(window.__drift.CP.pd.s), window.__drift.stats.carHits]"))
        await step("D.CP.state === 'park'", 200); await shot('park')
        ok = await step("D.CP.state === 'wait' && D.CP.open >= 1", 900)
        await step("false", 30); await shot('cards')
        print('cards', ok, await pg.evaluate("(() => { const D = window.__drift; return D.CP.pd && D.CP.pd.rv ? D.CP.pd.rv.map(e => D.RIVALS[e.i].name) : null; })()"))
        print('race start', await pg.evaluate("window.__drift.raceStart()"))
        for k in range(6):
            await step("false", 45); await shot(f'race{k}')
            print(k, await pg.evaluate("(() => { const D = window.__drift, R = D.RACE; return [R.state, D.CP.state, Math.round(D.car.speed), D.stats.carHits, D.stats.hits, R.lat0, R.s0 && Math.round(R.s0)]; })()"))
        for k in range(40):
            await step("false", 120)
        print('later', await pg.evaluate("(() => { const D = window.__drift, R = D.RACE; return [R.state, R.area, R.won, R.lost, Math.round(D.car.speed), D.stats.carHits, D.stats.hits]; })()"))
        print('errors', errs)
        await b.close()
asyncio.run(main())
