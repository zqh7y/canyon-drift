// A/B of AI brains in the real game (traffic, police, every area): the shipped brain against one or more brain codes.
//   NODE_PATH=$(npm root -g) node tests/live/brainab.js "seeds" SECS "CANYON-BRAIN v.. g.. n.n.n..." [more codes]
// Each brain drives the same seeds with the same random numbers; no lot stops (no cash). Prints, per brain: average
// speed (px/s; ×0.27 = km/h), share of time drifting, links, wall hits (and big ones), car hits, time against a wall,
// slow time, points a minute. env PORT (8765), PAR (2): pages at once.
const { chromium } = require('playwright');
const seeds = (process.argv[2] || '1 2 3 4 5 6').split(/\s+/).map(Number), secs = +(process.argv[3] || 70);
const codes = process.argv.slice(4), port = process.env.PORT || 8765, PAR = +(process.env.PAR || 2);
const parse = c => { const m = c.trim().match(/^CANYON-BRAIN v(\d+) g(\d+) ([\d.]+)$/); if (!m) throw new Error('not a brain code: ' + c); return m[3].split('.').map(v => +v / 1e5); };
const brains = [{ name: 'shipped', x: null }, ...codes.map((c, i) => ({ name: 'code' + (i + 1) + ' ' + c.split(' ').slice(0, 3).join(' '), x: parse(c) }))];
for (const b of brains) if (b.x && b.x.length !== 14) throw new Error(b.name + ': ' + b.x.length + ' numbers, not 14');
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const jobs = []; for (const br of brains) for (const sd of seeds) jobs.push({ br, sd });
  const res = {};
  const run = async ({ br, sd }) => {
    const pg = await B.newPage({ viewport: { width: 412, height: 868 } });
    await pg.addInitScript(([sd, x]) => {
      let a = (sd * 2654435761) >>> 0;                 // the same random numbers for every brain on this seed
      Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      try {
        localStorage.clear();
        if (x) localStorage.setItem('canyonDriftLab', JSON.stringify({ v: 3, gen: 1e6, ver: 2, shipped: 'test', pop: [x], champ: x }));   // (trained "longer" than any shipped brain: kept)
      } catch (_) {}
    }, [sd, br.x]);
    await pg.goto(`http://localhost:${port}/index.html?seed=${sd}`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
    const got = await pg.evaluate(() => { window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.SCORE.total = 0; D.resetStats(); return D.LAB.champ && D.LAB.champ.slice(0, 3); });
    for (let t = 0; t < secs; t += 5) await pg.evaluate(() => window.__drift.advance(5));
    const s = await pg.evaluate(() => Object.assign(window.__drift.stats, { pts: window.__drift.SCORE.total }));   // (pts: what it scored, fines and all)
    await pg.close();
    (res[br.name] = res[br.name] || []).push(s);
    process.stderr.write(`${br.name} seed ${sd}: ${Math.round(s.dist / s.t)} px/s  (champ ${JSON.stringify(got)})\n`);
  };
  const q = jobs.slice(); await Promise.all(Array.from({ length: PAR }, async () => { while (q.length) await run(q.shift()); }));
  await B.close();
  console.log('brain'.padEnd(40), 'px/s  drift  links  hits  big  carHits  wallT  slowT  pts/min');
  for (const br of brains) {
    const R = res[br.name], sum = k => R.reduce((a, s) => a + (s[k] || 0), 0), T = sum('t');
    console.log(br.name.padEnd(40), String(Math.round(sum('dist') / T)).padStart(4), (sum('driftT') / T * 100).toFixed(0).padStart(5) + '%',
      String(sum('links')).padStart(6), String(sum('hits')).padStart(5), String(sum('big')).padStart(4), String(sum('carHits')).padStart(8),
      sum('wallT').toFixed(1).padStart(6), sum('slowT').toFixed(1).padStart(6), String(Math.round(sum('pts') / T * 60)).padStart(8));
  }
})();
