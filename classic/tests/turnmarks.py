# the marks a police U-turn leaves: a close-up of where it turned, just after
import asyncio, base64, io, sys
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
        step = "(n => { const D = window.__drift; for (let i = 0; i < n; i++) D.advance(1 / 60); })"
        await pg.evaluate(step + "(240)")
        await pg.evaluate("(() => { const D = window.__drift; D.offence(); D.COP.spawnT = 99; })()")
        for k in range(40):
            if await pg.evaluate("(() => !!window.__drift.copSpawn('head'))()"): break
            await pg.evaluate(step + "(20)")
        for k in range(1500):
            if await pg.evaluate("window.__drift.COP.cars.some(c => c.state === 'turn')"): break
            await pg.evaluate(step + "(1)")
        pos = await pg.evaluate("(() => { const c = window.__drift.COP.cars.find(c => c.state === 'turn'); return [c.x, c.y]; })()")
        ims = []
        for n in [12, 12, 12, 30]:
            await pg.evaluate(step + f"({n})")
            # hold the camera on the spot to look at it
            await pg.evaluate(f"(() => {{ const D = window.__drift; D.cam.x = {pos[0]} - D.cam.sx; D.cam.y = {pos[1]} - D.cam.sy; D.advance(0); }})()")
            url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
            im = Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB')
            w, h = im.size; ims.append(im.crop((w // 2 - 120, h // 2 - 120, w // 2 + 120, h // 2 + 120)))
        sh = Image.new('RGB', (240 * 4 + 18, 240), (255, 255, 255))
        for i, im in enumerate(ims): sh.paste(im, (i * 246, 0))
        sh.resize((sh.width * 2, sh.height * 2), Image.LANCZOS).save('/tmp/phys/turn_marks.png')
        await b.close()
asyncio.run(main())
