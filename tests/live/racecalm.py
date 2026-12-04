# a race from the first lot: how much traffic is about in the first seconds after the go? python3 racecalm.py SEED
import asyncio, json, sys
from playwright.async_api import async_playwright
SEED = sys.argv[1]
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
        await pg.evaluate("(() => { const D = window.__drift; D.TEST.noTier = true; D.LAB.newsT = 0; D.SCORE.total = 60000; })()")
        out = await pg.evaluate("""(() => { const D = window.__drift, log = [];
          for (let k = 0; k < 4000 && D.CP.state !== 'wait'; k++) D.advance(1 / 15);
          if (D.CP.state !== 'wait') return 'no lot';
          D.advance(1); if (!D.raceStart()) return 'no race';
          const vis = () => D.TRAF.cars.filter(t => t.live && !t.out).length;
          const near = () => { let m = 1e9; for (const t of D.TRAF.cars) if (t.live && !t.out) m = Math.min(m, Math.hypot(t.x - D.car.x, t.y - D.car.y)); return Math.round(m); };
          for (let k = 0; k < 400 && D.RACE.state !== 'launch'; k++) D.advance(1 / 15);
          log.push(['launch', D.RACE.state, vis(), near(), D.trafCars().filter(t => t.out).length]);
          for (let sec = 1; sec <= 16; sec++) { D.advance(1); log.push([sec, D.RACE.state, vis(), near(), Math.round(D.hwyAt(D.playerRoad().s) * 100) / 100]); }
          return log; })()""")
        print(json.dumps(out)); print('errors', errs)
        await b.close()
asyncio.run(main())
