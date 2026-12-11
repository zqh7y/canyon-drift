# a rally jump in the real page: the ramp coming up, the car in the air, the landing
import asyncio, json, base64, io, sys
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
        await pg.wait_for_timeout(8000)
        # fast-forward to a stretch with a jump a little way ahead
        for k in range(80):
            st = await pg.evaluate("""(() => { const D = window.__drift, R = D.road, car = D.car, p = R.pts[car.hint];
              const j = R.jumps.find(j => j.s > p.s + 700); return { s: Math.round(p.s), to: j ? Math.round(j.s - p.s) : null, T: D.T }; })()""")
            if st['to'] is not None and st['to'] < 1500: break
            await pg.evaluate("(() => window.__drift.advance(2))()")
        print('ff', st)
        shots = []; t = 0; got = set()
        while t < 25 and len(got) < 4:
            await pg.wait_for_timeout(40); t += 0.04
            st = await pg.evaluate("""(() => { const D = window.__drift, R = D.road, car = D.car, p = R.pts[car.hint];
              const j = R.jumps.find(j => j.s > p.s - 900); const air = car.air ? +(car.air.t / car.air.T).toFixed(2) : -1;
              return { to: j ? Math.round(j.s - p.s) : null, air, v: Math.round(car.speed) }; })()""")
            kind = None
            if st['to'] is not None and 300 < st['to'] < 380 and 'ramp' not in got: kind = 'ramp'
            elif 0.4 < st['air'] < 0.6 and 'air' not in got: kind = 'air'
            elif 0.15 < st['air'] < 0.3 and 'takeoff' not in got: kind = 'takeoff'
            elif st['air'] < 0 and st['to'] is not None and -160 < st['to'] < -60 and 'air' in got and 'land' not in got: kind = 'land'
            if kind:
                got.add(kind)
                url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
                im = Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))); f = f'/tmp/phys/jump_{SEED}_{len(shots)}_{kind}.png'; im.save(f); shots.append([f, st])
        print(json.dumps({"errs": errs[:3], "shots": shots}))
        await b.close()
asyncio.run(main())
