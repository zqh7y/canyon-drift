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
        shots = []; t = 0; was = False
        while t < 200 and len(shots) < 3:
            await pg.wait_for_timeout(250); t += 0.25
            st = await pg.evaluate("""(() => { const D = window.__drift; if (!D) return null; const h = D.car.hint, P = D.road.pts;
              let ahead = 0; for (let i = h; i < h + 120 && i < P.length; i++) if (P[i].sk !== undefined && P[i].sk < 0.5) { ahead = i - h; break; }
              const p = P[h] || {}; return { T: +D.T.toFixed(1), sk: +(p.sk || 0).toFixed(2), ahead }; })()""")
            if not st: continue
            if st['sk'] > 0.9: was = True
            if was and st['ahead'] > 0 and st['ahead'] < 100 and (not shots or st['T'] - shots[-1][1]['T'] > 1.5):
                f = f"/tmp/phys/exit_{SEED}_{len(shots)}.png"; await pg.screenshot(path=f); shots.append([f, st])
        print(json.dumps({"errs": errs[:3], "shots": shots}))
        await b.close()
    ims = [Image.open(s[0]) for s in shots]
    if ims:
        sheet = Image.new('RGB', (412 * len(ims), 868))
        for k, im in enumerate(ims): sheet.paste(im, (k * 412, 0))
        sheet.save(f'/tmp/phys/exit_sheet_{SEED}.png')
asyncio.run(main())
