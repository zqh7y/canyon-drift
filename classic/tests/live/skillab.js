// A skill against none on the very same stretch of road: the car's state is saved, the stretch driven for SECS with the
// skill fired, the car put back and the stretch driven again without it (no traffic, no police: pace only).
//   NODE_PATH=$(npm root -g) node tests/live/skillab.js "seeds" N id [SECS]   (id: send, nitro, over, sticky, line, cut…; env CFG, PORT)
const { chromium } = require('playwright');
const seeds = (process.argv[2] || '3 5').split(/\s+/).map(Number), N = +(process.argv[3] || 6), id = process.argv[4] || 'send', port = process.env.PORT || 8765;
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const pg = await B.newPage({ viewport: { width: 412, height: 868 } });
  const errs = []; pg.on('pageerror', e => errs.push(String(e)));
  const tot = { a: 0, b: 0, wa: 0, wb: 0, ba: 0, bb: 0, n: 0, hw: 0 };
  for (const sd of seeds) {
    await pg.addInitScript(sd => { let a = (sd * 2654435761) >>> 0;
      Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      try { localStorage.clear(); } catch (_) {} }, sd);
    await pg.goto(`http://localhost:${port}/index.html?seed=${sd}`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready && window.__drift.rivalsIn >= 24, null, { timeout: 60000 });
    const r = await pg.evaluate(([N, id, secs, cfg]) => {
      window.requestAnimationFrame = () => 0;
      const D = window.__drift, I = D.SKI[id], dt = 1 / 30; D.TEST.noTier = true; D.TEST.autoStop = false; D.ASKSET.on = false; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.setQ(0.5);
      if (cfg) eval(cfg);
      const clear = () => { for (const c of D.TRAF.cars) { c.live = false; c.wait = 1e9; } D.COP.cars.length = 0; };
      const keep = () => [Object.assign({}, D.car), Object.assign({}, D.AI), Object.assign({}, D.CTL), Object.assign({}, D.TGT)];
      const put = S => { Object.assign(D.car, S[0]); Object.assign(D.AI, S[1]); Object.assign(D.CTL, S[2]); Object.assign(D.TGT, S[3]); };
      const drive = on => { for (const q of D.SK) { q.t = 0; q.cd = 0; } D.SKX.k.fill(0); D.SKX.cutL = D.SKX.cutR = 0; D.BT.k = 1; if (on) D.skFire(I, true); const s0 = D.carS(D.car), st0 = D.stats;
        for (let t = 0; t < secs; t += dt) { clear(); D.advance(dt); }
        const st = D.stats; return { d: D.carS(D.car) - s0, w: st.hits - st0.hits, big: st.big - st0.big }; };
      D.advance(3); clear(); D.advance(2);
      const R = [];
      for (let k = 0, g = 0; k < N && g < 200; g++) {
        clear(); D.advance(1);
        if (D.CP.state || D.RACE.state || D.car.speed < 150) continue;
        k++;
        const S = keep(), a = drive(true); put(S); const b = drive(false);
        R.push({ a: Math.round(a.d), b: Math.round(b.d), wa: a.w, wb: b.w, ba: a.big, bb: b.big, hw: D.hwyAt(D.carS(D.car)) > 0.5 ? 1 : 0 });
      }
      return R;
    }, [N, id, +(process.argv[5] || ({ nitro: 3, rocket: 5, over: 5, sticky: 6, line: 8, cut: 8 }[id] || 10)), process.env.CFG || '']);
    for (const x of r) { tot.a += x.a; tot.b += x.b; tot.wa += x.wa; tot.wb += x.wb; tot.ba += x.ba; tot.bb += x.bb; tot.n++; tot.hw += x.hw; }
    console.log(sd, r.map(x => `${x.a}/${x.b}${x.hw ? 'h' : ''}`).join(' '));
  }
  console.log(`TOTAL ${id}: with ${tot.a} px, without ${tot.b} px (${((tot.a / tot.b - 1) * 100).toFixed(1)}% further), walls with ${tot.wa} (big ${tot.ba}) without ${tot.wb} (big ${tot.bb}), ${tot.n} stretches (${tot.hw} on the bridge)`);
  console.log('errors', errs.length ? errs.slice(0, 3).join('\n') : 'none');
  await B.close();
})();
