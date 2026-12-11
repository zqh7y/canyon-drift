// Two traffic cars meeting head-on on a mountain road, both of one style (slow ones hog the middle), with your car
// parked out of the way: do they get by each other? Prints, per case, whether they passed and how long it took,
// or where they ended up.
//   NODE_PATH=$(npm root -g) node tests/live/headon.js [style 0-3] [lat offset px]
// env PORT (8765). Cases: on a few stretches of road (narrow and wide), each starting 500 px apart.
const { chromium } = require('playwright');
const style = +(process.argv[2] || 2), off = +(process.argv[3] || 0), port = process.env.PORT || 8765;
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const pg = await B.newPage({ viewport: { width: 412, height: 868 } });
  await pg.addInitScript(() => { try { localStorage.clear(); } catch (_) {} });
  await pg.goto(`http://localhost:${port}/index.html?seed=5`);
  await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
  const out = await pg.evaluate(([style, off, DS0, DS1, DSS]) => {
    window.requestAnimationFrame = () => 0;
    const D = window.__drift, R = [];
    const roadAt = s => { const P = D.road.pts; let lo = 0, hi = P.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (P[m].s < s) lo = m; else hi = m; } return Object.assign({ i: hi }, P[hi]); };   // (the nearest point, no blending)
    D.TEST.noAI = true; D.TEST.hold = false; D.COP.cars.length = 0;
    D.advance(0.5);
    const ps = D.playerRoad();
    for (let ds = DS0; ds <= DS1; ds += DSS) {
      for (const c of D.TRAF.cars) c.live = false, c.wait = 1e9;             // just these two
      const s0 = ps.s + ds, A = D.TRAF.cars[0], Bc = D.TRAF.cars[1];
      const put = (c, s, dir) => {
        Object.assign(c, { live: true, out: false, dir, style, state: 'drive', hwy: false, kind: 0, L: 52, W: 30, wb: 31, cruise: 150 * [1, 1.14, 0.82, 1.02][style], v: 120, hitT: 0, giveT: 0, boostT: 0, tapT: 0, meetT: 0, yieldT: 0, blockT: 0, pad: null, spot: null, decided: null, trans: null, honks: 0, ph: 0 });
        const r = roadAt(s), lat = dir * Math.max(D.TRAF.lane, r.hw * 0.48) * [1, 1, 0.55, 1][style] + off * dir;
        c.x = r.x + r.nx * lat; c.y = r.y + r.ny * lat; c.a = r.a + (dir < 0 ? Math.PI : 0); c.i = r.i; c.s = s; c.lat = lat; c.latT = lat; c.goal = lat; c.steer = 0; c.sx = c.sy = c.yawV = 0;
      };
      put(A, s0, 1); put(Bc, s0 + 500, -1);
      const hw = Math.round(roadAt(s0 + 250).hw);
      let t = 0, passed = -1;
      for (; t < 12; t += 0.1) { D.advance(0.1); if (passed < 0 && A.s > Bc.s + 60) passed = t; if (passed >= 0 && t > passed + 0.5) break; }
      if (!A.live || !Bc.live) { R.push(`hw ${hw}: (taken off the road: not counted)`); continue; }
      R.push(passed >= 0 ? `hw ${hw}: passed in ${passed.toFixed(1)} s` : `hw ${hw}: STUCK after 12 s (A v${Math.round(A.v)} lat ${Math.round(A.lat)}, B v${Math.round(Bc.v)} lat ${Math.round(Bc.lat)}, ${Math.round(Bc.s - A.s)} px apart)`);
    }
    return R;
  }, [style, off, +(process.env.DS0 || 500), +(process.env.DS1 || 2000), +(process.env.DSS || 250)]);   // (env DS0, DS1, DSS: where on the road, px ahead)
  const st = out.filter(l => l.includes('STUCK')).length, ok = out.filter(l => l.includes('passed')).length;
  console.log(`style ${['steady', 'quick', 'slow', 'jumpy'][style]}, offset ${off}: passed ${ok}, stuck ${st}`); for (const l of out) if (!l.includes('passed')) console.log('  ' + l);
  await B.close();
})();
