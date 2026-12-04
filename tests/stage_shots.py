import asyncio, json, sys
from playwright.async_api import async_playwright
SEED = sys.argv[1] if len(sys.argv) > 1 else '3'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        shots = []; t = 0
        while t < 90 and len(shots) < 4:
            await pg.wait_for_timeout(500); t += 0.5
            st = await pg.evaluate("(() => { const D = window.__drift; return D ? { T: +D.T.toFixed(1), dirt: +(D.car.dirt || 0).toFixed(2), v: Math.round(D.car.speed), slip: Math.round(D.car.slip * 57.3) } : null; })()")
            if st and st['dirt'] > 0.5 and (not shots or st['T'] - shots[-1][1]['T'] > (0.5 if len(shots) < 2 else 3)):
                f = f"/tmp/phys/stage_{SEED}_{len(shots)}.png"; await pg.screenshot(path=f); shots.append([f, st])
        print(json.dumps({"errs": errs[:3], "shots": shots}))
        await b.close()
asyncio.run(main())
