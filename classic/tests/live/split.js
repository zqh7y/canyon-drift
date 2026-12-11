// Up the middle (SPLIT): mountain roads with traffic, how often the AI threads between a car going its way and one
// coming, and whether it's clean. Pace, following share (and why), splits, time up the middle, hits (those during a
// split marked S), police and lots off. Compare with SPLIT off: cfg 'D.SPLIT.on = false'.
//   NODE_PATH=$(npm root -g) node tests/live/split.js "seeds" SECS "cfg"     (env LOG=1: each hit; PAR: pages at once)
const { chromium } = require('playwright');
const seeds = (process.argv[2] || '1 2 4 6').split(/\s+/).map(Number), secs = +(process.argv[3] || 70), cfg = process.argv[4] || '', port = process.env.PORT || 8765, PAR = +(process.env.PAR || 2);
async function one(B, sd) {
  const pg = await B.newPage({ viewport: { width: 412, height: 868 } });
  const errs = []; pg.on('pageerror', e => errs.push(String(e)));
  await pg.addInitScript(sd => {
    let a = (sd * 2654435761) >>> 0;
    Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    try { localStorage.clear(); } catch (_) {}
  }, sd);
  await pg.goto(`http://localhost:${port}/index.html?seed=${sd}`);
  await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
  await pg.evaluate(() => { window.requestAnimationFrame = () => 0; }); await pg.waitForTimeout(100);
  const r = await pg.evaluate(([secs, cfg]) => {
    const D = window.__drift, R = D.road, c = D.car; D.TEST.noTier = true; D.TEST.autoStop = false; D.ASKSET.on = false; D.LAB.newsT = 0; D.LAB.cloudNews = false;
    eval(cfg); D.TEST.hitLog = [];
    D.advance(2); D.resetStats(); D.TEST.hitLog.length = 0;
    let n = 0, fol = 0, sp = 0, spl = 0; const WHY = {};
    for (let t = 0; t < secs * 10; t++) {
      for (const pd of R.pads) pd.aiDone = pd.cpDone = true;
      D.COP.cool = 99;
      D.advance(0.1);
      if ((R.pts[c.hint].hwy || 0) > 0.05) continue;
      n++; sp += c.speed;
      if (D.DODGE.split) spl++;
      if (D.DODGE.follow) { fol++; WHY[D.DODGE.why || '?'] = (WHY[D.DODGE.why || '?'] || 0) + 1; }
    }
    const H = D.TEST.hitLog.filter(h => h.hwy < 0.3);
    return { no: D.SPLIT.no, n, v: Math.round(sp / Math.max(1, n)), fol: +(fol / Math.max(1, n)).toFixed(3), why: WHY, splits: D.stats.splits, splitT: +(spl / 10).toFixed(1), hits: H.length, big: H.filter(h => h.imp > 110).length, sHits: H.filter(h => Array.isArray(h.dodge) && h.dodge[3] === 'S').length, carHits: H.filter(h => h.car && h.car[0] === 'traf').length, log: H };
  }, [secs, cfg]);
  await pg.close();
  return Object.assign(r, { sd, err: errs[0] });
}
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const out = [], q = seeds.slice();
  await Promise.all(Array.from({ length: PAR }, async () => { while (q.length) { const sd = q.shift(); const r = await one(B, sd); out.push(r);
    console.log('seed', sd, 'v', r.v, 'fol', r.fol, JSON.stringify(r.why), 'splits', r.splits, '(' + r.splitT + ' s)', 'hits', r.hits, 'car', r.carHits, 'big', r.big, 'during split', r.sHits, JSON.stringify(r.no), r.err ? 'ERR ' + r.err : '');
    if (process.env.LOG) for (const h of r.log) console.log('   ', JSON.stringify(h)); } }));
  const N = out.reduce((a, r) => a + r.n, 0), W = {};
  for (const r of out) for (const k in r.why) W[k] = (W[k] || 0) + r.why[k];
  console.log('ALL', cfg || '(stock)', 'v', Math.round(out.reduce((a, r) => a + r.v * r.n, 0) / N), 'fol', (out.reduce((a, r) => a + r.fol * r.n, 0) / N).toFixed(3), JSON.stringify(W), 'splits', out.reduce((a, r) => a + r.splits, 0), 'hits', out.reduce((a, r) => a + r.hits, 0), 'car', out.reduce((a, r) => a + r.carHits, 0), 'big', out.reduce((a, r) => a + r.big, 0), 'during split', out.reduce((a, r) => a + r.sHits, 0));
  await B.close();
})();
