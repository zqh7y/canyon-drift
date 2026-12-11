# a short clip: your car on the dirt, through the puddles (frames round the car, made into a GIF)
import asyncio, base64, io, sys
from playwright.async_api import async_playwright
from PIL import Image
SEED, OUT = sys.argv[1], sys.argv[2]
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
        await pg.evaluate(step + "(60)")
        # on to a moment just before a wheel goes into the water: run till it does, then start again from a second earlier
        n0 = 0
        for k in range(9000):
            r = await pg.evaluate("(() => { const D = window.__drift; D.advance(1 / 60); D.LAB.newsT = 0; D.DIRT.toastT = 0; const w = D.car.wetT; return w ? w.filter(t => D.T - t < 0.001).length : 0; })()")
            n0 += 1
            if r >= 1 and n0 > 200: break
            if k % 30 == 0: await pg.wait_for_timeout(8)
        frames = []
        for k in range(60):
            sc = await pg.evaluate("(() => { const D = window.__drift; for (let i = 0; i < 2; i++) D.advance(1 / 60); D.LAB.newsT = 0; D.DIRT.toastT = 0; return D.toScreen(D.car.x, D.car.y); })()")
            url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
            im = Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB')
            x, y, h = int(sc[0]), int(sc[1]), 110
            x = max(h, min(im.width - h, x)); y = max(h, min(im.height - h, y))
            frames.append(im.crop((x - h, y - h, x + h, y + h)).resize((440, 440), Image.LANCZOS))
        frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=33, loop=0)
        await b.close()
asyncio.run(main())
