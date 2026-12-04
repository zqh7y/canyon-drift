# a short clip: the AI swimming through the traffic on the bridge
import asyncio, base64, sys
from playwright.async_api import async_playwright
SEED, OFF, N = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)
        pg = await ctx.new_page()
        await pg.add_init_script("{ let a = (" + SEED + " * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
        await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.evaluate("window.requestAnimationFrame = () => 0"); await pg.wait_for_timeout(200)   # (the page's own loop stops: frames only as we step them)
        sa = await pg.evaluate("""(() => { const D = window.__drift, R = D.road; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.TEST.noTier = true; for (let k = 0; k < 40; k++) { D.ensure(D.car.y - 3000 * k); const P = R.pts; for (let i = 0; i < R.fin; i++) if ((P[i].hwy || 0) > 0.5) return P[i].s; } return -1; })()""")
        await pg.evaluate(f"""(() => {{
          const D = window.__drift, R = D.road, P = R.pts; let i = 0; while (i < R.fin - 1 && P[i].s < {sa} + {OFF}) i++;
          const p = P[i], c = D.car; c.x = p.x; c.y = p.y; c.a = p.a; c.vx = Math.sin(p.a) * 400; c.vy = -Math.cos(p.a) * 400; c.w = 0; c.hint = i; c.hold = false; c.orbit = null;
          D.cam.x = c.x; D.cam.y = c.y - 250;
        }})()""")
        await pg.evaluate("window.__drift.advance(5)")
        for f in range(N):
            url = await pg.evaluate("(() => { if (" + ("1" if __import__("os").environ.get("NOPAD") else "0") + ") for (const pd of window.__drift.road.pads) pd.aiDone = pd.cpDone = true; window.__drift.advance(1 / 30); return document.getElementById('game').toDataURL('image/jpeg', 0.92); })()")
            open(f"/tmp/phys/hwy/vid/f{f:04d}.jpg", 'wb').write(base64.b64decode(url.split(',')[1]))
        print('stats', await pg.evaluate("JSON.stringify(window.__drift.stats)"))
        await b.close()
asyncio.run(main())
