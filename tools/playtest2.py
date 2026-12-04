"""Fast-forward playtest using the hidden __drift.advance() hook."""
import asyncio
import json
import sys
import time
from pathlib import Path

from playwright.async_api import async_playwright

URL = sys.argv[1]
OUT = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)

STATE = """(() => { const D = window.__drift, c = D.car;
  return { T: +D.T.toFixed(1), x: Math.round(c.x), y: Math.round(c.y), speed: Math.round(c.speed), slip: +c.slip.toFixed(2),
           charge: +c.charge.toFixed(2), hold: c.hold, onPad: D.onPad(), padAhead: D.padAhead(), chunks: D.chunks.size,
           air: D.flying.length, smoke: D.smoke.length, birds: D.birdsAir.length }; })()"""


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await browser.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2, is_mobile=True, has_touch=True)
        page = await ctx.new_page()
        logs = []
        page.on("console", lambda m: logs.append(f"{m.type}: {m.text}"))
        page.on("pageerror", lambda e: logs.append(f"PAGEERROR: {e}"))
        await page.goto(URL)
        await page.wait_for_function("window.__drift !== undefined", timeout=20000)
        await page.evaluate("window.__drift.TEST.auto = true")
        out = []

        async def shot(name, sec):
            t = time.time()
            await page.evaluate(f"window.__drift.advance({sec})")
            dt = time.time() - t
            await page.screenshot(path=str(OUT / name))
            s = await page.evaluate(STATE)
            s.update(shot=name, adv_ms_per_sim_s=round(dt * 1000 / max(sec, 0.001)))
            out.append(s)

        await shot("a_start.png", 1.6)
        await shot("b_road.png", 4)
        # run until we reach a drift pad
        for _ in range(80):
            if await page.evaluate("window.__drift.onPad()"):
                break
            await page.evaluate("window.__drift.advance(0.5)")
        await shot("c_pad_enter.png", 0.3)
        await page.evaluate("window.__drift.TEST.donut = true")
        await shot("d_donuts.png", 4.5)
        await page.evaluate("window.__drift.TEST.donut = false")
        await shot("e_leave.png", 2.5)
        await shot("f_later.png", 12)
        print(json.dumps(out, indent=1))
        print("LOGS:")
        for l in logs[:40]:
            print(" ", l)
        await browser.close()

asyncio.run(main())
