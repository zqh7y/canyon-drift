# the animals and the horn's waves, placed in view: python3 anishots.py SEED OUT [where]
import asyncio, base64, sys
from playwright.async_api import async_playwright
SEED, OUT = sys.argv[1], sys.argv[2]; WHERE = sys.argv[3] if len(sys.argv) > 3 else 'dirt'
KEY = {'tar': "!(p.dirt > 0.1) && !(p.hwy > 0.1) && !(p.sk > 0.1)", 'dirt': "p.dirt > 0.99", 'sak': "p.sk > 0.99"}[WHERE]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text[:200]))
        await pg.add_init_script("{ let a = (" + SEED + " * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
        await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.evaluate("window.requestAnimationFrame = () => 0"); await pg.wait_for_timeout(100)
        ok = await pg.evaluate("""(() => { const D = window.__drift, R = D.road, c = D.car; D.TEST.noTier = true; D.LAB.newsT = 0; D.LAB.cloudNews = false;
          const has = () => { for (let i = 0; i < R.fin; i++) { const p = R.pts[i]; if (R.pts[i].s - R.pts[0].s > 2500 && (""" + KEY + """)) return i; } return -1; };
          let i = -1; for (let k = 0; k < 80 && (i = has()) < 0; k++) D.ensure(D.car.y - 3000 * k);
          if (i < 0) return false; const i0 = i; while (i < R.fin - 1 && R.pts[i].s < R.pts[i0].s + 1500) i++;
          const p = R.pts[i]; c.x = p.x; c.y = p.y; c.a = p.a; c.vx = Math.sin(p.a) * 200; c.vy = -Math.cos(p.a) * 200; c.w = 0; c.hint = i; c.hold = false; c.orbit = null; D.cam.x = c.x; D.cam.y = c.y - 250;
          for (const pd of R.pads) pd.aiDone = pd.cpDone = true; D.COP.cool = 99; D.advance(1.5);
          // put some in view: a deer and a boar standing, a fox crossing, an owl over the road
          const ps = D.playerRoad(), at = (ds, lat) => { let j = c.hint; while (j < R.fin - 1 && R.pts[j].s < ps.s + ds) j++; const q = R.pts[j]; return [q.x + q.nx * lat, q.y + q.ny * lat, q]; };
          D.ANI.list.length = 0; D.ANI.t = 99; D.ANI.owlT = 99;
          const put = (kind, ds, side, st, extra) => { const [x, y, q] = at(ds, side * (q0hw + 26)); const a = st === 'stand' ? Math.atan2(-side * q.nx, side * q.ny) : Math.atan2(side * q.nx, -side * q.ny); D.ANI.list.push(Object.assign({ kind, x, y, a, side, st, t: 0.6, v: 0, ph: 1, cross: false, life: 0, nx: q.nx, ny: q.ny }, extra || {})); };
          const q0hw = R.pts[c.hint].hw;
          put('deer', 620, 1, 'stand'); put('boar', 680, -1, 'stand'); put('tanuki', 760, 1, 'stand');
          { const [x, y, q] = at(600, 0); D.ANI.list.push({ kind: 'owl', x: x + q.nx * 60, y: y + q.ny * 60, a: Math.atan2(-q.nx, q.ny), st: 'fly', t: 0.5, v: 160, ph: 0, life: 60 }); }
          D.HORN.fx = 0; window.__hornAt = 2.2;
          return true; })()""")
        print('placed', ok)
        import os
        N = int(os.environ.get('FRAMES', '6')); DT = float(os.environ.get('DT', '0.35'))
        for k in range(N):
            url = await pg.evaluate("(() => { const D = window.__drift; for (const pd of D.road.pads) pd.aiDone = pd.cpDone = true; D.COP.cool = 99; D.advance(" + ("0" if k == 0 else str(DT)) + "); return document.getElementById('game').toDataURL('image/jpeg', 0.9); })()")
            open(f"{OUT}_{k:04d}.jpg", 'wb').write(base64.b64decode(url.split(',')[1]))
        print('ani', await pg.evaluate("JSON.stringify(window.__drift.ANI.list.map(m => [m.kind, m.st, Math.round(m.t * 10) / 10]))"), 'errors', errs)
        await b.close()
asyncio.run(main())
