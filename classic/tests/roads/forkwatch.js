// Watch a fork's traffic and its lights: your car parked on the shoulder AT px out from one of its ends (END 0: before the
// split; END 1: past an eye's rejoin; on the side away from the branch, out of the way), the traffic left to it for SECS.
// Counts the cars that went up to the split (pass) and took the branch (took), left the branch at its far end (out: into a
// Y's tunnel, or on past an eye's rejoin) or at the split (in), cars stood still over 8 s on the branch (stood), any car
// near the fork stood still over 20 s (stall), traffic bumps (and big ones), cars past the asphalt's edge on the branch
// (off); the lights: cars that stopped at a red (red) and the longest stop (maxRed), cars over a line on red (runs), how
// often each end gave the branch its green (cyc); the longest wait at a line. SHOTS=dir: a still every 10 s.
// KIND eye|y: only that kind. UP=s: a car going in at that end (up to the split, down to an eye's rejoin) put 450 px before it every s. The road is
// made 200,000 px on, so the traffic's own cars are spread far: UP brings them to the fork (and END=1 wants AT small, e.g. 250).
//   NODE_PATH=$(npm root -g) node tests/roads/forkwatch.js "seeds" [N] [SECS] [AT]   (env PORT, CFG, UP, KIND, END, LOG=1)
const { chromium } = require('playwright');
const SEEDS = (process.argv[2] || '1 2 3').split(/\s+/).map(Number), N = +(process.argv[3] || 1), SECS = +(process.argv[4] || 90), AT = +(process.argv[5] || 650), port = process.env.PORT || 8765;
const KIND = process.env.KIND || '', END = +(process.env.END || 0);
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const keys = ['pass', 'took', 'out', 'in', 'stood', 'stall', 'bumps', 'big', 'off', 'red', 'runs', 'cyc'];
  const tot = { forks: 0, maxWait: 0, maxRed: 0, waits: [] }; for (const k of keys) tot[k] = 0;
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
    const F = await pg.evaluate(([n, kind, end]) => { const D = window.__drift; D.ensureRoadTo(200000);
      return D.JN.list.filter(j => j.kind === 'fork' && (!kind || j.type === kind) && j.ends.length > end).slice(0, n).map(j => ({ sF: j.sF, sd: j.sd, id: j.id, type: j.type, dirt: !!j.br.pts[5].dirt })); }, [N, KIND, END]);
    for (const f of F) {
      await pg.evaluate(([f, at, end]) => {
        const D = window.__drift, J = D.JN.list.find(j => j.id === f.id), E = J.ends[end];
        const s = E.sJ - E.ro * at, lat = -f.sd * 96;
        D.TEST.noAI = true; D.place(s, lat, 0);
        window.__fw = { s, lat, J, E, seen: new Map(), hit: new Map(), still: new Map(), prev: new Map(), red: new Map(), log: [], pass: 0, ups: new Set(), out: 0, inn: 0, stood: 0, stall: 0, off: 0, runs: 0, cyc: 0, ph: J.ends.map(E => E.lt.ph), maxWait: 0, waits: [], b0: D.SOLID_HIT.n, g0: D.SOLID_HIT.big };
      }, [f, AT, END]);
      for (let t = 0; t < SECS; t += 0.25) {
        await pg.evaluate(([t, up]) => {
          const D = window.__drift, W = window.__fw, J = W.J, DS = 8;
          { const E = W.E, s0 = E.sJ - E.ro * 450; if (up && t % up < 0.01 && !D.TRAF.cars.some(o => o.live && o.dir === E.ro && Math.abs(o.s - s0) < 200)) D.trafAt(s0, E.ro); }   // (UP: one going in at that end now and then)
          for (let k = 0; k < 15; k++) { D.place(W.s, W.lat, 0); D.SK[D.SKI.ghost].t = 2; D.advance(1 / 60); }   // (held each frame: with the AI off the car still drives
          // to its target speed; and Ghost on: stood on the shoulder it pokes onto the asphalt, and cars keeping to their edge would press into it)
          J.ends.forEach((E, i) => { if (E.lt.ph === 'g' && W.ph[i] !== 'g') W.cyc++; W.ph[i] = E.lt.ph; });
          const lg = (...a) => { if (W.log.length < 60) W.log.push(a); };
          for (const tc of D.TRAF.cars) {
            if (!tc.live) { W.ups.delete(tc); W.prev.delete(tc); W.still.delete(tc); continue; }
            if (tc.hwy || tc.bty) continue;
            if (tc.dir > 0 && Math.abs(tc.s - J.sF) < 40 && !W.ups.has(tc) && !(tc.fk === J && D.jnOnBr(tc) && tc.bk > 8)) { W.ups.add(tc); W.pass++; }
            const h0 = W.hit.get(tc) || 0; if (tc.hitT > h0 + 0.05) lg('hit', Math.round(D.T), Math.round(tc.s - J.sF), Math.round(tc.lat), tc.dir, tc.fk ? 'b' + tc.bk : '-', Math.round(tc.v)); W.hit.set(tc, tc.hitT || 0);
            // the lights: stopped at a red, over a line on red
            if (tc.redStop && tc.s > J.s0 - 300 && tc.s < J.s1 + 300) W.red.set(tc, (W.red.get(tc) || 0) + 0.25);
            const lines = [];
            if (tc.fk === J && D.jnOnBr(tc)) { const E = D.jnEndTo(tc); if (E) lines.push(['b' + J.ends.indexOf(E), (tc.bk - (E.kV + E.bd * 3)) * E.bd * DS - tc.L / 2, D.jnPh(E, 'br')]); }
            else J.ends.forEach((E, i) => { const ro = E.ro, u = (tc.s - E.sJ) * ro;
              if (tc.dir === ro) lines.push(['i' + i, -D.JNL.stopIn - u - tc.L / 2, D.jnPh(E, 'in')]);
              else if (tc.fk !== J) lines.push(['l' + i, u - ((E.sV - E.sJ) * ro + D.JNL.stopLeg) - tc.L / 2, D.jnPh(E, 'leg')]); });
            let pv = W.prev.get(tc); if (!pv) W.prev.set(tc, pv = {});
            for (const [k, d, ph] of lines) { const p = pv[k]; if (p && Math.abs(d) < 200 && p.d > 0 && d <= 0 && p.ph === 'r' && ph === 'r') { W.runs++; lg('run', Math.round(D.T), k, Math.round(tc.s - J.sF), Math.round(tc.v), tc.dir, tc.fk ? 'b' + tc.bk : '-'); } pv[k] = { d, ph }; }
            // stood still: on the branch (8 s), anywhere near the fork (20 s)
            const near = tc.s > J.s0 - 300 && tc.s < J.s1 + 300, st = tc.v < 5 && near ? (W.still.get(tc) || 0) + 0.25 : 0; W.still.set(tc, st);
            if (st > 20 && !tc.__stall) { tc.__stall = 1; W.stall++; lg('stall', Math.round(D.T), Math.round(tc.s - J.sF), Math.round(tc.lat), tc.dir, tc.fk ? 'b' + tc.bk : '-', tc.redStop, +(tc.waitT || 0).toFixed(1), J.ends.map(E => E.lt.ph).join(''), D.TRAF.cars.filter(o => o !== tc && o.live && Math.hypot(o.x - tc.x, o.y - tc.y) < 140).map(o => [Math.round(o.s - J.sF), Math.round(o.lat), o.dir, o.fk ? 'b' + o.bk : '-', Math.round(o.v), o.state]), Math.round(Math.hypot(D.car.x - tc.x, D.car.y - tc.y))); }
            let m = W.seen.get(tc);
            if (tc.fk === J) {
              if (!m) { m = { still: 0 }; W.seen.set(tc, m); }
              { const q = J.br.pts[tc.bk], dq = q ? Math.hypot(tc.x - q.x, tc.y - q.y) : -1; if ((dq > 90 || dq < 0) && !m.bkoff) { m.bkoff = 1; lg('bkoff', Math.round(D.T), tc.bk, Math.round(dq), tc.dir, Math.round(tc.s - J.sF), Math.round(tc.lat), tc.state, J.br.iP, J.br.pts.length); } }
              m.bk = tc.bk; m.dir = tc.dir; m.still = tc.v < 5 ? m.still + 0.25 : 0; m.wait = tc.waitT || 0;
              if (m.still > 8 && !m.flag) { m.flag = true; W.stood++; lg('stood', Math.round(D.T), Math.round(tc.s - J.sF), Math.round(tc.lat), tc.dir, 'b' + tc.bk, +(tc.waitT || 0).toFixed(1), tc.clr, J.ends.map(E => E.lt.ph).join('')); }
              if (tc.bk > 4 && tc.bk < J.br.pts.length - 5) { const b = D.brNear(J, tc.x, tc.y, tc.bk); if (Math.abs(b.lat) > b.q.hw + 8 && !m.off) { m.off = true; W.off++; } }
              if (tc.dir > 0 && tc.s < J.sF + 40 && !m.took) { m.took = true; W.took = (W.took || 0) + 1; }
            } else if (m && !m.done) {
              m.done = true; if (m.wait > 0.2) W.waits.push(+m.wait.toFixed(1)); W.maxWait = Math.max(W.maxWait, m.wait);
              if (m.dir > 0 && (J.type === 'y' ? m.bk >= J.br.iP : tc.s > J.sM)) W.out++;
              else if (m.dir < 0 && tc.s < J.sF) W.inn++;
            }
          }
        }, [t, +(process.env.UP || 0)]);
        if (process.env.SHOTS && Math.abs(t % 10) < 0.01) await pg.screenshot({ path: `${process.env.SHOTS}/w${sd}_${f.id}_${String(t).padStart(3, '0')}.png` });
      }
      const r = await pg.evaluate(() => { const D = window.__drift, W = window.__fw, rv = [...W.red.values()];
        return { log: W.log, pass: W.pass, took: W.took || 0, out: W.out, in: W.inn, stood: W.stood, stall: W.stall, off: W.off, red: rv.length, maxRed: rv.length ? Math.max(...rv) : 0, runs: W.runs, cyc: W.cyc,
          maxWait: +W.maxWait.toFixed(1), waits: W.waits, bumps: D.SOLID_HIT.n - W.b0, big: D.SOLID_HIT.big - W.g0, fk: W.seen.size }; });
      const lg = r.log; delete r.log;
      console.log('seed', sd, f.type, f.id, f.sd > 0 ? 'R' : 'L', f.dirt ? 'dirt' : '', JSON.stringify(r));
      if (process.env.LOG) for (const e of lg) console.log('   ', JSON.stringify(e));
      tot.forks++; for (const k of keys) tot[k] += r[k]; tot.maxWait = Math.max(tot.maxWait, r.maxWait); tot.maxRed = Math.max(tot.maxRed, r.maxRed); tot.waits.push(...r.waits);
    }
    if (errs.length) console.log('ERRORS', errs.slice(0, 4).join(' | '));
    await pg.close();
  }
  console.log('TOTAL', JSON.stringify(tot));
  await B.close();
})();
