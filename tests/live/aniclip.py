# animals as they happen on the mountain roads, close up: python3 aniclip.py SEED OUT [from_s] [clips]
# Renders at twice the usual resolution; each clip starts a moment before an animal steps onto the road and follows
# it (OUT/cN_pos.json: its screen position per frame) until a second after it's gone. Also checks the rule: a ground
# animal is never drawn off the asphalt. passmp4.py (AT=0.45) makes the close-up mp4. Serve the repo on 8765 first.
import asyncio, base64, sys, os, collections, json
from playwright.async_api import async_playwright
SEED, OUT = sys.argv[1], sys.argv[2]
FROM = float(sys.argv[3]) if len(sys.argv) > 3 else 6
NCLIP = int(sys.argv[4]) if len(sys.argv) > 4 else 3
os.makedirs(OUT, exist_ok=True)
PRE, POST = 20, 30
STEP = """(() => { const D = window.__drift, R = D.road; for (const pd of R.pads) pd.aiDone = pd.cpDone = true; D.COP.cool = 99; D.ANI.t = Math.min(D.ANI.t, 1.5);
  D.advance(1 / 30);
  const v = D.view, LZ = v[0] * D.cam.z, scr = m => [(v[2] >> 1) + (m.x - v[4]) * LZ, (v[3] >> 1) + (m.y - v[5]) * LZ];
  const L = D.ANI.list.filter(m => m.kind !== 'owl');
  // (the rule: on the ground, drawn only while on the asphalt)
  let bad = 0; for (const m of L) { const ri = D.roadInfoAt(m.x, m.y, m.i); if (m.on !== (Math.abs(ri.lat) < ri.hw)) bad++; }
  const vis = L.filter(m => m.on).map(m => [m.kind, m.st, ...scr(m).map(Math.round)]);
  return [vis, L.map(m => m.kind + ':' + m.st).join(' '), bad, document.getElementById('game').toDataURL('image/jpeg', 0.9)]; })()"""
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
        ring = collections.deque(maxlen=PRE); got = None; clips = 0; seen = 0; bad = 0; ends = collections.Counter(); last = None
        for f in range(30 * 240):
            vis, allst, b_, u = await pg.evaluate(STEP)
            bad += b_
            if vis and not last: seen += 1
            last = vis
            if got is None:
                ring.append((u, None))
                inview = vis and 60 < vis[0][2] < 833 and 120 < vis[0][3] < 1700      # (only one that happens on the screen)
                if inview: got = list(ring); tail = POST; print('animal on the road at frame', f, vis, flush=True)
            else:
                pos = (vis[0][2], vis[0][3]) if vis else None
                got.append((u, pos))
                if not vis:
                    tail -= 1
                    if tail <= 0 or len(got) > 600:
                        pts = [q for _, q in got]
                        firstp = next(q for q in pts if q)
                        lastp = firstp; filled = []
                        for q in pts: lastp = q or lastp; filled.append(list(lastp))
                        for k, (uu, _) in enumerate(got): open(f"{OUT}/c{clips}_{k:04d}.jpg", 'wb').write(base64.b64decode(uu.split(',')[1]))
                        json.dump(filled, open(f"{OUT}/c{clips}_pos.json", 'w'))
                        clips += 1; got = None; ring.clear()
                        if clips >= NCLIP: break
        print('clips', clips, 'animals seen on the road', seen, 'drawn off the asphalt (frames x animals):', bad, 'errors', errs)
        await b.close()
asyncio.run(main())
