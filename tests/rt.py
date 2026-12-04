import asyncio, time
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True)).new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
        await pg.goto("http://localhost:8765/index.html?seed=21")
        await pg.wait_for_function("window.__drift !== undefined", timeout=20000)
        cdp = await pg.context.new_cdp_session(pg)
        for thr in [1, 4]:
            await cdp.send("Emulation.setCPUThrottlingRate", {"rate": thr})
            await pg.evaluate("window.__ft = []; (function tick(t) { window.__ft.push(t); requestAnimationFrame(tick); })(performance.now())")
            await asyncio.sleep(30)
            ft = await pg.evaluate("(() => { const a = window.__ft; window.__ft = []; return a; })()")
            d = [ft[i + 1] - ft[i] for i in range(len(ft) - 1)]
            st = await pg.evaluate("[window.__drift.stats, window.__drift.fps]")
            print(f"cpu x{thr}: raf fps={len(d) / ((ft[-1] - ft[0]) / 1000):.1f} drops>20ms={sum(1 for x in d if x > 20)} worst={max(d):.0f}ms  game fps={st[1]} hits={st[0]['hits']} driftT={st[0]['driftT']:.1f}/{st[0]['t']:.1f}")
        print('errors', errs[:3])
        await b.close()
asyncio.run(main())
