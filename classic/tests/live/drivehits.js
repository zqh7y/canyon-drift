// Does the AI drive cleanly with a change (cfg)? Plain driving over every area: pace, drift, wall and car hits,
// nitro shots, pace and hits on the bridge. env LOG=1 prints each big hit (with the nitro's state just before); env X: a JS
// expression against D printed at the end of each seed (e.g. X='D.FUEL.n').
//   NODE_PATH=$(npm root -g) node tests/live/drivehits.js "seeds" SECS "cfg"   (e.g. cfg: 'D.SKK.nitro.pow = 0.8;')
const { chromium } = require('playwright');
const seeds = (process.argv[2] || '1 2').split(/\s+/).map(Number), secs = +(process.argv[3] || 180), cfg = process.argv[4] || '', port = process.env.PORT || 8765;
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const tot = { t: 0, dist: 0, drift: 0, hits: 0, big: 0, car: 0, carBig: 0, nos: 0, cash: 0, hw: 0, hwDist: 0, hwHits: 0 };
  for (const sd of seeds) {
    const pg = await B.newPage({ viewport: { width: 412, height: 868 } });
    const errs = []; pg.on('pageerror', e => errs.push(String(e)));
    await pg.addInitScript(sd => {
      let a = (sd * 2654435761) >>> 0;
      Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      try { localStorage.clear(); } catch (_) {}
    }, sd);
    await pg.goto(`http://localhost:${port}/index.html?seed=${sd}`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready && window.__drift.rivalsIn >= 24, null, { timeout: 60000 });
    await pg.evaluate(() => { window.requestAnimationFrame = () => 0; }); await pg.waitForTimeout(100);
    const r = await pg.evaluate(([secs, cfg, xp]) => {
      const D = window.__drift; D.TEST.noTier = true; D.TEST.autoStop = false; D.ASKSET.on = false; D.LAB.newsT = 0; D.LAB.cloudNews = false;
      eval(cfg); D.applyTune();
      D.advance(2); D.resetStats(); D.TEST.hitLog = []; const NL = []; const c0 = D.SCORE.total; let hw = 0, hwD = 0, hwH = 0, n0 = D.NOS.n;
      for (let t = 0; t < secs * 4; t++) {
        const h0 = D.stats.hits + D.stats.carHits;
        D.advance(0.25); NL.push(+D.NOS.k.toFixed(2)); if (NL.length > 12) NL.shift();
        if (D.TEST.hitLog.length && !D.TEST.hitLog[D.TEST.hitLog.length - 1].nk) D.TEST.hitLog[D.TEST.hitLog.length - 1].nk = NL.join(' ');
        const p = D.road.pts[D.car.hint];
        if ((p.hwy || 0) > 0.5) { hw += 0.25; hwD += D.car.speed * 0.25; hwH += D.stats.hits + D.stats.carHits - h0; }
      }
      const S = D.stats;
      return { rp: D.RPARK_HIT ? D.RPARK_HIT.n : 0, t: S.t, dist: S.dist, drift: S.driftT, hits: S.hits, big: S.big, car: S.carHits, carBig: S.carBig, nos: D.NOS.n - n0, cash: D.SCORE.total - c0, hw, hwDist: hwD, hwHits: hwH, x: xp ? JSON.stringify(eval(xp)) : undefined, log: D.TEST.hitLog.filter(h => h.imp > 110).map(h => JSON.stringify({ T: h.T, hwy: h.hwy, imp: h.imp, v: h.v, slip: h.slip, dodge: h.dodge, calm: h.calm, nk: h.nk })) };
    }, [secs, cfg, process.env.X || '']);
    for (const k in tot) tot[k] += r[k];
    console.log('seed', sd, 'lot racers hit', r.rp, 'v', Math.round(r.dist / r.t), 'drift', Math.round(100 * r.drift / r.t) + '%', 'wall', r.hits, '(big ' + r.big + ')', 'car', r.car, '(big ' + r.carBig + ')', 'nitro', r.nos, 'hwy v', r.hw ? Math.round(r.hwDist / r.hw) : '-', 'hwy hits', r.hwHits, r.x !== undefined ? 'x ' + r.x : '', errs.length ? 'ERR ' + errs[0] : ''); if (process.env.LOG) for (const l of r.log) console.log('   ', l);
    await pg.close();
  }
  console.log('ALL', cfg || '(stock)', 'v', Math.round(tot.dist / tot.t), 'drift', Math.round(100 * tot.drift / tot.t) + '%', 'wall', tot.hits, '(big ' + tot.big + ')', 'car', tot.car, '(big ' + tot.carBig + ')', 'nitro', tot.nos, 'hwy v', Math.round(tot.hwDist / Math.max(1, tot.hw)), 'hwy hits', tot.hwHits, 'yen/min', Math.round(tot.cash / tot.t * 60));
  await B.close();
})();
