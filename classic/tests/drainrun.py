# your car through a puddle on the dirt: frames around the car as it goes through, then the puddle after
import asyncio, base64, io, json, sys
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw
SEED = sys.argv[1]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)).new_page()
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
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
        # on until one of your wheels goes into the water
        q = None
        for k in range(6000):
            r = await pg.evaluate("""(() => { const D = window.__drift; D.advance(1 / 60); D.LAB.newsT = 0; D.DIRT.toastT = 0;
              const w = D.car.wetT; if (w && w.some(t => D.T - t < 0.001)) { let best = null, bd = 1e9; for (const q of D.PUD.vis) { const d = Math.hypot(q.x - D.car.x, q.y - D.car.y); if (d < bd) { bd = d; best = q; } } return best ? [best.i, D.PUD.lv.get(best.i)] : null; } return null; })()""")
            if r: q = r; break
            if k % 20 == 0: await pg.wait_for_timeout(10)
        print('in the water at puddle', q)
        frames, info = [], []
        async def grab(tag, cx, cy, h=55):
            url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
            im = Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB')
            x, y = int(cx), int(cy); return im.crop((x - h, y - h, x + h, y + h)).resize((180, 180), Image.LANCZOS)
        qi = q[0]
        for k in range(8):
            sc = await pg.evaluate(f"(() => {{ const D = window.__drift, q = D.puddleAt({qi}); D.advance(0); return D.toScreen(q.x, q.y).concat([+(D.PUD.lv.get(q.i) || 1).toFixed(2), +D.T.toFixed(2)]); }})()")
            frames.append(await grab(k, sc[0], sc[1])); info.append(f"{sc[4]}s  water {sc[3]}")
            await pg.evaluate(step + "(3)")
        # the puddle once you're gone: the camera put back on it to look
        await pg.evaluate(step + "(40)")
        sc = await pg.evaluate(f"(() => {{ const D = window.__drift, q = D.puddleAt({qi}); D.cam.x = q.x - D.cam.sx; D.cam.y = q.y - D.cam.sy; D.advance(0); return D.toScreen(q.x, q.y).concat([+(D.PUD.lv.get(q.i) || 1).toFixed(2), +D.T.toFixed(2)]); }})()")
        frames.append(await grab('after', sc[0], sc[1])); info.append(f"after  water {sc[3]}")
        W = 180; sh = Image.new('RGB', (len(frames) * (W + 4), W + 18), (12, 12, 16)); dr = ImageDraw.Draw(sh)
        for i, f in enumerate(frames): sh.paste(f, (i * (W + 4), 18)); dr.text((i * (W + 4) + 3, 3), info[i], fill=(255, 255, 0))
        sh.resize((sh.width * 2, sh.height * 2), Image.LANCZOS).save('/tmp/phys/drain_run.png')
        print(json.dumps({"errs": errs[:3]}))
        await b.close()
asyncio.run(main())
