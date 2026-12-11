# step the game frame by frame in the browser and capture crops around a car: python3 scene.py <seed> <mode> [frames] [every] [crop]
# modes: headon (a police car coming at you, the spin round, the chase), bust, yield (traffic pulling over), park (a lot)
import asyncio, json, base64, io, sys
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw, ImageFont
SEED, MODE = sys.argv[1], sys.argv[2]
NF = int(sys.argv[3]) if len(sys.argv) > 3 else 18; EVERY = int(sys.argv[4]) if len(sys.argv) > 4 else 6; CROP = int(sys.argv[5]) if len(sys.argv) > 5 else 360
URL = sys.argv[6] if len(sys.argv) > 6 else 'index.html'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto(f"http://localhost:8765/{URL}?seed={SEED}")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.wait_for_timeout(1500)
        await pg.evaluate("window.__drift.TEST.hold = true")
        step = "(n => { const D = window.__drift; for (let i = 0; i < n; i++) D.advance(1 / 60); })"
        # set up the scene
        if MODE in ('headon', 'bust'):
            await pg.evaluate(step + "(240)")
            await pg.evaluate("(() => { const D = window.__drift; D.offence(); D.COP.spawnT = 99; })()")
            ok = False
            for k in range(40):
                if await pg.evaluate("(() => !!window.__drift.copSpawn('head'))()"): ok = True; break
                await pg.evaluate(step + "(20)")
            # run until it is close
            for k in range(900):
                d = await pg.evaluate("(() => { const D = window.__drift; const c = D.COP.cars.find(c => c.state === 'oncoming' || c.state === 'turn'); return c ? Math.hypot(c.x - D.car.x, c.y - D.car.y) : -1; })()")
                if 0 <= d < (int(sys.argv[7]) if len(sys.argv) > 7 else (330 if MODE == 'headon' else 200)): break
                await pg.evaluate(step + "(2)")
            target = "D.COP.cars.find(c => !c.quit) || D.car"
            if MODE == 'bust': target = "D.car"
            if len(sys.argv) > 8 and sys.argv[8] == 'turn':
                for k in range(600):
                    if await pg.evaluate("(() => window.__drift.COP.cars.some(c => c.state === 'turn'))()"): break
                    await pg.evaluate(step + "(1)")
                await pg.evaluate(step + "(" + (sys.argv[9] if len(sys.argv) > 9 else '0') + ")")
        elif MODE == 'bust2':
            await pg.evaluate(step + "(120)")
            await pg.evaluate("(() => { const D = window.__drift; D.offence(); D.addStar(); D.COP.spawnT = 1; })()")
            for k in range(2400):
                n = await pg.evaluate("(() => { const D = window.__drift; if (!D.COP.chase) { D.offence(); D.addStar(); } return D.COP.cars.filter(c => c.state === 'chase' && !c.quit && Math.hypot(c.x - D.car.x, c.y - D.car.y) < 230).length; })()")
                if n >= 2: break
                await pg.evaluate(step + "(3)")
            print(await pg.evaluate("(() => { const D = window.__drift; return D.COP.cars.map(c => [c.state, c.quit, Math.round(Math.hypot(c.x - D.car.x, c.y - D.car.y)), D.toScreen(c.x, c.y).map(Math.round), c.dark]); })()"))
            await pg.evaluate("(() => { window.__drift.COP.bust = 1.2; })()")
            await pg.evaluate(step + "(2)")
            target = "D.car"
        elif MODE == 'yield':
            await pg.evaluate(step + "(120)")
            await pg.evaluate("(() => { const D = window.__drift; D.offence(); D.addStar(); D.COP.spawnT = 99; D.copSpawn('back'); })()")
            for k in range(900):
                d = await pg.evaluate("(() => { const D = window.__drift; let n = 1e9; for (const c of D.trafCars()) for (const q of D.COP.cars) if (c.dir === -1) n = Math.min(n, Math.hypot(c.x - q.x, c.y - q.y)); return n; })()")
                if d < 420: break
                await pg.evaluate(step + "(3)")
            target = "D.COP.cars[0] || D.car"
        elif MODE == 'dirt':
            for k in range(4000):
                if await pg.evaluate("window.__drift.onDirt > 0.9"): break
                await pg.evaluate(step + "(30)")
            # on to the next puddle just ahead of the car
            for k in range(3000):
                d = await pg.evaluate("(() => { const D = window.__drift, h = D.road.pts.length; let best = 1e9; for (const q of D.PUD.vis) { const dx = q.x - D.car.x, dy = q.y - D.car.y, d = Math.hypot(dx, dy); if (dx * D.car.vx + dy * D.car.vy > 0) best = Math.min(best, d); } return best; })()")
                if d < (int(sys.argv[7]) if len(sys.argv) > 7 else 160): break
                await pg.evaluate(step + "(2)")
            target = "D.car"
        elif MODE == 'splash':
            for k in range(4000):
                if await pg.evaluate("window.__drift.onDirt > 0.9"): break
                await pg.evaluate(step + "(30)")
            for k in range(20000):
                n = await pg.evaluate("(() => { const D = window.__drift; for (let i = 0; i < 3; i++) { D.advance(1 / 60); if (D.car.wet && D.car.wet.some(t => t > 0 && D.T - t < 0.02)) return 1; } return 0; })()")
                if n: break
            target = "D.car"
        elif MODE == 'free':
            await pg.evaluate(step + "(" + (sys.argv[7] if len(sys.argv) > 7 else '600') + ")")
            target = "D.car"
        elif MODE == 'park':
            for k in range(1500):
                d = await pg.evaluate("(() => { const D = window.__drift; const c = D.trafCars().find(c => c.state === 'toPark' || c.state === 'leave'); return c ? Math.hypot(c.x - D.car.x, c.y - D.car.y) : -1; })()")
                if 0 <= d < 600: break
                await pg.evaluate(step + "(6)")
            target = "D.trafCars().find(c => c.state === 'toPark' || c.state === 'leave' || c.state === 'parked') || D.car"
        frames = []
        info = []
        for k in range(NF):
            st = await pg.evaluate("(() => { const D = window.__drift; const t = " + target + "; const [x, y, z] = D.toScreen(t.x, t.y); const cops = D.COP.cars.map(c => c.state + (c.quit ? '/' + c.quit : '') + ' ' + Math.round(c.v)); return { x, y, z, T: +D.T.toFixed(2), cops, st: (t.state || 'you') + ' v' + Math.round(t.v || 0) + ' lat' + Math.round(t.lat || 0) + ' g' + Math.round(t.goal || 0) + ' sp' + (t.spot ? Math.round((t.pad.s + t.spot.u - t.s) * t.dir) : '-') + ' b' + (t.blockT ? t.blockT.toFixed(1) : 0) + ' orb' + (D.car.orbit ? 1 : 0) }; })()")
            url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
            im = Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB')
            cx, cy, h = int(st['x']), int(st['y']), CROP // 2
            cx = max(h, min(im.width - h, cx)); cy = max(h, min(im.height - h, cy))
            frames.append(im.crop((cx - h, cy - h, cx + h, cy + h)) if CROP < 400 else im)
            info.append(f"{st['T']}  {st['st']}")
            await pg.evaluate(step + f"({EVERY})")
        cols = 6; rows = (NF + cols - 1) // cols; w, hh = frames[0].size
        sc = 1.0 if w > 300 else (2.4 if w <= 180 else 1.4)
        W, H = int(w * sc), int(hh * sc)
        sheet = Image.new('RGB', (cols * (W + 4), rows * (H + 4)), (10, 10, 14)); dr = ImageDraw.Draw(sheet)
        for i, f in enumerate(frames):
            x0, y0 = (i % cols) * (W + 4), (i // cols) * (H + 4)
            sheet.paste(f.resize((W, H), Image.LANCZOS), (x0, y0)); dr.text((x0 + 4, y0 + 4), info[i], fill=(255, 255, 0))
        out = f'/tmp/phys/scene_{MODE}_{SEED}.png'; sheet.save(out)
        print(json.dumps({"errs": errs[:3], "out": out, "size": sheet.size}))
        await b.close()
asyncio.run(main())
