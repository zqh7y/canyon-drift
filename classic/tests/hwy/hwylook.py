# python3 hwylook.py <seed> <out-prefix> [spots...]: put the car on the highway at a few spots and take pictures
# spot: 'shore' (just before the bridge starts), 'tower' (just before a tower), 'pa' (a lot on the bridge), 'mid', 'end'
import asyncio, json, base64, io, sys
from playwright.async_api import async_playwright
from PIL import Image
SEED, OUT = sys.argv[1], sys.argv[2]
SPOTS = sys.argv[3:] or ['shore', 'mid', 'tower', 'pa', 'end']
VW, VH = 412, 868
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": VW, "height": VH}, device_scale_factor=2)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:400]))
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text[:300]))
        await pg.add_init_script("{ let a = (" + SEED + " * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
        await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.wait_for_timeout(800)
        await pg.evaluate("window.__drift.LAB.newsT = 0")
        info = await pg.evaluate("""(() => {
          const D = window.__drift, R = D.road; D.ensure(-40000);
          const P = R.pts; let a = -1, b = -1;
          for (let i = 0; i < R.fin; i++) { const h = P[i].hwy || 0; if (a < 0 && h > 0.5) a = i; if (a >= 0 && h > 0.5) b = i; if (a >= 0 && h <= 0.5 && b > 0) break; }
          const pads = R.pads.filter(pd => pd.s > P[a].s && pd.s < P[b].s).map(pd => Math.round(pd.s));
          return { a, b, sa: Math.round(P[a].s), sb: Math.round(P[b].s), pads };
        })()""")
        print('highway', json.dumps(info))
        async def put(s, v=420, stay=False):
            js = f"""(() => {{
              const D = window.__drift, R = D.road, P = R.pts; let i = 0; while (i < R.fin - 1 && P[i].s < {s}) i++;
              const p = P[i], c = D.car; c.x = p.x - p.nx * 30; c.y = p.y - p.ny * 30; c.a = p.a; c.vx = Math.sin(p.a) * {v}; c.vy = -Math.cos(p.a) * {v}; c.w = 0; c.hint = i; c.hold = false; c.orbit = null;
              D.cam.x = c.x; D.cam.y = c.y - 250;
            }})()"""
            await pg.evaluate(js)
            for k in range(8):
                await pg.evaluate("window.__drift.advance(0.25)")
                if stay: await pg.evaluate(js)
        async def shot(name):
            await pg.evaluate("window.__drift.advance(1 / 60)")
            url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
            Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB').save(f"{OUT}_{name}.png")
            st = await pg.evaluate("(() => { const D = window.__drift; return [Math.round(D.car.speed), D.trafCars().length, D.bakes, D.stats.carHits, D.stats.hits]; })()")
            print(name, json.dumps(st))
        tw = await pg.evaluate(f"""(() => {{ const D = window.__drift, R = D.road, P = R.pts; const out = []; for (let i = {info['a']} + 1; i < {info['b']}; i++) if (Math.floor(P[i - 1].s / 2700) !== Math.floor(P[i].s / 2700)) out.push(Math.round(P[i].s)); return out; }})()""")
        print('tower candidates', tw)
        for sp in SPOTS:
            if sp == 'shore': await put(info['sa'] - 520, 300)
            elif sp == 'shore2': await put(info['sa'] - 120, 380, True)
            elif sp == 'tunnel': await put(info['sa'] - 330, 300, True)
            elif sp == 'pa2': await put(info['pads'][0] - 420, 380, True)
            elif sp == 'end2': await put(info['sb'] - 260, 380, True)
            elif sp == 'mid': await put(info['sa'] + 2400)
            elif sp == 'tower': await put(tw[1] - 700 if len(tw) > 1 else info['sa'] + 3000)
            elif sp == 'under': await put(tw[1] - 520, 300, True)
            elif sp == 'pa': await put(info['pads'][0] - 900 if info['pads'] else info['sa'] + 5000)
            elif sp == 'end': await put(info['sb'] - 700, 300)
            await shot(sp)
        print('errors', errs)
        await b.close()
asyncio.run(main())
