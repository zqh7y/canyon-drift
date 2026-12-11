# each car, in the dark and under a lamp: is it easy to see?
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)).new_page()
        await pg.goto("http://localhost:8765/index.html?seed=3")
        await pg.wait_for_function("window.__drift !== undefined", timeout=30000)
        await pg.wait_for_timeout(2500)
        shots = []
        for c in range(3):
            # step until the car is in the dark, then until it is under a lamp
            for want in ['dark', 'lit']:
                for _ in range(200):
                    await pg.evaluate("window.__drift.advance(0.1)")
                    L = await pg.evaluate("(() => { const D = window.__drift, ch = D.chunks.get(Math.floor(D.car.x / 512) * 1048576 + Math.floor(D.car.y / 512)); if (!ch || !ch.lamps) return -1; let I = 0; for (const L of ch.lamps) { const d = Math.hypot(D.car.x - L.lx, D.car.y - L.ly) / L.r; if (d < 1) I += L.k * (d < 0.35 ? 0.95 - d / 0.35 * 0.4 : d < 0.7 ? 0.55 - (d - 0.35) / 0.35 * 0.39 : 0.16 * (1 - d) / 0.3); } return I; })()")
                    if (want == 'dark' and 0 <= L < 0.03) or (want == 'lit' and L > 0.7): break
                await pg.wait_for_timeout(300)
                f = f'/tmp/phys/car_{c}_{want}.png'
                await pg.screenshot(path=f); shots.append(f)
            await pg.evaluate("window.__drift.nextCar()")
        await b.close()
asyncio.run(main())
