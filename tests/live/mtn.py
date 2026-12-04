# mountain roads with traffic: pace, slow time, hits, passes, honks. python3 mtn.py SEED SECS "cfg"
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
        await pg.goto(f"http://localhost:{__import__('os').environ.get('PORT', '8765')}/index.html?seed={SEED}")
        for k in range(60):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!(window.__drift && window.__drift.ready)"): break
        await pg.evaluate("window.requestAnimationFrame = () => 0"); await pg.wait_for_timeout(100)
        out = await pg.evaluate("""(([secs, cfg]) => { const D = window.__drift, R = D.road, c = D.car; D.TEST.noTier = true; D.LAB.newsT = 0; D.LAB.cloudNews = false; eval(cfg); D.TEST.hitLog = [];
          D.advance(2); D.resetStats(); D.TEST.hitLog.length = 0; const HK = [], WHY = {}; let fol = 0, left = 0, tn = 0, tleft = 0, n = 0, sp = 0, slow = 0, hw = 0, tg = 0;
          for (let t = 0; t < secs * 4; t++) {
            for (const pd of R.pads) pd.aiDone = pd.cpDone = true;
            D.COP.cool = 99;
            D.advance(0.25);
            for (const tc of D.TRAF.cars) { if (!tc.live) continue; if (tc.honkT > -9 && tc.honkT > (tc._seenHonk || -9)) { tc._seenHonk = tc.honkT; HK.push({ tc, t: D.T, sty: tc.style, hwy: tc.hwy, done: null }); } }
            for (const h of HK) if (h.done === null) { if (!h.tc.live) h.done = 'gone'; else if (!h.tc.ahead) h.done = +(D.T - h.t).toFixed(1); else if (D.T - h.t > 8) h.done = 'stuck'; }
            const p = R.pts[c.hint]; if ((p.hwy || 0) > 0.05) { hw++; continue; }
            n++; if (D.DODGE.follow) { fol++; WHY[D.DODGE.why || '?'] = (WHY[D.DODGE.why || '?'] || 0) + 1; } if ((D.AI ? 0 : 0) || false) {} sp += c.speed; tg += Math.max(c.speed, D.tgtV || 0); if (c.speed < 0.6 * (D.tgtV || 0)) slow++; { const q = D.playerRoad(); if (q.lat < -12) left++; let nearC = false; for (const tc of D.TRAF.cars) if (tc.live && Math.abs(tc.s - q.s) < 1200) nearC = true; if (nearC) { tn++; if (q.lat < -12) tleft++; } }
          }
          return { why: WHY, fol: +(fol / Math.max(1, n)).toFixed(3), hits: D.TEST.hitLog, left: +(left / Math.max(1, n)).toFixed(3), tleft: +(tleft / Math.max(1, tn)).toFixed(3), tn, hk: HK.map(h => [h.sty, h.hwy ? 'H' : 'M', h.done]), n, hw, v: Math.round(sp / Math.max(1, n)), tgt: Math.round(tg / Math.max(1, n)), slow, honks: D.HORN.n, stats: D.stats };
        })""", [SECS, CFG])
        print(json.dumps(out)); print('errors', errs)
        await b.close()
asyncio.run(main())
