# a police chase out on the bridge: who spawns, how they get on in the traffic, how it ends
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
        sa = await pg.evaluate("""(() => { const D = window.__drift, R = D.road; D.LAB.newsT = 0; D.ensure(-40000); const P = R.pts; for (let i = 0; i < R.fin; i++) if ((P[i].hwy || 0) > 0.5) return P[i].s; })()""")
        await pg.evaluate(f"""(() => {{
          const D = window.__drift, R = D.road, P = R.pts; let i = 0; while (i < R.fin - 1 && P[i].s < {sa} + 1200) i++;
          const p = P[i], c = D.car; c.x = p.x; c.y = p.y; c.a = p.a; c.vx = Math.sin(p.a) * 400; c.vy = -Math.cos(p.a) * 400; c.w = 0; c.hint = i; c.hold = false; c.orbit = null;
          D.cam.x = c.x; D.cam.y = c.y - 250;
        }})()""")
        await pg.evaluate("window.__drift.advance(3); window.__drift.offence(); window.__drift.addStar(); window.__drift.resetStats()")
        for t in range(30):
            r = await pg.evaluate("""(() => { const D = window.__drift; D.advance(1); const C = D.COP; return [Math.round(D.T), C.chase, C.stars, C.cars.length, C.cars.map(c => c.state + ':' + Math.round(c.s - D.road.pts[D.car.hint].s)).join(' '), +C.bust.toFixed(2), +C.esc.toFixed(2), C.res, D.stats.carHits]; })()""")
            print(json.dumps(r))
            if t in (6, 14):
                url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
                Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB').save(f"/tmp/phys/hwy/cop_{t}.png")
            if not r[1] and t > 3: break
        print('cop stats', await pg.evaluate("JSON.stringify(window.__drift.COP.stats)"))
        print('errors', errs)
        await b.close()
asyncio.run(main())
