# a long run: at every lot race the first racer you can pay; any error, any stuck state
import asyncio, sys, json, time
from playwright.async_api import async_playwright
SEED, N = sys.argv[1], int(sys.argv[2])
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text[:200]))
        await pg.add_init_script("{ let a = (" + SEED + " * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
        await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.evaluate("window.__drift.TEST.hold = true; window.__drift.LAB.newsT = 0; window.__drift.SCORE.total = 20000")
        t0 = time.time()
        for r in range(N):
            st = await pg.evaluate("(() => { const D = window.__drift; for (let i = 0; i < 400; i++) { D.advance(0.25); if (D.CP.state === 'wait') return 'wait'; } return 'no lot ' + D.CP.why + ' ' + Math.round(D.playerRoad().s) + (D.COP.chase ? ' chase' : ''); })()")
            if st != 'wait': print(r, st); continue
            info = await pg.evaluate("(() => { const D = window.__drift; for (let i = 0; i < 60; i++) D.advance(1 / 60); const pd = D.CP.pd, k = pd.rv.findIndex(e => !e.gone && D.RIVALS[e.i].bet <= D.SCORE.total); D.RACE.pick = Math.max(0, k); const ok = D.raceStart(); return [ok, pd.rv.map(e => D.RIVALS[e.i].name + ' ' + D.RIVALS[e.i].bet), Math.round(D.SCORE.total)]; })()")
            if not info[0]:
                await pg.evaluate("window.__drift.cpGo()"); print(r, 'no race', info); continue
            res = await pg.evaluate("(() => { const D = window.__drift, t0 = D.T; for (let i = 0; i < 1600; i++) { D.advance(0.25); if (!D.RACE.state && !D.CP.state) break; } const R = D.RACE; return [Math.round(D.T - t0), R.win, R.wins, R.res, R.state, D.CP.state, Math.round(D.SCORE.total), D.ECON.rivalN, D.fps]; })()")
            print(r, info[1], 'cash before', info[2], '->', json.dumps(res))
        print('wall', round(time.time() - t0), 's', 'errors', errs[:5])
        await b.close()
asyncio.run(main())
