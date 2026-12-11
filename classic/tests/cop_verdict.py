# the verdict banner (and what the HUD looks like while it's up)
import asyncio, json, base64, io, sys
from playwright.async_api import async_playwright
from PIL import Image
SEED = sys.argv[1] if len(sys.argv) > 1 else '5'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        await pg.wait_for_timeout(9000)
        await pg.evaluate("(() => { const D = window.__drift; D.offence(); D.addStar(); })()")
        shots = []; t = 0; esc = False
        while t < 120 and len(shots) < 2:
            await pg.wait_for_timeout(80); t += 0.08
            st = await pg.evaluate("""(() => { const D = window.__drift, C = D.COP;
              if (C.resT > 1.7 && C.resT < 2.2) return { res: C.res, url: document.getElementById('game').toDataURL('image/png') };
              if (C.chase && !C.sightNow && C.seen && C.esc > 0.3) return { res: 'losing', url: document.getElementById('game').toDataURL('image/png') };
              return null; })()""")
            if st and (st['res'] != 'losing' or not esc):
                if st['res'] == 'losing': esc = True
                im = Image.open(io.BytesIO(base64.b64decode(st['url'].split(',')[1]))); f = f"/tmp/phys/verdict_{SEED}_{st['res']}.png"; im.save(f); shots.append(f)
                if st['res'] != 'losing': break
        info = await pg.evaluate("(() => { const D = window.__drift; return [Math.round(D.T), D.COP.stats]; })()")
        print(json.dumps({"errs": errs[:3], "info": info, "shots": shots}))
        await b.close()
asyncio.run(main())
