// The juice (11 Dec 2026): near-miss hits, the speed rush, combo fever, the wreck, the phone's buzz. Headless, seeded.
// node tests/juice/juice.js "seeds" [N]   env PORT, W, H, CFG (JS against D)
// Per seed, on one finger's run (?one=1): N head-on misses staged one after another (one coming put 560 px ahead, your
// line held 12 px clear of it, as a bold player would), then a close pass (a slow car going your way, passed 12 px clear),
// then a wreck (held out into one coming). Prints, for the misses: how many counted, the words (never the same twice
// running), the hit-stop (the pace's low and how long it was under 0.5, real s), the camera's punch (its zoom's peak over
// the frame before), the shake's peak, sparks, buzzes; the combo each time and when the fever came on; the rush's peak;
// for the wreck: the freeze, the slowest pace after it, the spin (rad turned in the first game second), glass and parts
// thrown, the real s till the card, whether the stuck reset moved the car under the card, the chain under it (must stay 0:
// the spinning wreck scores nothing); Again: the wreck's state cleared, the combo back to 1.
const { chromium } = require('playwright');
const seeds = (process.argv[2] || '1 2').split(' ').map(Number), N = +(process.argv[3] || 6);
const PORT = process.env.PORT || 8765, W = +(process.env.W || 412), H = +(process.env.H || 868);
(async () => {
  const br = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  for (const seed of seeds) {
    const pg = await br.newPage({ viewport: { width: W, height: H } });
    const errs = []; pg.on('pageerror', e => errs.push(e.message));
    await pg.addInitScript(sd => { let x = sd * 2654435761 >>> 0; Math.random = () => { x ^= x << 13; x >>>= 0; x ^= x >> 17; x ^= x << 5; x >>>= 0; return x / 4294967296; }; try { localStorage.clear(); } catch (_) {} }, seed);
    await pg.goto(`http://localhost:${PORT}/index.html?seed=${seed}&one=1`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
    const r = await pg.evaluate(async ([N, CFG]) => {
      window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.advance(1); D.setQ(1);
      if (CFG) eval(CFG);
      const dt = 1 / 60, out = { misses: [], words: [], repeats: 0, feverAt: null, rushMax: 0 };
      let aim = null;                                       // the line to hold: just clear of the car being met
      const drive = () => {
        let hold = false;
        if (aim && aim !== 'force') { const tc = aim.tc; if (tc.live && tc.s > D.playerRoad().s - 60) hold = aim.head ? D.ONE.lat > tc.lat + (tc.W + 30) / 2 + 14 : D.ONE.lat > tc.lat - (tc.W + 30) / 2 - 12; }
        if (hold || aim === 'force') D.keys.add('Space'); else D.keys.delete('Space');
        const z0 = D.cam.z; D.advance(dt); return D.cam.z / z0;
      };
      for (let k = 0; k < 90; k++) drive();
      const meet = (head) => {
        const ps = D.playerRoad(), tc = head ? D.trafAt(ps.s + 560, -1) : D.trafAt(ps.s + 300, 1);
        if (!tc) return { err: 'no car' };
        if (!head) { tc.cruise = 60; tc.v = 60; }
        aim = { tc, head };
        const n0 = D.JUICE.n.near + D.JUICE.n.head, b0 = D.JUICE.n.buzz, sp0 = D.JUICE.n.sparks, o = { head, ok: false };
        let lo = 1, under = 0, punch = 1, shake = 0;
        for (let k = 0; k < 240; k++) {
          const zr = drive();
          if (D.JUICE.n.near + D.JUICE.n.head > n0) {
            o.ok = true; o.combo = D.SCORE.combo; o.word = D.JUICE.stamps.length ? D.JUICE.stamps[D.JUICE.stamps.length - 1].w : null;
            for (let j = 0; j < 40; j++) { const zr2 = drive(); lo = Math.min(lo, D.SLOW.k); if (D.SLOW.k < 0.5) under += dt; punch = Math.max(punch, zr2); shake = Math.max(shake, D.cam.shake); }
            punch = Math.max(punch, zr);
            break;
          }
          if (D.CHASE.over) { o.crashed = true; break; }
        }
        aim = null;
        Object.assign(o, { stop: +lo.toFixed(3), stopS: +under.toFixed(3), punch: +punch.toFixed(3), shake: +shake.toFixed(2), sparks: D.JUICE.n.sparks - sp0, buzz: D.JUICE.n.buzz - b0, fever: +D.JUICE.fever.toFixed(2) });
        for (let k = 0; k < 30; k++) { drive(); out.rushMax = Math.max(out.rushMax, D.JUICE.rush); }
        return o;
      };
      for (let m = 0; m < N; m++) {
        const o = meet(true); out.misses.push(o); if (o.word) { if (out.words.length && out.words[out.words.length - 1] === o.word) out.repeats++; out.words.push(o.word); }
        if (out.feverAt === null && o.combo >= D.JK.fever) out.feverAt = m + 1;
        if (D.CHASE.over) { D.chaseStart(); D.advance(0.5); }
      }
      out.close = meet(false);
      out.feverT = +D.JUICE.n.feverT.toFixed(2);
      // the wreck
      for (let k = 0; k < 60; k++) drive();
      if (D.CHASE.over) { D.chaseStart(); D.advance(0.5); }
      const ps = D.playerRoad(); D.trafAt(ps.s + 520, -1); aim = 'force';
      const w = { ok: false }; let a0 = 0, rt = 0;
      for (let k = 0; k < 600 && !D.CHASE.over; k++) { if (k % 40 === 39 && !D.TRAF.cars.some(q => q.live && q.dir < 0 && q.s - D.playerRoad().s > 100 && q.s - D.playerRoad().s < 600)) D.trafAt(D.playerRoad().s + 520, -1); drive(); }
      if (D.CHASE.over) {
        w.ok = true; w.why = D.CHASE.over.why; w.debris = D.JUICE.debris.length; w.word = D.JUICE.wreck && D.JUICE.wreck.w; w.buzz = D.JUICE.n.buzz;
        let chain = 0, lo = 1, frz = 0, slow = 1, gt = 0, turned = 0, aPrev = D.car.a, cardAt = null, x0 = D.car.x, y0 = D.car.y, jump = 0;
        for (let k = 0; k < 60 * 5; k++) {
          D.advance(dt); rt += dt;
          chain = Math.max(chain, D.SCORE.chain);    // (the wreck spinning out must score nothing)
          lo = Math.min(lo, D.SLOW.k); if (D.SLOW.k < 0.1) frz += dt; else slow = Math.min(slow, D.SLOW.k);
          if (gt < 1) { turned += Math.abs(D.car.a - aPrev); gt += dt * D.SLOW.k; } aPrev = D.car.a;
          if (cardAt === null && D.CHASE.over.a > 0) cardAt = rt;
          jump = Math.max(jump, Math.hypot(D.car.x - x0, D.car.y - y0) - (rt * 400)); x0 = D.car.x; y0 = D.car.y;
        }
        Object.assign(w, { freeze: +frz.toFixed(3), slow: +slow.toFixed(2), spin: +turned.toFixed(2), card: cardAt && +cardAt.toFixed(2), stuckJump: jump > 60, stamp: !!D.JUICE.wreck, chainUnder: Math.round(chain) });
        D.chaseStart(); D.advance(0.1);
        w.again = { wreck: D.JUICE.wreck, spinT: +Math.max(0, D.JUICE.spinT).toFixed(2), stamps: D.JUICE.stamps.length, debris: D.JUICE.debris.length, combo: D.SCORE.combo };
      }
      out.wreck = w; out.n = D.JUICE.n;
      return out;
    }, [N, process.env.CFG || '']);
    console.log('seed', seed);
    for (const m of r.misses) console.log('  miss', JSON.stringify(m));
    console.log('  close', JSON.stringify(r.close));
    console.log('  words', r.words.join(' '), '| repeats', r.repeats, '| fever at miss', r.feverAt, '| fever s', r.feverT, '| rush max', r.rushMax.toFixed(2));
    console.log('  wreck', JSON.stringify(r.wreck));
    console.log('  n', JSON.stringify(r.n), errs.length ? 'ERR ' + errs.slice(0, 3).join(' | ') : 'no errors');
    await pg.close();
  }
  await br.close();
})();
