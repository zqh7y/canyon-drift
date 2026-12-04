# same map, real time, slowed CPU: frame drops and how long update/render take per frame (old build vs new)
import asyncio, sys
from playwright.async_api import async_playwright
PAGES = sys.argv[1].split(',')
THR = float(sys.argv[2]) if len(sys.argv) > 2 else 4
async def run(p, page):
    b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
    pg = await (await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True)).new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
    await pg.goto(f"http://localhost:8765/{page}?seed=21")
    await pg.wait_for_function("window.__drift !== undefined", timeout=20000)
    await asyncio.sleep(4)
    cdp = await pg.context.new_cdp_session(pg)
    await cdp.send("Emulation.setCPUThrottlingRate", {"rate": THR})
    await pg.evaluate("window.__drift.jsTimes(); window.__drift.resetStats()")
    await asyncio.sleep(25)
    js = await pg.evaluate("window.__drift.jsTimes()")
    st = await pg.evaluate("[window.__drift.fps, window.__drift.stats.t]")
    print(f"{page:28s} cpu x{THR}: update {js[0]:.2f} ms  render {js[1]:.2f} ms  frames {js[2]}  (game time {st[1]:.1f}s, fps now {st[0]})  errors {errs[:1]}")
    await b.close()
async def main():
    async with async_playwright() as p:
        for pg in PAGES: await run(p, pg)
asyncio.run(main())
