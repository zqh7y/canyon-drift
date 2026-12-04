# the shipped brain in the browser: a new player, and a player with a saved v3 brain
import asyncio, json
from playwright.async_api import async_playwright
OLD = {"v": 3, "gen": 25, "ver": 3, "pop": [[0.5] * 14] * 4, "champ": [0.6] * 14}
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        out = {}
        # a new player
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
        await pg.goto("http://localhost:8765/index.html?seed=5")
        await pg.wait_for_function("window.__drift !== undefined", timeout=30000)
        await pg.wait_for_timeout(4300)
        await pg.screenshot(path='/tmp/phys/ship_new.png')
        out['new'] = await pg.evaluate("[window.__drift.LAB.ver, window.__drift.LAB.gen, window.__drift.LAB.shipped, document.querySelector('button').textContent, window.__drift.fps]")
        await pg.reload(); await pg.wait_for_function("window.__drift !== undefined", timeout=30000); await pg.wait_for_timeout(4000)
        out['new_reload'] = await pg.evaluate("[window.__drift.LAB.ver, window.__drift.LAB.gen, window.__drift.LAB.cloudNews || false]")
        # reset is remembered
        await pg.click('text=/AI LAB/'); await pg.wait_for_timeout(800)
        await pg.click('text=RESET BRAIN'); await pg.click('text=TAP AGAIN TO FORGET ALL'); await pg.wait_for_timeout(800)
        await pg.click('text=BACK TO DRIVING'); await pg.wait_for_timeout(500)
        await pg.reload(); await pg.wait_for_function("window.__drift !== undefined", timeout=30000); await pg.wait_for_timeout(3000)
        out['after_reset_reload'] = await pg.evaluate("[window.__drift.LAB.ver, window.__drift.LAB.gen, !!window.__drift.LAB.champ, document.querySelector('button').textContent]")
        out['errors_new'] = errs[:3]
        await ctx.close()
        # a player who already trained a v3 in the lab
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)
        await ctx.add_init_script("localStorage.setItem('canyonDriftLab', " + json.dumps(json.dumps(OLD)) + ")")
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
        await pg.goto("http://localhost:8765/index.html?seed=5")
        await pg.wait_for_function("window.__drift !== undefined", timeout=30000)
        await pg.wait_for_timeout(4300)
        await pg.screenshot(path='/tmp/phys/ship_old.png')
        out['old'] = await pg.evaluate("[window.__drift.LAB.ver, window.__drift.LAB.gen, window.__drift.LAB.shipped, document.querySelector('button').textContent, JSON.stringify(window.__drift.LAB.champ).slice(0, 40)]")
        out['errors_old'] = errs[:3]
        await b.close()
        print(json.dumps(out))
asyncio.run(main())
