# a puddle under the spot where the moon shows in the water, and the same puddle a little way off it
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
        while not await pg.evaluate("window.__drift.onDirt > 0.9"):
            await pg.evaluate(step + "(30)"); await pg.wait_for_timeout(15)
        for k in range(8): await pg.evaluate(step + "(6)"); await pg.wait_for_timeout(30)
        qi = await pg.evaluate("(() => { const D = window.__drift; D.PUD.lv.clear(); const q = D.PUD.vis.slice().sort((a, b) => b.rx - a.rx)[0]; q.show = 1; return q.i; })()")
        ims = []
        for off in [0, 0.45, 0.9]:
            sc = await pg.evaluate(f"""(() => {{ const D = window.__drift, q = D.puddleAt({qi}), v = D.view, LZ = v[0], SW = v[2], SH = v[3];
              D.cam.x = q.x + (SW * 0.16 + {off} * q.rx * LZ) / LZ - D.cam.sx; D.cam.y = q.y + SH * 0.2 / LZ - D.cam.sy; q.show = 1; D.advance(0); return D.toScreen(q.x, q.y); }})()""")
            url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
            im = Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB')
            x, y, h = int(sc[0]), int(sc[1]), 45
            ims.append(im.crop((x - h, y - h, x + h, y + h)).resize((270, 270), Image.LANCZOS))
        sh = Image.new('RGB', (3 * 274, 270), (255, 255, 255))
        for i, im in enumerate(ims): sh.paste(im, (i * 274, 0))
        sh.save('/tmp/phys/moon_look.png')
        await b.close()
asyncio.run(main())
