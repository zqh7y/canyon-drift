// Your car put on a fork's branch past the nose, heading up it at 200 px/s: it must be put back on your road
// ("Back on the road") after JNK.lost s. The first 3 forks per seed, each of their ends (at an eye's rejoin: on the branch
// before its nose, heading for the rejoin), no traffic.
//   NODE_PATH=$(npm root -g) node tests/roads/lost.js "seeds"
const { chromium } = require('playwright');
const SEEDS = (process.argv[2] || '3 4').split(/\s+/).map(Number);
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  for (const sd of SEEDS) {
    const pg = await (await B.newContext({ viewport: { width: 412, height: 868 } })).newPage();
    const errs = []; pg.on('pageerror', e => errs.push(String(e)));
    await pg.addInitScript(sd => { let a = (sd * 2654435761) >>> 0;
      Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      try { localStorage.clear(); } catch (_) {} }, sd);
    await pg.goto(`http://localhost:8765/index.html?seed=${sd}`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
    const r = await pg.evaluate(() => { window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.TEST.autoStop = false; D.advance(2); D.setQ(0.5); D.COP.off = true; D.TEST.noTraffic = true;
      D.ensureRoadTo(160000); const out = [];
      for (const J of D.JN.list.filter(j => j.kind === 'fork').slice(0, 3)) for (const E of J.ends) {
        const q = J.br.pts[E.kN + E.bd * (E.at === 'M' ? 40 : 10)], l0 = D.JN.lost || 0;   // (at a rejoin, heading for it: further back, or it's through the mouth and on your road before it counts)
        D.place(J.sF - 200, 0, 0); D.advance(0.05);
        const c = D.car; c.x = q.x; c.y = q.y; c.a = q.a; c.vx = Math.sin(q.a) * 200; c.vy = -Math.cos(q.a) * 200; c.w = 0; c.hint = E.jN + E.ro * 10; D.STUCK.me.s = null; c.jnLost = 0;
        let t = 0; while (t < 2 && (D.JN.lost || 0) === l0) { D.advance(1 / 60); t += 1 / 60; }
        const ps = D.playerRoad();
        out.push({ fork: J.id, type: J.type, end: E.at, sd: J.sd, reset: (D.JN.lost || 0) - l0, after: +t.toFixed(2), lat: Math.round(ps.lat), ds: Math.round(ps.s - J.sF) });
      }
      return out; });
    for (const o of r) console.log('seed', sd, JSON.stringify(o));
    if (errs.length) console.log('ERR', errs[0]);
    await pg.close();
  }
  await B.close();
})();
