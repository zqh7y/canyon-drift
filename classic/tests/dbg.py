# time series of the driver: speed/target, slip/target, steering, spin, brake, lateral position vs line
import asyncio, sys, json
from playwright.async_api import async_playwright
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
PAGE, SEED, T0, SECS, OUT = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
SETUP = sys.argv[6] if len(sys.argv) > 6 else ''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 360, "height": 640})).new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(f"http://localhost:8765/{PAGE}?seed={SEED}")
        await pg.wait_for_function("window.__drift !== undefined", timeout=20000)
        if SETUP: await pg.evaluate(SETUP)
        await pg.evaluate(f"window.__drift.advance({T0}); window.__drift.TEST.dbg = true; window.__drift.takeDbg()")
        d = []
        for _ in range(int(SECS)):
            await pg.evaluate("window.__drift.advance(1)")
            d += await pg.evaluate("window.__drift.takeDbg()")
        await b.close()
    print('errors', errs[:2], len(d))
    t = [r[0] for r in d]
    fig, ax = plt.subplots(6, 1, figsize=(16, 17), sharex=True)
    ax[0].plot(t, [r[1] for r in d], label='speed'); ax[0].plot(t, [r[2] for r in d], label='target v'); ax[0].legend(); ax[0].grid()
    ax[1].plot(t, [57.3 * r[3] for r in d], label='slip deg'); ax[1].plot(t, [57.3 * r[4] for r in d], label='target slip'); ax[1].plot(t, [57.3 * r[5] for r in d], label='steer deg', alpha=0.7); ax[1].legend(); ax[1].grid()
    ax[2].plot(t, [r[6] for r in d], label='spin'); ax[2].plot(t, [100 * r[7] for r in d], label='brake x100'); ax[2].plot(t, [r[13] for r in d], label='rear slide'); ax[2].plot(t, [r[16] for r in d], label='front slide', alpha=0.6); ax[2].legend(); ax[2].grid()
    ax[3].plot(t, [r[8] for r in d], label='lat'); ax[3].plot(t, [r[9] for r in d], label='line'); ax[3].axhline(60, color='k'); ax[3].axhline(-60, color='k'); ax[3].legend(); ax[3].grid()
    ax[4].plot(t, [r[10] for r in d], label='wanted turn rate'); ax[4].plot(t, [r[11] for r in d], label='yaw rate'); ax[4].plot(t, [r[12] for r in d], label='hold dir'); ax[4].plot(t, [r[14] for r in d], label='road k x1000'); ax[4].legend(); ax[4].grid()
    ax[5].plot(t, [r[15] for r in d], label='ctl cost'); ax[5].set_yscale('log'); ax[5].legend(); ax[5].grid()
    plt.tight_layout(); plt.savefig(OUT, dpi=55)
    json.dump(d, open(OUT + '.json', 'w'))
asyncio.run(main())
