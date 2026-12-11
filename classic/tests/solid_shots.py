# cars bunched up: police with police, police with traffic. Crops round where they are closest.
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
        await pg.evaluate("(() => { const D = window.__drift; D.offence(); D.addStar(); D.addStar(); D.COP.spawnT = 0; })()")
        shots = []; t = 0; last = -9
        while t < 90 and len(shots) < 6:
            await pg.wait_for_timeout(60); t += 0.06
            st = await pg.evaluate("""(() => { const D = window.__drift, v = D.view, k = v[0] * D.cam.z, C = D.COP.cars, L = D.TRAF ? D.TRAF.cars : [];
              let best = null;
              for (let i = 0; i < C.length; i++) for (const o of C.slice(i + 1).concat(D.trafCars ? D.trafCars() : [])) {
                const a = C[i], d = Math.hypot(a.x - o.x, a.y - o.y); if (d > 85) continue;
                const mx = (a.x + o.x) / 2, my = (a.y + o.y) / 2, sx = v[2] / 2 + (mx - v[4]) * k, sy = v[3] / 2 + (my - v[5]) * k;
                if (sx < 90 || sy < 110 || sx > v[2] - 90 || sy > v[3] - 110) continue;
                if (!best || d < best.d) best = { d: Math.round(d), sx: Math.round(sx), sy: Math.round(sy), kind: o.cop ? 'cop-cop' : 'cop-traffic' };
              }
              if (!best) return null; best.url = document.getElementById('game').toDataURL('image/png'); return best; })()""")
            if st and t - last > 1.2:
                last = t
                im = Image.open(io.BytesIO(base64.b64decode(st.pop('url').split(',')[1]))); x, y = st['sx'], st['sy']
                im = im.crop((x - 90, y - 110, x + 90, y + 110)).resize((360, 440), Image.LANCZOS)
                f = f"/tmp/phys/solid_{SEED}_{len(shots)}_{st['kind']}.png"; im.save(f); shots.append([f, st])
        print(json.dumps({"errs": errs[:3], "shots": shots}))
        await b.close()
asyncio.run(main())
