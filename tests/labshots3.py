# the lab mid-race, phone-shaped and desktop-shaped; checks errors, also after a reload with a learned brain
import asyncio, sys, json
from playwright.async_api import async_playwright
async def run(p, vw, vh, dpr, tag, seed, wait_ms, speed_clicks):
    b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
    pg = await (await b.new_context(viewport={"width": vw, "height": vh}, device_scale_factor=dpr)).new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
    await pg.goto("http://localhost:8765/index.html?seed=" + seed)
    await pg.wait_for_function("window.__drift !== undefined", timeout=30000)
    await pg.wait_for_timeout(4000)
    await pg.click('text=AI LAB')
    for _ in range(speed_clicks): await pg.click('text=/SPEED x/')
    out = []
    for k, w in enumerate(wait_ms):
        await pg.wait_for_timeout(w)
        await pg.screenshot(path=f'/tmp/phys/l3_{tag}_{k}.png')
        out.append(await pg.evaluate("(() => { const L = window.__drift.LAB; return [L.gen, L.t.toFixed(1), L.msg, L.pop.filter(g => !g.out && !g.done).length, window.__drift.fps] })()"))
    js = await pg.evaluate("window.__drift.jsTimes()")
    await pg.click('text=BACK TO DRIVING'); await pg.wait_for_timeout(1500)
    await pg.reload(); await pg.wait_for_function("window.__drift !== undefined", timeout=30000); await pg.wait_for_timeout(4000)
    after = await pg.evaluate("[window.__drift.fps, Math.round(window.__drift.car.speed), window.__drift.LAB.gen]")
    await b.close()
    return {'tag': tag, 'states': out, 'js': js, 'afterReload': after, 'errors': errs[:4]}
async def main():
    async with async_playwright() as p:
        r1 = await run(p, 412, 868, 2, 'phone', sys.argv[1], [2500, 2500, 6000], 0)
        print(json.dumps(r1))
asyncio.run(main())
