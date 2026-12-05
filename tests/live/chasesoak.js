//   NODE_PATH=$(npm root -g) node tests/live/chasesoak.js "seeds" MAX   (env PORT)
// chase runs: start a run, log every event (stars, lost them, hiding, spotted, escapes, backup, roadblocks, spikes, heli) till busted
const { chromium } = require('playwright');
const SEEDS = (process.argv[2] || '7').split(' ').map(Number), MAX = +(process.argv[3] || 300), port = process.env.PORT || 8765;
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const sum = [];
  for (const SEED of SEEDS) {
    const pg = await (await B.newContext({ viewport: { width: 412, height: 868 } })).newPage();
    const errs = []; pg.on('pageerror', e => errs.push(String(e.stack || e)));
    await pg.addInitScript(sd => { let a = (sd * 2654435761) >>> 0;
      Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      try { localStorage.clear(); } catch (_) {} }, SEED);
    await pg.goto(`http://localhost:${port}/index.html?seed=${SEED}`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
    await pg.evaluate(() => { window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.TEST.autoStop = false; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.advance(2); D.setQ(1); D.chaseStart(); });
    let prev = {}, t = 0;
    const log = [];
    for (; t < MAX; t += 0.5) {
      await pg.evaluate(() => window.__drift.advance(0.5));
      const st = await pg.evaluate(() => { const D = window.__drift, C = D.COP; return { st: C.stars, mode: C.mode || 'chase', chase: C.chase, sd: D.SD.st, heli: D.HELI.on && !D.HELI.out, rb: D.RBL.list.length, punc: D.PUNC.t > 0, over: !!(D.CHASE.over), esc: D.CHASE.esc, backup: C.stats.backup || 0, spotted: C.stats.spotted || 0, cars: C.cars.filter(c => !c.quit).length }; });
      const ev = [];
      if (st.chase !== prev.chase) ev.push(st.chase ? 'CHASE★' + st.st : 'chase over');
      else if (st.st !== prev.st) ev.push('★' + st.st);
      if (st.mode !== prev.mode && st.chase) ev.push(st.mode === 'cool' ? 'LOST THEM' : 'spotted');
      if (st.sd !== prev.sd) ev.push('sd:' + (st.sd || '-'));
      if (st.heli !== prev.heli) ev.push(st.heli ? 'HELI' : 'heli gone');
      if (st.rb > (prev.rb || 0)) ev.push('ROADBLOCK');
      if (st.punc && !prev.punc) ev.push('SPIKED');
      if (st.backup > (prev.backup || 0)) ev.push('backup');
      if (ev.length) log.push(t.toFixed(1) + ' ' + ev.join(', ') + ' [' + st.cars + ' cars]');
      prev = st;
      if (st.over) break;
      if (errs.length) break;
    }
    const S = await pg.evaluate(() => { const D = window.__drift; return { rb: D.RBL.n, sd: D.SD.n, heli: D.HELI.n, cools: D.COP.stats.cools || 0, spotted: D.COP.stats.spotted || 0, lasted: +D.CHASE.t.toFixed(1), esc: D.CHASE.esc }; });
    console.log('SEED', SEED, 'lasted', S.lasted, 'escapes', S.esc, JSON.stringify(S));
    for (const l of log) console.log('   ', l);
    console.log('   errors', errs.length ? errs.slice(0, 2).join('\n') : 'none');
    sum.push(S);
    await pg.close();
  }
  console.log('SUM lasted', sum.map(s => s.lasted).join(' '), 'escapes', sum.map(s => s.esc).join(' '));
  await B.close();
})();
