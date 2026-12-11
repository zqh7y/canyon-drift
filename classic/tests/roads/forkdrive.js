// Drive through forks with traffic: the car put FROM px before each of the first N forks (either kind: KIND eye|y to pick),
// the AI driving (police off), till it's well past the fork (a Y's split, an eye's rejoin). Per fork: your car and wall hits,
// put back on the road (lost up the branch, stuck), traffic bumps, the branch's cars (out: off it at its far end, into a Y's
// tunnel or onto your road past an eye's rejoin; in: off it onto your road at the split), the longest wait at a line, cars
// stood at a red (and the longest), any branch car stood still for over 8 s, the closest to a nose; walls: each wall hit
// [s from the split, lat, px from the nearest nose, speed, s lost].
//   NODE_PATH=$(npm root -g) node tests/roads/forkdrive.js "seeds" [N] [FROM]   (env PORT, KIND, CFG: JS against D, LOG=1)
const { chromium } = require('playwright');
const SEEDS = (process.argv[2] || '1 2 3').split(/\s+/).map(Number), N = +(process.argv[3] || 2), FROM = +(process.argv[4] || 1000), port = process.env.PORT || 8765, KIND = process.env.KIND || '';
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const tot = { forks: 0, eye: 0, y: 0, carHits: 0, wall: 0, lost: 0, stuck: 0, bumps: 0, big: 0, out: 0, in: 0, took: 0, stood: 0, maxWait: 0, red: 0, maxRed: 0, minNose: 1e9 };
  for (const sd of SEEDS) {
    const pg = await (await B.newContext({ viewport: { width: 412, height: 868 } })).newPage();
    const errs = []; pg.on('pageerror', e => errs.push(String(e)));
    await pg.addInitScript(sd => { let a = (sd * 2654435761) >>> 0;
      Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      try { localStorage.clear(); } catch (_) {} }, sd);
    await pg.goto(`http://localhost:${port}/index.html?seed=${sd}`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
    await pg.evaluate(() => { window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.TEST.autoStop = false; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.advance(2); D.setQ(0.5); D.COP.off = true; D.TEST.hitLog = []; });
    if (process.env.CFG) await pg.evaluate(c => { const D = window.__drift; eval(c); }, process.env.CFG);
    const F = await pg.evaluate(([n, kind]) => { const D = window.__drift; D.ensureRoadTo(200000);
      return D.JN.list.filter(j => j.kind === 'fork' && (!kind || j.type === kind)).slice(0, n).map(j => ({ sF: j.sF, sEnd: j.type === 'eye' ? j.sM : j.tu ? j.tu[1] + 100 : j.ends[0].sZ, sd: j.sd, id: j.id, type: j.type + (j.tu ? '-thru' : ''), dirt: !!j.br.pts[5].dirt })); }, [N, KIND]);
    for (const f of F) {
      const r = await pg.evaluate(([f, from]) => {
        const D = window.__drift, J = D.JN.list.find(j => j.id === f.id);
        if (!J) return { gone: true };
        D.place(f.sF - from, 0, 220); D.TEST.noAI = false; D.STUCK.me.s = null; D.STUCK.me.t = 0;
        window.__wh = D.stats.hits; window.__wl = [];
        const nose = c => Math.min(...J.ends.map(E => Math.hypot(c.x - E.N[0], c.y - E.N[1])));
        const s0 = { car: D.stats.carHits, wall: D.stats.hits, lost: D.JN.lost || 0, stuck: D.STUCK.log.length, bumps: D.SOLID_HIT.n, big: D.SOLID_HIT.big };
        const seen = new Map(), reds = new Map(); let out = 0, inn = 0, took = 0, maxWait = 0, stood = 0, minNose = 1e9, t = 0;
        while (t < 50) {
          D.advance(0.25); t += 0.25;
          const ps = D.playerRoad(), c = D.car;
          minNose = Math.min(minNose, nose(c));
          const wh = D.stats.hits; if (wh > (window.__wh || 0)) window.__wl.push([Math.round(ps.s - f.sF), Math.round(ps.lat), Math.round(nose(c)), Math.round(c.speed), +(c.jnLost || 0).toFixed(2)]); window.__wh = wh;
          for (const tc of D.TRAF.cars) {
            if (tc.live && tc.redStop) reds.set(tc, (reds.get(tc) || 0) + 0.25);
            let m = seen.get(tc);
            if (tc.live && tc.fk === J) {
              if (!m) { m = { dir: tc.dir, still: 0, took: tc.dir > 0 && tc.s < J.sF }; seen.set(tc, m); if (m.took) took++; }
              m.bk = tc.bk; m.dir = tc.dir; m.still = tc.v < 5 ? m.still + 0.25 : 0; maxWait = Math.max(maxWait, tc.waitT || 0);
              if (m.still > 8 && !m.flag) { m.flag = true; stood++; }
            } else if (m && !m.done) {
              m.done = true;
              if (m.dir > 0 && (J.type === 'y' ? m.bk >= J.br.iP : tc.live && tc.s > J.sM)) out++;
              else if (m.dir < 0 && tc.live && tc.s < J.sF) inn++;
            }
          }
          if (ps.s > f.sEnd + 900) break;
        }
        const rv = [...reds.values()];
        return { walls: window.__wl, t, out, inn, took, maxWait: +maxWait.toFixed(1), stood, red: rv.length, maxRed: rv.length ? Math.max(...rv) : 0, minNose: Math.round(minNose),
          car: D.stats.carHits - s0.car, wall: D.stats.hits - s0.wall, lost: (D.JN.lost || 0) - s0.lost, stuck: D.STUCK.log.length - s0.stuck, bumps: D.SOLID_HIT.n - s0.bumps, big: D.SOLID_HIT.big - s0.big, fk: seen.size };
      }, [f, FROM]);
      console.log('seed', sd, f.type, f.id, f.sd > 0 ? 'R' : 'L', f.dirt ? 'dirt' : '', JSON.stringify(r));
      if (r.gone) continue;
      tot.forks++; tot[f.type]++;
      for (const k of ['carHits', 'wall', 'lost', 'stuck', 'bumps', 'big', 'out', 'took', 'stood', 'red']) tot[k] += r[k === 'carHits' ? 'car' : k];
      tot.in += r.inn; tot.maxWait = Math.max(tot.maxWait, r.maxWait); tot.maxRed = Math.max(tot.maxRed, r.maxRed); tot.minNose = Math.min(tot.minNose, r.minNose);
    }
    if (process.env.LOG) console.log(JSON.stringify(await pg.evaluate(() => window.__drift.TEST.hitLog.slice(-6))));
    if (errs.length) console.log('ERRORS', errs.slice(0, 4).join(' | '));
    await pg.close();
  }
  console.log('TOTAL', JSON.stringify(tot));
  await B.close();
})();
