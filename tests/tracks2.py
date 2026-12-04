# the ground round a puddle before and after your car goes through it (the same frame count both runs)
import asyncio, base64, io, json, sys
from playwright.async_api import async_playwright
from PIL import Image, ImageChops, ImageOps
SEED = sys.argv[1]
async def session(p, stop_at=None, before=None, qi=None):
    b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
    pg = await (await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)).new_page()
    await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
    for k in range(60):
        await pg.wait_for_timeout(500)
        if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
    await pg.evaluate("window.__drift.TEST.hold = true")
    n = 0; out = None
    async def fr(k):
        nonlocal n
        await pg.evaluate(f"(() => {{ const D = window.__drift; for (let i = 0; i < {k}; i++) D.advance(1 / 60); D.LAB.newsT = 0; D.DIRT.toastT = 0; }})()"); n += k
    if stop_at is None:
        while not await pg.evaluate("window.__drift.onDirt > 0.9"): await fr(30); await pg.wait_for_timeout(15)
        await fr(60)
        for k in range(9000):
            r = await pg.evaluate("(() => { const D = window.__drift; D.advance(1 / 60); const w = D.car.wetT; if (w && w.some(t => D.T - t < 0.001)) { let best = null, bd = 1e9; for (const q of D.PUD.vis) { const d = Math.hypot(q.x - D.car.x, q.y - D.car.y); if (d < bd) { bd = d; best = q; } } return best ? best.i : -1; } return null; })()"); n += 1
            if r is not None and r >= 0: out = (n, r); break
            if k % 30 == 0: await pg.wait_for_timeout(10)
    else:
        while n < stop_at - 40:
            await fr(min(30, stop_at - 40 - n)); await pg.wait_for_timeout(15)
        imgs = []
        for wait in [0, 110]:
            await fr(wait)
            sc = await pg.evaluate(f"(() => {{ const D = window.__drift, q = D.puddleAt({qi}); const cx = D.cam.x, cy = D.cam.y; D.cam.x = q.x - D.cam.sx; D.cam.y = q.y - D.cam.sy; D.advance(0); const s = D.toScreen(q.x, q.y); D.cam.x = cx; D.cam.y = cy; return s.concat([+(D.PUD.lv.get(q.i) || 1).toFixed(2)]); }})()")
            url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
            im = Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB')
            x, y, h = int(sc[0]), int(sc[1]), 80
            imgs.append((im.crop((x - h, y - h, x + h, y + h)), sc[3]))
        out = imgs
    await b.close()
    return out
async def main():
    async with async_playwright() as p:
        n, qi = await session(p)
        print('first splash at frame', n, 'puddle', qi)
        imgs = await session(p, stop_at=n, qi=qi)
        (a, la), (bb, lb) = imgs
        diff = ImageOps.autocontrast(ImageOps.grayscale(ImageChops.difference(a, bb)))
        sh = Image.new('RGB', (160 * 3 + 12, 160), (255, 255, 255))
        sh.paste(a, (0, 0)); sh.paste(bb, (166, 0)); sh.paste(diff.convert('RGB'), (332, 0))
        sh.resize((sh.width * 3, sh.height * 3), Image.LANCZOS).save('/tmp/phys/tracks_ba.png')
        print(json.dumps({"water_before": la, "water_after": lb}))
asyncio.run(main())
