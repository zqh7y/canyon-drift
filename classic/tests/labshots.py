# the AI lab in the browser: press the button, let it train at x4, take screenshots
import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)).new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto("http://localhost:8765/index.html?seed=" + sys.argv[1])
        await pg.wait_for_function("window.__drift !== undefined", timeout=30000)
        await pg.wait_for_timeout(4000)
        await pg.click('text=AI LAB')
        await pg.wait_for_timeout(300)
        for k, w in enumerate([1500, 3000, 5000, 9000, 12000, 15000]):
            await pg.wait_for_timeout(w if k == 0 else w - [1500, 3000, 5000, 9000, 12000, 15000][k - 1])
            await pg.screenshot(path=f'/tmp/phys/lab_{k}.png')
        st = await pg.evaluate("[window.__drift.LAB.gen, window.__drift.LAB.best, window.__drift.LAB.pop.length, window.__drift.fps, window.__drift.LAB.speed]")
        await pg.click('text=BACK TO DRIVING')
        await pg.wait_for_timeout(2500)
        await pg.screenshot(path='/tmp/phys/lab_back.png')
        st2 = await pg.evaluate("[window.__drift.LAB.on, window.__drift.PCTL.a0, window.__drift.car.speed]")
        print('lab', st, 'after', st2, 'errors', errs[:3])
        await b.close()
asyncio.run(main())
