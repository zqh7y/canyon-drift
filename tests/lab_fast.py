import asyncio, json, sys
from playwright.async_api import async_playwright
PAGE = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto(f"http://localhost:8765/{PAGE}?seed=5")
        await pg.wait_for_timeout(5000)
        async def click(txt):
            for bt in await pg.query_selector_all("button"):
                if txt in ((await bt.inner_text()) or ""): await bt.click(); return True
            return False
        await click("AI LAB"); await pg.wait_for_timeout(1000)
        out = {}
        for label in ["default", "MAX"]:
            if label == "MAX":
                for _ in range(6):
                    t = await pg.evaluate("window.__drift.LAB.speed")
                    if t >= 999: break
                    await click("SPEED"); await pg.wait_for_timeout(200)
            g0 = await pg.evaluate("[window.__drift.LAB.gen, window.__drift.LAB.speed, performance.now()]")
            await pg.evaluate("window.__drift.jsTimes()")
            await pg.wait_for_timeout(15000)
            g1 = await pg.evaluate("(() => { const D = window.__drift, j = D.jsTimes(); return [D.LAB.gen, D.fps, j[0], j[1], performance.now(), !!D.LAB.exam, D.LAB.ver, D.LAB.streak]; })()")
            out[label] = {"speed": g0[1], "gens": g1[0] - g0[0], "secs": round((g1[4] - g0[2]) / 1000, 1), "fps": g1[1], "updMs": g1[2], "renMs": g1[3], "exam": g1[5], "ver": g1[6], "form": g1[7]}
            await pg.screenshot(path=f"/tmp/phys/labfast_{label}.png")
        await click("SHARE BRAIN"); await pg.wait_for_timeout(500)
        msg1 = await pg.evaluate("window.__drift.LAB.msg")
        await pg.evaluate("window.__drift.LAB.champ = window.__drift.LAB.champ.map(v => v * 0.99)")
        await click("SHARE BRAIN"); await pg.wait_for_timeout(800)
        box = await pg.evaluate("(() => { const b = document.getElementById('brainBox'); return b ? [b.firstChild.textContent, b.querySelector('textarea').value] : null; })()")
        await pg.screenshot(path="/tmp/phys/labfast_share.png")
        print(json.dumps({"errs": errs[:3], "runs": out, "share1": msg1, "box": box}))
        await b.close()
asyncio.run(main())
