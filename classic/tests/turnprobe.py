# a police U-turn, followed numerically: where it is, which way it points (relative to the road and to you)
import asyncio, json, sys, math
from playwright.async_api import async_playwright
SEED = sys.argv[1]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868})).new_page()
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.evaluate("window.__drift.TEST.hold = true")
        step = "(n => { const D = window.__drift; for (let i = 0; i < n; i++) D.advance(1 / 60); })"
        await pg.evaluate(step + "(240)")
        await pg.evaluate("(() => { const D = window.__drift; D.offence(); D.COP.spawnT = 99; })()")
        for k in range(40):
            if await pg.evaluate("(() => !!window.__drift.copSpawn('head'))()"): break
            await pg.evaluate(step + "(20)")
        for k in range(1500):
            if await pg.evaluate("window.__drift.COP.cars.some(c => c.state === 'turn')"): break
            await pg.evaluate(step + "(1)")
        rows = []
        for k in range(70):
            r = await pg.evaluate("""(() => { const D = window.__drift, c = D.COP.cars.find(c => c.state === 'turn' || c.state === 'chase');
              if (!c) return null; const hx = Math.sin(c.a), hy = -Math.cos(c.a), px = D.car.x - c.x, py = D.car.y - c.y, d = Math.hypot(px, py);
              return [+D.T.toFixed(2), c.state, Math.round(c.s), Math.round(c.lat), c.dir, +((hx * px + hy * py) / d).toFixed(2), Math.round(c.v), Math.round(d)]; })()""")
            rows.append(r)
            await pg.evaluate(step + "(2)")
        for r in rows[::3]: print(r)
        await b.close()
asyncio.run(main())
