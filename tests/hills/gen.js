// Hills: lay a long road on each seed and list the hills (kind, s, height, the steepest grades, length, stage) and why
// the rest weren't laid (HILL.why), with the seconds of driving per hill.
//   NODE_PATH=$(npm root -g) node tests/hills/gen.js "seeds" [s_far]   (env PORT; CFG: JS against D first)
const { chromium } = require('playwright');
const SEEDS = (process.argv[2] || '1 2 3 4').split(/\s+/).map(Number), FAR = +(process.argv[3] || 120000), port = process.env.PORT || 8765;
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const tot = { hill: 0, jump: 0, dip: 0, secs: 0, msecs: 0, len: 0 }, why = {};
  for (const sd of SEEDS) {
    const pg = await (await B.newContext({ viewport: { width: 412, height: 868 } })).newPage();
    const errs = []; pg.on('pageerror', e => errs.push(String(e)));
    await pg.goto(`http://localhost:${port}/index.html?seed=${sd}`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
    if (process.env.CFG) await pg.evaluate(c => { const D = window.__drift; eval(c); }, process.env.CFG);
    const r = await pg.evaluate(far => {
      window.requestAnimationFrame = () => 0;
      const D = window.__drift, t0 = performance.now(); D.ensureRoadTo(far);
      const P = D.road.pts, S0 = P[0].s;
      const at = s => P[Math.min(D.road.fin - 1, Math.round((s - S0) / 8))];
      const list = D.HILL.list.map(h => ({ k: h.kind, s: Math.round(h.s0), H: Math.round(h.H), g: h.ga + '/' + h.gb, L: Math.round(h.s1 - h.s0), st: at(h.s0).stage, dirt: +(at(h.s0).dirt || 0).toFixed(1), sk: +(at(h.s0).sk || 0).toFixed(1), side: h.side }));
      let secs = 0, msecs = 0; for (let i = 1; i < D.road.fin; i++) { secs += 8 / (P[i].hwy > 0.5 ? 600 : 300); if (!P[i].hg) msecs += 8 / 300; }
      return { ms: Math.round(performance.now() - t0), list, why: D.HILL.why, len: Math.round(P[D.road.fin - 1].s), secs: Math.round(secs), msecs: Math.round(msecs), forks: D.JN.list.length, spurs: D.SPUR.n };
    }, FAR);
    console.log('seed', sd, 'len', r.len, 'ms', r.ms, 'secs', r.secs, 'forks', r.forks, 'spurs', JSON.stringify(r.spurs), errs.length ? 'ERR ' + errs.slice(0, 2).join(' | ') : '');
    for (const o of r.list) console.log('  ', JSON.stringify(o));
    for (const [k, v] of Object.entries(r.why)) why[k] = (why[k] || 0) + v;
    for (const o of r.list) tot[o.k]++;
    tot.secs += r.secs; tot.msecs += r.msecs; tot.len += r.len;
    await pg.close();
  }
  const n = tot.hill + tot.jump + tot.dip;
  console.log('TOTAL', JSON.stringify(tot), 'hills', n, '| s of driving per hill', (tot.secs / n).toFixed(1), '| per minute', (n / tot.secs * 60).toFixed(2), '| per minute off the bridge', (n / tot.msecs * 60).toFixed(2));
  console.log('why', JSON.stringify(why));
  await B.close();
})();
