// Drive over hills: the car put FROM px before each of the first N hills of a kind (KIND jump|hill|dip, all if unset), the AI
// driving (police off, traffic on unless TRAF=0), till 300 px past it. Per hill: its height and grades, the speed at its
// start, at the top (or the bottom of a dip) and at its end, the camera's zoom (min, max), and for a jump: off the ground
// (how long, how high, how far), the landing's impact and the slide's angle at the lip; wall and car hits (each wall hit's
// `wallAt`: px from the crest, km/h, in the air or not), stuck resets.
//   NODE_PATH=$(npm root -g) node tests/hills/jumps.js "seeds" [N] [FROM]   (env PORT, KIND, TRAF=0, CFG: JS against D)
const { chromium } = require('playwright');
const SEEDS = (process.argv[2] || '1 2 3 4').split(/\s+/).map(Number), N = +(process.argv[3] || 3), FROM = +(process.argv[4] || 900), port = process.env.PORT || 8765, KIND = process.env.KIND || '';
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const tot = { n: 0, air: 0, wall: 0, car: 0, stuck: 0, flew: 0, maxImp: 0, maxZa: 0 };
  for (const sd of SEEDS) {
    const pg = await (await B.newContext({ viewport: { width: 412, height: 868 } })).newPage();
    const errs = []; pg.on('pageerror', e => errs.push(String(e)));
    await pg.addInitScript(sd => { let a = (sd * 2654435761) >>> 0;
      Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      try { localStorage.clear(); } catch (_) {} }, sd);
    await pg.goto(`http://localhost:${port}/index.html?seed=${sd}`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
    await pg.evaluate(t => { window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.TEST.autoStop = false; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.advance(2); D.setQ(0.5); D.COP.off = true; if (t) D.TEST.noTraffic = true; }, process.env.TRAF === '0');
    if (process.env.CFG) await pg.evaluate(c => { const D = window.__drift; eval(c); }, process.env.CFG);
    const H = await pg.evaluate(([n, kind]) => { const D = window.__drift; D.ensureRoadTo(120000);
      return D.HILL.list.filter(h => !kind || h.kind === kind).slice(0, n).map(h => ({ id: h.id, kind: h.kind, s0: h.s0, sc: h.sc, s1: h.s1, H: Math.round(h.H), g: h.ga + '/' + h.gb })); }, [N, KIND]);
    for (const h of H) {
      const r = await pg.evaluate(([h, from]) => {
        const D = window.__drift;
        if (!D.HILL.list.find(x => x.id === h.id)) return { gone: true };
        D.place(h.s0 - from, 0, 260); D.TEST.noAI = false; D.STUCK.me.s = null; D.STUCK.me.t = 0;
        const s0 = { car: D.stats.carHits, wall: D.stats.hits, stuck: D.STUCK.log.length, jumps: D.HILL.jumps, lands: D.HILL.lands };
        D.HILL.airMax = 0;
        let t = 0, v0 = null, vc = null, v1 = null, zMin = 9, zMax = 0, airT = 0, air0 = null, air1 = null, slip = null, imp = 0, wasAir = false; const wallAt = []; let wh = D.stats.hits;
        while (t < 30) {
          D.advance(1 / 30); t += 1 / 30;
          const ps = D.playerRoad(), c = D.car;
          if (v0 == null && ps.s >= h.s0) v0 = c.speed;
          if (vc == null && ps.s >= h.sc) { vc = c.speed; slip = Math.abs(c.slip); }
          if (v1 == null && ps.s >= h.s1) v1 = c.speed;
          if (ps.s > h.s0 - 200 && ps.s < h.s1 + 200) { zMin = Math.min(zMin, D.cam.z); zMax = Math.max(zMax, D.cam.z); }
          if (c.air) { airT += 1 / 30; if (air0 == null) air0 = ps.s; }
          if (wasAir && !c.air) { air1 = ps.s; imp = Math.max(imp, D.HILL.landV || 0); }
          wasAir = !!c.air;
          if (D.stats.hits > wh) { wh = D.stats.hits; wallAt.push([Math.round(ps.s - h.sc), Math.round(c.speed * 0.27), c.air ? 'air' : 'gnd']); }
          if (ps.s > h.s1 + 300) break;
        }
        const k = x => x == null ? null : Math.round(x * 0.27);
        return { kmh: [k(v0), k(vc), k(v1)], zoom: [+zMin.toFixed(3), +zMax.toFixed(3)], air: +airT.toFixed(2), za: +D.HILL.airMax.toFixed(1), far: air0 != null && air1 != null ? Math.round(air1 - air0) : 0, imp, slip: slip == null ? null : +slip.toFixed(2),
          jumps: D.HILL.jumps - s0.jumps, car: D.stats.carHits - s0.car, wall: D.stats.hits - s0.wall, stuck: D.STUCK.log.length - s0.stuck, t: +t.toFixed(1), ...(wallAt.length ? { wallAt } : {}) };
      }, [h, FROM]);
      console.log('seed', sd, h.kind, h.id, 'H', h.H, 'g', h.g, JSON.stringify(r));
      if (r.gone) continue;
      tot.n++; tot.air += r.air; tot.wall += r.wall; tot.car += r.car; tot.stuck += r.stuck; if (r.jumps) tot.flew++; tot.maxImp = Math.max(tot.maxImp, r.imp); tot.maxZa = Math.max(tot.maxZa, r.za);
    }
    if (errs.length) console.log('ERR', errs.slice(0, 3).join(' | '));
    await pg.close();
  }
  console.log('TOTAL', JSON.stringify(tot));
  await B.close();
})();
