// Slipstream, controlled: on a mountain road a slow car is put ahead of you (going your way, in its lane, nothing else
// about), and it's timed how long until you're past it; every other time with Slipstream fired as it's put there.
//   NODE_PATH=$(npm root -g) node tests/live/slippass.js "seeds" N [ahead px] [its speed]   (env CFG, PORT)
const { chromium } = require('playwright');
const seeds = (process.argv[2] || '3 5').split(/\s+/).map(Number), N = +(process.argv[3] || 8), AH = +(process.argv[4] || 500), VC = +(process.argv[5] || 170), port = process.env.PORT || 8765;
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const pg = await B.newPage({ viewport: { width: 412, height: 868 } });
  const errs = []; pg.on('pageerror', e => errs.push(String(e)));
  const all = [[], []], sl = [0, 0], dr = [0, 0], hits = [0, 0];
  for (const sd of seeds) {
    await pg.addInitScript(sd => { let a = (sd * 2654435761) >>> 0;
      Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      try { localStorage.clear(); } catch (_) {} }, sd);
    await pg.goto(`http://localhost:${port}/index.html?seed=${sd}`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready && window.__drift.rivalsIn >= 24, null, { timeout: 60000 });
    const r = await pg.evaluate(([N, AH, VC, cfg]) => {
      window.requestAnimationFrame = () => 0;
      const D = window.__drift, dt = 1 / 30, I = D.SKI.slip; D.TEST.noTier = true; D.TEST.autoStop = false; D.ASKSET.on = false; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.setQ(0.5);
      if (cfg) eval(cfg); window.TRL = [];
      const roadAt = s => { const P = D.road.pts; let lo = 0, hi = P.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (P[m].s < s) lo = m; else hi = m; } return Object.assign({ i: hi }, P[hi]); };
      D.advance(3);
      const R = [[], []], sl = [0, 0], dr = [0, 0], hit = [0, 0];
      for (let k = 0, guard = 0; k < N * 2 && guard < 400; guard++) {
        D.advance(0.5);
        const s = D.carS(D.car);
        if (D.CP.state || D.RACE.state || D.COP.cars.length || D.car.speed < 200 || D.hwyAt(s + 1500) > 0.05 || D.hwyAt(s) > 0.05) continue;
        const w = k % 2; k++;
        for (const c of D.TRAF.cars) { c.live = false; c.wait = 1e9; }
        const A = D.TRAF.cars[0];
        Object.assign(A, { live: true, out: false, dir: 1, style: 0, state: 'drive', hwy: false, kind: 0, L: 52, W: 30, wb: 31, cruise: VC, v: VC, hitT: 0, giveT: 0, boostT: 0, tapT: 0, meetT: 0, yieldT: 0, blockT: 0, pad: null, spot: null, decided: null, trans: null, honks: 0, ph: 0 });
        const r = roadAt(s + AH), lat = Math.max(D.TRAF.lane, r.hw * 0.48);
        A.x = r.x + r.nx * lat; A.y = r.y + r.ny * lat; A.a = r.a; A.i = r.i; A.s = s + AH; A.lat = lat; A.latT = lat; A.goal = lat; A.steer = 0; A.sx = A.sy = A.yawV = 0;
        for (const q of D.SK) { q.t = 0; q.cd = 0; }
        if (w) D.skFire(I, true);
        const sl0 = D.SKX.n.sling, h0 = D.stats.carHits; let t = 0, done = -1;
        for (; t < 10; t += dt) { D.advance(dt); if (window.TR && k <= 2) { const ps = D.playerRoad(); window.TRL.push([w, +t.toFixed(1), Math.round(A.s - D.carS(D.car)), Math.round(D.car.speed), Math.round(A.v), Math.round(D.TGT.v), D.DODGE.vCap > 1e8 ? '-' : Math.round(D.DODGE.vCap), D.DODGE.why || '', +D.SKX.draft.toFixed(2), +D.SKX.slingK.toFixed(2), D.SKX.tuck === null ? '-' : Math.round(D.SKX.tuck), Math.round(ps.lat), Math.round(A.lat)].join(' ')); } for (const c of D.TRAF.cars) if (c !== A) { c.live = false; c.wait = 1e9; } if (D.SKX.draft > 0.3) dr[w] += dt; if (D.carS(D.car) > A.s + 60) { done = t; break; } if (!A.live) break; }
        R[w].push(done >= 0 ? +done.toFixed(2) : 99); sl[w] += D.SKX.n.sling - sl0; hit[w] += D.stats.carHits - h0;
        for (const c of D.TRAF.cars) c.wait = 0;
        D.SK[I].t = 0;
      }
      return { R, sl, dr, hit, trl: window.TRL };
    }, [N, AH, VC, process.env.CFG || '']);
    if (process.env.TR) console.log(r.trl.filter((x, j) => j % 3 === 0).join('\n'));
    console.log(sd, 'plain', JSON.stringify(r.R[0]), '| slip', JSON.stringify(r.R[1]), '| slingshots', r.sl[1], 'draft s', r.dr.map(x => +x.toFixed(1)), 'hits', r.hit);
    for (const w of [0, 1]) { all[w].push(...r.R[w]); sl[w] += r.sl[w]; dr[w] += r.dr[w]; hits[w] += r.hit[w]; }
  }
  const md = a => { const b = a.slice().sort((x, y) => x - y); return b.length ? b[b.length >> 1] : '-'; }, avg = a => { const b = a.filter(x => x < 99); return b.length ? (b.reduce((x, y) => x + y, 0) / b.length).toFixed(2) : '-'; };
  console.log(`TOTAL: plain median ${md(all[0])} s avg ${avg(all[0])} (not past in 10 s: ${all[0].filter(x => x >= 99).length}/${all[0].length}) | slip median ${md(all[1])} s avg ${avg(all[1])} (not past: ${all[1].filter(x => x >= 99).length}/${all[1].length}), slingshots ${sl[1]}, draft ${dr[1].toFixed(1)} s, hits plain ${hits[0]} slip ${hits[1]}`);
  console.log('errors', errs.length ? errs.slice(0, 3).join('\n') : 'none');
  await B.close();
})();
