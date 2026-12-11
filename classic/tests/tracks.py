# the wet tracks and wet spots: your car through a puddle, then a close look behind it
import asyncio, base64, io, json, sys
from playwright.async_api import async_playwright
from PIL import Image
SEED = sys.argv[1]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)).new_page()
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.evaluate("window.__drift.TEST.hold = true")
        step = "(n => { const D = window.__drift; for (let i = 0; i < n; i++) D.advance(1 / 60); D.LAB.newsT = 0; D.DIRT.toastT = 0; })"
        for k in range(4000):
            if await pg.evaluate("window.__drift.onDirt > 0.9"): break
            await pg.evaluate(step + "(30)"); await pg.wait_for_timeout(15)
        await pg.evaluate(step + "(60)")
        got = 0
        for k in range(8000):
            r = await pg.evaluate("""(() => { const D = window.__drift; D.advance(1 / 60); D.LAB.newsT = 0; D.DIRT.toastT = 0;
              const w = D.car.wetT; return w ? w.filter(t => D.T - t < 0.001).length : 0; })()""")
            if r >= 1: got = r; break
            if k % 20 == 0: await pg.wait_for_timeout(10)
        q = await pg.evaluate("(() => { const D = window.__drift; let best = null, bd = 1e9; for (const q of D.PUD.vis) { const d = Math.hypot(q.x - D.car.x, q.y - D.car.y); if (d < bd) { bd = d; best = q; } } return [best.x, best.y, best.i, D.car.x, D.car.y]; })()")
        await pg.evaluate(step + "(24)")
        cx, cy = (q[0] + q[3]) / 2, (q[1] + q[4]) / 2
        sc = await pg.evaluate(f"(() => {{ const D = window.__drift; D.cam.x = {cx} - D.cam.sx; D.cam.y = {cy} - D.cam.sy; D.advance(0); return D.toScreen({cx}, {cy}).concat([+(D.PUD.lv.get({q[2]}) || 1).toFixed(2)]); }})()")
        url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
        im = Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB')
        x, y, h = int(sc[0]), int(sc[1]), 75
        im.crop((x - h, y - h, x + h, y + h)).resize((450, 450), Image.LANCZOS).save('/tmp/phys/tracks.png')
        print(json.dumps({"wheels_in": got, "water_left": sc[3]}))
        await b.close()
asyncio.run(main())
