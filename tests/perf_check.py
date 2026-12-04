# frame cost over time, old vs new page, phone-sized: js update / render ms per frame, fps
import asyncio, json, sys
from playwright.async_api import async_playwright
PAGES = sys.argv[1].split(',')
SECS = int(sys.argv[2]) if len(sys.argv) > 2 else 120
LAB = len(sys.argv) > 3 and sys.argv[3] == 'lab'
LABSPD = int(sys.argv[4]) if len(sys.argv) > 4 else 0
async def run(p, page):
    b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
    ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)
    pg = await ctx.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
    await pg.goto(f"http://localhost:8765/{page}?seed=5")
    await pg.wait_for_timeout(4000)
    if LAB:
        btns = await pg.query_selector_all("button")
        for bt in btns:
            t = (await bt.inner_text()) or ""
            if "AI LAB" in t: await bt.click(); break
        await pg.wait_for_timeout(1500)
        for s in range(LABSPD):
            for bt in await pg.query_selector_all("button"):
                t = (await bt.inner_text()) or ""
                if "SPEED" in t: await bt.click(); break
            await pg.wait_for_timeout(300)
    await pg.evaluate("window.__drift.jsTimes()")
    rows = []
    for k in range(SECS // 10):
        await pg.wait_for_timeout(10000)
        r = await pg.evaluate("(() => { const D = window.__drift; const j = D.jsTimes(); return { T: +D.T.toFixed(0), fps: D.fps, upd: j[0], ren: j[1], n: j[2] }; })()")
        rows.append(r)
    await b.close()
    return {"page": page, "errs": errs[:3], "rows": rows}
async def main():
    async with async_playwright() as p:
        for page in PAGES:
            r = await run(p, page)
            print(r["page"], r["errs"]); 
            for x in r["rows"]: print("  ", x)
asyncio.run(main())
