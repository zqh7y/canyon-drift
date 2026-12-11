# follow the traffic: screenshots whenever a traffic car is near the player, to see how they drive
import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)).new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto(f"http://localhost:8765/index.html?seed={seed}")
        await pg.wait_for_function("window.__drift !== undefined", timeout=30000)
        await pg.wait_for_timeout(2500)
        n = 0
        for step in range(400):
            await pg.evaluate("window.__drift.advance(0.25)")
            near = await pg.evaluate("""(() => { const D = window.__drift; let best = 1e9, st = '';
              for (const c of D.TRAF.cars) if (c.live) { const d = Math.hypot(c.x - D.car.x, c.y - D.car.y); if (d < best) { best = d; st = c.state + (c.blink ? ' blink' : '') + (c.hazard > 0 ? ' hazard' : ''); } }
              return [best, st]; })()""")
            if near[0] < 260 or (n < 2 and near[0] < 600 and step > 30):
                await pg.wait_for_timeout(150)
                await pg.screenshot(path=f'/tmp/phys/traf_{n}.png'); print(step, round(near[0]), near[1]); n += 1
                if n >= 6: break
                await pg.evaluate("window.__drift.advance(0.6)")
        print('errors', errs[:3])
        await b.close()
asyncio.run(main())
