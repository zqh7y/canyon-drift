// The "Stop at the lot?" question: when it comes up, how long it stays, and what Stop, Continue and no answer do.
//   NODE_PATH=$(npm root -g) node tests/live/askstop.js [seed] [secs] [outDir]
// env PORT (8765), W/H (412x868), SHOTS=1 for stills of the question. Serve the repo first (bash tests/serve.sh).
const { chromium } = require('playwright');
const seed = +(process.argv[2] || 7), secs = +(process.argv[3] || 240), out = process.argv[4] || '/tmp/askstop';
const port = process.env.PORT || 8765, W = +(process.env.W || 412), H = +(process.env.H || 868);
require('fs').mkdirSync(out, { recursive: true });
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const errs = [];
  // one run per answer: the first lot is answered this way, the rest the same
  for (const mode of ['none', 'stop', 'go']) {
    const pg = await b.newPage({ viewport: { width: W, height: H } });
    pg.on('pageerror', e => errs.push(mode + ': ' + e));
    await pg.addInitScript(() => { try { localStorage.clear(); } catch (_) {} });
    await pg.goto(`http://localhost:${port}/index.html?seed=${seed}`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready && window.__drift.rivalsIn >= 24, null, { timeout: 60000 });
    await pg.evaluate(() => { window.requestAnimationFrame = () => 0; }); await pg.waitForTimeout(100);
    await pg.evaluate(cash => { const D = window.__drift; D.TEST.autoStop = false; D.TEST.noTier = true; D.SCORE.total = cash; }, +(process.env.CASH || 5e7));   // (CASH=0: no racer you can pay)
    const asks = []; let cur = null, shot = 0, parked = 0;
    for (let t = 0; t < secs; t += 0.25) {
      await pg.evaluate(() => window.__drift.advance(0.25));
      const st = await pg.evaluate(() => { const D = window.__drift; return { on: D.askOn(), a: D.ASKUI.a, pd: !!D.CP.pd, why: D.CP.why, state: D.CP.state, off: !!(D.CP.pd && D.CP.pd.off), hwy: D.hwyAt(D.playerRoad().s), v: Math.round(D.car.speed), left: D.CP.askL }; });
      // a lot asked about: how long the question is up, what came of it
      if (st.on && !cur) { cur = { t0: t, off: st.off, hwy: +st.hwy.toFixed(2), v0: st.v, vMin: st.v }; }
      if (cur) {
        if (st.on) cur.up = +(t - cur.t0).toFixed(2); else cur.vMin = Math.min(cur.vMin, st.v);
        if (st.on && st.a >= 1 && process.env.SHOTS && shot < 2 && st.left < 0.75) await pg.screenshot({ path: `${out}/ask_${W}_${mode}_${shot++}.png` });
        if (st.on && st.a >= 1 && mode !== 'none' && t - cur.t0 > 1.5) {
          cur.ans = mode;
          await pg.getByRole('button', { name: mode === 'stop' ? /^Stop at the lot/ : /^Continue/ }).click({ timeout: 2000 });
        }
        if (st.state === 'wait' || !st.pd) { cur.out = st.state === 'wait' ? 'parked' : st.why; cur.t1 = +(t - cur.t0).toFixed(2); asks.push(cur); cur = null; }
      }
      if (st.state === 'wait') {          // parked: say so, then drive on
        parked++;
        if (process.env.SHOTS && parked === 1) await pg.screenshot({ path: `${out}/parked_${W}.png` });
        await pg.evaluate(() => window.__drift.cpGo());
      }
    }
    console.log(mode, 'asks:', asks.length, 'parked:', parked);
    for (const a of asks) console.log('  ', JSON.stringify(a));
    await pg.close();
  }
  await b.close();
  console.log('errors:', errs.length ? errs : 'none');
})();
