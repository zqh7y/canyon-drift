// Clips of the AI going up the middle (SPLIT) in ordinary driving: it drives a mountain road (SPLIT.p = 1, so it takes
// every chance), and whenever a car going its way is close ahead with one coming the other way not far off, it records
// frames (twice the usual resolution) with your car's screen position; a stretch is kept if it went up the middle and
// all three were side by side at some point (from 2 s before that to 1.5 s after).
// Then: python3 tests/live/passmp4.py OUT OUT/split.mp4 (a close-up that follows the car).
//   NODE_PATH=$(npm root -g) node tests/live/splitclip.js SEED OUT [clips] [max s]   (env CFG, PORT)
const { chromium } = require('playwright'), fs = require('fs');
const SEED = +(process.argv[2] || 25), OUT = process.argv[3] || '/tmp/splitclip', NC = +(process.argv[4] || 3), MAXS = +(process.argv[5] || 400), port = process.env.PORT || 8765;
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const pg = await (await B.newContext({ viewport: { width: 412, height: 868 }, deviceScaleFactor: 2 })).newPage();
  const errs = []; pg.on('pageerror', e => errs.push(String(e)));
  await pg.addInitScript(sd => { let a = (sd * 2654435761) >>> 0;
    Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    try { localStorage.clear(); } catch (_) {} }, SEED);
  await pg.goto(`http://localhost:${port}/index.html?seed=${SEED}`);
  await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
  await pg.evaluate(cfg => { window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.TEST.autoStop = false; D.ASKSET.on = false; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.SPLIT.p = 1; if (cfg) eval(cfg); D.advance(2); D.setQ(2); }, process.env.CFG || '');
  // is a chance forming? (a car its way within 450 px ahead, one coming within 1500)
  const near = () => pg.evaluate(() => { const D = window.__drift, R = D.road, ps = D.playerRoad(); for (const pd of R.pads) pd.aiDone = pd.cpDone = true; D.COP.cool = 99;
    D.advance(0.1); if ((R.pts[D.car.hint].hwy || 0) > 0.05) return false;
    const c = D.TRAF.cars.filter(t => t.live && !t.hwy);
    return c.some(t => t.dir > 0 && t.s - ps.s > 0 && t.s - ps.s < 450) && c.some(t => t.dir < 0 && t.s - ps.s > 0 && t.s - ps.s < 1500); });
  const frame = () => pg.evaluate(() => { const D = window.__drift; for (const pd of D.road.pads) pd.aiDone = pd.cpDone = true; D.COP.cool = 99; const n0 = D.stats.splits;
    D.advance(1 / 30); const ps = D.playerRoad(), by = d => D.TRAF.cars.some(t => t.live && !t.hwy && t.dir === d && Math.abs(t.s - ps.s) < 70);
    const three = D.DODGE.split && by(1) && by(-1), v = D.view, LZ = v[0] * D.cam.z, sx = (v[2] >> 1) + (D.car.x - v[4]) * LZ, sy = (v[3] >> 1) + (D.car.y - v[5]) * LZ;
    return [D.stats.splits > n0, D.DODGE.split, document.getElementById('game').toDataURL('image/jpeg', 0.9), Math.round(sx), Math.round(sy), D.stats.carHits, three]; });
  let clips = 0, t = 0;
  while (clips < NC && t < MAXS) {
    if (!(await near())) { t += 0.1; continue; }
    const got = []; let split = -1, after = 0, h0 = null, ab = -1;
    for (let f = 0; f < 30 * 7; f++) {
      const r = await frame(); if (h0 === null) h0 = r[5];
      got.push([r[2], r[3], r[4]]);
      if (r[0] && split < 0) split = f;
      if (r[6] && ab < 0) ab = f;
      if (split >= 0 && !r[1] && ++after > 45) break;            // (a moment and a half after it's through)
      if (split < 0 && f > 75) break;                             // (nothing in 2.5 s: not this time)
    }
    t += got.length / 30;
    if (split < 0 || ab < 0) continue;                                 // (kept only if all three were side by side at some point)
    const keep = got.slice(Math.max(0, Math.min(split - 30, ab - 60)), ab + 45), pos = [];
    keep.forEach(([u, x, y], k) => { fs.writeFileSync(`${OUT}/c${clips}_${String(k).padStart(4, '0')}.jpg`, Buffer.from(u.split(',')[1], 'base64')); pos.push([x, y]); });
    fs.writeFileSync(`${OUT}/c${clips}_pos.json`, JSON.stringify(pos));
    const hits = (await pg.evaluate(() => window.__drift.stats.carHits)) - h0;
    console.log('clip', clips, 'at', t.toFixed(1), 's,', keep.length, 'frames, car hits', hits); clips++;
  }
  console.log('clips', clips, 'errors', errs.length ? errs.slice(0, 2).join(' | ') : 'none');
  await B.close();
})();
