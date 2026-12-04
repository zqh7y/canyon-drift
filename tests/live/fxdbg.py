# stills of the living night: python3 fxshots.py SEED OUT [where: tar|dirt|sak|hwy] [secs]
import asyncio, base64, sys
from playwright.async_api import async_playwright
SEED, OUT, WHERE = sys.argv[1], sys.argv[2], sys.argv[3]; SECS = float(sys.argv[4]) if len(sys.argv) > 4 else 6
KEY = {'tar': "(p.stage||0) === 0 && !(p.dirt > 0.1) && !(p.hwy > 0.1) && !(p.sk > 0.1)", 'dirt': "p.dirt > 0.99", 'sak': "p.sk > 0.99", 'hwy': "p.hwy > 0.99"}[WHERE]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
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
          const p = R.pts[i]; c.x = p.x; c.y = p.y; c.a = p.a; c.vx = Math.sin(p.a) * 300; c.vy = -Math.cos(p.a) * 300; c.w = 0; c.hint = i; c.hold = false; c.orbit = null; D.cam.x = c.x; D.cam.y = c.y - 250;
          for (const pd of R.pads) pd.aiDone = pd.cpDone = true; return true; })()""")
        print('placed', ok)
        for k in range(int(SECS * 4)):
            await pg.evaluate("(() => { const D = window.__drift; for (const pd of D.road.pads) pd.aiDone = pd.cpDone = true; D.COP.cool = 99; D.advance(0.25); })()")
            if True: print(await pg.evaluate("(() => { const D = window.__drift, F = D.FX; const sp = F.sparks[0], sc = sp ? D.toScreen(sp.x, sp.y).map(Math.round) : null, sh = F.shells[0], ss = sh ? D.toScreen(sh.x, sh.y).map(Math.round) : null; return JSON.stringify([F.shells.length, F.sparks.length, sc, ss, D.toScreen(D.car.x, D.car.y).map(Math.round)]); })()"))
            if k in (12, 13, 14, 15, 16, 17, 18, 19, 20):
                url = await pg.evaluate("document.getElementById('game').toDataURL('image/jpeg', 0.85)")
                open(f"{OUT}_k{k}.jpg", 'wb').write(base64.b64decode(url.split(',')[1]))
            if False:
                url = await pg.evaluate("document.getElementById('game').toDataURL('image/jpeg', 0.85)")
                open(f"{OUT}_{k // 4}.jpg", 'wb').write(base64.b64decode(url.split(',')[1]))
        print("done", errs)
        await b.close()
asyncio.run(main())
