import asyncio, json, sys
from playwright.async_api import async_playwright
CFG = sys.argv[1] if len(sys.argv) > 1 else ""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)).new_page()
        await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
        await pg.goto("http://localhost:8765/index.html?seed=7")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.evaluate("window.requestAnimationFrame = () => 0"); await pg.wait_for_timeout(100)
        sa = await pg.evaluate("""(() => { const D = window.__drift, R = D.road; D.LAB.newsT = 0; D.TEST.noTier = true; for (let k = 0; k < 40; k++) { D.ensure(D.car.y - 3000 * k); const P = R.pts; for (let i = 0; i < R.fin; i++) if ((P[i].hwy || 0) > 0.5) return P[i].s; } return -1; })()""")
        await pg.evaluate("(() => { const D = window.__drift; D.TRAFH.n = 0; for (const tc of D.TRAF.cars) tc.live = false; D.TEST.goal = 30; " + CFG + " })()")
        await pg.evaluate(f"""(() => {{ const D = window.__drift, R = D.road, P = R.pts; let i = 0; while (i < R.fin - 1 && P[i].s < {sa} + 1500) i++;
              const p = P[i], c = D.car; c.x = p.x; c.y = p.y; c.a = p.a; c.vx = Math.sin(p.a) * 600; c.vy = -Math.cos(p.a) * 600; c.w = 0; c.hint = i; c.hold = false; c.orbit = null; }})()""")
        await pg.evaluate("window.__drift.advance(2)")
        for t in range(60):
            r = await pg.evaluate("""(() => { const D = window.__drift, c = D.car; for (const pd of D.road.pads) pd.aiDone = pd.cpDone = true; D.advance(0.1); const ps = D.playerRoad();
              return [Math.round(ps.lat), Math.round(D.TGT.latV), c.slip.toFixed(2), D.TGT.slip.toFixed(2), c.dir, c.hold ? (D.AI.straight ? 'S' : 'H') : '-', Math.round(D.AI.swimC), Math.round(D.AI.swimA), (D.TGT.thd || 0).toFixed(3), Math.round(c.speed), (D.road.pts[c.hint].k || 0).toFixed(5)]; })()""")
            print(round(t * 0.1, 1), *r)
        await b.close()
asyncio.run(main())
