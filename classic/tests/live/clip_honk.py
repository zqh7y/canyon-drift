# the horn on a mountain road, caught as it happens: python3 clip_honk.py SEED OUTDIR [from_s]
import asyncio, base64, sys, os, collections
from playwright.async_api import async_playwright
SEED, OUT = sys.argv[1], sys.argv[2]; FROM = float(sys.argv[3]) if len(sys.argv) > 3 else 30
os.makedirs(OUT, exist_ok=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868}, device_scale_factor=2)).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.add_init_script("{ let a = (" + SEED + " * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
        await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.evaluate("window.requestAnimationFrame = () => 0"); await pg.wait_for_timeout(100)
        await pg.evaluate("(([t]) => { const D = window.__drift; D.TEST.noTier = true; D.LAB.newsT = 0; D.LAB.cloudNews = false; while (D.T < t) { for (const pd of D.road.pads) pd.aiDone = pd.cpDone = true; D.COP.cool = 99; D.advance(0.1); } })", [FROM])
        ring = collections.deque(maxlen=60); after = None; got = []
        for f in range(30 * 120):
            r = await pg.evaluate("(() => { const D = window.__drift, R = D.road; for (const pd of R.pads) pd.aiDone = pd.cpDone = true; D.COP.cool = 99; const n = D.HORN.n; D.advance(1 / 30); return [D.HORN.n > n && (R.pts[D.car.hint].hwy || 0) < 0.05, document.getElementById('game').toDataURL('image/jpeg', 0.9)]; })()")
            if after is None:
                ring.append(r[1])
                if r[0]: after = 150; got = list(ring); print('honk at frame', f)
            else:
                got.append(r[1]); after -= 1
                if after <= 0: break
        for k, u in enumerate(got): open(f"{OUT}/f{k:04d}.jpg", 'wb').write(base64.b64decode(u.split(',')[1]))
        print('frames', len(got), 'errors', errs)
        await b.close()
asyncio.run(main())
