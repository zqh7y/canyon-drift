# police round 2 in the real page: force a chase, then catch the head-on car spinning round, the stars and the bar,
# a lot ambush, and whatever verdict comes up
import asyncio, json, base64, io, sys
from playwright.async_api import async_playwright
from PIL import Image
SEED = sys.argv[1] if len(sys.argv) > 1 else '3'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        await pg.wait_for_timeout(9000)
        shots = []; got = {}
        async def grab(kind, crop=None):
            st = await pg.evaluate("""(() => { const D = window.__drift; return { url: document.getElementById('game').toDataURL('image/png'), T: +D.T.toFixed(1), st: D.COP.stars, esc: +D.COP.esc.toFixed(2), bust: +D.COP.bust.toFixed(2),
              cars: D.COP.cars.map(c => [c.state, Math.round(Math.hypot(c.x - D.car.x, c.y - D.car.y)), c.dark ? 'D' : '']) }; })()""")
            im = Image.open(io.BytesIO(base64.b64decode(st.pop('url').split(',')[1])))
            if crop: x, y = crop; im = im.crop((max(0, x - 150), max(0, y - 180), x + 150, y + 180)).resize((450, 540), Image.LANCZOS)
            f = f'/tmp/phys/cop3_{SEED}_{len(shots)}_{kind}.png'; im.save(f); shots.append([f, kind, st]); got[kind] = got.get(kind, 0) + 1
        # 1) wanted, and a patrol car coming the other way
        await pg.evaluate("(() => { const D = window.__drift; D.offence(); D.COP.spawnT = 99; })()")
        for k in range(20):
            if await pg.evaluate("(() => !!window.__drift.copSpawn('head'))()"): break
            await pg.wait_for_timeout(400)
        t = 0
        while t < 25:
            await pg.wait_for_timeout(50); t += 0.05
            st = await pg.evaluate("""(() => { const D = window.__drift, v = D.view, k = v[0] * D.cam.z;
              for (const c of D.COP.cars) { if (c.state !== 'turn' && !(c.state === 'oncoming' && Math.hypot(c.x - D.car.x, c.y - D.car.y) < 330)) continue;
                const sx = v[2] / 2 + (c.x - v[4]) * k, sy = v[3] / 2 + (c.y - v[5]) * k; return { s: c.state, tT: c.tT, sx: Math.round(sx), sy: Math.round(sy) }; }
              return null; })()""")
            if st and st['s'] == 'oncoming' and got.get('oncoming', 0) < 1: await grab('oncoming', (st['sx'], st['sy']))
            if st and st['s'] == 'turn' and got.get('turn', 0) < 2 and st['tT'] > 0.25 * got.get('turn', 0) + 0.1: await grab('turn', (st['sx'], st['sy']))
            if got.get('turn', 0) >= 2: break
        # 2) on your tail, with the stars up top
        await pg.evaluate("(() => { const D = window.__drift; if (!D.COP.chase) D.offence(); D.addStar(); D.addStar(); D.COP.spawnT = 0; })()")
        t = 0
        while t < 40:
            await pg.wait_for_timeout(100); t += 0.1
            near = await pg.evaluate("(() => { const D = window.__drift; let n = 1e9; for (const c of D.COP.cars) if (!c.quit) n = Math.min(n, Math.hypot(c.x - D.car.x, c.y - D.car.y)); return n; })()")
            if near < 260 and got.get('tail', 0) < 1: await grab('tail')
            n = await pg.evaluate("(() => window.__drift.COP.cars.filter(c => c.state === 'chase' && !c.quit && Math.hypot(c.x - window.__drift.car.x, c.y - window.__drift.car.y) < 380).length)()")
            if n >= 2: await grab('pack'); break
        # 3) a lot up ahead with one waiting in it
        ok = await pg.evaluate("(() => { const D = window.__drift; return !!D.copSpawn('lot'); })()")
        t = 0
        while ok and t < 30:
            await pg.wait_for_timeout(100); t += 0.1
            st = await pg.evaluate("""(() => { const D = window.__drift, v = D.view, k = v[0] * D.cam.z;
              for (const c of D.COP.cars) { if (c.state !== 'parked' || c.dark) continue; const sx = v[2] / 2 + (c.x - v[4]) * k, sy = v[3] / 2 + (c.y - v[5]) * k;
                if (sx > 60 && sy > 120 && sx < v[2] - 60 && sy < v[3] * 0.55) return { sx: Math.round(sx), sy: Math.round(sy) }; }
              return null; })()""")
            if st: await grab('lot', (st['sx'], st['sy'])); await grab('lotfull'); break
        # 4) whatever the end is
        t = 0
        while t < 70:
            await pg.wait_for_timeout(100); t += 0.1
            r = await pg.evaluate("(() => { const D = window.__drift; return D.COP.resT > 1.6 && D.COP.resT < 2.3 ? D.COP.res : ''; })()")
            if r: await grab(r); break
        stats = await pg.evaluate("(() => { const D = window.__drift; return [Math.round(D.T), D.COP.stats, D.fps]; })()")
        print(json.dumps({"errs": errs[:3], "stats": stats, "shots": shots}))
        await b.close()
asyncio.run(main())
