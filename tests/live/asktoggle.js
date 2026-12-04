// The lot question's on/off switch (bottom right): stills with it on (driving, and with the question up) and off, then
// a tap while the question is up (that lot passed, the switch off and saved), then a stretch with it off (no question,
// no stop), then back on (the next lot asks).
//   NODE_PATH=$(npm root -g) node tests/live/asktoggle.js [seed] [outDir]
// env PORT (8765), W/H (412x868)
const { chromium } = require('playwright');
const seed = +(process.argv[2] || 7), out = process.argv[3] || '/tmp/asktoggle', port = process.env.PORT || 8765, W = +(process.env.W || 412), H = +(process.env.H || 868);
require('fs').mkdirSync(out, { recursive: true });
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const pg = await b.newPage({ viewport: { width: W, height: H } });
  const errs = []; pg.on('pageerror', e => errs.push('' + e));
  await pg.addInitScript(() => { try { localStorage.clear(); } catch (_) {} });
  await pg.goto(`http://localhost:${port}/index.html?seed=${seed}`);
  await pg.waitForFunction(() => window.__drift && window.__drift.ready && window.__drift.rivalsIn >= 24, null, { timeout: 60000 });
  await pg.evaluate(() => { window.requestAnimationFrame = () => 0; }); await pg.waitForTimeout(100);
  const D = (f, a) => pg.evaluate(f, a);
  await D(() => { const D = window.__drift; D.TEST.autoStop = false; D.TEST.noTier = true; D.SCORE.total = 5e7; D.advance(3); });
  await pg.screenshot({ path: `${out}/on_${W}.png` });
  // up to the first question
  let up = false;
  for (let t = 0; t < 200 && !up; t += 0.25) up = await D(() => { const D = window.__drift; D.advance(0.25); return D.askOn() && D.ASKUI.a >= 1; });
  if (!up) { console.log('no question came up'); process.exit(1); }
  await pg.screenshot({ path: `${out}/ask_${W}.png` });
  await pg.getByRole('switch', { name: 'Ask at every lot' }).click();
  const r1 = await D(() => { const D = window.__drift; D.advance(0.1); return { on: D.ASKSET.on, ask: D.askOn(), why: D.CP.why, saved: localStorage.getItem('canyonDriftAsk') }; });
  console.log('tapped while asked:', JSON.stringify(r1));
  await D(() => window.__drift.advance(1.5));
  await pg.screenshot({ path: `${out}/off_${W}.png` });
  // off: a long stretch
  const r2 = await D(() => {
    const D = window.__drift; let asks = 0, stops = 0, skips = 0, was = false, prev = '';
    for (let t = 0; t < 180; t += 0.1) {
      D.advance(0.1); const a = D.askOn(); if (a && !was) asks++; was = a;
      if (D.CP.state === 'wait') { stops++; D.cpGo(); }
      if (D.CP.why === 'skip' && prev !== 'skip') skips++; prev = D.CP.why; if (D.CP.why === 'skip') D.CP.why = '';
    }
    return { asks, stops, skips };
  });
  console.log('off for 180 s:', JSON.stringify(r2));
  await pg.getByRole('switch', { name: 'Ask at every lot' }).click();
  const r3 = await D(() => { const D = window.__drift; let t = 0; for (; t < 200 && !D.askOn(); t += 0.1) D.advance(0.1); return { on: D.ASKSET.on, askedAfter: +t.toFixed(1), saved: localStorage.getItem('canyonDriftAsk') }; });
  console.log('back on:', JSON.stringify(r3));
  console.log('errors:', errs.length ? errs : 'none');
  await b.close();
})();
