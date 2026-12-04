import asyncio, sys, time
from playwright.async_api import async_playwright
RATE = float(sys.argv[1]); OUT = sys.argv[2]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        if RATE > 1:
            cdp = await ctx.new_cdp_session(pg)
            await cdp.send('Emulation.setCPUThrottlingRate', {'rate': RATE})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
        t0 = time.time()
        await pg.goto("http://localhost:8765/_cmp/pub.html?seed=11")
        for k in range(8):
            await pg.wait_for_timeout(2500)
            st = await pg.evaluate("window.__drift ? [Math.round(window.__drift.T), window.__drift.fps, window.__drift.view[2] + 'x' + window.__drift.view[3]] : null")
            print(f"t={time.time() - t0:5.1f}s T,fps,canvas={st}", flush=True)
        await pg.screenshot(path=OUT)
        print('errors', errs)
        await b.close()
asyncio.run(main())
