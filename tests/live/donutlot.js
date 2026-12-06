//   NODE_PATH=$(npm root -g) node tests/live/donutlot.js "seeds" N     (env CFG: JS against D)
// donuts in a lot with racers parked in it (solid since 6 Dec 2026): N lots a road, the car put 520 px before each (no
// traffic, no police), told to spin donuts there; how wide the donut went (from the circle's centre), the closest it came
// to a parked racer (centre to centre; touching is about 30-60), and every hit
const { chromium } = require('playwright');
const SEEDS = (process.argv[2] || '1 2').split(' ').map(Number), N = +(process.argv[3] || 5), CFG = process.env.CFG || '', port = process.env.PORT || 8765;
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const tot = { lots: 0, donuts: 0, hits: 0, minNear: 1e9 };
  for (const SEED of SEEDS) {
    const pg = await (await B.newContext({ viewport: { width: 412, height: 868 } })).newPage();
    const errs = []; pg.on('pageerror', e => errs.push(String(e)));
    await pg.addInitScript(sd => { let a = (sd * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; try { localStorage.clear(); } catch (_) {} }, SEED);
    await pg.goto(`http://localhost:${port}/index.html?seed=${SEED}`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
    const r = await pg.evaluate(([N, CFG, TR]) => { const process = { env: { TR } };
      window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.TEST.autoStop = false; D.ASKSET.on = false; D.LAB.newsT = 0; D.advance(2); if (CFG) eval(CFG);
      const out = []; let done = new Set();
      for (let k = 0; k < N; k++) {
        let pd = null;
        for (let tries = 0; tries < 40 && !pd; tries++) {
          D.ensure(D.car.y - 8000);
          for (const p of D.road.pads) if (!p.off && !done.has(p) && p.s > D.playerRoad().s + 700) { D.racersAt(p); if (p.rv && p.rv.some(e => !e.gone)) { pd = p; break; } }
          if (!pd) D.advance(1);
        }
        if (!pd) break;
        done.add(pd);
        const r0 = D.road.pts.find(q => q.s >= pd.s - pd.hl - 520), v = 200;
        D.TRAF.cars.length = 0; D.COP.cars.length = 0;
        Object.assign(D.car, { x: r0.x, y: r0.y, a: r0.a, vx: Math.sin(r0.a) * v, vy: -Math.cos(r0.a) * v, w: 0, speed: v, slip: 0, orbit: null, hold: false });
        D.car.hint = D.roadInfoAt(D.car.x, D.car.y).i; D.cam.x = D.car.x; D.cam.y = D.car.y; D.AI.pad = null;
        pd.aiWant = true; pd.aiDone = false;
        const c = pd.circles[0], h0 = D.RPARK_HIT.n, w0 = D.stats.wallHits || 0; let orb = false, dmax = 0, near = 1e9, sameLot = true, off = 0;
        for (let f = 0; f < 14 * 30; f++) {
          D.advance(1 / 30); D.TRAF.cars.length = 0; D.COP.cars.length = 0;
          if (D.car.orbit) { orb = true; dmax = Math.max(dmax, Math.hypot(D.car.x - c.x, D.car.y - c.y)); if (!D.car.onAsphalt) off++; }
          let nb = null, nd = 1e9; for (const e of pd.rv) if (e.body && !e.gone) { const d = Math.hypot(e.body.x - D.car.x, e.body.y - D.car.y); if (d < nd) { nd = d; nb = e; } }
          near = Math.min(near, nd);
          if (process.env.TR) { const uu = (D.car.x - pd.x) * pd.tx + (D.car.y - pd.y) * pd.ty, vv = (D.car.x - pd.x) * pd.nx + (D.car.y - pd.y) * pd.ny; (window.__tr = window.__tr || []).push([k, f, D.car.orbit ? 'O' : D.AI.pad ? 'A' : '-', Math.round(uu), Math.round(vv), Math.round(D.car.speed), +D.car.slip.toFixed(2), Math.round(nd), nb ? nb.sp.u + '/' + nb.sp.side : '', D.RPARK_HIT.n - h0, Math.round(Math.hypot(D.car.x - c.x, D.car.y - c.y)), D.AI.exitT > 0 ? 'X' : '', D.DODGE.on ? D.DODGE.why + Math.round(D.DODGE.lo) + ',' + Math.round(D.DODGE.hi) : '']); }
          const u = (D.car.x - pd.x) * pd.tx + (D.car.y - pd.y) * pd.ty;
          if (u > pd.hl + 60 && !D.AI.pad) break;
        }
        out.push({ orb, r: Math.round(D.car.orbit ? D.car.orbit.r : 0), dmax: Math.round(dmax), near: Math.round(near), hits: D.RPARK_HIT.n - h0, wall: (D.stats.wallHits || 0) - w0, offF: off });
      }
      return  (window.__tr ? { out, tr: window.__tr } : out);
    }, [N, CFG, process.env.TR || '']);
    if (r.tr) { const tr = r.tr; let first = {}, mn = {}; for (let i = 0; i < tr.length; i++) { const k = tr[i][0]; if (tr[i][7] < 60 && (mn[k] === undefined || tr[i][7] < tr[mn[k]][7])) mn[k] = i; } first = mn;
      for (const k in first) { console.log('lot', k, 'closest at frame', tr[first[k]][1]); for (let i = Math.max(0, first[k] - 45); i <= first[k]; i += 3) console.log('  ', JSON.stringify(tr[i])); }
      r.splice ? 0 : 0; }
    const rr = r.out || r;
    for (const o of rr) { tot.lots++; tot.donuts += o.orb ? 1 : 0; tot.hits += o.hits; tot.wall = (tot.wall || 0) + o.wall; tot.offF = (tot.offF || 0) + o.offF; tot.minNear = Math.min(tot.minNear, o.near); }
    console.log(SEED, JSON.stringify(rr), errs.length ? errs[0] : '');
    await pg.close();
  }
  console.log('TOTAL', JSON.stringify(tot));
  await B.close();
})();
