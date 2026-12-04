# a race against one racer (by index), from the first lot: who's over each line first and by how long.
# python3 racegap.py SEED RIVAL "cfg"
import asyncio, json, sys
from playwright.async_api import async_playwright
SEED, RIV = sys.argv[1], int(sys.argv[2]); CFG = sys.argv[3] if len(sys.argv) > 3 else ''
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
            if await pg.evaluate("!!(window.__drift && window.__drift.ready && window.__drift.rivalsIn >= 24)"): break
        await pg.evaluate("window.requestAnimationFrame = () => 0"); await pg.wait_for_timeout(100)
        out = await pg.evaluate("""(([riv, cfg]) => { const D = window.__drift; D.TEST.noTier = true; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.ECON.rivalN = riv; D.SCORE.total = 5e7; eval(cfg);
          for (let k = 0; k < 6000 && D.CP.state !== 'wait'; k++) D.advance(1 / 15);
          if (D.CP.state !== 'wait') return 'no lot';
          D.advance(1); D.RACE.pick = 0; if (!D.raceStart()) return 'no race';
          const R = D.RACE, log = [];
          for (let k = 0; k < 4000 && R.state && R.state !== 'done'; k++) {
            D.advance(1 / 15);
            const f = R.done - 1;
            if (f >= 0 && log.length === f) { const a = R.cross[0][f], b = R.cross[1][f]; log.push([R.res[f], a !== undefined && b !== undefined ? +(b - a).toFixed(2) : a !== undefined ? 'opp>' + 0 : 'me late']); }
          }
          // how far behind the other was when the area was decided: keep stepping a little to see the second crossing
          for (let k = 0; k < 150; k++) D.advance(1 / 15);
          const gaps = R.cross[0].map((a, f) => R.cross[1][f] !== undefined && a !== undefined ? +(R.cross[1][f] - a).toFixed(2) : null);
          return { name: D.RIVALS[R.i].name, skill: D.RIVALS[R.i].skill, res: R.res, wins: R.wins, gaps, hits: R.opp ? [R.opp.hits, R.opp.big] : null };
        })""", [RIV, CFG])
        print(json.dumps(out)); print('errors', errs)
        await b.close()
asyncio.run(main())
