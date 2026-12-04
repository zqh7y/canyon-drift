# a long drive: does anything pile up (road points, parking lots, chunks, canvases, memory) or get slower over time?
import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    mins = float(sys.argv[1]) if len(sys.argv) > 1 else 20
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--enable-precise-memory-info", "--js-flags=--expose-gc"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)).new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto("http://localhost:8765/index.html?seed=9")
        await pg.wait_for_function("window.__drift !== undefined", timeout=30000)
        await pg.wait_for_timeout(2500)
        steps = int(mins * 2)
        for k in range(steps):
            await pg.evaluate("window.__drift.advance(30)")
            if k % 4 == 3 or k == 0:
                st = await pg.evaluate("""(() => { const D = window.__drift; if (window.gc) window.gc();
                  const L = D.leak, pr = D.profile(60);
                  return { min: +(D.T / 60).toFixed(1), dist: Math.round(D.stats.dist / 1000), pts: L.pts, trimmed: D.road.trimmed || 0, pads: L.pads, chunks: L.chunks,
                           pool: D.pool.join('/'), mb: D.canvasMB, heap: L.heap, mk: L.mk, rg: L.rg, gg: L.gg, smoke: L.smoke,
                           upd: pr.update, draw: pr.renderTotal, bakes: D.bakes[0] }; })()""")
                print(st, flush=True)
        print('errors', errs[:3])
        await b.close()
asyncio.run(main())
