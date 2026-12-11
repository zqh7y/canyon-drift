// One finger (11 Dec 2026): the AI drives, you hold to swing out into the other lane. Headless, seeded.
// node tests/one/run.js "seeds" SECS [policy]   policy: none (never hold), bot (hold to pass a slow car when the other
// lane looks clear, a simple player), always (hold all the time). Env: PORT, W, H, CFG (JS against D), LOG=1, X (a JS expression against D, printed at the end).
// Prints per seed: px/s, km, crashes (each: why, km/h, the car hit), passes, near misses, head-on misses, cash a minute,
// live cars within 1,500 px (mean), the share of time holding, fps cost (ms a frame, update + render).
const { chromium } = require('playwright');
const seeds = (process.argv[2] || '1 2').split(' ').map(Number), SECS = +(process.argv[3] || 60), POL = process.argv[4] || 'bot';
const PORT = process.env.PORT || 8765, W = +(process.env.W || 412), H = +(process.env.H || 868);
(async () => {
  const br = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  for (const seed of seeds) {
    const pg = await br.newPage({ viewport: { width: W, height: H } });
    const errs = []; pg.on('pageerror', e => errs.push(e.message));
    await pg.addInitScript(sd => { let x = sd * 2654435761 >>> 0; Math.random = () => { x ^= x << 13; x >>>= 0; x ^= x >> 17; x ^= x << 5; x >>>= 0; return x / 4294967296; }; try { localStorage.clear(); } catch (_) {} }, seed);
    await pg.goto(`http://localhost:${PORT}/index.html?seed=${seed}&one=1`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
    const r = await pg.evaluate(async ([SECS, POL, CFG, LOG, X]) => {
      window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.advance(1); D.setQ(+(window.__Q || 1));
      if (CFG) eval(CFG);
      const out = { crashes: [], live: 0, n: 0, hold: 0, ms: 0, again: 0 }, ring = [];
      const keys = D.keys;
      // a simple player: out of its lane to get by a slow car when nothing's coming for long enough, back in once it's by
      // (or when one coming gets too near); on the bridge: across when the lane it's in is blocked ahead
      const B = {};
      const bot = () => {
        const ps = D.playerRoad(), v = Math.max(150, ps.vs), cars = D.TRAF.cars.filter(q => q.live && !q.out), hwy = D.hwyAt(ps.s) > 0.5;
        const L = D.oneLanes(ps.s), mid = (L[0] + L[1]) / 2, out = D.ONE.lat < mid;
        if (hwy) {                                    // the lane with the most room ahead (staying put unless another's clearly better), then feather to it
          const lanes = [0, 1, 2, 3].map(k => D.hwyLane(k)), room = lanes.map(l => Math.min(2000, ...cars.filter(q => Math.abs(q.lat - l) < 40 && q.s - ps.s > -70).map(q => q.s - ps.s)));
          const cur = lanes.reduce((b, l, k) => Math.abs(l - D.ONE.lat) < Math.abs(lanes[b] - D.ONE.lat) ? k : b, 0);
          if (B.k === undefined || room[B.k] < 300) B.k = cur; let best = B.k;
          for (let k = 0; k < 4; k++) if (room[k] > room[best] + 250 && Math.abs(k - cur) <= 1) best = k;
          B.k = best; const T = lanes[best];
          return D.ONE.lat > T + 4 ? true : D.ONE.lat < T - 4 ? false : (D.T * 7) % 1 < 0.3;
        }
        const slow = cars.find(q => q.dir > 0 && q.lat > mid - 5 && q.s - ps.s > -40 && q.s - ps.s < 340 && q.v < v - 20);
        const meetT = Math.min(9, ...cars.filter(q => q.dir < 0 && q.s - ps.s > -20).map(q => (q.s - ps.s) / (v + q.v)));
        if (out) {                                    // out there: stay till it's by, unless one coming is too near
          const by = !cars.some(q => q.dir > 0 && q.lat > mid - 5 && q.s - ps.s > -70 && q.s - ps.s < 90);
          return !by && meetT > 0.75;
        }
        if (!slow) return false;
        const need = (slow.s - ps.s + 90) / Math.max(40, v - slow.v) + 0.6;
        return meetT > need + 0.8;
      };
      let cash0 = D.SCORE.total, s0 = D.carS(D.car), t0 = D.stats.t, dist = 0, sL = s0;
      const tick = 1 / 10;
      for (let t = 0; t < SECS; t += tick) {
        // the player
        let want = false;
        if (POL === 'always') want = true;
        else if (POL === 'bot') want = bot();
        if (want) keys.add('Space'); else keys.delete('Space');
        const a = performance.now(); D.advance(tick); out.ms += performance.now() - a;
        if (LOG && !(D.CHASE.over)) { const ps = D.playerRoad(), cs = D.TRAF.cars.filter(q => q.live && !q.out && Math.abs(q.s - ps.s) < 400).sort((a, b) => Math.abs(a.s - ps.s) - Math.abs(b.s - ps.s)).slice(0, 3);
          ring.push([+t.toFixed(1), Math.round(ps.lat), Math.round(D.ONE.lat), D.ONE.hold ? 'H' : '-', Math.round(D.car.speed), Math.round(Math.min(9999, D.tgtV)), Math.round(Math.min(9999, D.DODGE.vCap)), +D.car.slip.toFixed(2), cs.map(q => [Math.round(q.s - ps.s), q.dir, Math.round(q.lat), Math.round(q.v)].join(',')).join(' ')]); if (ring.length > 16) ring.shift(); }
        if (D.ONE.hold) out.hold += tick;
        const ps = D.playerRoad(); let n = 0; for (const tc of D.TRAF.cars) if (tc.live && Math.abs(tc.s - ps.s) < 1500) n++;
        out.live += n; out.n++;
        const s = D.carS(D.car); dist += Math.max(0, Math.min(200, s - sL)); sL = s;
        const o = D.CHASE.over;
        if (o && o.one && !o.logged) {
          o.logged = true;
          const near = D.TRAF.cars.filter(q => q.live).map(q => [Math.hypot(q.x - D.car.x, q.y - D.car.y), q]).sort((a, b) => a[0] - b[0])[0];
          out.crashes.push({ t: +t.toFixed(1), why: o.why, km: (o.m / 1000).toFixed(2), v: Math.round(D.car.speed * 0.27), car: near ? [Math.round(near[0]), near[1].dir, Math.round(near[1].lat)] : null, lat: Math.round(ps.lat), ring: LOG ? ring.slice() : undefined });
        }
        if (o && o.a > 0.6) { D.chaseStart(); out.again++; }
      }
      const C = D.CHASE, mins = (D.stats.t - t0) / 60;
      return { pxs: Math.round(dist / (D.stats.t - t0)), km: (dist * 0.075 / 1000).toFixed(2), crashes: out.crashes, pass: D.ONE.n.pass, near: D.ONE.n.near, head: D.ONE.n.head,
        cashMin: Math.round((D.SCORE.total - cash0) / mins), live: (out.live / out.n).toFixed(1), hold: (out.hold / SECS).toFixed(2), ms: (out.ms / out.n / 6).toFixed(1), bust: D.ONE.n.bust, illegal: D.ONE.n.illegal, seen: D.ONE.n.seen, hunt: D.HUNT.n, x: X ? eval(X) : undefined };
    }, [SECS, POL, process.env.CFG || '', !!process.env.LOG, process.env.X || '']);
    if (process.env.LOG) for (const c of r.crashes) { console.log('crash', c.t, c.why, c.v, c.car, c.lat); for (const l of c.ring || []) console.log('   ', JSON.stringify(l)); delete c.ring; }
    console.log('seed', seed, POL, JSON.stringify(r), errs.length ? 'ERR ' + errs.slice(0, 3).join(' | ') : '');
    await pg.close();
  }
  await br.close();
})();
