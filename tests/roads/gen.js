// Forks and O's: lay a long road on each seed and count them, where they are (s, stage) and why the rest weren't laid.
//   NODE_PATH=$(npm root -g) node tests/roads/gen.js "seeds" [s_far]   (env PORT; CFG: JS against D first)
const { chromium } = require('playwright');
const SEEDS = (process.argv[2] || '1 2 3 4 5 6').split(/\s+/).map(Number), FAR = +(process.argv[3] || 120000), port = process.env.PORT || 8765;
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  let tot = { loop: 0, fork: 0, len: 0, secs: 0, kinds: {} }, why = {};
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
        const o = { k: J.kind, t: J.type || J.cls, s: Math.round(J.s0), len: Math.round(J.s1 - J.s0), st: P[J.i0].stage, dirt: +(P[J.i0].dirt || 0).toFixed(1), sk: +(P[J.i0].sk || 0).toFixed(1) };
        if (J.kind === 'fork') { o.sd = J.sd; o.shape = J.shape; if (J.tu) o.thru = Math.round(J.tu[1] - J.tu[0]); o.br = J.br.pts.length * 8; if (J.ends[1]) o.eye = Math.round(J.sM - J.sF); }
        if (J.kind === 'loop') { const L = P[J.iL], U = P[J.iU]; o.ang = Math.round(Math.abs(Math.atan2(Math.sin(U.a - L.a), Math.cos(U.a - L.a))) * 180 / Math.PI); o.d = Math.round(Math.hypot(L.x - U.x, L.y - U.y)); o.hw = Math.round(U.hw) + '/' + Math.round(L.hw); o.w = Math.round(U.wl) + '/' + Math.round(U.wr); }
        out.push(o);
      }
      // the stages laid: [kind of each] and the length
      let secs = 0; for (let i = 1; i < D.road.fin; i++) secs += 8 / (P[i].hwy > 0.5 ? 600 : 300);   // (a guess at the time it takes to drive: ~300 px/s on the mountain, ~600 on the bridge)
      // the bends: runs of the road turning (tighter than 2,000 px of radius), by how far each turns (degrees)
      const hist = { '<30': 0, '30-60': 0, '60-100': 0, '100-150': 0, '>150': 0 };
      let i0 = -1, sum = 0, gap = 0;
      const flush = () => { const d = Math.abs(sum) * 180 / Math.PI; if (d > 8) hist[d < 30 ? '<30' : d < 60 ? '30-60' : d < 100 ? '60-100' : d < 150 ? '100-150' : '>150']++; i0 = -1; sum = 0; gap = 0; };
      for (let i = 1; i < D.road.fin; i++) {
        const da = Math.atan2(Math.sin(P[i].a - P[i - 1].a), Math.cos(P[i].a - P[i - 1].a)), on = Math.abs(da) / 8 > 1 / 2000;
        if (on) { if (i0 >= 0 && Math.sign(da) !== Math.sign(sum)) flush(); if (i0 < 0) i0 = i; sum += da; gap = 0; }
        else if (i0 >= 0 && ++gap > 3) flush();
      }
      return { pads: D.road.pads.length, hist, ms: Math.round(performance.now() - t0), list: out, why: D.JN.why, len: Math.round(P[D.road.fin - 1].s), acc: Math.round(D.JN.acc), bounds: D.gen.bounds.length, secs: Math.round(secs) };
    }, FAR);
    for (const [k, v] of Object.entries(r.hist)) tot.bends = Object.assign(tot.bends || {}, { [k]: ((tot.bends || {})[k] || 0) + v });
    console.log('seed', sd, 'pads', r.pads, 'len', r.len, 'ms', r.ms, 'stages', r.bounds, 'acc', r.acc, 'secs', r.secs, errs.length ? 'ERR ' + errs.slice(0, 2).join(' | ') : '');
    for (const o of r.list) console.log('  ', JSON.stringify(o));
    for (const [k, v] of Object.entries(r.why)) why[k] = (why[k] || 0) + v;
    tot.loop += r.list.filter(o => o.k === 'loop').length; tot.fork += r.list.filter(o => o.k === 'fork').length; tot.len += r.len; tot.secs += r.secs;
    for (const o of r.list) { const k = o.t + (o.dirt > 0.5 ? '(dirt)' : ''); tot.kinds[k] = (tot.kinds[k] || 0) + 1; }
    await pg.close();
  }
  console.log('TOTAL', JSON.stringify(tot), 'per 100K px: loops', (tot.loop / tot.len * 1e5).toFixed(2), 'forks', (tot.fork / tot.len * 1e5).toFixed(2), '| s of driving per fork', (tot.secs / tot.fork).toFixed(0), 'per O', (tot.secs / tot.loop).toFixed(0));
  console.log('why', JSON.stringify(why));
  await B.close();
})();
