// The nitro close up: its seal filling, full and burning, and the flame (a tap on the seal fires it).
//   NODE_PATH=$(npm root -g) node tests/live/nitro.js OUT_PREFIX
const { chromium } = require('playwright');
const out = process.argv[2] || '/tmp/nitro', sd = +(process.env.SEED || 3), port = process.env.PORT || 8765;
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const pg = await B.newPage({ viewport: { width: 412, height: 868 }, deviceScaleFactor: 2 });
  const errs = []; pg.on('pageerror', e => errs.push(String(e)));
  await pg.addInitScript(sd => {
    let a = (sd * 2654435761) >>> 0;
    Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    try { localStorage.clear(); } catch (_) {}
  }, sd);
  await pg.goto(`http://localhost:${port}/index.html?seed=${sd}`);
  await pg.waitForFunction(() => window.__drift && window.__drift.ready && window.__drift.rivalsIn >= 24, null, { timeout: 60000 });
  await pg.evaluate(() => { window.requestAnimationFrame = () => 0; }); await pg.waitForTimeout(100);
  await pg.evaluate(() => { const D = window.__drift; D.TEST.noTier = true; D.TEST.autoStop = false; D.ASKSET.on = false; D.LAB.newsT = 0; D.LAB.cloudNews = false;
    D.ECON.lv.nos = 120; D.ECON.lv.top = 120; D.ECON.lv.pow = 120; D.applyTune(); D.advance(3); });
  const car = async () => pg.evaluate(() => { const D = window.__drift, v = D.view, c = D.car; return { x: (c.x - D.cam.x - D.cam.sx) * v[0] * D.cam.z / v[1] + v[2] / v[1] / 2, y: (c.y - D.cam.y - D.cam.sy) * v[0] * D.cam.z / v[1] + v[3] / v[1] / 2 }; });
  // filling
  for (let t = 0; t < 40; t++) { await pg.evaluate(() => window.__drift.advance(0.25)); if (await pg.evaluate(() => window.__drift.NOS.f > 0.55)) break; }
  await pg.screenshot({ path: out + '_fill.png', clip: { x: 0, y: 868 - 80, width: 160, height: 80 } });
  // full (held back from firing for the still)
  await pg.evaluate(() => { const D = window.__drift; D.NOS.f = 1; D.NOSK.minV = 1e9; D.advance(0.3); });
  await pg.screenshot({ path: out + '_full.png', clip: { x: 0, y: 868 - 80, width: 160, height: 80 } });
  // burning: tap the seal
  const P = await pg.evaluate(() => window.__drift.tuneTileXY());
  await pg.mouse.click(P.nx, P.ny);
  for (let k = 0; k < 4; k++) { await pg.evaluate(() => window.__drift.advance(0.1)); }
  const n = await pg.evaluate(() => ({ ...window.__drift.NOS }));
  console.log('after tap', JSON.stringify(n));
  await pg.evaluate(() => window.__drift.advance(1 / 60));
  const c = await car();
  await pg.screenshot({ path: out + '_burn.png' });
  await pg.screenshot({ path: out + '_burnc.png', clip: { x: Math.max(0, c.x - 90), y: Math.max(0, c.y - 90), width: 180, height: 180 } });
  await pg.screenshot({ path: out + '_burnhud.png', clip: { x: 0, y: 868 - 80, width: 160, height: 80 } });
  console.log('car at', JSON.stringify(c), 'errors', errs.length ? errs.join('\n') : 'none');
  await B.close();
})();
