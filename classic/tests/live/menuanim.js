// The main screen's animations and the parked start: stills through the intro (the title's letters, the tiles, the %
// counting up, the bars wiping in), the car parked in a lot under it, a real click on a tile (the ring, the flash, the
// tile growing to fill the screen), then the car under it: lights off, flickering on, the engine catching, the
// wheelspin and out. Prints the car's state at each step.
//   NODE_PATH=$(npm root -g) node tests/live/menuanim.js OUT [seed] [career|chase]   (env W, H, PORT; CLIP=1: frames at
//   30 a second from the main screen opening to driving off, in OUT/clip, for ffmpeg)
const { chromium } = require('playwright'), fs = require('fs');
const OUT = process.argv[2] || '/tmp/menuanim', SEED = +(process.argv[3] || 7), MODE = process.argv[4] || 'career';
const W = +(process.env.W || 412), H = +(process.env.H || 868), port = process.env.PORT || 8765, CLIP = !!process.env.CLIP;
(async () => {
  fs.mkdirSync(OUT + (CLIP ? '/clip' : ''), { recursive: true });
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const pg = await (await B.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: CLIP ? 1 : 2 })).newPage();
  const errs = []; pg.on('pageerror', e => errs.push(String(e)));
  await pg.addInitScript(sd => { let a = (sd * 2654435761) >>> 0;
    Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    try { localStorage.clear(); } catch (_) {} }, SEED);
  await pg.goto(`http://localhost:${port}/index.html?seed=${SEED}`);
  await pg.waitForFunction(() => window.__drift && window.__drift.ready && window.__drift.rivalsIn >= 24, null, { timeout: 60000 });
  await pg.evaluate(() => { window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.TEST.autoStop = false; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.advance(4); D.setQ(2);
    D.ECON.beat.push(0, 1, 2, 5, 7); D.ECON.rivalN = 9; D.CHASE.best = { t: 154, esc: 3 }; });
  const adv = s => pg.evaluate(s => window.__drift.advance(s), s);
  let fn = 0;
  const shot = async n => { if (CLIP) { await pg.screenshot({ path: `${OUT}/clip/f${String(fn++).padStart(4, '0')}.jpg`, quality: 85, type: 'jpeg' }); return; } await pg.screenshot({ path: `${OUT}/${n}.png` }); console.log('shot', n); };
  const st = () => pg.evaluate(() => { const D = window.__drift, c = D.car; return { menu: D.MENU.on, a: +D.MENU.a.toFixed(2), go: D.MENU.go && D.MENU.go.k, cp: D.CP.state, cpMenu: !!D.CP.menu, lit: D.PARK.lit, v: Math.round(c.speed), s: Math.round(D.carS(c)), chase: D.CHASE.on, cop: D.COP.chase, t: +D.CHASE.t.toFixed(1) }; });
  // play the main screen from a point, stills (or frames) at given times
  const play = async (marks, dt) => { let t = 0; for (const [at, n] of marks) { while (t < at - 1e-6) { const d = Math.min(dt || at - t, at - t); await adv(d); t += d; if (CLIP) await shot(); } if (!CLIP) await shot(n); } };
  await pg.evaluate(() => { const D = window.__drift; D.menuOpen(); });
  const s0 = await st(); console.log('opened', JSON.stringify(s0));
  if (CLIP) await play([[2.4]], 1 / 30);
  else await play([[0.15, 'in_015'], [0.35, 'in_035'], [0.6, 'in_060'], [0.9, 'in_090'], [1.4, 'in_140'], [2.4, 'in_240']]);
  console.log('parked', JSON.stringify(await st()), 'layout', JSON.stringify(await pg.evaluate(() => window.__drift.menuLayout())));
  // a real click on the tile (pressed, then let go)
  const b = pg.locator(`button[aria-label^="${MODE === 'chase' ? 'Police chase' : 'Continue career'}"]`).filter({ visible: true }).first();
  const bb = await b.boundingBox(), px = bb.x + bb.width * 0.5, py = bb.y + bb.height * (MODE === 'chase' ? 0.8 : 0.9);
  await pg.mouse.move(px, py); await pg.mouse.down(); await adv(0.12); if (!CLIP) await shot('press'); else for (let k = 0; k < 4; k++) { await adv(1 / 30); await shot(); }
  console.log('pressed', await pg.evaluate(() => JSON.stringify(window.__drift.MENU.pk)));
  await pg.mouse.up(); await adv(1 / 60);
  console.log('after click', JSON.stringify(await st()));
  if (CLIP) await play([[6.5]], 1 / 30);
  else await play([[0.08, 'go_008'], [0.25, 'go_025'], [0.45, 'go_045'], [0.62, 'go_062'], [0.75, 'go_075'], [1.1, 'lot_110'], [1.45, 'lot_145'], [1.7, 'lot_170'], [2.15, 'lot_215'], [2.6, 'out_260'], [3.4, 'out_340'], [5, 'out_500']]);
  console.log('after', JSON.stringify(await st()));
  await adv(4); console.log('4 s on', JSON.stringify(await st()));
  console.log('errors', errs.length ? errs.slice(0, 3).join(' | ') : 'none');
  await B.close();
})();
