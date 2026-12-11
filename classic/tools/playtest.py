"""Headless playtest: load the game on a phone-sized viewport, drive it with a
simple 'player' that holds through corners, grab screenshots + console errors."""
import asyncio
import json
import sys
from pathlib import Path

from playwright.async_api import async_playwright

URL = sys.argv[1]
OUT = Path(sys.argv[2])
SHOTS = [float(x) for x in (sys.argv[3] if len(sys.argv) > 3 else "2.5,5,8,11,14,17").split(",")]
AUTO = (sys.argv[4] if len(sys.argv) > 4 else "auto")
OUT.mkdir(parents=True, exist_ok=True)

DRIVER = """
(() => {
  const D = window.__drift;
  let holding = false;
  window.__driver = setInterval(() => {
    const c = D.car, P = D.road.pts;
    if (!P.length) return;
    // aim at a point ahead on the road; hold while the angle is large
    let best = 0, bd = 1e18;
    const i0 = Math.max(0, c.hint - 40), i1 = Math.min(P.length - 1, c.hint + 40);
    for (let i = i0; i <= i1; i++) { const d = (P[i].x - c.x) ** 2 + (P[i].y - c.y) ** 2; if (d < bd) { bd = d; best = i; } }
    const j = Math.min(P.length - 1, best + 18);
    const tx = P[j].x - c.x, ty = P[j].y - c.y;
    const sp = Math.hypot(c.vx, c.vy) || 1, ux = c.vx / sp, uy = c.vy / sp;
    const ang = Math.atan2(ux * ty - uy * tx, ux * tx + uy * ty);
    const want = Math.abs(ang) > 0.16;
    if (want && !holding) { D.setHold(true); holding = true; }
    else if (holding && (Math.abs(ang) < 0.05 || Math.sign(ang) !== c.dir)) { D.setHold(false); holding = false; }
  }, 40);
})();
"""


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        ctx = await browser.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2, is_mobile=True, has_touch=True)
        page = await ctx.new_page()
        logs = []
        page.on("console", lambda m: logs.append(f"{m.type}: {m.text}"))
        page.on("pageerror", lambda e: logs.append(f"PAGEERROR: {e}"))
        await page.goto(URL)
        await page.wait_for_function("window.__drift !== undefined", timeout=20000)
        if AUTO == "auto":
            await page.evaluate(DRIVER)
        t0 = await page.evaluate("performance.now()")
        stats = []
        for t in SHOTS:
            while True:
                now = (await page.evaluate("performance.now()") - t0) / 1000
                if now >= t:
                    break
                await asyncio.sleep(min(0.25, t - now))
            name = OUT / f"shot_{t:05.1f}.png"
            await page.screenshot(path=str(name))
            s = await page.evaluate("""(() => { const D = window.__drift; const c = D.car;
              return { T: +D.T.toFixed(2), fps: D.fps, x: Math.round(c.x), y: Math.round(c.y), speed: Math.round(c.speed),
                       slip: +c.slip.toFixed(2), charge: +c.charge.toFixed(2), hold: c.hold, chunks: D.chunks.size,
                       air: D.flying.length, smoke: D.smoke.length, birds: D.birdsAir.length }; })()""")
            stats.append({"shot": name.name, **s})
        print(json.dumps(stats, indent=1))
        print("LOGS:")
        for l in logs[:40]:
            print(" ", l)
        await browser.close()

asyncio.run(main())
