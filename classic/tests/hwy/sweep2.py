# quick: average speed / slip on the bridge for each config (no traffic unless the config adds it), 20 s each
import asyncio, json, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)
        pg = await ctx.new_page()
        await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
        await pg.goto("http://localhost:8765/index.html?seed=7")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        sa = await pg.evaluate("""(() => { const D = window.__drift, R = D.road; D.LAB.newsT = 0; for (let k = 0; k < 40; k++) { D.ensure(D.car.y - 3000 * k); const P = R.pts; for (let i = 0; i < R.fin; i++) if ((P[i].hwy || 0) > 0.5) return P[i].s; } return -1; })()""")
        base = await pg.evaluate("JSON.stringify([window.__drift.SWIM, window.__drift.TRAFH.n])")
        for cfg in sys.argv[1:]:
            await pg.evaluate("(() => { const D = window.__drift, B = JSON.parse('" + base + "'); Object.assign(D.SWIM, B[0]); D.TRAFH.n = B[1]; " + cfg + " })()")
            await pg.evaluate(f"""(() => {{
              const D = window.__drift, R = D.road, P = R.pts; let i = 0; while (i < R.fin - 1 && P[i].s < {sa} + 1500) i++;
              const p = P[i], c = D.car; c.x = p.x; c.y = p.y; c.a = p.a; c.vx = Math.sin(p.a) * 380; c.vy = -Math.cos(p.a) * 380; c.w = 0; c.hint = i; c.hold = false; c.orbit = null;
              D.cam.x = c.x; D.cam.y = c.y - 250; for (const tc of D.TRAF.cars) tc.live = false; Object.assign(D.AI, {{ pad: null, latT: 0, latOff: 0, straight: false, exitT: 0, postT: 0, swimLane: undefined, swimGoal: undefined, swimC: undefined }}); D.CP.pd = null; D.CP.sp = null; D.CP.state = '';
            }})()""")
            await pg.evaluate("window.__drift.advance(3)"); await pg.evaluate("window.__drift.resetStats()")
            sp = []; sl = []
            for t in range(int(__import__('os').environ.get('NT', '40'))):
                r = await pg.evaluate("(() => { const D = window.__drift, c = D.car; D.advance(0.5); return [c.speed, Math.abs(c.slip), D.road.pts[c.hint].hwy || 0]; })()")
                if r[2] > 0.9: sp.append(r[0]); sl.append(r[1])
            st = await pg.evaluate("window.__drift.stats")
            n = max(1, len(sp))
            print(json.dumps(dict(cfg=cfg, n=len(sp), v=round(sum(sp) / n), vmin=round(min(sp)) if sp else 0, slow=sum(1 for v in sp if v < 200), slip=round(sum(sl) / n, 2), drift=round(st['driftT'] / max(1, st['t']), 2), presses=st['presses'], walls=st['hits'], carHits=st['carHits'], passes=st['passes'])))
        await b.close()
asyncio.run(main())
