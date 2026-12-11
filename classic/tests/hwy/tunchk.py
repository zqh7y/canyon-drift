# at the bridge's end: does the traffic go into the tunnel and vanish there, with no pile-up? and at the start: out of it
import asyncio, json, sys
from playwright.async_api import async_playwright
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
        r = await pg.evaluate("""(() => { const D = window.__drift, R = D.road; D.LAB.newsT = 0; D.TEST.noTier = true; let a = -1, b = -1;
          for (let k = 0; k < 40 && b < 0; k++) { D.ensure(D.car.y - 3000 * k); const P = R.pts; for (let i = 0; i < R.fin; i++) { const h = P[i].hwy || 0; if (a < 0 && h > 0.5) a = P[i].s; if (a > 0 && b < 0 && h < 0.5 && P[i].s > a + 1000) { b = P[i].s; break; } } }
          return [a, b]; })()""")
        sa, sb = r
        print('bridge', sa, sb)
        for start, label in ((sa - 1800, 'start'), (sb - 3200, 'end')):
            await pg.evaluate(f"""(() => {{
              const D = window.__drift, R = D.road, P = R.pts; let i = 0; while (i < R.fin - 1 && P[i].s < {start}) i++;
              const p = P[i], c = D.car; c.x = p.x; c.y = p.y; c.a = p.a; c.vx = Math.sin(p.a) * 300; c.vy = -Math.cos(p.a) * 300; c.w = 0; c.hint = i; c.hold = false; c.orbit = null;
              for (const tc of D.TRAF.cars) tc.live = false; D.resetStats();
            }})()""")
            stuck = 0; worst = 0; beyond = 0; inTun = 0; out = 0; seen = set(); maxN = 0
            for t in range(90):
                q = await pg.evaluate(f"""(() => {{ const D = window.__drift; for (const pd of D.road.pads) pd.aiDone = pd.cpDone = true; D.advance(0.5);
                  const L = D.TRAF.cars.filter(tc => tc.live), ps = D.playerRoad();
                  return [ps.s, L.length, L.filter(tc => tc.v < 60 && tc.state === 'drive').length, L.filter(tc => tc.hwy && tc.s > {sb} + 200).length, L.filter(tc => D.tunnelAt(tc.s)).length, L.filter(tc => tc.hwy && tc.s < {sa}).length]; }})()""")
                stuck += q[2]; worst = max(worst, q[2]); beyond += q[3]; inTun += q[4]; out += q[5]; maxN = max(maxN, q[1])
                if q[0] > (sa + 2500 if label == 'start' else sb + 1500): break
            st = await pg.evaluate("window.__drift.stats")
            print(label, dict(t=t * 0.5, carsMax=maxN, stuckSamples=stuck, worstStuck=worst, hwyCarsPastEnd=beyond, inTunnelSamples=inTun, hwyCarsBeforeStart=out, carHits=st['carHits'], walls=st['hits']))
        print('errors', await pg.evaluate("(window.__errs || []).length"))
        await b.close()
asyncio.run(main())
