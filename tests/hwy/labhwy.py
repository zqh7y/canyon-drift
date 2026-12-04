import asyncio, json, base64, io
from playwright.async_api import async_playwright
from PIL import Image
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:400]))
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text[:300]))
        await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
        await pg.goto("http://localhost:8765/index.html?seed=7")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        sa = await pg.evaluate("""(() => { const D = window.__drift, R = D.road; D.LAB.newsT = 0; D.ensure(-40000); const P = R.pts; for (let i = 0; i < R.fin; i++) if ((P[i].hwy || 0) > 0.5) return P[i].s; })()""")
        await pg.evaluate(f"""(() => {{
          const D = window.__drift, R = D.road, P = R.pts; let i = 0; while (i < R.fin - 1 && P[i].s < {sa} + 2000) i++;
          const p = P[i], c = D.car; c.x = p.x; c.y = p.y; c.a = p.a; c.vx = Math.sin(p.a) * 400; c.vy = -Math.cos(p.a) * 400; c.w = 0; c.hint = i; c.hold = false; c.orbit = null;
          D.cam.x = c.x; D.cam.y = c.y - 250;
        }})()""")
        await pg.evaluate("window.__drift.advance(3)")
        print('lab start', await pg.evaluate("(() => { const D = window.__drift; D.labStart(); return D.LAB.on; })()"))
        for k in range(8): await pg.evaluate("window.__drift.advance(1)")
        url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
        Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB').save("/tmp/phys/hwy/lab_hwy.png")
        print('lab', await pg.evaluate("(() => { const D = window.__drift; return [D.LAB.on, D.LAB.gen, D.LAB.pop ? D.LAB.pop.length : 0]; })()"))
        await pg.evaluate("window.__drift.labStop()")
        for k in range(5): await pg.evaluate("window.__drift.advance(1)")
        print('after', await pg.evaluate("(() => { const D = window.__drift; return [D.LAB.on, Math.round(D.car.speed), D.trafCars().length]; })()"))
        print('errors', errs)
        await b.close()
asyncio.run(main())
