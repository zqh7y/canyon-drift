# the racer's name tag over their car and the gap stroke up the right edge, caught in a race:
#   python3 racetag.py W H SEED RIVAL OUT [clipframes]
# Starts a race at the first lot, then writes OUT_near.png (their car on the screen, the tag over it), OUT_ahead.png
# (them in front: the seal up the stroke) and OUT_crop.png (the tag, close). With clipframes it also writes
# OUT_f0000.jpg… from the go, every 1/30 s, for a clip. Serve the repo on 8765 first.
import asyncio, base64, sys
from playwright.async_api import async_playwright
W, H, SEED, RIV, OUT = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), sys.argv[5]
CLIP = int(sys.argv[6]) if len(sys.argv) > 6 else 0
WHERE = """(() => { const D = window.__drift, o = D.RACE.opp; if (!o || o.lost) return null; const v = D.view, LZ = v[0] * D.cam.z, c = o.car;
  const sx = (v[2] >> 1) + (c.x - v[4]) * LZ, sy = (v[3] >> 1) + (c.y - v[5]) * LZ;
  return [sx / v[2], sy / v[3], Math.round(D.carS(D.car) - D.carS(c)), D.RACE.state, Math.round(sx), Math.round(sy)]; })()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": W, "height": H}, device_scale_factor=3)).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.add_init_script("{ let a = (" + SEED + " * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
        await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
        await pg.goto(f"http://localhost:8765/index.html?seed={SEED}")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready && window.__drift.rivalsIn >= 24)"): break
        await pg.evaluate("window.requestAnimationFrame = () => 0"); await pg.wait_for_timeout(100)
        ok = await pg.evaluate("""(([riv]) => { const D = window.__drift; D.TEST.noTier = true; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.ECON.rivalN = riv; D.SCORE.total = 5e7;
          for (let k = 0; k < 6000 && D.CP.state !== 'wait'; k++) D.advance(1 / 15);
          D.advance(1); D.RACE.pick = 0; if (!D.raceStart()) return false;
          for (let k = 0; k < 4000 && D.RACE.state !== 'count'; k++) D.advance(1 / 15);
          return D.RACE.state; })""", [RIV])
        print('state', ok, flush=True)
        shot = lambda: pg.evaluate("document.getElementById('game').toDataURL('image/png')")
        save = lambda u, f: open(f, 'wb').write(base64.b64decode(u.split(',')[1]))
        n = 0
        if CLIP:
            for k in range(CLIP):
                u = await pg.evaluate("(() => { window.__drift.advance(1 / 30); return document.getElementById('game').toDataURL('image/jpeg', 0.88); })()")
                save(u, f"{OUT}_f{k:04d}.jpg")
        near = ahead = False
        for k in range(30 * 120):
            w = await pg.evaluate("(() => { window.__drift.advance(1 / 30); return " + WHERE + "; })()")
            if not w: continue
            if not near and w[3] == 'go' and 0.12 < w[0] < 0.88 and 0.15 < w[1] < 0.85:
                save(await shot(), f"{OUT}_near.png"); near = True; print('near', w, flush=True)
                from PIL import Image
                im = Image.open(f"{OUT}_near.png"); sx, sy = w[4], w[5]
                im.crop((max(0, sx - 90), max(0, sy - 110), sx + 90, sy + 50)).resize((360, 320)).save(f"{OUT}_crop.png")
            if not ahead and w[3] == 'go' and w[2] < -150:
                save(await shot(), f"{OUT}_ahead.png"); ahead = True; print('ahead', w, flush=True)
            if near and ahead: break
        print('near', near, 'ahead', ahead, 'errors', errs)
        await b.close()
asyncio.run(main())
