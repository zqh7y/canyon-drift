// The stuck reset: a car that gets nowhere for 2 s is put back on the road 10 m on. Three checks:
//   wedge: your car (and in a race the racer's) stood nose into the edge of the road, turned across it, still: is it
//          back on the asphalt about 10 m on, facing up the road, after about 2 s?
//   normal: plain driving on a few roads: how many resets (there should be next to none)
//   NODE_PATH=$(npm root -g) node tests/live/stuck.js "seeds" SECS
// env PORT (8765)
const { chromium } = require('playwright');
const seeds = (process.argv[2] || '1 2 3').split(/\s+/).map(Number), secs = +(process.argv[3] || 120), port = process.env.PORT || 8765;
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  let resets = 0, mins = 0;
  for (const sd of seeds) {
    const pg = await B.newPage({ viewport: { width: 412, height: 868 } });
    await pg.addInitScript(sd => {
      let a = (sd * 2654435761) >>> 0;
      Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      try { localStorage.clear(); } catch (_) {}
    }, sd);
    await pg.goto(`http://localhost:${port}/index.html?seed=${sd}`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready && window.__drift.rivalsIn >= 24, null, { timeout: 60000 });
    await pg.evaluate(() => { window.requestAnimationFrame = () => 0; }); await pg.waitForTimeout(100);
    const r = await pg.evaluate(secs => {
      const D = window.__drift, out = [];
      D.TEST.noTier = true; D.advance(4);
      // pinned: held where it is (as a wall or a knot of cars would) until the reset comes, or 5 s
      const pin = (c, who) => {
        const x = c.x, y = c.y, a = c.a, s0 = D.carS(c), n0 = D.STUCK.n; let tR = -1;
        for (let t = 0; t < 5; t += 1 / 30) {
          D.advance(1 / 30);
          if (D.STUCK.n > n0) { tR = t; break; }
          c.x = x; c.y = y; c.a = a; c.vx = c.vy = 0; c.speed = 0; c.w = 0;
        }
        const i2 = D.roadInfoAt(c.x, c.y, c.hint), off = Math.abs(Math.atan2(Math.sin(c.a - D.road.pts[i2.i].a), Math.cos(c.a - D.road.pts[i2.i].a)));
        return tR < 0 ? `${who}: NO RESET in 5 s` : `${who}: reset after ${tR.toFixed(1)} s, ${Math.round(D.carS(c) - s0)} px on (10 m = 133), across ${Math.round(i2.lat)} of ±${Math.round(i2.hw)}, ${off.toFixed(2)} rad off the road's line`;
      };
      out.push(pin(D.car, 'you'));
      // a race, and the racer pinned
      D.SCORE.total = 5e7;
      for (let t = 0; t < 200 && D.CP.state !== 'wait'; t += 0.5) D.advance(0.5);
      if (D.CP.state === 'wait' && D.raceStart()) {
        for (let t = 0; t < 30 && D.RACE.state !== 'go'; t += 0.25) D.advance(0.25);
        D.advance(3);
        out.push(pin(D.RACE.opp.car, 'racer'));
        for (let t = 0; t < 300 && D.RACE.state; t += 1) D.advance(1);
      } else out.push('racer: no race (state ' + D.CP.state + ')');
      // plain driving
      D.STUCK.n = 0; D.SCORE.total = 0;
      for (let t = 0; t < secs; t += 5) D.advance(5);
      out.push(`normal ${secs} s: ${D.STUCK.n} resets`);
      for (const l of D.STUCK.log.slice(-D.STUCK.n)) out.push('  reset ' + JSON.stringify(l));
      return { out, n: D.STUCK.n };
    }, secs);
    console.log(`seed ${sd}:`, r.out.join(' | ')); resets += r.n; mins += secs / 60;
    await pg.close();
  }
  console.log(`TOTAL: ${resets} resets in ${mins.toFixed(1)} min of plain driving`);
  await B.close();
})();
