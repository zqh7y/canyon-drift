# the puddles, close: a stretch of the dirt with some in view, one of them at a few levels, and a splash
import asyncio, base64, io, json, sys
from playwright.async_api import async_playwright
from PIL import Image
SEED = sys.argv[1]; OUT = sys.argv[2]; PAGE = sys.argv[3]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)).new_page()
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto(f"http://localhost:8765/{PAGE}?seed={SEED}")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.evaluate("window.__drift.TEST.hold = true")
        step = "(n => { const D = window.__drift; for (let i = 0; i < n; i++) D.advance(1 / 60); D.LAB.newsT = 0; D.DIRT.toastT = 0; })"
        for k in range(4000):
            if await pg.evaluate("window.__drift.onDirt > 0.9"): break
            await pg.evaluate(step + "(30)"); await pg.wait_for_timeout(15)
        for k in range(10): await pg.evaluate(step + "(6)"); await pg.wait_for_timeout(30)
        async def snap():
            url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
            return Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB')
        # the stretch ahead, with whatever puddles are in view (none drained yet: put back to full)
        await pg.evaluate("(() => { const D = window.__drift; if (D.PUD.lv) { D.PUD.lv.clear(); for (const q of D.PUD.vis) q.show = 1; } D.advance(0); })()")
        im = await snap(); w, h = im.size
        im.crop((0, int(h * 0.12), w, int(h * 0.62))).resize((w * 2, int(h * 0.5) * 2), Image.LANCZOS).save(OUT + '_view.png')
        if PAGE != 'index.html':
            await b.close(); return
        # one, close, at a few levels: the one in view with the most lamp light, and the darkest
        qs = await pg.evaluate("(() => { const D = window.__drift; const L = D.PUD.vis.map(q => [q.i, q.I || 0]); L.sort((a, b) => b[1] - a[1]); return L; })()")
        print('in view', qs)
        rows = []
        for qi in ([qs[0][0], qs[-1][0]] if len(qs) > 1 else [qs[0][0]]):
            row = []
            for v in [1, 0.55, 0.2, 0]:
                sc = await pg.evaluate(f"(() => {{ const D = window.__drift, q = D.puddleAt({qi}); D.PUD.lv.set(q.i, {v}); q.show = {v}; D.cam.x = q.x - D.cam.sx; D.cam.y = q.y - D.cam.sy; D.advance(0); return D.toScreen(q.x, q.y); }})()")
                im = await snap(); x, y, hh = int(sc[0]), int(sc[1]), 42
                row.append(im.crop((x - hh, y - hh, x + hh, y + hh)).resize((252, 252), Image.LANCZOS))
            rows.append(row)
        sh = Image.new('RGB', (4 * 256, len(rows) * 256), (255, 255, 255))
        for r, row in enumerate(rows):
            for c, im in enumerate(row): sh.paste(im, (c * 256, r * 256))
        sh.save(OUT + '_levels.png')
        print(json.dumps({"errs": errs[:3]}))
        await b.close()
asyncio.run(main())
