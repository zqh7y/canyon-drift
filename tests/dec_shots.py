# the decisions in the real page: wait for each to come up, screenshot it (buttons included), tap a side, see the result
import asyncio, json, sys
from playwright.async_api import async_playwright
SEED = sys.argv[1] if len(sys.argv) > 1 else '3'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=1)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:400]))
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        got = []; t = 0; side = 'L'
        while t < 150 and len(got) < 5:
            await pg.wait_for_timeout(200); t += 0.2
            st = await pg.evaluate("(() => { const D = window.__drift; return D && D.DEC.on ? { title: D.DEC.on.title, t: +D.DEC.t.toFixed(2) } : null; })()")
            if not st or st['t'] < 0.6: continue
            f = f'/tmp/phys/dec_{SEED}_{len(got)}.png'; await pg.screenshot(path=f)
            btns = await pg.evaluate("(() => ['decL', 'decR'].map(id => { const b = document.getElementById(id), r = b.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2, b.textContent]; }))()")
            x, y, label = btns[0] if side == 'L' else btns[1]
            await pg.mouse.click(x, y)
            await pg.wait_for_timeout(700)
            after = await pg.evaluate("(() => { const D = window.__drift; return { on: !!D.DEC.on, rep: +D.DEC.rep.toFixed(2), stats: D.DEC.stats, capS: Math.round(D.DEC.capS), boostS: Math.round(D.DEC.boostS) }; })()")
            f2 = f'/tmp/phys/dec_{SEED}_{len(got)}_after.png'; await pg.screenshot(path=f2)
            got.append([st['title'], side, label, after, f, f2]); side = 'R' if side == 'L' else 'L'
        print(json.dumps({"errs": errs[:3], "got": got}, indent=0))
        await b.close()
asyncio.run(main())
