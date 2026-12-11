# the city in the real page: fast-forward until the car is downtown, then a few frames
import asyncio, json, base64, io, sys
from playwright.async_api import async_playwright
from PIL import Image
SEED = sys.argv[1] if len(sys.argv) > 1 else '7'
N = int(sys.argv[2]) if len(sys.argv) > 2 else 3
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:400]))
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        await pg.wait_for_timeout(8000)
        for k in range(150):
            st = await pg.evaluate("""(() => { const D = window.__drift, p = D.road.pts[D.car.hint]; return { city: +(p.city || 0).toFixed(2), s: Math.round(p.s), T: Math.round(D.T) }; })()""")
            if st['city'] > 0.9: break
            await pg.evaluate("(() => window.__drift.advance(2))()")
        print('ff', st, errs[:2])
        await pg.evaluate("(() => window.__drift.advance(1.5))()")
        shots = []
        for k in range(N):
            await pg.wait_for_timeout(2600)
            url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
            f = f'/tmp/phys/city_{SEED}_{k}.png'; Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).save(f); shots.append(f)
        info = await pg.evaluate("(() => { const D = window.__drift; return [Math.round(D.T), D.fps, D.bakes, D.trafCars().length]; })()")
        print(json.dumps({"errs": errs[:3], "info": info, "shots": shots}))
        await b.close()
asyncio.run(main())
