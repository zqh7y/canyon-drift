import asyncio, sys, json
from playwright.async_api import async_playwright
PAGE, SEED, TT = sys.argv[1], int(sys.argv[2]), [float(x) for x in sys.argv[3].split(',')]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 360, "height": 640})).new_page()
        await pg.goto(f"http://localhost:8765/{PAGE}?seed={SEED}")
        await pg.wait_for_function("window.__drift !== undefined", timeout=20000)
        now = 0
        for t in TT:
            await pg.evaluate(f"window.__drift.advance({t - now})"); now = t
            r = await pg.evaluate("window.__drift.ctlTable()")
            print('T', await pg.evaluate("window.__drift.T.toFixed(2)"), {k: v for k, v in r.items() if k != 'rows'}, 'steer', round(await pg.evaluate("window.__drift.CTL.d") * 57.3), 'spin', round(await pg.evaluate("window.__drift.CTL.spin")))
            for row in r['rows']: print('  ', row)
        await b.close()
asyncio.run(main())
