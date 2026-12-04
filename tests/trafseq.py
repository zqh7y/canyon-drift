# a close look at one traffic car over a couple of seconds (does it drive like a car?)
import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)).new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto("http://localhost:8765/index.html?seed=" + sys.argv[1])
        await pg.wait_for_function("window.__drift !== undefined", timeout=30000)
        await pg.wait_for_timeout(2000)
        # wait until a traffic car is on screen and near-ish
        for step in range(500):
            await pg.evaluate("window.__drift.advance(0.2)")
            d = await pg.evaluate("Math.min(...window.__drift.TRAF.cars.filter(c => c.live).map(c => Math.hypot(c.x - window.__drift.car.x, c.y - window.__drift.car.y)), 1e9)")
            if d < 420: break
        frames = []
        for k in range(8):
            await pg.evaluate("window.__drift.advance(0.12)")
            await pg.wait_for_timeout(60)
            box = await pg.evaluate("""(() => { const D = window.__drift, [Z, PX, SW, SH, LX, LY] = D.view; const k0 = Z * D.cam.z;
              const c = D.TRAF.cars.filter(c => c.live).sort((a, b) => Math.hypot(a.x - D.car.x, a.y - D.car.y) - Math.hypot(b.x - D.car.x, b.y - D.car.y))[0];
              return [(SW / 2 + (c.x - LX) * k0) / PX, (SH / 2 + (c.y - LY) * k0) / PX, c.state, Math.round(c.v), +c.steer.toFixed(2), c.blink, c.hazard > 0]; })()""")
            f = f'/tmp/phys/seq_{k}.png'
            await pg.screenshot(path=f, clip={"x": max(0, box[0] - 110), "y": max(0, box[1] - 110), "width": 220, "height": 220})
            print(k, box[2:])
        print('errors', errs[:2])
        await b.close()
asyncio.run(main())
