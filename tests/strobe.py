# strobe picture of the car: road edges + the car's outline every 0.1 s, coloured by speed; front marked
import asyncio, sys, json, math
from playwright.async_api import async_playwright
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
PAGE, SEED, SECS, OUT = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
PANELS = int(sys.argv[5]) if len(sys.argv) > 5 else 4
START = float(sys.argv[6]) if len(sys.argv) > 6 else 3
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 360, "height": 640})).new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(f"http://localhost:8765/{PAGE}?seed={SEED}")
        await pg.wait_for_function("window.__drift !== undefined", timeout=20000)
        await pg.evaluate(f"window.__drift.advance({START}); window.__drift.takeTrace(); window.__drift.TEST.trace = true; window.__drift.resetStats()")
        tr = []
        for _ in range(int(SECS / 2)):
            await pg.evaluate("window.__drift.advance(2)")
            tr += await pg.evaluate("window.__drift.takeTrace()")
        road = await pg.evaluate("window.__drift.roadDump(0, 100000)")
        st = await pg.evaluate("window.__drift.stats")
        await b.close()
    T = [t for t in tr if t[0] != 'hit']; H = [t for t in tr if t[0] == 'hit']
    print('errors', errs[:2], 'hits', len(H), 'samples', len(T))
    n = len(T); per = n // PANELS
    fig, axes = plt.subplots(1, PANELS, figsize=(5.5 * PANELS, 9))
    if PANELS == 1: axes = [axes]
    for k, ax in enumerate(axes):
        seg = T[k * per:(k + 1) * per]
        xs = [t[0] for t in seg]; ys = [t[1] for t in seg]
        x0, x1, y0, y1 = min(xs) - 120, max(xs) + 120, min(ys) - 120, max(ys) + 120
        for side in (-1, 1):
            pts = [(r[0] + r[2] * side * (r[4] if side < 0 else r[5]), r[1] + r[3] * side * (r[4] if side < 0 else r[5])) for r in road if x0 - 200 < r[0] < x1 + 200 and y0 - 200 < r[1] < y1 + 200]
            ax.plot([q[0] for q in pts], [q[1] for q in pts], '.', color='#666', ms=1.5)
            pts = [(r[0] + r[2] * side * r[7], r[1] + r[3] * side * r[7]) for r in road if x0 - 200 < r[0] < x1 + 200 and y0 - 200 < r[1] < y1 + 200]
            ax.plot([q[0] for q in pts], [q[1] for q in pts], '.', color='#ccc', ms=1)
        ax.plot(xs, ys, color='#888', lw=0.8)
        for j, t in enumerate(seg):
            if j % 3: continue
            x, y, a, sp = t[0], t[1], t[4], t[3]
            fx, fy = math.sin(a), -math.cos(a); rx, ry = -fy, fx
            L, W = 30, 13
            poly = [(x + fx * L + rx * W, y + fy * L + ry * W), (x + fx * L - rx * W, y + fy * L - ry * W), (x - fx * L - rx * W, y - fy * L - ry * W), (x - fx * L + rx * W, y - fy * L + ry * W)]
            c = plt.cm.viridis(min(1, sp / 400))
            ax.add_patch(Polygon(poly, closed=True, fill=False, ec=c, lw=0.9))
            ax.plot([x + fx * L * 0.6, x + fx * L], [y + fy * L * 0.6, y + fy * L], color='r', lw=1.4)
        for h in H:
            if x0 < h[1] < x1 and y0 < h[2] < y1: ax.plot(h[1], h[2], 'kx', ms=10, mew=2)
        ax.set_xlim(x0, x1); ax.set_ylim(y1, y0); ax.set_aspect('equal'); ax.set_title(f'{PAGE} seed {SEED} part {k+1}')
    plt.tight_layout(); plt.savefig(OUT, dpi=70)
    m = st['t'] / 60
    print('hits/min %.2f drift%% %.0f angle %.0f speed %.0f' % (st['hits'] / m, 100 * st['driftT'] / st['t'], 57.3 * st['angSum'] / max(0.01, st['driftT']), st['dist'] / st['t']))
asyncio.run(main())
