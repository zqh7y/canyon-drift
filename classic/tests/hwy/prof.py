import asyncio, json, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
        await pg.goto("http://localhost:8765/index.html?seed=7")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.evaluate("window.__drift.LAB.newsT = 0; window.__drift.advance(3)")
        print('land', json.dumps(await pg.evaluate("window.__drift.profile(60)")))
        sa = await pg.evaluate("""(() => { const D = window.__drift, R = D.road; for (let k = 0; k < 40; k++) { D.ensure(D.car.y - 3000 * k); const P = R.pts; for (let i = 0; i < R.fin; i++) if ((P[i].hwy || 0) > 0.5) return P[i].s; } return -1; })()""")
        for off in [2400, 3300]:
            await pg.evaluate(f"""(() => {{
              const D = window.__drift, R = D.road, P = R.pts; let i = 0; while (i < R.fin - 1 && P[i].s < {sa} + {off}) i++;
              const p = P[i], c = D.car; c.x = p.x; c.y = p.y; c.a = p.a; c.vx = Math.sin(p.a) * 400; c.vy = -Math.cos(p.a) * 400; c.w = 0; c.hint = i; c.hold = false; c.orbit = null;
              D.cam.x = c.x; D.cam.y = c.y - 250;
            }})()""")
            await pg.evaluate("window.__drift.advance(4)")
            print("bridge", off, json.dumps(await pg.evaluate("window.__drift.profile(60)")))
        print('errors', errs)
        await b.close()
asyncio.run(main())
