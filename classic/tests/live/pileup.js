// Pile-ups on the mountain roads: three or more cars (traffic, police, yours) within PR px of each other, all nearly
// stopped, for a moment. Logs each one as it starts (who's in it: style, way, lane, speed, state, hit) and a still,
// plus the bumps between traffic cars (SOLID_HIT) and your hits, per minute.
//   NODE_PATH=$(npm root -g) node tests/live/pileup.js "seeds" SECS OUT
// env PORT (8765), PAR (2), SHOTS=1 for stills, CFG (JS run against D = window.__drift after load)
const { chromium } = require('playwright');
const seeds = (process.argv[2] || '1 2 3 4').split(/\s+/).map(Number), secs = +(process.argv[3] || 150), out = process.argv[4] || '/tmp/pileup';
const port = process.env.PORT || 8765, PAR = +(process.env.PAR || 2), CFG = process.env.CFG || '';
require('fs').mkdirSync(out, { recursive: true });
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const tot = { t: 0, mtnT: 0, piles: 0, bumps: 0, big: 0, hits: 0 };
  const run = async sd => {
    const pg = await B.newPage({ viewport: { width: 412, height: 868 } });
    await pg.addInitScript(sd => {
      let a = (sd * 2654435761) >>> 0;
      Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      try { localStorage.clear(); } catch (_) {}
    }, sd);
    await pg.goto(`http://localhost:${port}/index.html?seed=${sd}`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
    await pg.evaluate(cfg => { window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.SCORE.total = 0; D.resetStats(); D.TEST.hitLog = []; if (cfg) new Function('D', cfg)(D); }, CFG);
    let inPile = 0, n = 0, mtnT = 0; const h0 = await pg.evaluate(() => ({ ...window.__drift.SOLID_HIT }));
    for (let t = 0; t < secs; t += 0.25) {
      await pg.evaluate(() => window.__drift.advance(0.25));
      const st = await pg.evaluate(() => {
        const D = window.__drift, ps = D.playerRoad(), hw = D.hwyAt(ps.s);
        const V = [{ who: 'you', x: D.car.x, y: D.car.y, v: D.car.speed }];
        for (const c of D.TRAF.cars) if (c.live && !c.out && c.state !== 'parked' && !c.spot) V.push({ who: 'traf', x: c.x, y: c.y, v: c.v, c });
        for (const c of D.COP.cars) if (c.state !== 'parked') V.push({ who: 'cop', x: c.x, y: c.y, v: c.v || 0, c });
        let best = null;
        for (const p of V) {                       // the biggest knot of slow cars around any one of them
          const k = V.filter(q => Math.hypot(q.x - p.x, q.y - p.y) < 90 && q.v < 40);
          if (k.length >= 3 && (!best || k.length > best.length)) best = k;
        }
        return { hw, lot: !!D.CP.state, pile: best ? best.map(q => q.who === 'you' ? 'YOU v' + Math.round(q.v) : `${q.who}:${['steady','quick','slow','jumpy'][q.c.style] || '-'} d${q.c.dir} lat${Math.round(q.c.lat)} v${Math.round(q.v)} ${q.c.state}${q.c.hitT > 0 ? ' HIT' : ''}${q.c.giveT > 0 ? ' give' : ''}${q.c.quit ? ' quit' : ''}`) : null };
      });
      if (st.hw < 0.3) mtnT += 0.25;
      if (st.pile && st.hw < 0.3 && !st.lot) {          // (not at a lot you've stopped at: they're waiting for you there)
        if (++inPile === 4) {                      // a second of it: a pile-up
          n++; console.log(`seed ${sd} t=${t.toFixed(1)}: ${st.pile.join(' | ')}`);
          if (process.env.SHOTS && n <= 3) await pg.screenshot({ path: `${out}/pile_${sd}_${n}.png` });
        }
      } else inPile = 0;
    }
    const r = await pg.evaluate(h0 => { const D = window.__drift; return { bumps: D.SOLID_HIT.n - h0.n, big: D.SOLID_HIT.big - h0.big, hits: D.stats.carHits, log: D.TEST.hitLog.slice(0, 6) }; }, h0);
    await pg.close();
    tot.t += secs; tot.mtnT += mtnT; tot.piles += n; tot.bumps += r.bumps; tot.big += r.big; tot.hits += r.hits;
    console.log(`seed ${sd}: piles ${n}, traffic bumps ${r.bumps} (big ${r.big}), your car hits ${r.hits}, mountain ${Math.round(mtnT)} s`);
  };
  const q = seeds.slice(); await Promise.all(Array.from({ length: PAR }, async () => { while (q.length) await run(q.shift()); }));
  await B.close();
  const m = tot.mtnT / 60;
  console.log(`TOTAL ${seeds.length} seeds: piles ${tot.piles} (${(tot.piles / m).toFixed(2)}/min on mountain roads), traffic bumps ${tot.bumps} (big ${tot.big}), your hits ${tot.hits}; mountain ${Math.round(tot.mtnT)} s`);
})();
