# a few full-size stills along the road (game held, stepped): python3 still.py <seed> <steps between> <count> [url] [out]
import asyncio, json, base64, io, sys
from playwright.async_api import async_playwright
from PIL import Image
SEED, GAP, N = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
URL = sys.argv[4] if len(sys.argv) > 4 else 'index.html'; OUT = sys.argv[5] if len(sys.argv) > 5 else f'/tmp/phys/still_{SEED}'
SKIP = int(sys.argv[6]) if len(sys.argv) > 6 else 0
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)
        pg = await ctx.new_page(); errs = []
        await pg.add_init_script("{ let a = (" + SEED + " * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto(f"http://localhost:8765/{URL}?seed={SEED}")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.wait_for_timeout(1500)
        await pg.evaluate("window.__drift.TEST.hold = true")
        step = "(n => { const D = window.__drift; for (let i = 0; i < n; i++) D.advance(1 / 60); })"
        if SKIP: await pg.evaluate(step + f"({SKIP})")
        outs = []
        for k in range(N):
            # let the map pieces bake: a few frames with the car held still
            await pg.evaluate("(() => { const D = window.__drift; for (let i = 0; i < 40; i++) D.advance(0); })()")
            url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
            im = Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB')
            o = f"{OUT}_{k}.png"; im.save(o); outs.append(o)
            await pg.evaluate(step + f"({GAP})")
        print(json.dumps({"errs": errs[:3], "out": outs, "size": im.size}))
        await b.close()
asyncio.run(main())
