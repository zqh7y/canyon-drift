# how often do traffic, police and the racer go past the road's edge? python3 offroad.py SEED SECONDS [race]
import asyncio, json, sys
from playwright.async_api import async_playwright
SEED, SECS = int(sys.argv[1]), int(sys.argv[2]); MODE = sys.argv[3] if len(sys.argv) > 3 else ''; RACE = MODE == 'race'; COPS = MODE == 'cop'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)).new_page()
        await pg.add_init_script("{ let a = (" + str(SEED) + " * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
        await pg.add_init_script("try { localStorage.setItem('canyonDriftSave', JSON.stringify({ v: 1, cash: 200000, lv: {}, own: [true, true, true], car: 0, reb: 0, rate: 0, earned: 0, t: Date.now() })); } catch (e) {}")
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.evaluate("window.requestAnimationFrame = () => 0"); await pg.wait_for_timeout(100)
        await pg.evaluate("(() => { const D = window.__drift; D.TEST.noTier = true; D.LAB.newsT = 0; const b = [...document.querySelectorAll('[role=dialog] button')].find(x => (x.getAttribute('aria-label') || '').startsWith('Collect')); if (b) b.click(); })()")
        res = await pg.evaluate("""(([secs, race, cops]) => { const D = window.__drift, R = D.road, out = { traffic: [0, 0, 0], cop: [0, 0, 0], racer: [0, 0, 0], races: 0, samples: 0, ev: {} };
          const edge = (x, y, hint, W) => { let bi = Math.max(0, Math.min(R.fin - 1, hint)), bd = 1e18; for (let j = Math.max(0, bi - 40); j < Math.min(R.fin, bi + 40); j++) { const q = R.pts[j], d = (q.x - x) ** 2 + (q.y - y) ** 2; if (d < bd) { bd = d; bi = j; } }
            const p = R.pts[bi]; for (const q of R.pads) if (Math.abs(p.s - q.s) < (q.hl || 250) + 60) return [-99, p]; const lat = (x - p.x) * p.nx + (y - p.y) * p.ny; return [Math.max(-p.hw - (lat - W / 2), lat + W / 2 - p.hw), p]; };
          out.log = []; const note = (k, ex, tag, extra) => { if (ex > 6 && out.log.length < 60) out.log.push([tag, Math.round(ex), ...(extra || [])]); out[k][0]++; if (ex > 2) { out[k][1]++; out.ev[tag] = (out.ev[tag] || 0) + 1; } out[k][2] = Math.max(out[k][2], Math.round(ex)); };
          const where = p => (p.hwy || 0) > 0.5 ? 'hwy' : (p.dirt || 0) > 0.5 ? 'dirt' : 'tar';
          for (let t = 0; t < secs * 4; t++) {
            if (race && D.CP.state === 'wait' && !D.RACE.state) { if (D.raceStart()) out.races++; }
            if (cops && !D.COP.chase && t % 40 === 0) { D.COP.cool = 0; D.offence(); D.offence(); }
            D.advance(0.25); out.samples++;
            for (const tc of D.TRAF.cars) if (tc.live) { const [ex, p] = edge(tc.x, tc.y, tc.i, tc.W); if (ex > -90) note('traffic', ex, 'traf:' + tc.state + (tc.hitT > 0 ? ':hit' : '') + (tc.blockT > 2.5 ? ':round' : '') + ':' + where(p), [Math.round(tc.lat), Math.round(p.hw), Math.round(tc.goal || 0), Math.round(tc.latT || 0), Math.round(tc.v), +(p.k * 1000).toFixed(1), tc.kind, D.offScreen ? !D.offScreen(tc.x, tc.y) : '?', Math.round(Math.hypot(tc.sx, tc.sy))]); }
            for (const c of D.COP.cars) if (c.live !== false) { const [ex, p] = edge(c.x, c.y, c.i, c.W); if (ex > -90) note('cop', ex, 'cop:' + c.state + (c.quit ? ':' + c.quit : '') + ':' + where(p), [Math.round(c.lat), Math.round(p.hw), Math.round(c.goal || 0), Math.round(c.latT || 0), Math.round(c.v), +(p.k * 1000).toFixed(1), c.wing, D.offScreen ? !D.offScreen(c.x, c.y) : '?', Math.round(Math.hypot(c.sx || 0, c.sy || 0)), Math.round(D.playerRoad().lat)]); }
            const o = D.RACE.opp; if (o && !o.lost && D.RACE.state && D.RACE.state !== 'line' && D.RACE.state !== 'count') { const [ex, p] = edge(o.car.x, o.car.y, o.car.hint, 30); if (ex > -90) note('racer', ex, 'racer:' + where(p), [Math.round(o.car.speed), +(p.k * 1000).toFixed(1), Math.round(p.hw), D.RIVALS[D.RACE.i].skill]); }
            { const [ex, p] = edge(D.car.x, D.car.y, D.car.hint, 30); if (ex > -90) { out.me = out.me || [0, 0]; out.me[0]++; if (ex > 2) out.me[1]++; } }
          }
          return out; })""", [SECS, RACE, COPS])
        print(json.dumps(res))
        await b.close()
asyncio.run(main())
