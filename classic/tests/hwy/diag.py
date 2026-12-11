import asyncio, json, sys
from playwright.async_api import async_playwright
SEED = '7'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        for cfg in sys.argv[1:]:
            ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)
            pg = await ctx.new_page()
            await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
            await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
            for k in range(60):
                await pg.wait_for_timeout(500)
                if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
            await pg.evaluate("(() => { const D = window.__drift; D.LAB.newsT = 0; " + cfg + " })()")
            # walk the car up to the bridge the normal way (teleport onto the land before it), so the road is built as in play
            sa = await pg.evaluate("""(() => { const D = window.__drift, R = D.road; for (let k = 0; k < 40; k++) { D.ensure(D.car.y - 3000 * k); const P = R.pts; for (let i = 0; i < R.fin; i++) if ((P[i].hwy || 0) > 0.5) return P[i].s; } return -1; })()""")
            await pg.evaluate(f"""(() => {{
              const D = window.__drift, R = D.road, P = R.pts; let i = 0; while (i < R.fin - 1 && P[i].s < {sa} + 300) i++;
              const p = P[i], c = D.car; c.x = p.x; c.y = p.y; c.a = p.a; c.vx = Math.sin(p.a) * 380; c.vy = -Math.cos(p.a) * 380; c.w = 0; c.hint = i; c.hold = false; c.orbit = null;
              D.cam.x = c.x; D.cam.y = c.y - 250;
            }})()""")
            await pg.evaluate("window.__drift.advance(4)")
            await pg.evaluate("window.__drift.resetStats()")
            rows = []
            for t in range(int(__import__("os").environ.get("NT", "40"))):
                r = await pg.evaluate("""(() => { const D = window.__drift, c = D.car; D.advance(0.5); const sP = D.road.pts[c.hint].s, ahead = D.trafCars().map(tc => Math.round(tc.s - sP)).sort((a, b) => a - b); const ri = D.road.pts[c.hint], lat = Math.round((c.x - ri.x) * ri.nx + (c.y - ri.y) * ri.ny); return [Math.round(c.speed), Math.round(D.tgtV), +Math.abs(c.slip).toFixed(2), ahead.filter(d => d > -500 && d < 1200).length, D.DODGE.on ? Math.round(Math.min(9999, D.DODGE.vCap)) : 0, D.AI.straight ? 1 : 0, D.car.hold ? 1 : 0, lat, D.AI.swimLane, D.AI.swimGoal === undefined ? null : Math.round(D.AI.swimGoal), Math.round(Math.max(-999, D.DODGE.lo)), Math.round(Math.min(999, D.DODGE.hi)), D.AI.swimC === undefined ? null : Math.round(D.AI.swimC), +(D.DODGE.tIn).toFixed(2), D.SWT.map(v => +v.toFixed(1)).join(' '), D.SWB.map(b => b ? 'X' : '.').join('')]; })()""")
                rows.append(r)
            st = await pg.evaluate("window.__drift.stats")
            print(cfg[:60], 'passes', st['passes'], 'carHits', st['carHits'], 'walls', st['hits'])
            print('  [speed, tgt, slip, near, dodgeCap, manji, hold, lat, lane, goal, lo, hi, swimC, tIn, SWT, SWB]')
            for r in rows: print('  ', r)
            await ctx.close()
        await b.close()
asyncio.run(main())
