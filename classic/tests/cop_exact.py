import asyncio, json, base64, io, sys
from playwright.async_api import async_playwright
from PIL import Image
SEED = sys.argv[1] if len(sys.argv) > 1 else '6'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        t = 0; n = 0
        while t < 220 and n < 2:
            await pg.wait_for_timeout(60); t += 0.06
            st = await pg.evaluate("""(() => { const D = window.__drift; if (!D) return null; const C = D.COP, car = D.car, v = D.view, k = v[0] * D.cam.z;
              for (const c of C.cars) { if (c.quit) continue; const d = Math.hypot(c.x - car.x, c.y - car.y), ph = (D.T * 2.1 + c.ph) % 1;
                if (d > 340 || !((ph < 0.16) || (ph >= 0.5 && ph < 0.66))) continue;
                const mx = (c.x + car.x) / 2, my = (c.y + car.y) / 2, sx = v[2] / 2 + (mx - v[4]) * k, sy = v[3] / 2 + (my - v[5]) * k;
                if (sx < 130 || sy < 160 || sx > v[2] - 130 || sy > v[3] - 160) continue;
                return { sx: Math.round(sx), sy: Math.round(sy), url: document.getElementById('game').toDataURL('image/png') }; }
              return null; })()""")
            if st:
                im = Image.open(io.BytesIO(base64.b64decode(st['url'].split(',')[1]))); x, y = st['sx'], st['sy']
                im.crop((x - 125, y - 150, x + 125, y + 150)).resize((500, 600), Image.LANCZOS).save(f'/tmp/phys/cop_exact_{n}.png'); n += 1
                await pg.wait_for_timeout(3000); t += 3
        info = await pg.evaluate('(() => { const D = window.__drift; return [Math.round(D.T), D.COP.stats, D.fps]; })()')
        print('captured', n, errs[:2], info)
        await b.close()
asyncio.run(main())
