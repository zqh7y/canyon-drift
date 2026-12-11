# the driver passing a car out on the other side of a mountain road, caught as it happens (TRIGGER=honk: the horn
# instead, on a mountain road).
#   python3 clip_pass.py SEED OUTDIR [from_s] [clips]
# Renders at twice the usual resolution and also writes, per frame, where your car is on screen (pos.json), so
# passmp4.py can make a sharp close-up that follows the car. Serve the repo on 8765 first.
import asyncio, base64, sys, os, collections, json
from playwright.async_api import async_playwright
SEED, OUT = sys.argv[1], sys.argv[2]
FROM = float(sys.argv[3]) if len(sys.argv) > 3 else 8
NCLIP = int(sys.argv[4]) if len(sys.argv) > 4 else 2
os.makedirs(OUT, exist_ok=True)
HONK = os.environ.get('TRIGGER') == 'honk'
PRE, POST = (20, 45) if HONK else (75, 90)
STEP = """(() => { const D = window.__drift, R = D.road; for (const pd of R.pads) pd.aiDone = pd.cpDone = true; D.COP.cool = 99;
  const n0 = D.HORN.n, ps0 = D.playerRoad(), s0 = ps0.s, ahead = D.TRAF.cars.filter(t => t.live && t.dir > 0 && !t.hwy && t.s > s0);
  D.advance(1 / 30); const ps = D.playerRoad();
  const passed = (HONK ? D.HORN.n > n0 : ahead.some(t => t.live && t.s < ps.s) && ps.lat < -10) && (R.pts[D.car.hint].hwy || 0) < 0.05;
  const v = D.view, LZ = v[0] * D.cam.z, sx = (v[2] >> 1) + (D.car.x - v[4]) * LZ, sy = (v[3] >> 1) + (D.car.y - v[5]) * LZ;
  return [passed, document.getElementById('game').toDataURL('image/jpeg', 0.9), Math.round(sx), Math.round(sy)]; })()"""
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
        await pg.evaluate("(([t]) => { const D = window.__drift; D.TEST.noTier = true; D.LAB.newsT = 0; D.LAB.cloudNews = false; while (D.T < t) { for (const pd of D.road.pads) pd.aiDone = pd.cpDone = true; D.COP.cool = 99; D.advance(0.1); } D.setQ(2); })", [FROM])
        # (which side the other way's cars keep to, so "lat < 0" can be checked as the far side)
        side = await pg.evaluate("(() => { const D = window.__drift; const c = D.TRAF.cars.filter(t => t.live && !t.hwy); const m = d => { const a = c.filter(t => t.dir === d); return a.length ? Math.round(a.reduce((u, t) => u + t.lat, 0) / a.length) : null; }; return [m(1), m(-1)]; })()")
        print('mean lat: going your way', side[0], ' coming the other way', side[1], flush=True)
        ring = collections.deque(maxlen=PRE); after = None; got = []; clips = 0
        for f in range(30 * 200):
            r = await pg.evaluate(STEP.replace("HONK", "true" if HONK else "false"))
            fr = (r[1], r[2], r[3])
            if after is None:
                ring.append(fr)
                if r[0]: after = POST; got = list(ring); print('pass at frame', f, flush=True)
            else:
                got.append(fr); after -= 1
                if after <= 0:
                    pos = []
                    for k, (u, x, y) in enumerate(got):
                        open(f"{OUT}/c{clips}_{k:04d}.jpg", 'wb').write(base64.b64decode(u.split(',')[1])); pos.append([x, y])
                    json.dump(pos, open(f"{OUT}/c{clips}_pos.json", 'w'))
                    clips += 1; after = None; ring.clear()
                    if clips >= NCLIP: break
        print('clips', clips, 'errors', errs)
        await b.close()
asyncio.run(main())
