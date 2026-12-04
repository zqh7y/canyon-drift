# a splash, close: frames around your car as it goes into the water
import asyncio, base64, io, json, sys
from playwright.async_api import async_playwright
from PIL import Image
SEED = sys.argv[1]; NAME = sys.argv[2] if len(sys.argv) > 2 else 'index.html'; OUT = sys.argv[3] if len(sys.argv) > 3 else '/tmp/phys/splash_look.png'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)).new_page()
        await pg.goto(f"http://localhost:8765/{NAME}?seed={SEED}")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.evaluate("window.__drift.TEST.hold = true")
        step = "(n => { const D = window.__drift; for (let i = 0; i < n; i++) D.advance(1 / 60); D.LAB.newsT = 0; D.DIRT.toastT = 0; })"
        while not await pg.evaluate("window.__drift.onDirt > 0.9"):
            await pg.evaluate(step + "(30)"); await pg.wait_for_timeout(15)
        await pg.evaluate(step + "(60)")
        for k in range(9000):
            r = await pg.evaluate("(() => { const D = window.__drift; D.advance(1 / 60); D.LAB.newsT = 0; D.DIRT.toastT = 0; const w = D.car.wetT || D.car.wet; return w ? w.filter(t => t && D.T - t < 0.001).length : 0; })()")
            if r >= 1: break
            if k % 30 == 0: await pg.wait_for_timeout(10)
        ims = []
        for k in range(5):
            sc = await pg.evaluate("(() => { const D = window.__drift; D.advance(0); return D.toScreen(D.car.x, D.car.y); })()")
            url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
            im = Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB')
            x, y, h = int(sc[0]), int(sc[1]), 60
            ims.append(im.crop((x - h, y - h, x + h, y + h)).resize((300, 300), Image.LANCZOS))
            await pg.evaluate(step + "(3)")
        sh = Image.new('RGB', (len(ims) * 304, 300), (255, 255, 255))
        for i, im in enumerate(ims): sh.paste(im, (i * 304, 0))
        sh.save(OUT)
        await b.close()
asyncio.run(main())
