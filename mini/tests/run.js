// Plays runs of the mini game headless with an auto player and prints what happened.
//   NODE_PATH=$(npm root -g) node mini/tests/run.js "seeds" SECS [bot]
// bot: lazy (swings out only when it must: the fair-play planner's own player, should never crash
// into a car coming), eager (out as soon as a slow car's within 40 m and the other lane looks clear for
// 2.5 s), none (never: crashes into the first slow car). Again is pressed after each crash.
// env PORT (8770), W, H, CFG (JS run against D = window.__mini), LOG=1 (each crash with the 2 s before it)
const { chromium } = require('playwright');
const seeds = (process.argv[2] || '1 2 3').split(/\s+/).map(Number), SECS = +(process.argv[3] || 120), BOT = process.argv[4] || 'lazy';
const PORT = process.env.PORT || 8770;
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const tot = { km: 0, crash: 0, onc: 0, same: 0, side: 0, ov: 0, t: 0 };
  for (const seed of seeds) {
    const pg = await b.newPage({ viewport: { width: +(process.env.W || 412), height: +(process.env.H || 868) } });
    const errs = []; pg.on('pageerror', e => errs.push(e.message));
    await pg.addInitScript(() => { localStorage.clear(); });
    // (a busy machine has made a load time out now and then: one more go)
    for (let k = 0; ; k++) { try { await pg.goto(`http://localhost:${PORT}/index.html?seed=${seed}`, { timeout: 60000 }); break; } catch (e) { if (k) throw e; } }
    await pg.waitForFunction(() => window.__mini && window.__mini.ready, null, { timeout: 30000 });
    const r = await pg.evaluate(async ([SECS, BOT, CFG, LOG]) => {
      window.requestAnimationFrame = () => 0;
      const D = window.__mini; if (CFG) eval(CFG);
      D.GAME.auto = BOT; D.start();
      const runs = [], log = [], hist = []; let t = 0, ms = 0, frames = 0, held = 0, cars = 0, carsN = 0, vS = 0;
      while (t < SECS) {
        for (let i = 0; i < 6; i++) {
          D.update(1 / 60); t += 1 / 60;
          if (D.P.hold) held += 1 / 60; vS += D.P.v / 60;
          if (LOG) { hist.push({ t: +t.toFixed(2), s: +D.P.s.toFixed(1), lat: +D.P.lat.toFixed(2), v: +D.P.v.toFixed(1), h: D.P.hold ? 1 : 0,
            near: D.TRAF.list.filter(c => Math.abs(c.s - D.P.s) < 40).map(c => `${c.dir > 0 ? '+' : '-'}${(c.s - D.P.s).toFixed(1)}@${c.v.toFixed(0)}`).join(' ') }); if (hist.length > 130) hist.shift(); }
          if (D.GAME.st === 'over' && !D.GAME._seen) {
            D.GAME._seen = true; const c = D.P.crash;
            runs.push({ m: Math.round(D.GAME.dist), ov: D.GAME.ov, kind: c.kind, kmh: Math.round(D.P.v * 3.6), t: +t.toFixed(1) });
            if (LOG) log.push({ kind: c.kind, last: hist.filter((h, i) => i % 10 === 0) });
          }
          if (D.GAME.st === 'card' && D.GAME.cardT > 0.7) { runs[runs.length - 1].end = true; D.again(); D.GAME._seen = false; }
        }
        const a = performance.now(); D.render(); ms += performance.now() - a; frames++;
        const s = D.P.s; cars += D.TRAF.list.filter(c => Math.abs(c.s - s) < 150).length; carsN++;
      }
      if (D.GAME.st === 'run') runs.push({ m: Math.round(D.GAME.dist), ov: D.GAME.ov, kind: 'alive' });
      return { runs, ms: ms / frames, held: held / SECS, cars: cars / carsN, vavg: vS / SECS, n: D.TRAF.n, log };
    }, [SECS, BOT, process.env.CFG || '', !!process.env.LOG]);
    const crashes = r.runs.filter(x => x.kind !== 'alive');
    const km = r.runs.reduce((a, x) => a + x.m, 0) / 1000, ov = r.runs.reduce((a, x) => a + x.ov, 0);
    tot.km += km; tot.crash += crashes.length; tot.ov += ov; tot.t += SECS;
    for (const c of crashes) tot[c.kind]++;
    console.log(`seed ${seed}: ${km.toFixed(2)} km in ${SECS}s (${(r.vavg * 3.6).toFixed(0)} km/h avg), ${crashes.length} crashes [${crashes.map(c => `${c.kind} ${c.m}m ${c.kmh}km/h`).join(', ')}], ` +
      `${ov} overtakes, held ${(r.held * 100).toFixed(0)}%, cars within 150 m ${r.cars.toFixed(1)}, oncoming let in ${r.n.onc} / turned away ${r.n.rej}, same ${r.n.same}, ${r.ms.toFixed(2)} ms/frame` +
      (errs.length ? `  ERRORS: ${errs.slice(0, 3).join(' | ')}` : ''));
    if (process.env.LOG) for (const l of r.log) { console.log('  crash', l.kind); for (const h of l.last) console.log('   ', JSON.stringify(h)); }
    await pg.close();
  }
  console.log(`TOTAL ${BOT}: ${tot.km.toFixed(2)} km in ${tot.t}s, crashes ${tot.crash} (onc ${tot.onc}, same ${tot.same}, side ${tot.side}), ${tot.ov} overtakes, ${(tot.ov / tot.t * 60).toFixed(1)} a minute`);
  await b.close();
})();
