//   NODE_PATH=$(npm root -g) node tests/live/roadblock.js "seeds" [OUT]   (env STARS 3-5, LONE=1: a lone spike strip, GHOST=1: Ghost fired before it, SHOTS=1, AT, PORT, CFG: JS against D)
// block: a chase at STARS, a roadblock (or a lone strip: LONE=1) set up ahead; logs what happens going through it, stills near it (SHOTS=1)
const { chromium } = require('playwright'), fs = require('fs');
const SEEDS = (process.argv[2] || '7').split(' ').map(Number), OUT = process.argv[3] || '/tmp/block', port = process.env.PORT || 8765, SHOTS = !!process.env.SHOTS, STARS = +(process.env.STARS || 4), LONE = !!process.env.LONE, AT = +(process.env.AT || 20);
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const tot = { n: 0, smash: 0, spiked: 0, through: 0, copSpiked: 0, none: 0 };
  for (const SEED of SEEDS) {
    const pg = await (await B.newContext({ viewport: { width: 412, height: 868 }, deviceScaleFactor: SHOTS ? 2 : 1 })).newPage();
    const errs = []; pg.on('pageerror', e => errs.push(String(e.stack || e)));
    await pg.addInitScript(sd => { let a = (sd * 2654435761) >>> 0;
      Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      try { localStorage.clear(); } catch (_) {} }, SEED);
    await pg.goto(`http://localhost:${port}/index.html?seed=${SEED}`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
    await pg.evaluate(([at, cfg]) => { window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.TEST.autoStop = false; D.LAB.newsT = 0; D.LAB.cloudNews = false; if (cfg) eval(cfg); D.advance(at); D.setQ(1); }, [AT, process.env.CFG || '']);
    // a chase with the timers held off, then the block
    let ok = false;
    for (let k = 0; k < 150 && !ok; k++) {
      ok = await pg.evaluate(([st, lone]) => { const D = window.__drift; if (!D.COP.chase) D.copChase(st); D.COP.seen = true; Object.assign(D.COP, { rbT: -999, spT: -999, backT: -999 }); D.HELI.cool = 999; return D.rbPlace(lone); }, [STARS, LONE]);
      if (!ok) await pg.evaluate(() => window.__drift.advance(1));
    }
    if (!ok) { console.log(SEED, 'no place'); await pg.close(); continue; }
    tot.n++;
    const rb0 = await pg.evaluate(() => { const D = window.__drift, rb = D.RBL.list[D.RBL.list.length - 1]; return { s: Math.round(rb.s), spikes: rb.spikes, lone: rb.lone, items: rb.items.map(i => i.kind[0] + Math.round(i.lat) + '/' + Math.round(i.W)).join(' '), d: Math.round(rb.s - D.playerRoad().s) }; });
    let shot = 0, res = null, gh = false;
    for (let t = 0; t < 25; t += 0.1) {
      await pg.evaluate(() => { const D = window.__drift; if (D.COP.chase) { D.COP.esc = 0; D.COP.bust = 0; } D.advance(0.1); });
      const st = await pg.evaluate(() => { const D = window.__drift, rb = D.RBL.list[0], ps = D.playerRoad(); return { d: rb ? Math.round(rb.s - ps.s) : null, lat: Math.round(ps.lat), v: Math.round(D.car.speed), smash: rb && rb.smashed, spiked: rb && rb.spiked, punc: +D.PUNC.t.toFixed(1), chase: D.COP.chase, ghost: D.SKP.ghost, dodge: D.DODGE.on ? Math.round(D.DODGE.lo) + '..' + Math.round(D.DODGE.hi) : '', copSp: D.RBL.n.copSpiked }; });
      if (st.d !== null && st.d < 700 && st.d > -250 && Math.round(t * 10) % 2 === 0) { console.log(SEED, t.toFixed(1), JSON.stringify(st)); }
      if (SHOTS && st.d !== null && st.d < 420 && st.d > -200 && Math.round(t * 10) % 2 === 0) await pg.screenshot({ path: `${OUT}/b${SEED}_${String(shot++).padStart(2, '0')}.png` });
      if (process.env.GHOST && !gh && st.d !== null && st.d < 330) { gh = true; await pg.evaluate(() => { const D = window.__drift; D.skFire(D.SKI.ghost, true); }); }
      if (st.d !== null && st.d < -150 && !res) res = st;
      if (res && t > 0 && st.d === null) break;
      if (res && st.d < -400) break;
    }
    const R = await pg.evaluate(() => window.__drift.RBL.n);
    console.log(SEED, 'block', JSON.stringify(rb0), 'result', JSON.stringify(res), JSON.stringify(R));
    if (res) { if (res.smash) tot.smash++; if (res.spiked) tot.spiked++; if (!res.smash && !res.spiked) tot.through++; } else tot.none++;
    tot.copSpiked += R.copSpiked;
    console.log('errors', errs.length ? errs.slice(0, 2).join('\n') : 'none');
    await pg.close();
  }
  console.log('TOTAL', JSON.stringify(tot));
  await B.close();
})();
