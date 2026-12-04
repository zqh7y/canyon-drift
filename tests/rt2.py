# real time, laptop-sized window: frame rate, dropped frames, worst frame, at normal and 4x slower CPU
import asyncio, sys
from playwright.async_api import async_playwright
async def run(p, page):
    b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
    pg = await (await b.new_context(viewport={"width": 1280, "height": 760}, device_scale_factor=1.25)).new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
    await pg.goto(f"http://localhost:8765/{page}?seed=21")
    await pg.wait_for_function("window.__drift !== undefined", timeout=20000)
    cdp = await pg.context.new_cdp_session(pg)
    for thr in [1, 4]:
        await cdp.send("Emulation.setCPUThrottlingRate", {"rate": thr})
        await pg.evaluate("window.__ft = []; (function tick(t) { window.__ft.push(t); requestAnimationFrame(tick); })(performance.now())")
        await asyncio.sleep(25)
        ft = await pg.evaluate("(() => { const a = window.__ft; window.__ft = []; return a; })()")
        d = [ft[i + 1] - ft[i] for i in range(len(ft) - 1)]
        st = await pg.evaluate("[window.__drift.stats, window.__drift.fps, window.__drift.bakes, window.__drift.view[2] + 'x' + window.__drift.view[3]]")
        d.sort()
        print(f"{page:18s} cpu x{thr}: fps={len(d) / ((ft[-1] - ft[0]) / 1000):5.1f} drops>25ms={sum(1 for x in d if x > 25):3d} p99={d[int(len(d) * 0.99)]:5.1f}ms worst={d[-1]:5.0f}ms  bakes={st[2]} canvas={st[3]} hits={st[0]['hits']}")
    print('   errors', errs[:3])
    await b.close()
async def main():
    async with async_playwright() as p:
        for page in sys.argv[1].split(','): await run(p, page)
asyncio.run(main())
