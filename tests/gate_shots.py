import asyncio, json, sys
from playwright.async_api import async_playwright
from PIL import Image
SEED = sys.argv[1] if len(sys.argv) > 1 else '3'
N = int(sys.argv[2]) if len(sys.argv) > 2 else 6
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        shots = []; t = 0
        while t < 150 and len(shots) < N:
            await pg.wait_for_timeout(250); t += 0.25
            st = await pg.evaluate("""(() => { const D = window.__drift; if (!D) return null; const h = D.car.hint; let g = -1;
              for (let i = h + 4; i < h + 30; i++) if (D.toriiAt(i)) { g = i - h; break; }
              const p = D.road.pts[h] || {}; return { T: +D.T.toFixed(1), sk: +(p.sk || 0).toFixed(2), gate: g, v: Math.round(D.car.speed) }; })()""")
            if st and st['gate'] > 0 and (not shots or st['T'] - shots[-1][1]['T'] > 2.0):
                f = f"/tmp/phys/gate_{SEED}_{len(shots)}.png"; await pg.screenshot(path=f); shots.append([f, st])
        print(json.dumps({"errs": errs[:3], "shots": shots}))
        await b.close()
    ims = [Image.open(s[0]) for s in shots]
    if ims:
        sheet = Image.new('RGB', (412 * 3, 868 * 2))
        for k, im in enumerate(ims[:6]): sheet.paste(im, ((k % 3) * 412, (k // 3) * 868))
        sheet.resize((618, 868), Image.LANCZOS).save(f'/tmp/phys/gate_sheet_{SEED}.png')
asyncio.run(main())
