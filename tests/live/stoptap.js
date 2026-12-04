// Tap Stop on the "Stop at the lot?" question, R real seconds after it comes up, at every lot: does the car stop?
// Prints each lot (where, speed when asked, when Stop was tapped, what came of it and why) and a sum per R.
//   NODE_PATH=$(npm root -g) node tests/live/stoptap.js "seeds" SECS "R1 R2 ..."
// env PORT (8765), PAR (2), HOLD=1: Space held from the tap (since the skills, 4 Dec 2026, holding no longer drives: it changes nothing)
const { chromium } = require('playwright');
const seeds = (process.argv[2] || '1 2 3').split(/\s+/).map(Number), secs = +(process.argv[3] || 200);
const Rs = (process.argv[4] || '0.6 2 4 5.5').split(/\s+/).map(Number), port = process.env.PORT || 8765, PAR = +(process.env.PAR || 2);
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const jobs = []; for (const R of Rs) for (const sd of seeds) jobs.push({ R, sd });
  const sum = {};
  const run = async ({ R, sd }) => {
    const pg = await B.newPage({ viewport: { width: 412, height: 868 } });
    await pg.addInitScript(sd => {
      let a = (sd * 2654435761) >>> 0;
      Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      try { localStorage.clear(); } catch (_) {}
    }, sd);
    await pg.goto(`http://localhost:${port}/index.html?seed=${sd}`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready && window.__drift.rivalsIn >= 24, null, { timeout: 60000 });
    await pg.evaluate(() => { window.requestAnimationFrame = () => 0; }); await pg.waitForTimeout(100);
    const log = await pg.evaluate(([R, secs, HOLD]) => {
      const D = window.__drift; D.TEST.autoStop = false; D.TEST.noTier = true; D.SCORE.total = 5e7;
      const L = []; let cur = null;
      for (let t = 0; t < secs; t += 1 / 30) {
        D.advance(1 / 30);
        const on = D.askOn(), CP = D.CP;
        if (on && !cur) cur = { t0: t, hwy: +D.hwyAt(D.playerRoad().s).toFixed(1), off: !!CP.pd.off, v0: Math.round(D.car.speed), cop: !!D.COP.chase };
        if (cur && !cur.tap && on && t - cur.t0 >= R) { cur.tap = +(t - cur.t0).toFixed(2); cur.vTap = Math.round(D.car.speed); D.cpAnswer(true); if (HOLD) window.dispatchEvent(new KeyboardEvent('keydown', { code: 'Space' })); }
        if (cur && CP.ok && CP.pd && !CP.state) { cur.vMax = Math.max(cur.vMax || 0, Math.round(D.car.speed)); }
        if (cur && (CP.state || !CP.pd)) {
          cur.out = CP.state ? 'IN' : (CP.why || '?'); cur.vEnd = Math.round(D.car.speed); cur.cop2 = !!D.COP.chase;
          if (!cur.tap) cur.out = 'asked-closed:' + cur.out;
          L.push(cur); cur = null; if (HOLD) window.dispatchEvent(new KeyboardEvent('keyup', { code: 'Space' }));
          if (CP.state === 'park' || CP.state === 'wait') { for (let k = 0; k < 600 && CP.state !== 'wait'; k++) D.advance(1 / 30); D.cpGo(); }
        }
        if (CP.state === 'wait') D.cpGo();
      }
      return L;
    }, [R, secs, !!process.env.HOLD]);
    await pg.close();
    const S = sum[R] = sum[R] || { asked: 0, tapped: 0, inn: 0, fail: {} };
    for (const l of log) {
      S.asked++; if (l.tap !== undefined) S.tapped++;
      if (l.out === 'IN') S.inn++; else if (l.tap !== undefined) S.fail[l.out] = (S.fail[l.out] || 0) + 1;
      if (l.tap !== undefined && l.out !== 'IN') console.log(`R ${R} seed ${sd}: FAIL ${JSON.stringify(l)}`);
    }
  };
  const q = jobs.slice(); await Promise.all(Array.from({ length: PAR }, async () => { while (q.length) await run(q.shift()); }));
  await B.close();
  for (const R of Rs) { const S = sum[R]; console.log(`tap after ${R} s: asked ${S.asked}, tapped Stop ${S.tapped}, pulled in ${S.inn}, failed ${JSON.stringify(S.fail)}`); }
})();
