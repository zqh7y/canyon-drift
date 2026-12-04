# where a frame's time goes: each part of a game step and each layer of the drawing, average over 600 frames of driving
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 1280, "height": 760}, device_scale_factor=1.25)).new_page()
        await pg.goto("http://localhost:8765/prof_tmp.html?seed=21")
        await pg.wait_for_function("window.__drift !== undefined", timeout=30000)
        await pg.wait_for_timeout(3000)
        cdp = await pg.context.new_cdp_session(pg)
        for thr in [1, 4]:
            await cdp.send("Emulation.setCPUThrottlingRate", {"rate": thr})
            acc = {}
            for rep in range(5):
                r = await pg.evaluate("""(() => { window.UPROF = null; const pr = window.__drift.profile(120); const U = window.UPROF, o = {};
                    for (const k of ['plan', 'physicsAndDriver', 'mapBuild', 'effects']) o['step.' + k] = U[k] / U.n;
                    for (const k in pr) if (typeof pr[k] === 'number' && k !== 'update' && k !== 'renderTotal') o['draw.' + k] = pr[k];
                    return o; })()""")
                for k, v in r.items(): acc[k] = acc.get(k, 0) + v / 5
            tot = sum(acc.values())
            print(f"cpu x{thr}: total {tot:.2f} ms/frame")
            for k, v in sorted(acc.items(), key=lambda kv: -kv[1]): print(f"   {k:26s} {v:6.3f} ms  {100 * v / tot:5.1f}%")
        await b.close()
asyncio.run(main())
