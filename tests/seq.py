# a strip of frames, to watch how the police and the traffic move (mode: chase | headon | traffic)
import asyncio, json, base64, io, sys
from playwright.async_api import async_playwright
from PIL import Image
SEED = sys.argv[1] if len(sys.argv) > 1 else '3'; MODE = sys.argv[2] if len(sys.argv) > 2 else 'chase'
N = int(sys.argv[3]) if len(sys.argv) > 3 else 12; STEP = float(sys.argv[4]) if len(sys.argv) > 4 else 0.25
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:400]))
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        await pg.wait_for_timeout(9000)
        if MODE == 'chase':
            await pg.evaluate("(() => { const D = window.__drift; D.offence(); D.addStar(); })()")
            # wait until one is close behind
            for k in range(200):
                await pg.wait_for_timeout(100)
                d = await pg.evaluate("(() => { const D = window.__drift; let n = 1e9; for (const c of D.COP.cars) if (c.state === 'chase' && !c.quit) n = Math.min(n, Math.hypot(c.x - D.car.x, c.y - D.car.y)); return n; })()")
                if d < 500: break
        elif MODE == 'headon':
            await pg.evaluate("(() => { const D = window.__drift; D.offence(); D.COP.spawnT = 99; })()")
            for k in range(20):
                if await pg.evaluate("(() => !!window.__drift.copSpawn('head'))()"): break
                await pg.wait_for_timeout(300)
            for k in range(300):
                await pg.wait_for_timeout(50)
                d = await pg.evaluate("(() => { const D = window.__drift; const c = D.COP.cars.find(c => c.state === 'oncoming'); return c ? Math.hypot(c.x - D.car.x, c.y - D.car.y) : -1; })()")
                if 0 <= d < 420: break
        elif MODE == 'traffic':
            for k in range(300):
                await pg.wait_for_timeout(100)
                d = await pg.evaluate("(() => { const D = window.__drift; let n = 1e9; for (const c of D.trafCars()) n = Math.min(n, Math.hypot(c.x - D.car.x, c.y - D.car.y)); return n; })()")
                if d < 450: break
        frames = []
        for k in range(N):
            url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
            frames.append(Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB'))
            await pg.wait_for_timeout(int(STEP * 1000))
        cols = 6; rows = (N + cols - 1) // cols; w, h = 206, 434
        sheet = Image.new('RGB', (cols * w + (cols - 1) * 4, rows * h + (rows - 1) * 4), (10, 10, 14))
        for i, f in enumerate(frames): sheet.paste(f.resize((w, h), Image.LANCZOS), ((i % cols) * (w + 4), (i // cols) * (h + 4)))
        out = f'/tmp/phys/seq_{MODE}_{SEED}.png'; sheet.save(out)
        print(json.dumps({"errs": errs[:3], "out": out}))
        await b.close()
asyncio.run(main())
