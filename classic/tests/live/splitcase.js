// Up the middle, controlled: on a mountain road a slow car is put ahead of you in your lane and another coming the other
// way, timed to meet you about when you'd reach the first (nothing else about). Counts how often it goes up the middle,
// hits, and how long until you're past the slow car; every other time with SPLIT off (it follows, then passes).
//   NODE_PATH=$(npm root -g) node tests/live/splitcase.js "seeds" N [ahead px] [its speed] [meet s]   (env CFG, PORT; TR=1 traces)
const { chromium } = require('playwright');
const seeds = (process.argv[2] || '3 5').split(/\s+/).map(Number), N = +(process.argv[3] || 6), AH = +(process.argv[4] || 380), VA = +(process.argv[5] || 140), TM = +(process.argv[6] || 2.3), port = process.env.PORT || 8765;
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const pg = await B.newPage({ viewport: { width: 412, height: 868 } });
  const errs = []; pg.on('pageerror', e => errs.push(String(e)));
  const all = [[], []], spl = [0, 0], hits = [0, 0], gap = [[], []];
  for (const sd of seeds) {
    await pg.addInitScript(sd => { let a = (sd * 2654435761) >>> 0;
      Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      try { localStorage.clear(); } catch (_) {} }, sd);
    await pg.goto(`http://localhost:${port}/index.html?seed=${sd}`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready && window.__drift.rivalsIn >= 24, null, { timeout: 60000 });
    const r = await pg.evaluate(([N, AH, VA, TM, cfg, TR]) => {
      window.requestAnimationFrame = () => 0;
      const D = window.__drift, dt = 1 / 30; D.TEST.noTier = true; D.TEST.autoStop = false; D.ASKSET.on = false; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.setQ(0.5);
      D.SPLIT.p = 1;
      if (cfg) eval(cfg);
      const on0 = D.SPLIT.on, trl = [];
      const roadAt = s => { const P = D.road.pts; let lo = 0, hi = P.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (P[m].s < s) lo = m; else hi = m; } return Object.assign({ i: hi }, P[hi]); };
      const put = (A, s, dir, v) => {
        Object.assign(A, { live: true, out: false, dir, style: 0, state: 'drive', hwy: false, kind: 0, L: 52, W: 30, wb: 31, cruise: v, v, hitT: 0, giveT: 0, boostT: 0, tapT: 0, meetT: 0, squeezeT: 0, yieldT: 0, blockT: 0, pad: null, spot: null, decided: null, trans: null, honks: 0, ph: 0, splitRoll: undefined, splitNo: undefined, oncSeen: undefined, flash: 0, flashCool: 0 });
        const q = roadAt(s), lat = dir * Math.max(D.TRAF.lane, q.hw * 0.48);
        A.x = q.x + q.nx * lat; A.y = q.y + q.ny * lat; A.a = dir > 0 ? q.a : q.a + Math.PI; A.i = q.i; A.s = s; A.lat = lat; A.latT = lat; A.goal = lat; A.steer = 0; A.sx = A.sy = A.yawV = 0;
      };
      D.advance(3);
      const R = [[], []], sp = [0, 0], hit = [0, 0], G = [[], []], HL = [];
      for (let k = 0, guard = 0; k < N * 2 && guard < 600; guard++) {
        D.advance(0.5);
        const s = D.carS(D.car), v = D.car.speed;
        if (D.CP.state || D.RACE.state || D.COP.cars.length || v < 220 || D.hwyAt(s + 2000) > 0.05 || D.hwyAt(s) > 0.05) continue;
        const w = k % 2; k++;
        D.SPLIT.on = w ? false : on0;
        for (const c of D.TRAF.cars) { c.live = false; c.wait = 1e9; }
        const A = D.TRAF.cars[0], O = D.TRAF.cars[1];
        put(A, s + AH, 1, VA);
        const tCatch = (AH - 60) / Math.max(60, v - VA), tMeet = tCatch + (TM - 2.3);
        put(O, s + tMeet * (v + 150) + 150, -1, 150);
        const sp0 = D.stats.splits, h0 = D.stats.carHits; let t = 0, done = -1, minG = 1e9; const trk = []; D.TEST.hitLog = D.TEST.hitLog || [];
        for (; t < 10; t += dt) {
          D.advance(dt);
          for (const c of D.TRAF.cars) if (c !== A && c !== O) { c.live = false; c.wait = 1e9; }
          const ps = D.playerRoad();
          if (Math.abs(A.s - ps.s) < 60 && Math.abs(O.s - ps.s) < 60) minG = Math.min(minG, A.lat - O.lat);   // (all three abreast: the room between the two)
          trk.push([+t.toFixed(2), Math.round(A.s - ps.s), Math.round(O.s - ps.s), Math.round(ps.lat), Math.round(A.lat), Math.round(O.lat), Math.round(D.car.speed), D.DODGE.split ? 'S' : D.DODGE.follow ? 'F' : '-', +D.car.slip.toFixed(2), Math.round(D.DODGE.lo), Math.round(D.DODGE.hi)].join(' '));
          if (TR && k <= 2) trl.push([w, +t.toFixed(2), Math.round(A.s - ps.s), Math.round(O.s - ps.s), Math.round(ps.lat), Math.round(A.lat), Math.round(O.lat), Math.round(D.car.speed), D.DODGE.split ? 'S' : D.DODGE.follow ? 'F' : '-', +D.car.slip.toFixed(2)].join(' '));
          if (ps.s > A.s + 60 && ps.s > O.s + 60) { done = t; break; }
          if (!A.live) break;
        }
        if (D.stats.carHits > h0) HL.push({ w, k, hits: D.TEST.hitLog.slice(-2), tr: trk.filter((x, j) => j % 3 === 0).slice(-30) });
        R[w].push(done >= 0 ? +done.toFixed(2) : 99); sp[w] += D.stats.splits - sp0; hit[w] += D.stats.carHits - h0; if (minG < 1e9) G[w].push(Math.round(minG));
        for (const c of D.TRAF.cars) c.wait = 0;
      }
      D.SPLIT.on = on0;
      return { R, sp, hit, G, trl, no: D.SPLIT.no, HL };
    }, [N, AH, VA, TM, process.env.CFG || '', !!process.env.TR]);
    if (process.env.TR) console.log(r.trl.join('\n'));
    if (process.env.LOG) for (const h of r.HL) console.log('  hit', h.w ? 'off' : 'on', 'try', h.k, JSON.stringify(h.hits), '\n   ' + h.tr.join('\n   '));
    console.log(sd, 'split on', JSON.stringify(r.R[0]), 'splits', r.sp[0], 'hits', r.hit[0], '| off', JSON.stringify(r.R[1]), 'hits', r.hit[1], '| room abreast', JSON.stringify(r.G[0]), JSON.stringify(r.no));
    for (const w of [0, 1]) { all[w].push(...r.R[w]); spl[w] += r.sp[w]; hits[w] += r.hit[w]; gap[w].push(...r.G[w]); }
  }
  const avg = a => { const b = a.filter(x => x < 99); return b.length ? (b.reduce((x, y) => x + y, 0) / b.length).toFixed(2) : '-'; };
  console.log(`TOTAL: up the middle on: ${spl[0]} splits in ${all[0].length}, past in ${avg(all[0])} s avg, hits ${hits[0]} | off: past in ${avg(all[1])} s avg, hits ${hits[1]}`);
  console.log('errors', errs.length ? errs.slice(0, 3).join('\n') : 'none');
  await B.close();
})();
