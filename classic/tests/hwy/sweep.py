# python3 sweep.py <seed> <secs> '<js config>' ...: the AI on the bridge for each config (a fresh page each)
import asyncio, json, sys
from playwright.async_api import async_playwright
SEED, SECS, CFGS = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
async def run(b, cfg):
    ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)
    pg = await ctx.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    await pg.add_init_script("{ let a = (" + SEED + " * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
    await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
    await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
    for k in range(60):
        await pg.wait_for_timeout(500)
        if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
    await pg.evaluate("(() => { const D = window.__drift; D.LAB.newsT = 0; " + cfg + " })()")
    sa = await pg.evaluate("""(() => { const D = window.__drift, R = D.road; D.ensure(-40000); const P = R.pts; for (let i = 0; i < R.fin; i++) if ((P[i].hwy || 0) > 0.5) return P[i].s; })()""")
    await pg.evaluate(f"""(() => {{
      const D = window.__drift, R = D.road, P = R.pts; let i = 0; while (i < R.fin - 1 && P[i].s < {sa} + 300) i++;
      const p = P[i], c = D.car; c.x = p.x; c.y = p.y; c.a = p.a; c.vx = Math.sin(p.a) * 380; c.vy = -Math.cos(p.a) * 380; c.w = 0; c.hint = i; c.hold = false; c.orbit = null;
      D.cam.x = c.x; D.cam.y = c.y - 250;
    }})()""")
    await pg.evaluate("window.__drift.advance(4)")   # (the traffic fills in)
    await pg.evaluate("window.__drift.resetStats()")
    sp = []; tv = []; sl = []
    for t in range(SECS * 2):
        r = await pg.evaluate("(() => { const D = window.__drift, c = D.car; D.advance(0.5); return [c.speed, D.tgtV, Math.abs(c.slip), (D.road.pts[c.hint].hwy || 0)]; })()")
        if r[3] > 0.9: sp.append(r[0]); tv.append(min(r[1], 2000)); sl.append(r[2])
    st = await pg.evaluate("window.__drift.stats")
    n = max(1, len(sp))
    out = dict(cfg=cfg[:70], n=len(sp), v=round(sum(sp) / n), tgt=round(sum(tv) / n), slip=round(sum(sl) / n, 2), passes=st['passes'], carHits=st['carHits'], carBig=st['carBig'], walls=st['hits'], drift=round(st['driftT'] / max(1, st['t']), 2), slowT=round(st['slowT'], 1), near=0)
    await ctx.close()
    return out, errs
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        for cfg in CFGS:
            out, errs = await run(b, cfg)
            print(json.dumps(out), errs[:2])
        await b.close()
asyncio.run(main())
