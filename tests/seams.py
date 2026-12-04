# chunk borders on screen: is the picture continuous across them? (column/row jump vs its neighbours)
import asyncio, sys
from playwright.async_api import async_playwright
JS = """() => {
  const D = window.__drift, [ZOOM, PX, SW, SH, LCAMX, LCAMY] = D.view, k0 = ZOOM * D.cam.z, LCX = SW >> 1, LCY = SH >> 1;
  const cv = document.querySelector('canvas'), g = cv.getContext('2d'), im = g.getImageData(0, 0, SW, SH).data;
  const px = (x, y) => { const o = (y * SW + x) * 4; return im[o] + im[o + 1] + im[o + 2]; };
  const out = [];
  const colDiff = (x) => { let s = 0; for (let y = 30; y < SH - 30; y++) s += Math.abs(px(x, y) - px(x - 1, y)); return s / (SH - 60); };
  const rowDiff = (y) => { let s = 0; for (let x = 10; x < SW - 10; x++) s += Math.abs(px(x, y) - px(x, y - 1)); return s / (SW - 20); };
  for (let n = Math.ceil((LCAMX - LCX / k0) / 512); ; n++) {
    const x = Math.round(LCX + (n * 512 - LCAMX) * k0); if (x >= SW - 3) break; if (x < 3) continue;
    out.push(['col', x, +colDiff(x).toFixed(1), +((colDiff(x - 2) + colDiff(x + 2)) / 2).toFixed(1)]);
  }
  for (let n = Math.ceil((LCAMY - LCY / k0) / 512); ; n++) {
    const y = Math.round(LCY + (n * 512 - LCAMY) * k0); if (y >= SH - 3) break; if (y < 3) continue;
    out.push(['row', y, +rowDiff(y).toFixed(1), +((rowDiff(y - 2) + rowDiff(y + 2)) / 2).toFixed(1)]);
  }
  return out;
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)).new_page()
        await pg.goto("http://localhost:8765/index.html?seed=5")
        await pg.wait_for_function("window.__drift !== undefined", timeout=30000)
        await pg.wait_for_timeout(2500)
        for k in range(6):
            await pg.evaluate("window.__drift.advance(3)"); await pg.wait_for_timeout(500)
            print(await pg.evaluate(JS))
        await b.close()
asyncio.run(main())
