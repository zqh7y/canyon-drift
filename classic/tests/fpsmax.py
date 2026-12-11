# frames per second with vsync and the frame cap off: how much the whole pipeline (script + drawing + compositing) can push
import asyncio, sys
from playwright.async_api import async_playwright
PAGES = sys.argv[1].split(',')
async def run(p, page, gpu):
    args = ["--disable-gpu-vsync", "--disable-frame-rate-limit"] + (["--use-gl=swiftshader", "--enable-unsafe-swiftshader"] if gpu == 'swiftshader' else ["--disable-gpu"])
    b = await p.chromium.launch(args=args)
    pg = await (await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2.625, is_mobile=True, has_touch=True)).new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
    await pg.goto(f"http://localhost:8765/{page}?seed=21")
    await pg.wait_for_function("window.__drift !== undefined", timeout=20000)
    await asyncio.sleep(5)
    n0 = await pg.evaluate("new Promise(r => { let n = 0; const t0 = performance.now(); const f = () => { n++; if (performance.now() - t0 < 8000) requestAnimationFrame(f); else r([n, performance.now() - t0]); }; requestAnimationFrame(f); })")
    print(f"{page:20s} {gpu:12s} {n0[0] / n0[1] * 1000:6.1f} frames/s   errors {errs[:1]}")
    await b.close()
async def main():
    async with async_playwright() as p:
        for gpu in ['swiftshader', 'nogpu']:
            for pg in PAGES: await run(p, pg, gpu)
asyncio.run(main())
