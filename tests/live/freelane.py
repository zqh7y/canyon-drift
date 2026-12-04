# the highway: how many cars are in each lane ahead of you (0..2600 px), sampled; the free lane should stay clear.
# Also: honks, lane moves, styles. python3 freelane.py SEED SECONDS
import asyncio, json, sys
from playwright.async_api import async_playwright
SEED, SECS = sys.argv[1], int(sys.argv[2]); CFG = sys.argv[3] if len(sys.argv) > 3 else ''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await (await b.new_context(viewport={"width": 412, "height": 868})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.add_init_script("{ let a = (" + SEED + " * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }")
        await pg.add_init_script("try { localStorage.clear(); } catch (e) {}")
        await pg.goto(f"http://localhost:8765/index.html?seed=7")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.evaluate("window.requestAnimationFrame = () => 0"); await pg.wait_for_timeout(100)
        out = await pg.evaluate("""(([secs, cfg]) => { const D = window.__drift, R = D.road; D.TEST.noTier = true; eval(cfg); D.LAB.newsT = 0; D.LAB.cloudNews = false;
          // onto the bridge
          for (let k = 0; k < 40; k++) { D.ensure(D.car.y - 3000 * k); let f = false; for (let i = 0; i < R.fin; i++) if ((R.pts[i].hwy || 0) > 0.99) { f = true; break; } if (f) break; }
          let i = 0; while (i < R.fin - 1 && !((R.pts[i].hwy || 0) > 0.99)) i++; while (i < R.fin - 1 && R.pts[i].s < R.pts[Math.max(0, i - 1)].s + 1500) i++;
          const p = R.pts[i], c = D.car; c.x = p.x; c.y = p.y; c.a = p.a; c.vx = Math.sin(p.a) * 380; c.vy = -Math.cos(p.a) * 380; c.w = 0; c.hint = i; c.hold = false; c.orbit = null; D.cam.x = c.x; D.cam.y = c.y - 250;
          for (const pd of R.pads) pd.aiDone = pd.cpDone = true;
          D.advance(4); D.resetStats();
          const H = D.TRAFH, cnt = [0, 0, 0, 0], inFree = [], lanes = [], styles = [0, 0, 0, 0]; let walls = 0, n = 0, shifts = 0, lastFree = H.free, sp = 0;
          for (let t = 0; t < secs * 4; t++) {
            for (const pd of R.pads) pd.aiDone = pd.cpDone = true;
            D.advance(0.25); const ps = D.playerRoad(); if ((R.pts[c.hint].hwy || 0) < 0.95) continue;
            n++; sp += c.speed; if (H.free !== lastFree) { shifts++; lastFree = H.free; }
            let k = 0;
            for (const tc of D.TRAF.cars) if (tc.live && tc.hwy && tc.s > ps.s + 200 && tc.s < ps.s + 2600) { const ln = Math.max(0, Math.min(3, Math.round((tc.lat + 120) / 60 - 0.5))); cnt[ln]++; if (ln === H.free) k++; }
            inFree.push(k);
            { const A = []; for (const tc of D.TRAF.cars) if (tc.live && tc.hwy && tc.s > ps.s + 100 && tc.s < ps.s + 2600) A.push([tc.s, Math.max(0, Math.min(3, Math.round((tc.lat + 120) / 60 - 0.5)))]);
              A.sort((a, b) => a[0] - b[0]); let wall = false;
              for (let a = 0; a < A.length && !wall; a++) { const m = new Set(); for (let b = a; b < A.length && A[b][0] - A[a][0] < 300; b++) m.add(A[b][1]); if (m.size >= 4) wall = true; }
              if (wall) walls++; }
          }
          for (const tc of D.TRAF.cars) if (tc.live && tc.style !== undefined) styles[tc.style]++;
          return { walls, n, v: Math.round(sp / Math.max(1, n)), free: H.free, shifts, inFreeAvg: +(inFree.reduce((a, b) => a + b, 0) / Math.max(1, inFree.length)).toFixed(2), inFreeMax: Math.max(...inFree), perLaneAvg: cnt.map(x => +(x / Math.max(1, n)).toFixed(2)), honks: D.HORN ? D.HORN.n : '?', stats: D.stats, styles };
        })""", [SECS, CFG])
        print(json.dumps(out)); print('errors', errs)
        await b.close()
asyncio.run(main())
