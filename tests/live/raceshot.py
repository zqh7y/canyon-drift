# the race corner at a phone size: python3 raceshot.py W H SEED RIVAL OUT
import asyncio, base64, sys
from playwright.async_api import async_playwright
W, H, SEED, RIV, OUT = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), sys.argv[5]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": W, "height": H}, device_scale_factor=3)).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.add_init_script("{ let a = (" + SEED + " * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
        await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready && window.__drift.rivalsIn >= 24)"): break
        await pg.evaluate("window.requestAnimationFrame = () => 0"); await pg.wait_for_timeout(100)
        ok = await pg.evaluate("""(([riv]) => { const D = window.__drift; D.TEST.noTier = true; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.ECON.rivalN = riv; D.SCORE.total = 5e7;
          for (let k = 0; k < 6000 && D.CP.state !== 'wait'; k++) D.advance(1 / 15);
          D.advance(1); D.RACE.pick = 0; if (!D.raceStart()) return false;
          for (let k = 0; k < 4000 && D.RACE.state !== 'go'; k++) D.advance(1 / 15);
          D.advance(6); return D.RACE.state; })""", [RIV])
        print('state', ok)
        for k in range(3):
            url = await pg.evaluate("(() => { window.__drift.advance(1.5); return document.getElementById('game').toDataURL('image/png'); })()")
            open(f"{OUT}_{k}.png", 'wb').write(base64.b64decode(url.split(',')[1]))
        print('errors', errs)
        await b.close()
asyncio.run(main())
