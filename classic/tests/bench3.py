# total work per frame (game step + drawing), three builds, interleaved rounds, normal and 4x slower CPU
import asyncio, statistics as st
from playwright.async_api import async_playwright
PAGES = ['bench_forest.html', 'bench_presmoke.html', 'bench_now.html']
async def one(p, page):
    b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
    pg = await (await b.new_context(viewport={"width": 1280, "height": 760}, device_scale_factor=1.25)).new_page()
    await pg.goto(f"http://localhost:8765/{page}?seed=21")
    await pg.wait_for_function("window.__drift !== undefined", timeout=30000)
    await pg.wait_for_timeout(3000)
    cdp = await pg.context.new_cdp_session(pg)
    r = {}
    for thr in [1, 4]:
        await cdp.send("Emulation.setCPUThrottlingRate", {"rate": thr})
        vals = []
        for _ in range(4):
            pr = await pg.evaluate("window.__drift.profile(90)")
            vals.append(pr['update'] + pr['renderTotal'])
        r[thr] = st.median(vals)
    await b.close()
    return r
async def main():
    res = {pg: {1: [], 4: []} for pg in PAGES}
    async with async_playwright() as p:
        for rnd in range(3):
            for pg in PAGES:
                r = await one(p, pg)
                for t in (1, 4): res[pg][t].append(r[t])
    for pg in PAGES:
        print(f"{pg:20s} normal CPU {st.median(res[pg][1]):.2f} ms/frame   4x slower CPU {st.median(res[pg][4]):.2f} ms/frame   (rounds: {[round(v, 2) for v in res[pg][4]]})")
asyncio.run(main())
