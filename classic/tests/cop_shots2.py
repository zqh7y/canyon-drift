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
        shots = []; t = 0; got = {}
        while t < 240 and len(shots) < 6:
            await pg.wait_for_timeout(150); t += 0.15
            st = await pg.evaluate("""(() => { const D = window.__drift; if (!D) return null; const C = D.COP, c = D.car, h = c.hint;
              let cam = -1; for (let i = h + 20; i < h + 70; i++) if (D.camAt(i)) { cam = i - h; break; }
              let near = 1e9; for (const k of C.cars) if (!k.quit) near = Math.min(near, Math.hypot(k.x - c.x, k.y - c.y));
              return { T: +D.T.toFixed(1), cam, chase: C.chase, near: Math.round(near), res: C.resT > 2.3 ? C.res : '', meter: +C.meter.toFixed(2) }; })()""")
            if not st: continue
            kind = None
            if st['cam'] > 0 and got.get('cam', 0) < 1: kind = 'cam'
            elif st['res'] == 'BUSTED' and got.get('BUSTED', 0) < 1: kind = 'BUSTED'
            elif st['chase'] and st['near'] < 200 and st['meter'] < -0.3 and got.get('tail', 0) < 2: kind = 'tail'
            if kind:
                f = f"/tmp/phys/cop2_{SEED}_{len(shots)}.png"; await pg.screenshot(path=f); shots.append([f, st, kind]); got[kind] = got.get(kind, 0) + 1
                await pg.wait_for_timeout(1500); t += 1.5
        print(json.dumps({"errs": errs[:3], "shots": shots}))
        await b.close()
asyncio.run(main())
