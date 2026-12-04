# the new always-drift AI in a real browser: no errors, how much of the time it's sideways, a few frames
import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text[:200]))
        await pg.goto("http://localhost:8765/index.html?seed=3")
        await pg.wait_for_timeout(3000)
        await pg.mouse.click(206, 600); await pg.wait_for_timeout(300)
        shots = []; log = []
        for k in range(80):
            await pg.wait_for_timeout(350)
            st = await pg.evaluate("(() => { const D = window.__drift; if (!D) return null; const c = D.car, P = D.road.pts, i = c.hint || 0; let k = 0, n = 0; for (let j = i - 4; j <= i + 8; j++) if (P[j]) { k += P[j].ks || 0; n++; } k = Math.abs(k / Math.max(1, n)); return { t: +D.T.toFixed(1), v: Math.round(c.speed), slip: Math.round(c.slip * 57.3), hold: c.hold ? c.dir : 0, mj: k < 0.0006 ? 1 : 0, k: +(k * 1e4).toFixed(1) }; })()")
            if st and st['mj'] and len(shots) < 3 and abs(st['slip']) > 15:
                f = f"/tmp/phys/always_{len(shots)}.png"; await pg.screenshot(path=f); shots.append([f, st])
            log.append(st)
        side = [x for x in log if x and x['mj']]
        print(json.dumps({"errs": errs[:5], "samples": len(log), "straightSamples": len(side), "straightSideways": sum(1 for x in side if abs(x['slip']) > 11 and x['v'] > 110), "straightHold": sum(1 for x in side if x['hold']), "shots": shots, "log": log[:30]}))
        await b.close()
asyncio.run(main())
