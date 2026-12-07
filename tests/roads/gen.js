// Forks and O's: lay a long road on each seed and count them, where they are (s, stage) and why the rest weren't laid.
//   NODE_PATH=$(npm root -g) node tests/roads/gen.js "seeds" [s_far]   (env PORT; CFG: JS against D first)
const { chromium } = require('playwright');
const SEEDS = (process.argv[2] || '1 2 3 4 5 6').split(/\s+/).map(Number), FAR = +(process.argv[3] || 120000), port = process.env.PORT || 8765;
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  let tot = { loop: 0, fork: 0, len: 0 }, why = {};
  for (const sd of SEEDS) {
    const pg = await (await B.newContext({ viewport: { width: 412, height: 868 } })).newPage();
    const errs = []; pg.on('pageerror', e => errs.push(String(e)));
    await pg.goto(`http://localhost:${port}/index.html?seed=${sd}`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
    if (process.env.CFG) await pg.evaluate(c => { const D = window.__drift; eval(c); }, process.env.CFG);
    const r = await pg.evaluate(far => {
      window.requestAnimationFrame = () => 0;
      const D = window.__drift, t0 = performance.now(); D.ensureRoadTo(far);
      const P = D.road.pts, out = [];
      for (const J of D.JN.list) {
        const o = { k: J.kind, s: Math.round(J.s0), len: Math.round(J.s1 - J.s0), st: P[J.i0].stage, sk: +(P[J.i0].sk || 0).toFixed(1) };
        if (J.kind === 'loop') { const L = P[J.iL], U = P[J.iU]; o.ang = Math.round(Math.abs(Math.atan2(Math.sin(U.a - L.a), Math.cos(U.a - L.a))) * 180 / Math.PI); o.d = Math.round(Math.hypot(L.x - U.x, L.y - U.y)); o.hw = Math.round(U.hw) + '/' + Math.round(L.hw); o.w = Math.round(U.wl) + '/' + Math.round(U.wr); }
        out.push(o);
      }
      // the stages laid: [kind of each] and the length
      return { ms: Math.round(performance.now() - t0), list: out, why: D.JN.why, len: Math.round(P[D.road.fin - 1].s), acc: Math.round(D.JN.acc), bounds: D.gen.bounds.length };
    }, FAR);
    console.log('seed', sd, 'len', r.len, 'ms', r.ms, 'stages', r.bounds, 'acc', r.acc, errs.length ? 'ERR ' + errs.join(' | ') : '');
    for (const o of r.list) console.log('  ', JSON.stringify(o));
    for (const [k, v] of Object.entries(r.why)) why[k] = (why[k] || 0) + v;
    tot.loop += r.list.filter(o => o.k === 'loop').length; tot.fork += r.list.filter(o => o.k === 'fork').length; tot.len += r.len;
    await pg.close();
  }
  console.log('TOTAL', JSON.stringify(tot), 'per 100K px: loops', (tot.loop / tot.len * 1e5).toFixed(2), 'forks', (tot.fork / tot.len * 1e5).toFixed(2));
  console.log('why', JSON.stringify(why));
  await B.close();
})();
