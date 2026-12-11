# python3 hwyrun.py <seed> <out-prefix> [seconds]: the AI on the highway from the start of the bridge; how it gets on
import asyncio, json, base64, io, sys
from playwright.async_api import async_playwright
from PIL import Image
SEED, OUT = sys.argv[1], sys.argv[2]
SECS = int(sys.argv[3]) if len(sys.argv) > 3 else 40
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)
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
          return { a, b, sa: Math.round(P[a].s), sb: Math.round(P[b].s) };
        })()""")
        print('highway', json.dumps(info))
        # on the bridge, a little way in
        await pg.evaluate(f"""(() => {{
          const D = window.__drift, R = D.road, P = R.pts; let i = 0; while (i < R.fin - 1 && P[i].s < {info['sa']} + 300) i++;
          const p = P[i], c = D.car; c.x = p.x; c.y = p.y; c.a = p.a; c.vx = Math.sin(p.a) * 380; c.vy = -Math.cos(p.a) * 380; c.w = 0; c.hint = i; c.hold = false; c.orbit = null;
          D.cam.x = c.x; D.cam.y = c.y - 250; D.resetStats();
        }})()""")
        rows = []
        for t in range(SECS * 4):
            r = await pg.evaluate("""(() => { const D = window.__drift, c = D.car; D.advance(0.25); const st = D.stats; return [Math.round(c.speed), +Math.abs(c.slip).toFixed(2), st.carHits, st.hits, D.trafCars().length, Math.round(D.road.pts[c.hint].s), +(D.road.pts[c.hint].hwy || 0).toFixed(2), D.SCORE.chain | 0, D.DODGE.on ? Math.round(D.DODGE.vCap > 1e5 ? -1 : D.DODGE.vCap) : 0, D.AI.straight ? 1 : 0]; })()""")
            rows.append(r)
            if t % 20 == 10:
                url = await pg.evaluate("document.getElementById('game').toDataURL('image/png')")
                Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB').save(f"{OUT}_{t // 4:02d}.png")
            if r[6] < 0.5 and r[5] > info['sb']: break
        on = [r for r in rows if r[6] > 0.9]
        n = max(1, len(on))
        print('samples on bridge', len(on), 'avg speed', round(sum(r[0] for r in on) / n), 'max', max(r[0] for r in on) if on else 0,
              'drifting share', round(sum(1 for r in on if r[1] > 0.2 and r[0] > 110) / n, 2), 'manji share', round(sum(r[9] for r in on) / n, 2))
        print('car hits', rows[-1][2], 'wall hits', rows[-1][3], 'traffic live avg', round(sum(r[4] for r in on) / n, 1), 'dist', rows[-1][5] - rows[0][5])
        print('dodge capped share', round(sum(1 for r in on if r[8] > 0) / n, 2), 'avg cap', round(sum(r[8] for r in on if r[8] > 0) / max(1, sum(1 for r in on if r[8] > 0))))
        print('trace', rows[::8])
        st = await pg.evaluate("window.__drift.stats")
        print('stats', json.dumps({k: (round(v, 1) if isinstance(v, float) else v) for k, v in st.items()}))
        print('errors', errs)
        await b.close()
asyncio.run(main())
