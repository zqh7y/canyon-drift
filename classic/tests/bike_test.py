import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto("http://localhost:8765/_test.html?seed=3")
        await pg.wait_for_timeout(9000)
        shots = []
        for k in range(6):
            info = await pg.evaluate("""(() => { const D = window.__drift, T = D.TRAF, c = D.car; let n = 0; const out = [];
              for (const tc of T.cars) { if (!tc.live) continue; const kk = D.OFF_KINDS[n % 6]; tc.kind = kk; tc.L = D.TRAF_LEN[kk]; tc.W = D.TRAF_W[kk]; tc.wb = tc.L * 0.6; n++;
                out.push([Math.round(tc.x - c.x), Math.round(tc.y - c.y), kk]); }
              return out; })()""")
            await pg.wait_for_timeout(1500)
            f = f"/tmp/phys/bike_{k}.png"; await pg.screenshot(path=f); shots.append([f, info])
        print(json.dumps({"errs": errs[:3], "shots": shots}))
        await b.close()
asyncio.run(main())
