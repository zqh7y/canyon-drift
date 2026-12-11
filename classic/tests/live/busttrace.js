//   NODE_PATH=$(npm root -g) node tests/live/busttrace.js "seeds" MAX   (env PORT, RUNS: busts to trace per seed, default 3, CFG: JS against D, e.g. the old driver: Object.assign(D.CHK, {split: false, stuck: false, copM: 0}))
// what the car was doing when the police got it: Police chase runs (Again after each bust), a trace every 0.25 s; for
// every bust, the 4 s before it, and a guess at why it was slow (following a car, in a bend, off a wall, spiked, a patrol
// car in front, braking for a car coming, a stop). Sums the reasons up
const { chromium } = require('playwright');
const SEEDS = (process.argv[2] || '7').split(' ').map(Number), MAX = +(process.argv[3] || 600), port = process.env.PORT || 8765, RUNS = +(process.env.RUNS || 3);
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const why = {}, lasted = [];
  for (const SEED of SEEDS) {
    const pg = await (await B.newContext({ viewport: { width: 412, height: 868 } })).newPage();
    const errs = []; pg.on('pageerror', e => errs.push(String(e.stack || e)));
    await pg.addInitScript(sd => { let a = (sd * 2654435761) >>> 0;
      Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      try { localStorage.clear(); } catch (_) {} }, SEED);
    await pg.goto(`http://localhost:${port}/index.html?seed=${SEED}`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
    await pg.evaluate(cfg => { window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.TEST.autoStop = false; D.LAB.newsT = 0; D.LAB.cloudNews = false; if (cfg) eval(cfg); D.advance(2); D.setQ(1); D.chaseStart();
      window.__bt = { ring: [], busts: [], prevOver: false, wallT: -9 };
    }, process.env.CFG || '');
    let runs = 0, t = 0, t0 = 0;
    for (; t < MAX && runs < RUNS; t += 1) {
      const r = await pg.evaluate(() => {
        const D = window.__drift, bt = window.__bt;
        for (let k = 0; k < 4; k++) {
          D.advance(0.25);
          const C = D.COP, ps = D.playerRoad(), c = D.car;
          let ahead = null, behind = null, nOn = 0;
          for (const p of C.cars) { if (p.quit) continue; const g = p.s - ps.s, d = Math.hypot(p.x - c.x, p.y - c.y); if (d < (C.near || 150)) nOn++;
            if (g > 0 && Math.abs(p.lat - ps.lat) < 60 && (!ahead || g < ahead.g)) ahead = { g: Math.round(g), st: p.state, v: Math.round(p.v) };
            if (g <= 0 && (!behind || -g < behind.g)) behind = { g: Math.round(-g), st: p.state }; }
          let tAhead = null; for (const tc of D.TRAF.cars) { if (!tc.live) continue; const g = tc.s - ps.s; if (g > 0 && g < 300 && Math.abs(tc.lat - ps.lat) < 50 && (!tAhead || g < tAhead.g)) tAhead = { g: Math.round(g), dir: tc.dir, v: Math.round(tc.v) }; }
          const rr = D.road.pts[D.roadInfoAt(c.x, c.y).i];
          bt.ring.push({ t: +D.CHASE.t.toFixed(2), v: Math.round(c.speed), vt: Math.round(D.TGT.v), bust: +C.bust.toFixed(2), st: C.stars, on: nOn, mode: C.mode || '', sd: D.SD.st || '',
            fol: D.DODGE.follow ? (D.DODGE.why || 'f') : '', cap: D.DODGE.vCap < 1e8 ? Math.round(D.DODGE.vCap) : null, punc: +D.PUNC.t.toFixed(1), k: +((rr.k || 0) * 1000).toFixed(2), hwy: +(rr.hwy || 0).toFixed(1),
            lat: Math.round(ps.lat), hw: Math.round(rr.hw), wall: D.stats.hits, ahead, behind, tAhead, stuck: D.STUCK.log ? D.STUCK.log.length : 0, heli: D.HELI.on && !D.HELI.out, rb: D.RBL.list.length });
          if (bt.ring.length > 24) bt.ring.shift();
          const over = !!D.CHASE.over;
          if (over && !bt.prevOver) { bt.busts.push(bt.ring.slice()); bt.prevOver = true; return { bust: true, t: D.CHASE.t }; }
          bt.prevOver = over;
        }
        return { bust: false };
      });
      if (r.bust) {
        runs++; lasted.push(+r.t.toFixed(1));
        const ring = await pg.evaluate(() => window.__bt.busts[window.__bt.busts.length - 1]);
        // why slow, over the bust's build-up (bust > 0)
        const up = ring.filter(x => x.bust > 0.02);
        const cause = {};
        for (const x of up) {
          let w = x.punc > 0 ? 'spiked' : x.sd ? 'sidetrack:' + x.sd : x.v < 40 && x.stuck ? 'stuck' : x.fol ? 'follow:' + x.fol : x.ahead && x.ahead.g < 140 ? 'cop ahead:' + x.ahead.st : x.tAhead && x.tAhead.g < 160 ? 'car ahead' + (x.tAhead.dir < 0 ? ' (coming)' : '') : x.cap !== null && x.cap < x.v + 20 ? 'dodge cap' : x.vt < 260 ? 'bend (target ' + x.vt + ')' : x.v < x.vt - 120 ? 'below target' : 'other';
          cause[w] = (cause[w] || 0) + 1;
        }
        const top = Object.entries(cause).sort((a, b) => b[1] - a[1]);
        const w0 = top.length ? top[0][0].replace(/ \(target \d+\)/, '') : 'none';
        why[w0] = (why[w0] || 0) + 1;
        console.log(`SEED ${SEED} bust ${runs} at ${r.t.toFixed(1)} s, why: ${JSON.stringify(top)}`);
        for (const x of ring.slice(-16)) console.log('   ', JSON.stringify(x));
        await pg.evaluate(() => { const D = window.__drift; D.chaseStart(); window.__bt.prevOver = false; window.__bt.ring.length = 0; });
      }
      if (errs.length) { console.log('ERR', errs[0]); break; }
    }
    if (runs < RUNS) { const tt = await pg.evaluate(() => window.__drift.CHASE.t); console.log(`SEED ${SEED} still running at ${tt.toFixed(1)} s (not busted)`); lasted.push('>' + tt.toFixed(0)); }
    await pg.close();
  }
  console.log('WHY', JSON.stringify(why));
  console.log('LASTED', lasted.join(' '));
  await B.close();
})();
