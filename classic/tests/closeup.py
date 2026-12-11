# close-up frames of the car mid-drift (rendered), to judge the look
import asyncio, sys
from playwright.async_api import async_playwright
from PIL import Image
POS = """(() => { const D = window.__drift, c = D.car, v = D.view, cv = document.querySelector('canvas'), r = cv.getBoundingClientRect();
  return [r.left + (v[2] / 2 + (c.x - v[4]) * v[0]) / v[1], r.top + (v[3] / 2 + (c.y - v[5]) * v[0]) / v[1]]; })()"""
async def main():
    seed, out = int(sys.argv[1]), sys.argv[2]
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=3, is_mobile=True, has_touch=True)).new_page()
        await pg.goto(f"http://localhost:8765/index.html?seed={seed}")
        await pg.wait_for_function("window.__drift !== undefined", timeout=20000)
        await pg.evaluate("window.__drift.advance(3)")
        for _ in range(300):
            if await pg.evaluate("Math.abs(window.__drift.car.slip) > 0.6 && window.__drift.car.speed > 150"): break
            await pg.evaluate("window.__drift.advance(0.05)")
        tiles = []
        for k in range(8):
            await pg.evaluate("window.__drift.advance(0.12)")
            x, y = await pg.evaluate(POS)
            await pg.screenshot(path='/tmp/f.png')
            im = Image.open('/tmp/f.png'); cx, cy = int(x * 3), int(y * 3)
            tiles.append(im.crop((cx - 170, cy - 170, cx + 170, cy + 170)))
        sheet = Image.new('RGB', (4 * 350, 2 * 350))
        for k, t in enumerate(tiles): sheet.paste(t, ((k % 4) * 350, (k // 4) * 350))
        sheet.save(out)
        await b.close()
asyncio.run(main())
