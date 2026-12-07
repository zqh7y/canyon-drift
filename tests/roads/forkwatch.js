// Watch a fork's traffic: your car parked on the shoulder AT px before the split (on the way up's side, out of the way), the
// traffic left to it for SECS. Counts the cars that took the branch into its tunnel (out), came out of it and on down your
// road (in), the longest wait at a line, cars stood still over 8 s on or by the branch, traffic bumps (and big ones),
// and every car seen past the asphalt's edge on the branch (off: its lat past hw + 8). SHOTS=dir: a still every 10 s.
// UP=s: a car going up put 450 px before the split every s (took: those that went off up the branch).
//   NODE_PATH=$(npm root -g) node tests/roads/forkwatch.js "seeds" [N] [SECS] [AT]   (env PORT, CFG, UP, LOG=1: stalls and bumps)
const { chromium } = require('playwright');
const SEEDS = (process.argv[2] || '1 2 3').split(/\s+/).map(Number), N = +(process.argv[3] || 1), SECS = +(process.argv[4] || 90), AT = +(process.argv[5] || 650), port = process.env.PORT || 8765;
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const tot = { forks: 0, pass: 0, took: 0, out: 0, in: 0, stood: 0, bumps: 0, big: 0, off: 0, maxWait: 0, waits: [] };
  for (const sd of SEEDS) {
    const pg = await (await B.newContext({ viewport: { width: 412, height: 868 } })).newPage();
    const errs = []; pg.on('pageerror', e => errs.push(String(e)));
    await pg.addInitScript(sd => { let a = (sd * 2654435761) >>> 0;
      Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      try { localStorage.clear(); } catch (_) {} }, sd);
    await pg.goto(`http://localhost:${port}/index.html?seed=${sd}`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
    await pg.evaluate(() => { window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.TEST.autoStop = false; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.advance(2); D.setQ(0.5); D.COP.off = true; });
    if (process.env.CFG) await pg.evaluate(c => { const D = window.__drift; eval(c); }, process.env.CFG);
    const F = await pg.evaluate(n => { const D = window.__drift; D.ensureRoadTo(160000); return D.JN.list.filter(j => j.kind === 'fork').slice(0, n).map(j => ({ sF: j.sF, sd: j.sd, id: j.id })); }, N);
    for (const f of F) {
      await pg.evaluate(([f, at]) => {
        const D = window.__drift, r = D.road;
        D.TEST.noAI = true; D.place(f.sF - at, -f.sd * 96, 0);
        window.__fw = { s: f.sF - at, lat: 96, J: D.JN.list.find(j => j.id === f.id), seen: new Map(), hit: new Map(), log: [], pass: 0, ups: new Set(), out: 0, inn: 0, stood: 0, off: 0, maxWait: 0, waits: [], b0: D.SOLID_HIT.n, g0: D.SOLID_HIT.big };
      }, [f, AT]);
      for (let t = 0; t < SECS; t += 0.25) {
        await pg.evaluate(([t, up]) => {
          const D = window.__drift, W = window.__fw, J = W.J, c = D.car;
          if (up && t % up < 0.01 && !D.TRAF.cars.some(o => o.live && o.dir > 0 && Math.abs(o.s - (J.sF - 450)) < 200)) D.trafAt(J.sF - 450, 1);   // (UP: one going up now and then)
          D.place(W.s, W.lat, 0);
          D.advance(0.25);
          for (const tc of D.TRAF.cars) {
            if (tc.live && tc.dir > 0 && !tc.hwy && Math.abs(tc.s - J.sF) < 40 && !W.ups.has(tc)) { W.ups.add(tc); W.pass++; }
            if (!tc.live) W.ups.delete(tc);
            const h0 = W.hit.get(tc) || 0; if (tc.live && tc.hitT > h0 + 0.05 && W.log.length < 40) W.log.push(['hit', Math.round(D.T), Math.round(tc.s - J.sF), Math.round(tc.lat), tc.dir, tc.fk ? 'b' + tc.bk : '-', Math.round(tc.v)]); W.hit.set(tc, tc.hitT || 0);
            let m = W.seen.get(tc);
            if (tc.live && tc.fk === J) {
              if (!m) { m = { still: 0 }; W.seen.set(tc, m); }
              m.bk = tc.bk; m.dir = tc.dir; m.still = tc.v < 5 ? m.still + 0.25 : 0; m.wait = tc.waitT || 0;
              if (m.still > 8 && !m.flag) { m.flag = true; W.stood++; if (W.log.length < 40) W.log.push(['stood', Math.round(D.T), Math.round(tc.s - J.sF), Math.round(tc.lat), tc.dir, 'b' + tc.bk, +(tc.waitT || 0).toFixed(1), tc.clr, D.TRAF.cars.filter(o => o !== tc && o.live && Math.hypot(o.x - tc.x, o.y - tc.y) < 120).map(o => [Math.round(o.s - J.sF), Math.round(o.lat), o.dir, o.fk ? 'b' + o.bk : '-', Math.round(o.v)])]); }
              if (tc.bk > 4) { const b = D.brNear(J, tc.x, tc.y, tc.bk); if (Math.abs(b.lat) > b.q.hw + 8 && !m.off) { m.off = true; W.off++; } }
            } else if (m && !m.done) {
              m.done = true; if (m.wait > 0.2) W.waits.push(+m.wait.toFixed(1)); W.maxWait = Math.max(W.maxWait, m.wait);
              if (m.dir > 0 && m.bk >= J.br.iP) W.out++;
              else if (m.dir < 0 && tc.live && tc.s < J.sF) W.inn++;
            }
            if (tc.live && tc.fk === J && tc.dir > 0 && !m.took) { m.took = true; W.took = (W.took || 0) + 1; }
          }
        }, [t, +(process.env.UP || 0)]);
        if (process.env.SHOTS && Math.abs(t % 10) < 0.01) await pg.screenshot({ path: `${process.env.SHOTS}/w${sd}_${f.id}_${String(t).padStart(3, '0')}.png` });
      }
      const r = await pg.evaluate(() => { const D = window.__drift, W = window.__fw; return { log: W.log, pass: W.pass, took: W.took || 0, out: W.out, in: W.inn, stood: W.stood, off: W.off, maxWait: +W.maxWait.toFixed(1), waits: W.waits, bumps: D.SOLID_HIT.n - W.b0, big: D.SOLID_HIT.big - W.g0, fk: W.seen.size }; });
      const lg = r.log; delete r.log;
      console.log('seed', sd, 'fork', f.id, f.sd > 0 ? 'R' : 'L', JSON.stringify(r));
      if (process.env.LOG) for (const e of lg) console.log('   ', JSON.stringify(e));
      tot.forks++; for (const k of ['pass', 'took', 'out', 'in', 'stood', 'bumps', 'big', 'off']) tot[k] += r[k]; tot.maxWait = Math.max(tot.maxWait, r.maxWait); tot.waits.push(...r.waits);
    }
    if (errs.length) console.log('ERRORS', errs.slice(0, 4).join(' | '));
    await pg.close();
  }
  console.log('TOTAL', JSON.stringify(tot));
  await B.close();
})();
