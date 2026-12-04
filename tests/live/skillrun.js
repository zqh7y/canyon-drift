// One skill, fired again each time it's ready, over a long drive: speed and hits while it burns against while it doesn't
// (the same run, so the same roads and traffic mix; loads aren't repeatable enough for an A/B of single firings).
//   NODE_PATH=$(npm root -g) node tests/live/skillrun.js "seeds" SECS send|ghost|nitro|slip|rocket   (env PORT, CFG: JS run against D = window.__drift first)
// rocket: the car is stopped dead every 7 s, the skill fired at every other stop; the time back to 90% of the speed the
// driver wants, with it and without it.
const { chromium } = require('playwright');
const seeds = (process.argv[2] || '3 5').split(/\s+/).map(Number), secs = +(process.argv[3] || 120), id = process.argv[4] || 'send', port = process.env.PORT || 8765;
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const pg = await B.newPage({ viewport: { width: 412, height: 868 } });
  const errs = []; pg.on('pageerror', e => errs.push(String(e)));
  const all = { on: { t: 0, d: 0, hit: 0, big: 0, wall: 0, wallBig: 0 }, off: { t: 0, d: 0, hit: 0, big: 0, wall: 0, wallBig: 0 }, fired: 0, through: 0, draft: 0, sling: 0, rk: [[], []] };
  for (const sd of seeds) {
    await pg.addInitScript(sd => { let a = (sd * 2654435761) >>> 0;
      Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      try { localStorage.clear(); } catch (_) {} }, sd);
    await pg.goto(`http://localhost:${port}/index.html?seed=${sd}`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready && window.__drift.rivalsIn >= 24, null, { timeout: 60000 });
    const r = await pg.evaluate(([id, secs, cfg]) => {
      window.requestAnimationFrame = () => 0;
      const D = window.__drift, i = D.SKI[id], dt = 1 / 30; if (cfg) eval(cfg); D.TEST.noTier = true; D.TEST.autoStop = false; D.ASKSET.on = false; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.setQ(0.5);
      D.advance(3); D.resetStats();
      const R = { on: { t: 0, d: 0, hit: 0, big: 0, wall: 0, wallBig: 0 }, off: { t: 0, d: 0, hit: 0, big: 0, wall: 0, wallBig: 0 }, fired: 0, rk: [[], []] };
      const th0 = D.SKX.n.through, sl0 = D.SKX.n.sling; let draft = 0, stopT = 7, stops = 0, wait = null, s0 = D.carS(D.car), st0 = D.stats;
      for (let k = 0, n = Math.round(secs / dt); k < n; k++) {
        const free = !D.CP.state && !D.RACE.state && !(D.COP.pullT > 0) && !D.car.orbit;
        if (id === 'rocket') {
          stopT -= dt;
          if (stopT <= 0 && free && D.car.speed > 150) { stopT = 7; D.car.vx = D.car.vy = 0; D.car.w = 0; const w = stops++ % 2; if (w) D.skFire(i, true); wait = { w, t: 0 }; }
          if (wait) { wait.t += dt; if (D.car.speed > 0.9 * D.TGT.v && D.TGT.v > 150) { R.rk[wait.w].push(+wait.t.toFixed(2)); wait = null; } else if (wait.t > 6) wait = null; }
        } else if (free && D.SK[i].t <= 0 && D.SK[i].cd <= 0 && D.car.speed > 100) { D.skFire(i, true); R.fired++; }
        const burn = D.SK[i].t > 0 || (id === 'rocket' && wait && wait.w), B = burn ? R.on : R.off;
        D.advance(dt);
        const s1 = D.carS(D.car), st = D.stats;
        B.t += dt; B.d += Math.max(0, s1 - s0); B.hit += st.carHits - st0.carHits; B.big += st.carBig - st0.carBig; B.wall += st.hits - st0.hits; B.wallBig += st.big - st0.big;
        s0 = s1; st0 = st; if (D.SKX.draft > 0.3) draft += dt;
      }
      R.through = D.SKX.n.through - th0; R.sling = D.SKX.n.sling - sl0; R.draft = +draft.toFixed(1);
      return R;
    }, [id, secs, process.env.CFG || '']);
    const sp = b => b.t ? Math.round(b.d / b.t * 0.27) : 0;
    console.log(sd, id, 'on', JSON.stringify(r.on), sp(r.on) + ' km/h', '| off', JSON.stringify(r.off), sp(r.off) + ' km/h', '| fired', r.fired, 'through', r.through, 'draft', r.draft, 'sling', r.sling, id === 'rocket' ? 'rocket back ' + JSON.stringify(r.rk[1]) + ' plain ' + JSON.stringify(r.rk[0]) : '');
    for (const w of ['on', 'off']) for (const k in all[w]) all[w][k] += r[w][k];
    all.fired += r.fired; all.through += r.through; all.draft += r.draft; all.sling += r.sling; all.rk[0].push(...r.rk[0]); all.rk[1].push(...r.rk[1]);
  }
  const sp = b => b.t ? Math.round(b.d / b.t * 0.27) : 0, pm = (b, k) => b.t ? (b[k] / b.t * 60).toFixed(2) : '-';
  const avg = a => a.length ? (a.reduce((x, y) => x + y, 0) / a.length).toFixed(2) : '-';
  console.log(`TOTAL ${id}: burning ${Math.round(all.on.t)} s at ${sp(all.on)} km/h, car hits/min ${pm(all.on, 'hit')} (big ${all.on.big}), walls/min ${pm(all.on, 'wall')} (big ${all.on.wallBig}) | not burning ${Math.round(all.off.t)} s at ${sp(all.off)} km/h, car hits/min ${pm(all.off, 'hit')} (big ${all.off.big}), walls/min ${pm(all.off, 'wall')} (big ${all.off.wallBig}) | fired ${all.fired} through ${all.through} draft ${all.draft.toFixed(1)} s sling ${all.sling}` + (id === 'rocket' ? ` | back to speed: rocket ${avg(all.rk[1])} s (${all.rk[1].length}), plain ${avg(all.rk[0])} s (${all.rk[0].length})` : ''));
  console.log('errors', errs.length ? errs.slice(0, 3).join('\n') : 'none');
  await B.close();
})();
