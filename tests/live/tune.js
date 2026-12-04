// The Tune panel: stills at a phone size (env W, H, DPR, SEED), and buying by tap, by hold and with Max; then nitro.
//   NODE_PATH=$(npm root -g) node tests/live/tune.js OUT_PREFIX
const { chromium } = require('playwright');
const W = +(process.env.W || 412), H = +(process.env.H || 868), sd = +(process.env.SEED || 3), out = process.argv[2] || '/tmp/tune', port = process.env.PORT || 8765;
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const pg = await B.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: +(process.env.DPR || 1) });
  const errs = []; pg.on('pageerror', e => errs.push(String(e))); pg.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await pg.addInitScript(sd => {
    let a = (sd * 2654435761) >>> 0;
    Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    try { localStorage.clear(); } catch (_) {}
  }, sd);
  await pg.goto(`http://localhost:${port}/index.html?seed=${sd}`);
  await pg.waitForFunction(() => window.__drift && window.__drift.ready && window.__drift.rivalsIn >= 24, null, { timeout: 60000 });
  await pg.evaluate(() => { window.requestAnimationFrame = () => 0; }); await pg.waitForTimeout(100);
  const step = async (s) => { await pg.evaluate(s => { const D = window.__drift; D.advance(s); }, s); };
  await pg.evaluate(() => { const D = window.__drift; D.TEST.noTier = true; D.TEST.autoStop = false; D.SCORE.total = 2500; D.SCORE.odo = 2500; D.advance(6); });
  await pg.evaluate(() => window.__drift.render && window.__drift.render());
  await pg.screenshot({ path: out + '_tile.png' });
  // open by tapping the tile
  const P = await pg.evaluate(() => window.__drift.tuneTileXY());
  await pg.mouse.click(P.x + 20, P.y + 20); await step(0.5);
  await pg.screenshot({ path: out + '_open.png' });
  // buy: tap Top speed's button 3 times, hold Engine's for 1.5 s
  const L = await pg.evaluate(() => { const D = window.__drift, L = D.tuneLayout(); return { L, K: D.TUNEL }; });
  const by = i => L.L.y0 + i * (L.L.rowH + L.K.gap) + L.L.rowH / 2, bx = L.L.W - L.K.side - 7 - L.K.btnW / 2;
  for (let k = 0; k < 3; k++) { await pg.mouse.click(bx, by(0)); await step(0.05); }
  await pg.mouse.move(bx, by(1)); await pg.mouse.down(); await step(0.1);
  await pg.screenshot({ path: out + '_press.png' });
  for (let k = 0; k < 15; k++) await step(0.1);
  await pg.mouse.up(); await step(0.2);
  const r1 = await pg.evaluate(() => { const D = window.__drift; return { lv: { ...D.ECON.lv }, cash: Math.round(D.SCORE.total) }; });
  console.log('after taps/hold', JSON.stringify(r1));
  await pg.screenshot({ path: out + '_bought.png' });
  // lots of cash: Max on each, nitro too
  await pg.evaluate(() => { const D = window.__drift; D.SCORE.total = 5e7; D.TUNEUI.bulk = 2; });
  await step(0.1);
  await pg.screenshot({ path: out + '_max.png' });
  for (let i = 0; i < 6; i++) { await pg.mouse.click(bx, by(i)); await step(0.05); }
  await step(0.3);
  const r2 = await pg.evaluate(() => { const D = window.__drift; return { lv: { ...D.ECON.lv }, cash: Math.round(D.SCORE.total), mr: D.myRacer() }; });
  console.log('after max', JSON.stringify(r2));
  await pg.screenshot({ path: out + '_after.png' });
  // close; drive with nitro
  await pg.keyboard.press('Escape'); await step(1);
  for (let t = 0; t < 30; t++) { await step(0.5); const n = await pg.evaluate(() => window.__drift.NOS.n); if (n > 0) break; }
  await step(0.3);
  const r3 = await pg.evaluate(() => { const D = window.__drift; return { nos: { ...D.NOS }, v: Math.round(D.car.speed) }; });
  console.log('nitro', JSON.stringify(r3));
  await pg.screenshot({ path: out + '_nos.png' });
  console.log('errors', errs.length ? errs.join('\n') : 'none');
  await B.close();
})();
