//   NODE_PATH=$(npm root -g) node tests/live/lotcars.js "seeds" SECS [OUT]     (env CFG: JS against D; STOP=1 stops at lots)
// the racers parked in the lots are solid (RPARK): first your car aimed straight at one (it must bounce off, never go
// through), then plain driving past lots (STOP=1: pulling in and out of them, cash to pay): every touch of one, and the
// pace and car hits, so a driver that now crashes into them shows up (the staged roll only without STOP). OUT: a still of the staged hit
const { chromium } = require('playwright');
const SEEDS = (process.argv[2] || '1 2 3').split(' ').map(Number), SECS = +(process.argv[3] || 120), OUT = process.argv[4] || '';
const port = process.env.PORT || 8765, CFG = process.env.CFG || '', STOP = !!process.env.STOP;
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const tot = { hits: 0, car: 0, d: 0, t: 0 };
  for (const SEED of SEEDS) {
    const pg = await (await B.newContext({ viewport: { width: 412, height: 868 } })).newPage();
    const errs = []; pg.on('pageerror', e => errs.push(String(e.stack || e)));
    await pg.addInitScript(sd => { let a = (sd * 2654435761) >>> 0;
      Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      try { localStorage.clear(); } catch (_) {} }, SEED);
    await pg.goto(`http://localhost:${port}/index.html?seed=${SEED}`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
    await pg.evaluate(([CFG, STOP]) => { window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.TEST.autoStop = STOP; D.LAB.newsT = 0; D.LAB.cloudNews = false;
      if (STOP) D.SCORE.total = 5e7; D.advance(6); D.setQ(1); if (CFG) eval(CFG); }, [CFG, STOP]);
    // 1. staged: the next lot ahead with racers in it, your car 140 px behind one, at its lateral, rolling at it
    if (SEED === SEEDS[0] && !STOP) {                 // (with STOP the game's own lot stop takes the car over: not a fair roll)
      const r = await pg.evaluate(async () => {
        const D = window.__drift, ps = D.playerRoad();
        let pd = null;
        for (let k = 0; k < 60 && !pd; k++) {
          D.ensure(D.car.y - 6000);
          for (const p of D.road.pads) if (p.s > D.playerRoad().s + 300 && !p.off) { D.racersAt(p); if (p.rv && p.rv.some(e => !e.gone)) { pd = p; break; } }
          if (!pd) D.advance(1);
        }
        if (!pd) return 'no lot with racers';
        D.car.x = pd.x; D.car.y = pd.y; D.rparkUpdate();
        const b = D.RPARK.find(o => pd.rv.some(e => e.body === o));
        if (!b) return 'no racer body (' + (pd.rv || []).length + ' racers)';
        D.TEST.noAI = true; D.TRAF.cars.length = 0; D.COP.cars.length = 0;
        const fx = Math.sin(b.a), fy = -Math.cos(b.a), v = 260;
        Object.assign(D.car, { x: b.x - fx * 140, y: b.y - fy * 140, a: b.a, vx: fx * v, vy: fy * v, w: 0, speed: v, slip: 0 });
        D.car.hint = D.roadInfoAt(D.car.x, D.car.y).i; D.cam.x = D.car.x; D.cam.y = D.car.y;
        const h0 = D.RPARK_HIT.n, tr = [];
        let minD = 1e9;                              // (the closest the two boxes' centres came, and whether they ever overlapped)
        for (let k = 0; k < 90; k++) {
          D.advance(1 / 60);
          const dx = D.car.x - b.x, dy = D.car.y - b.y, u = dx * fx + dy * fy, w = dx * -fy + dy * fx;
          const over = Math.abs(u) < 60 - 8 && Math.abs(w) < b.W - 6;   // (deep in each other, along and across)
          minD = Math.min(minD, Math.hypot(dx, dy));
          if (k % 6 === 0 || over) tr.push([k, Math.round(u), Math.round(w), Math.round(D.car.speed), over ? 'IN' : '', D.RPARK.includes(b) ? 'r' : 'NOT', D.CP.state || '-', pd.rv.filter(e => !e.gone).length]);
        }
        return { hits: D.RPARK_HIT.n - h0, minD: Math.round(minD), overlap: tr.some(q => q[4]), tr: tr.slice(0, 16), log: D.RPARK_HIT.log.slice(-2) };
      });
      console.log('staged', JSON.stringify(r));
      if (OUT) { await pg.evaluate(() => { const D = window.__drift; D.TEST.noAI = false; }); await pg.screenshot({ path: OUT }); }
      await pg.goto(`http://localhost:${port}/index.html?seed=${SEED}`);
      await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
      await pg.evaluate(([CFG, STOP]) => { window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.TEST.autoStop = STOP; D.LAB.newsT = 0; D.LAB.cloudNews = false;
        if (STOP) D.SCORE.total = 5e7; D.advance(6); D.setQ(1); if (CFG) eval(CFG); }, [CFG, STOP]);
    }
    // 2. plain driving
    const res = await pg.evaluate(async SECS => {
      const D = window.__drift; D.resetStats(); const h0 = D.RPARK_HIT.n, s0 = D.carS(D.car); let lots = 0, stops = 0, near = 0, was = '', seen = new Set();
      for (let t = 0; t < SECS; t += 0.5) {
        D.advance(0.5);
        if (D.CP.state === 'wait' && D.CP.t > 2) D.cpGo();          // (parked by them: drive on, past the one in front)
        if (D.CP.state && D.CP.state !== was && D.CP.state === 'park') stops++;
        was = D.CP.state || '';
        for (const o of D.RPARK) if (!seen.has(o)) { seen.add(o); lots++; }
        for (const o of D.RPARK) if (Math.hypot(o.x - D.car.x, o.y - D.car.y) < 70) near++;
      }
      const st = D.stats;
      return { d: Math.round(D.carS(D.car) - s0), hits: D.RPARK_HIT.n - h0, log: D.RPARK_HIT.log.slice(-6), racers: lots, stops, near, carHits: st.carHits, wall: st.wallHits };
    }, SECS);
    tot.hits += res.hits; tot.car += res.carHits || 0; tot.d += res.d; tot.t += SECS;
    console.log('seed', SEED, JSON.stringify(res), 'errors', errs.length ? errs.slice(0, 2).join(' | ') : 'none');
    await pg.close();
  }
  console.log('total', JSON.stringify({ pace: Math.round(tot.d / tot.t), rparkHits: tot.hits, carHits: tot.car }));
  await B.close();
})();
