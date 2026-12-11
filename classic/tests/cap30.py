# browser capped at 30 fps (like Chrome's Energy Saver): the game must not freeze or degrade for nothing
import asyncio, sys
from playwright.async_api import async_playwright
CAP = """(() => { const raf = window.requestAnimationFrame.bind(window); let flip = false;
  window.requestAnimationFrame = cb => raf(function skip(t) { flip = !flip; if (flip) raf(skip); else cb(t); }); })();"""
async def main():
    mode = sys.argv[1]
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 1280, "height": 860})
        if mode == 'cap30': await ctx.add_init_script(CAP)
        pg = await ctx.new_page()
        if mode.startswith('cpu'):
            cdp = await ctx.new_cdp_session(pg); await cdp.send('Emulation.setCPUThrottlingRate', {'rate': float(mode[3:])})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
        await pg.goto("http://localhost:8765/index.html?seed=8")
        await pg.wait_for_function("window.__drift !== undefined", timeout=30000)
        prevT = None
        for k in range(26):
            await pg.wait_for_timeout(3000)
            st = await pg.evaluate("[window.__drift.fps, window.__drift.view[2] + 'x' + window.__drift.view[3], window.__drift.q, +window.__drift.T.toFixed(1)]")
            note = ''
            if prevT is not None and st[3] - prevT < 2.0: note = '  <-- game paused/slow'
            prevT = st[3]
            if k % 2 == 1 or note: print(f"t={3 * (k + 1):3d}s fps={st[0]:3d} canvas={st[1]:9s} quality={st[2]:.2f} gameT={st[3]}{note}")
        print('errors', errs[:2])
        await b.close()
asyncio.run(main())
