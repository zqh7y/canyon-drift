// The skill bar in a race (count, and racing) and pulling out of a lot, and Rocket's launch: how long from the go to
// 70 px off the line, with it and without.  NODE_PATH=$(npm root -g) node tests/live/skillrace.js OUT [rival] (env W, H, SEED)
const { chromium } = require('playwright');
const out = process.argv[2] || '/tmp/skrace', riv = +(process.argv[3] || 2), sd = +(process.env.SEED || 3), W = +(process.env.W || 412), H = +(process.env.H || 868);
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const pg = await B.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 2 });
  const errs = []; pg.on('pageerror', e => errs.push(String(e)));
  const go = async () => {
    await pg.addInitScript(sd => { let a = (sd * 2654435761) >>> 0;
      Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      try { localStorage.clear(); } catch (_) {} }, sd);
    await pg.goto(`http://localhost:8765/index.html?seed=${sd}`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready && window.__drift.rivalsIn >= 24, null, { timeout: 60000 });
    await pg.evaluate(() => { window.requestAnimationFrame = () => 0; });
  };
  const launch = async rk => {
    await go();
    return pg.evaluate(([riv, rk]) => { const D = window.__drift; D.TEST.noTier = true; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.ECON.rivalN = riv; D.SCORE.total = 5e7;
      for (let k = 0; k < 6000 && D.CP.state !== 'wait'; k++) D.advance(1 / 15);
      D.advance(1); D.RACE.pick = 0; if (!D.raceStart()) return 'no race';
      for (let k = 0; k < 4000 && D.RACE.state !== 'count'; k++) D.advance(1 / 15);
      if (rk) D.advance(1.5);
      const shown = D.skCan(D.SKI.rocket); if (rk) D.skTap(D.SKI.rocket);
      for (let k = 0; k < 600 && D.RACE.state === 'count'; k++) D.advance(1 / 60);
      let t = 0; while (t < 5 && D.RACE.state === 'launch' && D.RACE.memMe.go !== 1) { D.advance(1 / 60); t += 1 / 60; }
      const v = Math.round(D.car.speed); D.advance(1); return { canInCount: shown, offLine: +t.toFixed(2), vOut: v, after1s: Math.round(D.car.speed), state: D.RACE.state }; }, [riv, rk]);
  };
  console.log('plain launch', JSON.stringify(await launch(false)));
  console.log('rocket launch', JSON.stringify(await launch(true)));
  await pg.evaluate(() => window.__drift.advance(2)); await pg.screenshot({ path: out + '_race.png' });
  // pulling out of a lot: Drive on, then the bar's back while it pulls out
  await go();
  const r = await pg.evaluate(() => { const D = window.__drift; D.TEST.noTier = true; D.LAB.newsT = 0; D.LAB.cloudNews = false;
    for (let k = 0; k < 6000 && D.CP.state !== 'wait'; k++) D.advance(1 / 15);
    D.advance(1); const inLot = D.skCan(0); D.cpGo(); D.advance(0.3); return { inLot, leaving: D.CP.state, can: D.skCan(D.SKI.rocket) }; });
  console.log('lot', JSON.stringify(r));
  await pg.evaluate(() => window.__drift.advance(0.2)); await pg.screenshot({ path: out + '_leave.png' });
  console.log('errors', errs.length ? errs.slice(0, 3).join('\n') : 'none');
  await B.close();
})();
