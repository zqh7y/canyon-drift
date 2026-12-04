# the swim's own swing: hold one lane goal; how far does it swing about it, how fast does it go?  python3 lat2.py "cfg" ...
import asyncio, json, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        for CFG in sys.argv[1:]:
            pg = await (await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)).new_page()
            await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
            await pg.goto("http://localhost:8765/index.html?seed=7")
            for k in range(60):
                await pg.wait_for_timeout(500)
                if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
            await pg.evaluate("window.requestAnimationFrame = () => 0"); await pg.wait_for_timeout(100)
            sa = await pg.evaluate("""(() => { const D = window.__drift, R = D.road; D.LAB.newsT = 0; D.TEST.noTier = true; for (let k = 0; k < 40; k++) { D.ensure(D.car.y - 3000 * k); const P = R.pts; for (let i = 0; i < R.fin; i++) if ((P[i].hwy || 0) > 0.5) return P[i].s; } return -1; })()""")
            await pg.evaluate("(() => { const D = window.__drift; D.TRAFH.n = 0; for (const tc of D.TRAF.cars) tc.live = false; D.TEST.goal = 30; " + CFG + " })()")
            await pg.evaluate(f"""(() => {{
              const D = window.__drift, R = D.road, P = R.pts; let i = 0; while (i < R.fin - 1 && P[i].s < {sa} + 1500) i++;
              const p = P[i], c = D.car; c.x = p.x; c.y = p.y; c.a = p.a; c.vx = Math.sin(p.a) * 420; c.vy = -Math.cos(p.a) * 420; c.w = 0; c.hint = i; c.hold = false; c.orbit = null;
            }})()""")
            await pg.evaluate("window.__drift.advance(4)")
            out = []
            for goal in [30, -30, 30, -90, 90, 30]:
                tr = await pg.evaluate(f"""(() => {{ const D = window.__drift, out = []; for (const pd of D.road.pads) pd.aiDone = pd.cpDone = true; D.TEST.goal = {goal}; for (let k = 0; k < 100; k++) {{ D.advance(0.05); const ps = D.playerRoad(); out.push([ps.lat, D.car.speed, Math.abs(D.car.slip)]); }} return out; }})()""")
                t_in = next((i * 0.05 for i, r in enumerate(tr) if abs(r[0] - goal) < 12), 9)
                tail = tr[50:]
                out.append(dict(g=goal, t=round(t_in, 2), sw=round(max(abs(r[0] - goal) for r in tail)), v=round(sum(r[1] for r in tail) / len(tail)), slip=round(sum(r[2] for r in tail) / len(tail), 2)))
            st = await pg.evaluate("JSON.stringify(window.__drift.stats)")
            print(CFG or 'default', 't', [o['t'] for o in out], 'swing', [o['sw'] for o in out], 'v', [o['v'] for o in out], 'slip', [o['slip'] for o in out], 'walls', json.loads(st)['hits'])
            await pg.close()
        await b.close()
asyncio.run(main())
