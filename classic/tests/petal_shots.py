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
        while t < 150 and len(shots) < 6:
            await pg.wait_for_timeout(200); t += 0.2
            st = await pg.evaluate("""(() => { const D = window.__drift; if (!D) return null; const c = D.car, v = D.view, k = v[0] * D.cam.z;
              const p = D.road.pts[c.hint] || {};
              return { T: +D.T.toFixed(1), sk: +(p.sk || 0).toFixed(2), slip: +Math.abs(c.slip).toFixed(2), v: Math.round(c.speed), kick: D.PET.kick.length, air: D.PET.air.length,
                sx: Math.round(v[2] / 2 + (c.x - v[4]) * k), sy: Math.round(v[3] / 2 + (c.y - v[5]) * k) }; })()""")
            if st and st['sk'] > 0.9 and st['slip'] > 0.3 and st['kick'] > 25 and (not shots or st['T'] - shots[-1][1]['T'] > 2.0):
                f = f"/tmp/phys/pet_{SEED}_{len(shots)}.png"; await pg.screenshot(path=f); shots.append([f, st])
        print(json.dumps({"errs": errs[:3], "shots": shots}))
        await b.close()
    crops = []
    for f, st in shots:
        im = Image.open(f); x, y = st['sx'], st['sy']
        crops.append(im.crop((max(0, x - 130), max(0, y - 150), max(0, x - 130) + 260, max(0, y - 150) + 300)).resize((390, 450), Image.LANCZOS))
    if crops:
        sheet = Image.new('RGB', (390 * 3, 450 * 2))
        for k, c in enumerate(crops[:6]): sheet.paste(c, ((k % 3) * 390, (k // 3) * 450))
        sheet.save(f'/tmp/phys/pet_sheet_{SEED}.png')
asyncio.run(main())
