// Your car slid into the island's rail on your road just past a fork's nose (4, 12, 24 points on): it must stay on your road
// (end: its lat, by the rail) and never count as up the branch (jnLost 0). The first 3 forks per seed, each of their ends
// (an eye's rejoin too: the offsets run out from its nose into the split), no traffic.
//   NODE_PATH=$(npm root -g) node tests/roads/island.js "seeds"
const { chromium } = require('playwright');
const SEEDS = (process.argv[2] || '3 4').split(/\s+/).map(Number);
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  for (const sd of SEEDS) {
    const pg = await (await B.newContext({ viewport: { width: 412, height: 868 } })).newPage();
    const errs = []; pg.on('pageerror', e => errs.push(String(e)));
    await pg.addInitScript(sd => { let a = (sd * 2654435761) >>> 0;
      Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      try { localStorage.clear(); } catch (_) {} }, sd);
    await pg.goto(`http://localhost:8765/index.html?seed=${sd}`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
    const r = await pg.evaluate(() => { window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.TEST.autoStop = false; D.advance(2); D.setQ(0.5); D.COP.off = true; D.TEST.noTraffic = true;
      D.ensureRoadTo(160000); const out = [];
      for (const J of D.JN.list.filter(j => j.kind === 'fork').slice(0, 3)) for (const E of J.ends) {
        for (const off of [4, 12, 24]) {
          const i = E.jN + E.ro * off, p = D.road.pts[i]; if (!p) continue;
          const w = J.sd > 0 ? p.wr : p.wl, lat = J.sd * (w - 20 + 6);
          D.TEST.noAI = true; D.place(p.s, lat, 220); D.STUCK.me.s = null; D.car.jnLost = 0;
          D.car.vx += p.nx * J.sd * 160; D.car.vy += p.ny * J.sd * 160;      // (a slide outward, toward the island)
          let mx = 0, jl = 0, bl = null, firstLat = null;
          for (let k = 0; k < 30; k++) { D.advance(1 / 60); const ps = D.playerRoad(); if (firstLat === null) firstLat = Math.round(ps.lat * J.sd); mx = Math.max(mx, ps.lat * J.sd); jl = Math.max(jl, D.car.jnLost || 0); }
          const ps = D.playerRoad(), b = D.brNear(J, D.car.x, D.car.y);
          out.push({ fork: J.id, type: J.type, end: E.at, sd: J.sd, off, w: Math.round(w), lat0: Math.round(lat * J.sd), first: firstLat, maxLat: Math.round(mx), last: Math.round(ps.lat * J.sd), jnLost: +jl.toFixed(2), brLat: Math.round(b.lat * J.sd), brHw: Math.round(b.q.hw) });
        }
      }
      return out; });
    for (const o of r) console.log('seed', sd, JSON.stringify(o));
    if (errs.length) console.log('ERR', errs[0]);
    await pg.close();
  }
  await B.close();
})();
