# python3 geo_check.py <seed>: build the road far ahead and report the stages, the highway's stretch, widths, curvature
import asyncio, json, sys
from playwright.async_api import async_playwright
SEED = sys.argv[1] if len(sys.argv) > 1 else '7'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text[:200]))
        await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        r = await pg.evaluate("""(() => {
          const D = window.__drift, R = D.road;
          D.ensure(-60000);
          const P = R.pts, out = { fin: R.fin, pads: R.pads.length, stages: [], hwy: [] };
          let st = 0, hs = null;
          for (let i = 0; i < R.fin; i++) {
            const p = P[i];
            if (p.stage !== st) { st = p.stage; out.stages.push([st, Math.round(p.s)]); }
            if ((p.hwy || 0) > 0.5 && !hs) hs = { s0: Math.round(p.s), kMax: 0, hwMin: 1e9, wl: p.wl, wr: p.wr, onc: p.onc, aMax: 0 };
            if (hs && (p.hwy || 0) > 0.5) { hs.kMax = Math.max(hs.kMax, p.k || 0); hs.hwMin = Math.min(hs.hwMin, p.hw); hs.aMax = Math.max(hs.aMax, Math.abs(p.a)); hs.s1 = Math.round(p.s); }
            if (hs && (p.hwy || 0) <= 0.5 && hs.s1) { out.hwy.push(hs); hs = null; }
          }
          out.padsS = R.pads.map(pd => [Math.round(pd.s), !!pd.aiDone]);
          out.feat = D.feat;
          return out;
        })()""")
        print(json.dumps(r))
        print('errors', errs)
        await b.close()
asyncio.run(main())
