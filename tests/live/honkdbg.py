import asyncio, json, sys
from playwright.async_api import async_playwright
SEED = sys.argv[1]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868})).new_page()
        await pg.add_init_script("{ let a = (" + SEED + " * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
        await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.evaluate("window.requestAnimationFrame = () => 0"); await pg.wait_for_timeout(100)
        out = await pg.evaluate("""(() => { const D = window.__drift, R = D.road, c = D.car; D.TEST.noTier = true; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.TRAF.n = 7;
          D.advance(2); const log = []; let watch = null, wt = 0;
          for (let t = 0; t < 80 * 10 && log.length < 70; t++) {
            for (const pd of R.pads) pd.aiDone = pd.cpDone = true; D.COP.cool = 99;
            D.advance(0.1);
            if (!watch) for (const tc of D.TRAF.cars) if (tc.live && tc.honkT > D.T - 0.15 && !tc.hwy) { watch = tc; wt = D.T; }
            if (watch) { const ps = D.playerRoad(), tc = watch;
              log.push([+(D.T - wt).toFixed(1), Math.round(c.speed), Math.round(D.tgtV), Math.round(ps.lat), Math.round(tc.s - ps.s), Math.round(tc.lat), Math.round(tc.goal), Math.round(tc.v), +(tc.giveT || 0).toFixed(1), D.DODGE.on ? [Math.round(Math.max(-999, D.DODGE.lo)), Math.round(Math.min(999, D.DODGE.hi)), D.DODGE.follow ? (D.DODGE.follow.tc === tc ? 'F:it' : 'F:other') : '-', Math.round(Math.min(9999, D.DODGE.vCap))] : 'off', Math.round(R.pts[c.hint].hw), +(R.pts[c.hint].k * 1000).toFixed(1)]);
              if (D.T - wt > 6 || !tc.live || !tc.ahead) watch = null; }
          }
          return log; })()""")
        for l in out: print(json.dumps(l))
        await b.close()
asyncio.run(main())
