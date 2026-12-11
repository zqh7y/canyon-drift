import asyncio, json, sys
from playwright.async_api import async_playwright
from PIL import Image
SEED = sys.argv[1] if len(sys.argv) > 1 else '3'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        shots = []; t = 0
        while t < 120 and len(shots) < 6:
            await pg.wait_for_timeout(500); t += 0.5
            st = await pg.evaluate("(() => { const D = window.__drift; if (!D) return null; const p = D.road.pts[D.car.hint] || {}; return { T: +D.T.toFixed(1), hb: +(p.hb || 0).toFixed(2), v: Math.round(D.car.speed) }; })()")
            if st and st['hb'] > 0.5 and (not shots or st['T'] - shots[-1][1]['T'] > 3):
                f = f"/tmp/phys/harb_{SEED}_{len(shots)}.png"; await pg.screenshot(path=f); shots.append([f, st])
        print(json.dumps({"errs": errs[:3], "shots": shots}))
        await b.close()
    ims = [Image.open(s[0]) for s in shots]
    if ims:
        sheet = Image.new('RGB', (412 * 3, 868 * 2))
        for k, im in enumerate(ims): sheet.paste(im, ((k % 3) * 412, (k // 3) * 868))
        sheet.resize((618, 868), Image.LANCZOS).save(f'/tmp/phys/harb_sheet_{SEED}.png')
asyncio.run(main())
