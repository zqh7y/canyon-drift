import asyncio, json, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto("http://localhost:8765/index.html?seed=3")
        await pg.wait_for_timeout(9000)
        for k in range(6):
            r = await pg.evaluate("""(() => { const D = window.__drift, R = D.road, car = D.car, h = car.hint;
              const sCar = R.pts[h].s, sFin = R.pts[R.fin - 1].s, sLen = R.pts[R.pts.length - 1].s;
              const c = D.copSpawn('head'); const out = { sCar: Math.round(sCar), toFin: Math.round(sFin - sCar), toLen: Math.round(sLen - sCar), ok: !!c, st: c ? c.state : null };
              if (c) { c.quit = 'gone'; } return out; })()""")
            print(r); await pg.wait_for_timeout(1000)
        print(errs[:2])
        await b.close()
asyncio.run(main())
