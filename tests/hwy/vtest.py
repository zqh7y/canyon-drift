# how fast does it go on the bridge? python3 vtest.py TRAFFIC(0/1) NT "cfg" ...   (each cfg: fresh page, seed 3)
import asyncio, json, sys
from playwright.async_api import async_playwright
TRAF, NT = int(sys.argv[1]), int(sys.argv[2])
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        for CFG in sys.argv[3:]:
            pg = await (await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)).new_page()
            await pg.add_init_script("{ let a = (3 * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
            await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
            await pg.goto("http://localhost:8765/index.html?seed=7")
            for k in range(60):
                await pg.wait_for_timeout(500)
                if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
            await pg.evaluate("window.requestAnimationFrame = () => 0"); await pg.wait_for_timeout(100)
            sa = await pg.evaluate("""(() => { const D = window.__drift, R = D.road; D.LAB.newsT = 0; D.TEST.noTier = true; for (let k = 0; k < 40; k++) { D.ensure(D.car.y - 3000 * k); const P = R.pts; for (let i = 0; i < R.fin; i++) if ((P[i].hwy || 0) > 0.5) return P[i].s; } return -1; })()""")
            await pg.evaluate("(() => { const D = window.__drift; " + ("" if TRAF else "D.TRAFH.n = 0; for (const tc of D.TRAF.cars) tc.live = false;") + CFG + " })()")
            await pg.evaluate(f"""(() => {{
              const D = window.__drift, R = D.road, P = R.pts; let i = 0; while (i < R.fin - 1 && P[i].s < {sa} + 1200) i++;
              const p = P[i], c = D.car; c.x = p.x; c.y = p.y; c.a = p.a; c.vx = Math.sin(p.a) * 400; c.vy = -Math.cos(p.a) * 400; c.w = 0; c.hint = i; c.hold = false; c.orbit = null;
            }})()""")
            await pg.evaluate("window.__drift.advance(3)"); await pg.evaluate("window.__drift.resetStats()")
            sp = []; sl = []
            for t in range(NT):
                r = await pg.evaluate("(() => { const D = window.__drift, c = D.car; for (const pd of D.road.pads) pd.aiDone = pd.cpDone = true; D.advance(0.5); return [c.speed, Math.abs(c.slip), D.road.pts[c.hint].hwy || 0]; })()")
                if r[2] > 0.9: sp.append(r[0]); sl.append(r[1])
            st = await pg.evaluate("window.__drift.stats")
            n = max(1, len(sp))
            print(json.dumps(dict(cfg=CFG or 'default', n=len(sp), v=round(sum(sp) / n), kmh=round(sum(sp) / n * 0.27), vmax=round(max(sp)) if sp else 0, slow=sum(1 for v in sp if v < 300), slip=round(sum(sl) / n, 2), drift=round(st['driftT'] / max(1, st['t']), 2), walls=st['hits'], carHits=st['carHits'], passes=st['passes'])), flush=True)
            await pg.close()
        await b.close()
asyncio.run(main())
