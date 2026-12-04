# puddles going down: drive the dirt a while (how many get driven through, how far down), then one puddle at set levels
import asyncio, base64, io, json, sys
from playwright.async_api import async_playwright
from PIL import Image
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
            await pg.evaluate(step + "(30)")
            await pg.wait_for_timeout(15)
        # drive on the dirt for a while, a little at a time (so the map keeps up)
        for k in range(40):
            await pg.evaluate(step + "(12)")
            await pg.wait_for_timeout(15)
        st = await pg.evaluate("(() => { const D = window.__drift; return [...D.PUD.lv.entries()].map(([i, v]) => [i, +v.toFixed(2)]); })()")
        print('levels after driving the dirt:', st[:30], 'count', len(st))
        # one puddle in view, near the car: at set levels
        qi = await pg.evaluate("""(() => { const D = window.__drift, q = D.PUD.vis.slice().sort((a, b) => Math.hypot(a.x - D.car.x, a.y - D.car.y) - Math.hypot(b.x - D.car.x, b.y - D.car.y))[0]; return q ? q.i : -1; })()""")
        ims = []
        for v in [1, 0.6, 0.3, 0.1, 0]:
            sc = await pg.evaluate(f"""(() => {{ const D = window.__drift, q = D.puddleAt({qi}); D.PUD.lv.set(q.i, {v}); q.show = {v}; D.cam.x = q.x - D.cam.sx; D.cam.y = q.y - D.cam.sy; D.advance(0); return D.toScreen(q.x, q.y); }})()""")
            url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
            im = Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB')
            x, y = int(sc[0]), int(sc[1]); h = 46
            ims.append(im.crop((x - h, y - h, x + h, y + h)).resize((230, 230), Image.LANCZOS))
        sh = Image.new("RGB", (len(ims) * 236, 230), (255, 255, 255))
        for i, im in enumerate(ims): sh.paste(im, (i * 236, 0))
        sh.save('/tmp/phys/drain_levels.png')
        print(json.dumps({"errs": errs[:3], "puddle": qi}))
        await b.close()
asyncio.run(main())
