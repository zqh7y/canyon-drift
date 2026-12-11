# the AI lab in the browser, sped up: screenshots of the moments that matter, frame cost, then back to driving
import asyncio, sys, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 1100, "height": 760}, device_scale_factor=1)
        pg = await ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto("http://localhost:8765/index.html?seed=" + sys.argv[1])
        await pg.wait_for_function("window.__drift !== undefined", timeout=30000)
        await pg.wait_for_timeout(5000)
        await pg.screenshot(path='/tmp/phys/l2_drive.png')
        await pg.click('text=AI LAB')
        await pg.wait_for_timeout(1500)
        await pg.screenshot(path='/tmp/phys/l2_start.png')
        await pg.click('text=SPEED x4')
        shots, t0, seen = [], 0, set()
        for i in range(200):
            await pg.wait_for_timeout(500)
            st = await pg.evaluate("(() => { const L = window.__drift.LAB; return [L.gen, L.msg, L.msgT, L.exam ? 1 : 0, !!L.champ, window.__drift.fps] })()")
            key = None
            if st[3] and 'exam' not in seen: key = 'exam'
            elif 'UPGRADED' in st[1] and st[2] > 2 and 'beat' not in seen: key = 'beat'
            elif 'ROAD' in st[1] and st[2] > 1.5 and 'road' not in seen and st[0] > 2: key = 'road'
            elif i == 30 and 'mid' not in seen: key = 'mid'
            if key:
                seen.add(key); await pg.screenshot(path=f'/tmp/phys/l2_{key}.png'); shots.append((key, st))
            if 'beat' in seen and 'exam' in seen and 'road' in seen and 'mid' in seen: break
        perf = await pg.evaluate("window.__drift.jsTimes()")
        st = await pg.evaluate("(() => { const L = window.__drift.LAB; return [L.gen, L.stage, !!L.champ, L.ver, window.__drift.fps] })()")
        await pg.click('text=BACK TO DRIVING')
        await pg.wait_for_timeout(2500)
        await pg.screenshot(path='/tmp/phys/l2_back.png')
        back = await pg.evaluate("[window.__drift.LAB.on, Math.round(window.__drift.car.speed), window.__drift.fps]")
        btn = await pg.evaluate("Array.from(document.querySelectorAll('button')).map(b => b.textContent + (b.style.display === 'none' ? '(hidden)' : ''))")
        await pg.reload()
        await pg.wait_for_function("window.__drift !== undefined", timeout=30000)
        await pg.wait_for_timeout(3000)
        again = await pg.evaluate("[window.__drift.LAB.gen, window.__drift.LAB.ver, !!window.__drift.LAB.champ, Array.from(document.querySelectorAll('button')).map(b => b.textContent)[0]]")
        print(json.dumps({'shots': shots, 'jsTimes': perf, 'labEnd': st, 'back': back, 'buttons': btn, 'reload': again, 'errors': errs[:3]}))
        await b.close()
asyncio.run(main())
