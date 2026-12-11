# a chase on the dirt: how fast the police go there, how far they slide, and do they keep to the road
# python3 copdirt.py SEED SECS "cfg"
import asyncio, json, sys
from playwright.async_api import async_playwright
SEED, SECS = sys.argv[1], int(sys.argv[2]); CFG = sys.argv[3] if len(sys.argv) > 3 else ''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.add_init_script("{ let a = (" + SEED + " * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
        await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.evaluate("window.requestAnimationFrame = () => 0"); await pg.wait_for_timeout(100)
        out = await pg.evaluate("""(([secs, cfg]) => { const D = window.__drift, R = D.road, c = D.car; D.TEST.noTier = true; D.LAB.newsT = 0; D.LAB.cloudNews = false; eval(cfg);
          // onto the dirt
          for (let k = 0; k < 60; k++) { D.ensure(D.car.y - 3000 * k); let f = false; for (let i = 0; i < R.fin; i++) if ((R.pts[i].dirt || 0) > 0.99 && (R.pts[i].s - R.pts[0].s) > 0) { f = true; break; } if (f) break; }
          let i = 0; while (i < R.fin - 1 && !((R.pts[i].dirt || 0) > 0.99)) i++; const i0 = i; while (i < R.fin - 1 && R.pts[i].s < R.pts[i0].s + 1200) i++;
          const p = R.pts[i]; c.x = p.x; c.y = p.y; c.a = p.a; c.vx = Math.sin(p.a) * 300; c.vy = -Math.cos(p.a) * 300; c.w = 0; c.hint = i; c.hold = false; c.orbit = null; D.cam.x = c.x; D.cam.y = c.y - 250;
          for (const pd of R.pads) pd.aiDone = pd.cpDone = true;
          D.advance(2); D.COP.cool = 0; D.offence(); D.offence(); D.offence();
          let n = 0, cv = 0, sl = 0, slMax = 0, off = 0, offMax = 0, me = 0, dirtN = 0;
          for (let t = 0; t < secs * 10; t++) {
            for (const pd of R.pads) pd.aiDone = pd.cpDone = true;
            if (!D.COP.chase) { D.COP.cool = 0; D.offence(); D.offence(); }
            D.advance(0.1); me += c.speed;
            for (const k of D.COP.cars) { if (k.dark || k.quit || k.state !== 'chase') continue; const q = R.pts[k.i]; if (!q || (q.dirt || 0) < 0.9) continue;
              n++; cv += k.v; sl += Math.abs(k.slide || 0); slMax = Math.max(slMax, Math.abs(k.slide || 0));
              const ex = Math.abs(k.lat) + k.W / 2 - q.hw; if (ex > 2) off++; offMax = Math.max(offMax, ex); }
            if ((R.pts[c.hint].dirt || 0) > 0.9) dirtN++;
          }
          return { n, copV: Math.round(cv / Math.max(1, n)), meV: Math.round(me / (secs * 10)), slideAvg: +(sl / Math.max(1, n)).toFixed(3), slideMax: +slMax.toFixed(2), off, offMax: Math.round(offMax), dirtShare: +(dirtN / (secs * 10)).toFixed(2), busted: D.COP.stats.busted, escaped: D.COP.stats.escaped, chases: D.COP.stats.chases };
        })""", [SECS, CFG])
        print(json.dumps(out)); print('errors', errs)
        await b.close()
asyncio.run(main())
