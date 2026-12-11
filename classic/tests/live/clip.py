# a short clip of one moment: python3 clip.py SEG SEED OUTDIR   (SEG: bridge | honk | dirtcop | race)
import asyncio, base64, sys, os, json
from playwright.async_api import async_playwright
SEG, SEED, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
PRE = """const D = window.__drift, R = D.road, c = D.car; D.TEST.noTier = true; D.LAB.newsT = 0; D.LAB.cloudNews = false;
  const goTo = key => { const has = () => { for (let i = 0; i < R.fin; i++) { const p = R.pts[i]; if (R.pts[i].s - R.pts[0].s > 2500 && key(p)) return i; } return -1; };
    let i = -1; for (let k = 0; k < 80 && (i = has()) < 0; k++) D.ensure(D.car.y - 3000 * k);
    const i0 = i; while (i < R.fin - 1 && R.pts[i].s < R.pts[i0].s + 1500) i++;
    const p = R.pts[i]; c.x = p.x; c.y = p.y; c.a = p.a; c.vx = Math.sin(p.a) * 330; c.vy = -Math.cos(p.a) * 330; c.w = 0; c.hint = i; c.hold = false; c.orbit = null; D.cam.x = c.x; D.cam.y = c.y - 250; };"""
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
            if await pg.evaluate("!!(window.__drift && window.__drift.ready && window.__drift.rivalsIn >= 24)"): break
        await pg.evaluate("window.requestAnimationFrame = () => 0"); await pg.wait_for_timeout(100)
        dur = 7
        if SEG == 'bridge':
            await pg.evaluate("(() => { " + PRE + " goTo(p => p.hwy > 0.99); for (const pd of R.pads) pd.aiDone = pd.cpDone = true; D.advance(3); })()")
            dur = 8
        elif SEG == 'honk':
            t = await pg.evaluate("(() => { " + PRE + " for (let k = 0; k < 1500; k++) { for (const pd of R.pads) pd.aiDone = pd.cpDone = true; D.COP.cool = 99; const n = D.HORN.n; D.advance(0.1); if (D.HORN.n > n && (R.pts[c.hint].hwy || 0) < 0.05) return D.T; } return -1; })()")
            print('first honk at', t)
            await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
            for k in range(60):
                await pg.wait_for_timeout(500)
                if await pg.evaluate("!!(window.__drift && window.__drift.ready && window.__drift.rivalsIn >= 24)"): break
            await pg.evaluate("window.requestAnimationFrame = () => 0"); await pg.wait_for_timeout(100)
            await pg.evaluate("(([t]) => { " + PRE + " while (D.T < t - 2.2) { for (const pd of R.pads) pd.aiDone = pd.cpDone = true; D.COP.cool = 99; D.advance(0.1); } })", [t])
            dur = 7
        elif SEG == 'dirtcop':
            await pg.evaluate("(() => { " + PRE + " goTo(p => p.dirt > 0.99); for (const pd of R.pads) pd.aiDone = pd.cpDone = true; D.advance(1); D.COP.cool = 0; D.offence(); D.offence(); D.offence(); D.copSpawn('back'); D.advance(3.5); })()")
            dur = 7
        elif SEG == 'race':
            ok = await pg.evaluate("(() => { " + PRE + " D.SCORE.total = 60000; for (let k = 0; k < 6000 && D.CP.state !== 'wait'; k++) D.advance(1 / 15); if (D.CP.state !== 'wait') return false; D.advance(1.2); D.RACE.pick = 1; if (!D.raceStart()) return false; while (D.RACE.state !== 'count') D.advance(1 / 15); D.advance(1.6); return true; })()")
            print('race', ok); dur = 9
        n = int(dur * 30)
        for f in range(n):
            extra = "for (const pd of D.road.pads) pd.aiDone = pd.cpDone = true; D.COP.cool = 99;" if SEG in ('bridge', 'honk') else ""
            url = await pg.evaluate("(() => { const D = window.__drift; " + extra + " D.advance(1 / 30); return document.getElementById('game').toDataURL('image/jpeg', 0.9); })()")
            open(f"{OUT}/f{f:04d}.jpg", 'wb').write(base64.b64decode(url.split(',')[1]))
        print(SEG, 'frames', n, 'honks', await pg.evaluate("window.__drift.HORN.n"), 'errors', errs)
        await b.close()
asyncio.run(main())
