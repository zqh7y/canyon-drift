// What the road, traffic and police skills do, measured (on each seed, from the start: the mountain road first):
//  part:   the cars within reach ahead, how far over they are 1.5 s after firing (|lat| / hw), and your hits
//  empty:  traffic ahead before, 1 s after, and any that came in its 15 s
//  bullet: how fast the world runs against your car (traffic's way gone over its v; your car against plain), and hits
//  smoke, decoy: a chase started, the police on you, fired: seconds to "Escaped" (none fired: the same, for comparison)
//   NODE_PATH=$(npm root -g) node tests/live/skill9.js "seeds" [which]   (env PORT; which: e.g. "part,smoke")
const { chromium } = require('playwright');
const seeds = (process.argv[2] || '3 5 7').split(/\s+/).map(Number), which = (process.argv[3] || 'part,empty,bullet,smoke,decoy,none').split(','), port = process.env.PORT || 8765;
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const pg = await B.newPage({ viewport: { width: 412, height: 868 } });
  const errs = []; pg.on('pageerror', e => errs.push(String(e)));
  for (const sd of seeds) for (const id of which) {
    await pg.addInitScript(sd => { let a = (sd * 2654435761) >>> 0;
      Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      try { localStorage.clear(); } catch (_) {} }, sd);
    await pg.goto(`http://localhost:${port}/index.html?seed=${sd}`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
    const r = await pg.evaluate(id => {
      window.requestAnimationFrame = () => 0;
      const D = window.__drift, dt = 1 / 30; D.TEST.noTier = true; D.TEST.autoStop = false; D.ASKSET.on = false; D.LAB.newsT = 0; D.LAB.cloudNews = false;
      D.advance(6);
      const ps = () => D.playerRoad(), cars = () => D.TRAF.cars.filter(c => c.live && !c.out && c.state === 'drive');
      const ahead = (lo, hi) => cars().filter(c => c.s - ps().s > lo && c.s - ps().s < hi);
      const h0 = D.stats.hits;
      if (id === 'part') {
        for (let k = 0; k < 40 && ahead(100, 900).length < 2; k++) D.advance(0.5);
        const A = ahead(80, 1600), before = A.map(c => Math.abs(c.lat) / D.roadInfoAt(c.x, c.y, c.i).hw);
        D.skFire(D.SKI.part, true); D.advance(1.5);
        const after = A.filter(c => c.live).map(c => Math.abs(c.lat) / D.roadInfoAt(c.x, c.y, c.i).hw);
        D.advance(3.5);
        return { id, cars: A.length, before: before.map(x => +x.toFixed(2)).join(' '), after: after.map(x => +x.toFixed(2)).join(' '), hits: D.stats.hits - h0, bridge: D.hwyAt(ps().s) > 0.5 };
      }
      if (id === 'empty') {
        for (let k = 0; k < 40 && ahead(0, 1500).length < 2; k++) D.advance(0.5);
        const n0 = ahead(-200, 3000).length;
        D.skFire(D.SKI.empty, true); D.advance(1);
        const n1 = ahead(-200, 3000).length; let most = 0;
        for (let t = 0; t < 14; t += 0.5) { D.advance(0.5); most = Math.max(most, ahead(-200, 3000).length); }
        D.advance(4); const n2 = ahead(-200, 3000).length;
        return { id, before: n0, after1s: n1, mostWhileOn: most, after4sOff: n2 };
      }
      if (id === 'bullet') {
        for (let k = 0; k < 40 && ahead(100, 1500).length < 2; k++) D.advance(0.5);
        D.skFire(D.SKI.bullet, true); D.advance(0.6);
        const C = ahead(-300, 1500), s0 = C.map(c => c.s), v0 = C.map(c => c.v), m0 = D.carS(D.car), T0 = D.T;
        D.advance(1);
        const k = C.map((c, j) => c.live && v0[j] > 30 ? Math.abs(c.s - s0[j]) / v0[j] : null).filter(x => x !== null);
        return { id, world: k.length ? +(k.reduce((a, b) => a + b, 0) / k.length).toFixed(2) : null, T: +(D.T - T0).toFixed(2), me: Math.round(D.carS(D.car) - m0), v: Math.round(D.car.speed), hits: (D.advance(2.4), D.stats.hits - h0) };
      }
      // smoke, decoy, none: a chase on you, then fired: how long to get away
      D.COP.cool = 0; D.offence(); D.offence();
      let t = 0; for (; t < 25 && !(D.COP.cars.some(c => c.state === 'chase') && D.COP.seen); t += 0.25) D.advance(0.25);
      if (!D.COP.chase) return { id, note: 'no chase' };
      D.advance(1.5);
      const stars = D.COP.stars;
      if (id !== 'none') D.skFire(D.SKI[id], true);
      let e = 0; for (; e < 40 && D.COP.chase; e += 0.25) D.advance(0.25);
      return { id, stars, escapedIn: D.COP.chase ? '>40' : e, res: D.COP.res, busted: D.COP.stats.busted, lured: D.SKX.n.lured, blinded: D.SKX.n.blinded };
    }, id);
    console.log(sd, JSON.stringify(r));
  }
  console.log('errors', errs.length ? errs.slice(0, 3).join('\n') : 'none');
  await B.close();
})();
