# what happens just before the AI touches a car?  python3 hitdbg.py SEED NT "cfg"
import asyncio, json, sys
from playwright.async_api import async_playwright
SEED, NT, CFG = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else ""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)).new_page()
        await pg.add_init_script("{ let a = (" + str(SEED) + " * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
        await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
        await pg.goto("http://localhost:8765/index.html?seed=7")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.evaluate("window.requestAnimationFrame = () => 0"); await pg.wait_for_timeout(100)
        sa = await pg.evaluate("""(() => { const D = window.__drift, R = D.road; D.LAB.newsT = 0; D.TEST.noTier = true; for (let k = 0; k < 40; k++) { D.ensure(D.car.y - 3000 * k); const P = R.pts; for (let i = 0; i < R.fin; i++) if ((P[i].hwy || 0) > 0.5) return P[i].s; } return -1; })()""")
        await pg.evaluate("(() => { const D = window.__drift; " + CFG + " })()")
        await pg.evaluate(f"""(() => {{ const D = window.__drift, R = D.road, P = R.pts; let i = 0; while (i < R.fin - 1 && P[i].s < {sa} + 1500) i++;
          const p = P[i], c = D.car; c.x = p.x; c.y = p.y; c.a = p.a; c.vx = Math.sin(p.a) * 380; c.vy = -Math.cos(p.a) * 380; c.w = 0; c.hint = i; c.hold = false; c.orbit = null; }})()""")
        await pg.evaluate("window.__drift.advance(4)"); await pg.evaluate("window.__drift.resetStats()")
        buf = []; hits = 0; walls = 0
        for t in range(NT):
            r = await pg.evaluate("""(() => { const D = window.__drift, c = D.car; for (const pd of D.road.pads) pd.aiDone = pd.cpDone = true; D.advance(0.125);
              const ps = D.playerRoad(), DG = D.DODGE, AI = D.AI;
              const L = D.TRAF.cars.filter(tc => tc.live && tc.s - ps.s > -80 && tc.s - ps.s < 400).sort((a, b) => a.s - b.s);
              return [D.stats.carHits, D.stats.hits, c.speed | 0, Math.round(ps.lat), c.slip.toFixed(2), c.hold ? (AI.straight ? 'S' : 'H') : '-', 'p' + (D.SWS.slow ? Math.round(D.SWS.v) : '+') + '/' + D.SWS.k + '/' + (AI.swimGoal === undefined ? '' : Math.round(AI.swimGoal)), DG.on ? (DG.vCap > 1e8 ? '-' : Math.round(DG.vCap)) : 'off', DG.on ? Math.round(DG.lo) + '..' + Math.round(DG.hi) : '', L.map(tc => Math.round(tc.s - ps.s) + '@' + Math.round(tc.lat) + ':' + Math.round(tc.v)).join(' ')]; })()""")
            buf.append((t * 0.125, r[2:])); buf = buf[-10:]
            if r[0] > hits or r[1] > walls:
                print('== ' + ('CAR' if r[0] > hits else 'WALL') + ' hit at', t * 0.125)
                for tt, rr in buf: print('  ', tt, *rr)
                hits, walls = r[0], r[1]
        await b.close()
asyncio.run(main())
