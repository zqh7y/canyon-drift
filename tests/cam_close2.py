import asyncio, json
from playwright.async_api import async_playwright
from PIL import Image
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)
        pg = await ctx.new_page()
        await pg.goto("http://localhost:8765/index.html?seed=4")
        t = 0; out = None
        while t < 120:
            await pg.wait_for_timeout(100); t += 0.1
            st = await pg.evaluate("""(() => { const D = window.__drift; if (!D) return null; const c = D.car, h = c.hint, v = D.view, k = v[0] * D.cam.z;
              for (let i = h + 12; i < h + 40; i++) { const C = D.camAt(i); if (C) { const p = C.p, w = C.side < 0 ? p.wl : p.wr, x = p.x + p.nx * C.side * (w - 16.5) - p.tx * 9, y = p.y + p.ny * C.side * (w - 16.5) - p.ty * 9;
                return { sx: Math.round(v[2] / 2 + (x - v[4]) * k), sy: Math.round(v[3] / 2 + (y - v[5]) * k) }; } }
              return null; })()""")
            if st and 60 < st['sx'] < 352 and 120 < st['sy'] < 700:
                await pg.screenshot(path="/tmp/phys/cam_close.png"); out = st; break
        await b.close()
    if out:
        im = Image.open('/tmp/phys/cam_close.png'); x, y = out['sx'] * 2, out['sy'] * 2
        im.crop((x - 120, y - 120, x + 120, y + 120)).resize((480, 480), Image.LANCZOS).save('/tmp/phys/cam_close_zoom.png')
    print(out)
asyncio.run(main())
