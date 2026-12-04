import asyncio, json, sys
from playwright.async_api import async_playwright
from PIL import Image
SEED = sys.argv[1] if len(sys.argv) > 1 else '4'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        shots = []; t = 0; got = set()
        while t < 200 and len(shots) < 6:
            await pg.wait_for_timeout(150); t += 0.15
            st = await pg.evaluate("""(() => { const D = window.__drift; if (!D) return null; const C = D.COP, c = D.car;
              let near = 1e9; for (const k of C.cars) if (!k.quit) near = Math.min(near, Math.hypot(k.x - c.x, k.y - c.y));
              return { T: +D.T.toFixed(1), flash: +C.flash.toFixed(2), chase: C.chase, near: Math.round(near), meter: +C.meter.toFixed(2), res: C.resT > 2.2 ? C.res : '', cars: C.cars.length }; })()""")
            if not st: continue
            kind = None
            if st['flash'] > 0.75 and 'flash' not in got: kind = 'flash'
            elif st['chase'] and st['near'] < 260 and ('close' not in got or (len([s for s in shots if s[2] == 'close']) < 3 and st['T'] - shots[-1][1]['T'] > 2.5)): kind = 'close'
            elif st['res'] and st['res'] not in got: kind = st['res']
            if kind:
                f = f"/tmp/phys/cop_{SEED}_{len(shots)}.png"; await pg.screenshot(path=f); shots.append([f, st, kind]); got.add(kind)
        print(json.dumps({"errs": errs[:3], "shots": shots}))
        await b.close()
    ims = [Image.open(s[0]) for s in shots]
    if ims:
        sheet = Image.new('RGB', (412 * 3, 868 * 2))
        for k, im in enumerate(ims[:6]): sheet.paste(im, ((k % 3) * 412, (k // 3) * 868))
        sheet.resize((618, 868), Image.LANCZOS).save(f'/tmp/phys/cop_sheet_{SEED}.png')
asyncio.run(main())
