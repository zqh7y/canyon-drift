# race chosen racers, one per lot (the lot's first racer swapped for the one under test): who wins
import asyncio, sys, json
from playwright.async_api import async_playwright
SEED, LIST = sys.argv[1], [int(x) for x in sys.argv[2].split(',')]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.add_init_script("{ let a = (" + SEED + " * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
        await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.evaluate("window.__drift.TEST.hold = true; window.__drift.LAB.newsT = 0; window.__drift.SCORE.total = 1e9")
        tally = {}
        for ri in LIST:
            st = await pg.evaluate("(() => { const D = window.__drift; for (let i = 0; i < 6000; i++) { D.advance(1 / 60); if (D.CP.state === 'wait') return 'wait'; } return 'no lot'; })()")
            if st != 'wait': print('no lot'); continue
            ok = await pg.evaluate(f"(() => {{ const D = window.__drift; for (let i = 0; i < 60; i++) D.advance(1 / 60); D.CP.pd.rv[0].i = {ri}; D.RACE.pick = 0; return D.raceStart(); }})()")
            res = await pg.evaluate("(() => { const D = window.__drift; for (let i = 0; i < 9000; i++) { D.advance(1 / 60); if (!D.RACE.state && !D.CP.state) break; } const R = D.RACE; return [R.win, R.wins, R.sMe.pts.map(Math.round), R.sOp.pts.map(Math.round)]; })()")
            me, op = sum(res[2]), sum(res[3])
            print(ri + 1, await pg.evaluate(f"window.__drift.RIVALS[{ri}].name"), ok, 'win' if res[0] == 0 else 'lose' if res[0] == 1 else 'draw', res[1], 'pts me', me, 'them', op, 'ratio', round(op / max(me, 1), 2))
        print('errors', errs[:3])
        await b.close()
asyncio.run(main())
