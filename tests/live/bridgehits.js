// On the bridge with a change (cfg): the car put 1,500 px onto it, SECS of driving; speed, slow moments, hits, nitro shots
// (as tests/hwy/sweep3.py).   NODE_PATH=$(npm root -g) node tests/live/bridgehits.js "seeds" SECS "cfg"
const { chromium } = require('playwright');
const seeds = (process.argv[2] || '1 2 3').split(/\s+/).map(Number), secs = +(process.argv[3] || 28), cfg = process.argv[4] || '', port = process.env.PORT || 8765;
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const tot = { n: 0, v: 0, slow: 0, walls: 0, cars: 0, big: 0, nos: 0 };
  for (const sd of seeds) {
    const pg = await B.newPage({ viewport: { width: 412, height: 868 } });
    const errs = []; pg.on('pageerror', e => errs.push(String(e)));
    await pg.addInitScript(sd => {
      let a = (sd * 2654435761) >>> 0;
      Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      try { localStorage.clear(); } catch (_) {}
    }, sd);
    await pg.goto(`http://localhost:${port}/index.html?seed=${sd}`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready && window.__drift.rivalsIn >= 24, null, { timeout: 60000 });
    await pg.evaluate(() => { window.requestAnimationFrame = () => 0; }); await pg.waitForTimeout(100);
    const r = await pg.evaluate(([secs, cfg]) => {
      const D = window.__drift, R = D.road; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.TEST.noTier = true; D.TEST.autoStop = false; D.ASKSET.on = false;
      let sa = -1;
      for (let k = 0; k < 40 && sa < 0; k++) { D.ensure(D.car.y - 3000 * k); const P = R.pts; for (let i = 0; i < R.fin; i++) if ((P[i].hwy || 0) > 0.5) { sa = P[i].s; break; } }
      eval(cfg); D.applyTune();
      const P = R.pts; let i = 0; while (i < R.fin - 1 && P[i].s < sa + 1500) i++;
      const p = P[i], c = D.car; c.x = p.x; c.y = p.y; c.a = p.a; c.vx = Math.sin(p.a) * 380; c.vy = -Math.cos(p.a) * 380; c.w = 0; c.hint = i; c.hold = false; c.orbit = null;
      D.cam.x = c.x; D.cam.y = c.y - 250;
      D.advance(4); D.resetStats(); const n0 = D.NOS.n;
      let n = 0, v = 0, slow = 0;
      for (let t = 0; t < secs * 2; t++) {
        for (const pd of R.pads) pd.aiDone = pd.cpDone = true;
        D.advance(0.5);
        if ((R.pts[c.hint].hwy || 0) > 0.9) { n++; v += c.speed; if (c.speed < 250) slow++; }
      }
      const S = D.stats;
      return { n, v, slow, walls: S.hits, cars: S.carHits, big: S.big + S.carBig, nos: D.NOS.n - n0 };
    }, [secs, cfg]);
    for (const k in tot) tot[k] += r[k];
    console.log('seed', sd, 'v', Math.round(r.v / Math.max(1, r.n)), 'slow', r.slow, 'walls', r.walls, 'cars', r.cars, 'big', r.big, 'nitro', r.nos, errs.length ? 'ERR ' + errs[0] : '');
    await pg.close();
  }
  console.log('ALL', cfg || '(stock)', 'v', Math.round(tot.v / Math.max(1, tot.n)), 'slow', tot.slow, 'walls', tot.walls, 'cars', tot.cars, 'big', tot.big, 'nitro', tot.nos);
  await B.close();
})();
