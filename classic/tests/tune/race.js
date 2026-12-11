// A race with your car stock and with every part at Pro: myRacer, the pick screen's verdict against five racers, TUNE's
// factors, a race against racer 2 for 90 s (areas won), the lab (on the stock car) and after it.
//   NODE_PATH=$(npm root -g) node tests/tune/race.js   (env PORT)
const { chromium } = require('playwright');
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  for (const full of [false, true]) {
    const pg = await B.newPage({ viewport: { width: 412, height: 868 } });
    const errs = []; pg.on('pageerror', e => errs.push(String(e)));
    await pg.addInitScript(([sd, full]) => { let a = (sd * 2654435761) >>> 0;
      Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      try { localStorage.clear(); if (full) localStorage.setItem('canyonDriftTune', JSON.stringify({ v: 1, p: [4, 4, 4, 4, 4, 4], paint: 2, rim: 1, wing: 4, glow: 3 })); } catch (_) {} }, [3, full]);
    await pg.goto(`http://localhost:${process.env.PORT || 8765}/index.html?seed=3`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready && window.__drift.rivalsIn >= 24, null, { timeout: 60000 });
    const r = await pg.evaluate(() => { window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.ECON.rivalN = 2; D.SCORE.total = 5e7;
      const me = D.myRacer(), R = D.RIVALS, RS = [['pow'], ['grip'], ['top'], ['skill']];
      const verdict = i => { const n = RS.filter(([k]) => R[i][k] > me[k] + 0.25).length; return n === 0 ? 'stronger' : n <= 2 ? 'close' : 'weaker'; };
      const out = { me, tune: [+D.TUNE.pw.toFixed(3), +D.TUNE.top0.toFixed(3), +D.TUNE.grip.toFixed(3)], wing: D.CARS[0].wing, verdicts: [0, 2, 5, 11, 23].map(i => i + ':' + verdict(i)) };
      for (let k = 0; k < 6000 && D.CP.state !== 'wait'; k++) D.advance(1 / 15);
      D.advance(1); D.RACE.pick = 0; out.start = D.raceStart();
      for (let k = 0; k < 90 * 15; k++) { D.advance(1 / 15); if (!D.RACE.state) break; }
      out.race = { state: D.RACE.state, me: D.RACE.wins ? D.RACE.wins : null, score: D.RACE.score || null, area: D.RACE.area };
      D.labStart(); D.advance(1); out.lab = [+D.TUNE.pw.toFixed(3), +D.TUNE.top0.toFixed(3), +D.TUNE.grip.toFixed(3), D.myRacer().pow]; D.labStop(); D.advance(0.5);
      out.after = [+D.TUNE.pw.toFixed(3), +D.TUNE.top0.toFixed(3), +D.TUNE.grip.toFixed(3)];
      return out; });
    console.log(full ? 'FULL TUNE' : 'STOCK', JSON.stringify(r), 'errors', errs.length, errs.slice(0, 2));
    await pg.close();
  }
  await B.close();
})();
