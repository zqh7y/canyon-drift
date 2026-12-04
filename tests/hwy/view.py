import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2.625)).new_page()
        await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
        await pg.goto("http://localhost:8765/index.html?seed=7")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        r = await pg.evaluate("""(() => { const D = window.__drift, c = D.car; const z = D.toScreen(c.x, c.y)[2]; return { lz: z, cssH: innerHeight, canvasH: document.querySelector('canvas').height, worldTall: document.querySelector('canvas').height / z }; })()""")
        print(json.dumps(r))
        await b.close()
asyncio.run(main())
