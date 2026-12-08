// Stills of Tuning: the main screen's tile, the page (parts, a finger on a row, looks), and the car on the road with its
// looks (a close-up round it twice); then Enter on the page after a click on a stage (it must drive off, not fit it
// again) and Esc (back home).  NODE_PATH=$(npm root -g) node tests/tune/shots.js OUT   (env W, H, DPR, PORT)
const { chromium } = require('playwright');
const fs = require('fs');
const OUT = process.argv[2], W = +(process.env.W || 412), H = +(process.env.H || 868), DPR = +(process.env.DPR || 2);
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const pg = await (await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: DPR })).newPage();
  const errs = []; pg.on('pageerror', e => { errs.push(String(e.stack || e)); console.log('ERR', e.message); });
  await pg.addInitScript(() => { try { localStorage.clear(); } catch (_) {} });
  await pg.goto(`http://localhost:${process.env.PORT || 8765}/index.html?seed=3`);
  await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
  await pg.evaluate(() => { window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.advance(2); D.setQ(1); D.COP.off = true; });
  const shot = async n => { await pg.screenshot({ path: `${OUT}/${n}.png` }); console.log('shot', n); };
  const st = () => pg.evaluate(() => { const D = window.__drift; return { page: D.MENU.page, on: D.MENU.on, p: D.MYT.p.join(''), paint: D.MYT.paint, wing: D.MYT.wing, glow: D.MYT.glow, rim: D.MYT.rim, stats: D.tuneStats(), me: D.myRacer(), pw: +D.TUNE.pw.toFixed(3), top0: +D.TUNE.top0.toFixed(3), grip: +D.TUNE.grip.toFixed(3) }; });
  // the main screen
  await pg.evaluate(() => { const D = window.__drift; D.menuOpen(); D.advance(2.5); });
  await shot('1_home');
  // tap the Tuning tile (a real click on its see-through button)
  const tile = await pg.evaluate(() => { const b = [...document.querySelectorAll('button')].find(e => (e.getAttribute('aria-label') || '').startsWith('Tune your car:') && e.style.display !== 'none'); if (!b) return null; const r = b.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; });
  console.log('tile', tile);
  await pg.mouse.click(tile[0], tile[1]);
  await pg.evaluate(() => window.__drift.advance(0.3));
  await shot('2_tap');
  await pg.evaluate(() => window.__drift.advance(2.2));
  console.log(await st());
  await shot('3_parts');
  // fit some parts with real clicks: a tag, then a stage
  const click = async (label, n) => { for (let k = 0; k < (n || 1); k++) { const p = await pg.evaluate(l => { const b = [...document.querySelectorAll('button')].find(e => (e.getAttribute('aria-label') || '').startsWith(l) && e.style.display !== 'none'); if (!b) return null; const r = b.getBoundingClientRect(); return [r.x + r.width * 0.3, r.y + r.height / 2]; }, label); if (!p) { console.log('no button', label); return; } await pg.mouse.click(p[0], p[1]); await pg.evaluate(() => window.__drift.advance(0.05)); } };
  const fitTo = async (tag, opt) => { await click(tag + ','); await pg.evaluate(() => window.__drift.advance(0.3)); await click(tag + ': ' + opt); };
  await fitTo('Engine', 'Race'); await fitTo('Turbo', 'Sport'); await fitTo('Tyres', 'Pro'); await fitTo('Gearbox', 'Street');
  await pg.evaluate(() => window.__drift.advance(1));
  console.log(await st());
  await shot('4_parts_fitted');
  // a finger held on Suspension's Race: what it would do lit on the stats
  await click('Suspension,'); await pg.evaluate(() => window.__drift.advance(0.3));
  const sp = await pg.evaluate(() => { const b = [...document.querySelectorAll('button')].find(e => (e.getAttribute('aria-label') || '').startsWith('Suspension: Race')); const r = b.getBoundingClientRect(); return [r.x + r.width * 0.5, r.y + r.height / 2]; });
  await pg.mouse.move(sp[0], sp[1]); await pg.mouse.down(); await pg.evaluate(() => window.__drift.advance(0.3));
  await shot('5_press'); await pg.mouse.up(); await pg.evaluate(() => { const D = window.__drift; D.MENU.press = ''; D.advance(0.2); });
  // Engine back one (its Sport bar)
  await fitTo('Engine', 'Sport'); await pg.evaluate(() => window.__drift.advance(0.4)); console.log('after back', (await st()).p);
  // Looks
  await click('Looks'); await pg.evaluate(() => window.__drift.advance(1.2));
  await fitTo('Paint', 'Midnight'); await fitTo('Rims', 'Gold'); await fitTo('Wing', 'GT wing'); await fitTo('Underglow', 'Cyan');
  await pg.evaluate(() => window.__drift.advance(1));
  console.log(await st());
  await shot('6_looks');
  // DRIVE ON (Enter), then the car on the road
  await pg.keyboard.press('Enter'); await pg.evaluate(() => window.__drift.advance(0.3)); await shot('7_drive');
  for (let i = 0; i < 12; i++) console.log('after Enter', await pg.evaluate(i => { const D = window.__drift; D.advance(0.5); return [(i + 1) * 0.5 + 0.3, D.MENU.on, D.CP.state, D.CP.menu, +D.PARK.lit.toFixed(2), Math.round(Math.hypot(D.car.vx, D.car.vy)), D.LAB.on, D.CP.why, D.SD.st, D.TEST.autoStop]; }, i));
  console.log(await st());
  await shot('8_road');
  // close round the car
  const box = await pg.evaluate(() => { const D = window.__drift, [Z, PX, SW, SH, cx, cy] = D.view, cv = document.querySelector('canvas'), k = cv.clientWidth / cv.width, lz = Z * D.cam.z;
    return [(SW / 2 + (D.car.x - cx) * lz) * k, (SH / 2 + (D.car.y - cy) * lz) * k]; });
  console.log('car at', box);
  for (const [n, dt] of [['9_close', 0], ['10_close', 1.3]]) { await pg.evaluate(t => window.__drift.advance(t), dt);
    const bx = await pg.evaluate(() => { const D = window.__drift, [Z, PX, SW, SH, cx, cy] = D.view, cv = document.querySelector('canvas'), k = cv.clientWidth / cv.width, lz = Z * D.cam.z; return [(SW / 2 + (D.car.x - cx) * lz) * k, (SH / 2 + (D.car.y - cy) * lz) * k]; });
    await pg.screenshot({ path: `${OUT}/${n}.png`, clip: { x: Math.max(0, bx[0] - 90), y: Math.max(0, bx[1] - 90), width: 180, height: 180 } }); console.log('shot', n); }
  // Enter after a click on a stage must not fit anything again: back on the page, real clicks, then Enter drives off
  await pg.evaluate(() => { const D = window.__drift; D.menuOpen(); D.advance(1.5); D.tuneOpen(); D.advance(1.5); });
  const g0 = (await st()).p; await fitTo('Engine', 'Pro'); const g1 = (await st()).p;
  await pg.keyboard.press('Enter'); await pg.evaluate(() => window.__drift.advance(2));
  const s2 = await st(); console.log('enter test: parts', g0, '->', g1, '-> after Enter', s2.p, 'menu on', s2.on, 'page', s2.page);
  await pg.evaluate(() => { const D = window.__drift; D.menuOpen(); D.advance(1.5); D.tuneOpen(); D.advance(1.5); });
  await click('Turbo,'); await pg.keyboard.press('Escape'); await pg.evaluate(() => window.__drift.advance(1)); console.log('esc test: page', (await st()).page);
  console.log('errors', errs.length);
  await b.close();
})();
