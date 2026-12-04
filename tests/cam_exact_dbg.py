import asyncio, json, base64, io, sys
from playwright.async_api import async_playwright
from PIL import Image
SEED = sys.argv[1] if len(sys.argv) > 1 else '4'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)
        pg = await ctx.new_page()
        await pg.goto(f"http://localhost:8765/dbg_cam.html?seed={SEED}")
        t = 0; n = 0
        while t < 150 and n < 3:
            await pg.wait_for_timeout(100); t += 0.1
            st = await pg.evaluate("""(() => { const D = window.__drift; if (!D) return null; const c = D.car, h = c.hint, v = D.view, k = v[0] * D.cam.z;
              for (let i = h - 10; i < h + 60; i++) { const C = D.camAt(i); if (C) { const p = C.p, w = C.side < 0 ? p.wl : p.wr, x = p.x + p.nx * C.side * (w - 8), y = p.y + p.ny * C.side * (w - 8);
                const sx = v[2] / 2 + (x - v[4]) * k, sy = v[3] / 2 + (y - v[5]) * k;
                if (sx < 140 || sy < 140 || sx > v[2] - 140 || sy > v[3] - 140) return null;
                return { sx: Math.round(sx), sy: Math.round(sy), url: document.getElementById('game').toDataURL('image/png') }; } }
              return null; })()""")
            if st:
                im = Image.open(io.BytesIO(base64.b64decode(st['url'].split(',')[1]))); x, y = st['sx'], st['sy']
                im.crop((x - 130, y - 130, x + 130, y + 130)).resize((520, 520), Image.LANCZOS).save(f'/tmp/phys/cam_exact_{n}.png'); n += 1
                await pg.wait_for_timeout(2500); t += 2.5
        print('captured', n)
        await b.close()
asyncio.run(main())
