import asyncio, json, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)).new_page()
        await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
        await pg.goto("http://localhost:8765/index.html?seed=7")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.evaluate("window.requestAnimationFrame = () => 0"); await pg.wait_for_timeout(100)
        r = await pg.evaluate("""(() => { const D = window.__drift, R = D.road; for (let k = 0; k < 40; k++) D.ensure(D.car.y - 3000 * k);
          const P = R.pts, ks = []; for (let i = 0; i < R.fin; i++) if ((P[i].hwy || 0) > 0.95) ks.push(Math.abs(P[i].k || 0));
          ks.sort((a, b) => a - b); const q = f => ks[Math.floor(f * (ks.length - 1))];
          return { n: ks.length, p50: q(0.5), p90: q(0.9), max: q(1), vAtP90: Math.sqrt(0.8 * 420 / q(0.9)), vAtMax: Math.sqrt(0.8 * 420 / q(1)) }; })()""")
        print(json.dumps(r))
        await b.close()
asyncio.run(main())
