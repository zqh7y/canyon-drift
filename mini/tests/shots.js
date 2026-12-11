// Stills of the mini game at its key moments, the auto player driving.
//   NODE_PATH=$(npm root -g) node mini/tests/shots.js OUT [seed]
// env W, H (412x868), DPR (2), PORT (8770), CFG (JS against D = window.__mini),
// CLIP=secs: also JPEG frames at 30 a second for that long (OUT/clip/f0001.jpg ...), then
//   ffmpeg -framerate 30 -i OUT/clip/f%04d.jpg -pix_fmt yuv420p OUT/clip.mp4
const { chromium } = require('playwright');
const fs = require('fs');
const OUT = process.argv[2] || 'shots', SEED = +(process.argv[3] || 3), PORT = process.env.PORT || 8770;
const W = +(process.env.W || 412), H = +(process.env.H || 868), DPR = +(process.env.DPR || 2);
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const pg = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: DPR });
  const errs = []; pg.on('pageerror', e => errs.push(e.message)); pg.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await pg.addInitScript(() => localStorage.clear());
  await pg.goto(`http://localhost:${PORT}/index.html?seed=${SEED}&pdb=1`);
  await pg.waitForFunction(() => window.__mini && window.__mini.ready, null, { timeout: 30000 });
  await pg.evaluate(CFG => { window.requestAnimationFrame = () => 0; const D = window.__mini; if (CFG) eval(CFG); D.render(); }, process.env.CFG || '');
  const snap = async (name) => { await pg.screenshot({ path: `${OUT}/${name}_${W}.png` }); console.log('still', name); };
  await snap('title');
  // step till a condition holds (or max s), in game frames
  const until = (cond, max) => pg.evaluate(([cond, max]) => {
    const D = window.__mini, f = new Function('D', 'return ' + cond);
    for (let i = 0; i < max * 60; i++) { D.update(1 / 60); if (f(D)) { D.render(); return +D.GAME.t.toFixed(2); } }
    D.render(); return null;
  }, [cond, max]);
  await pg.evaluate(() => { const D = window.__mini; D.GAME.auto = 'lazy'; D.start(); });
  if (process.env.CLIP) {
    fs.mkdirSync(`${OUT}/clip`, { recursive: true });
    const n = Math.round(+process.env.CLIP * 30);
    for (let i = 1; i <= n; i++) {
      await pg.evaluate(() => { const D = window.__mini; D.update(1 / 60); D.update(1 / 60); if (D.GAME.st === 'card' && D.GAME.cardT > 1.5) D.again(); D.render(); });
      await pg.screenshot({ path: `${OUT}/clip/f${String(i).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 85 });
    }
    console.log('clip frames', n, errs.length ? 'ERRORS ' + errs.join(' | ') : 'no page errors');
    await b.close(); return;
  }
  console.log('straight', await until('D.GAME.t > 4 && D.TRAF.list.some(c => c.dir < 0 && c.s - D.P.s < 60 && c.s > D.P.s)', 20)); await snap('straight');
  console.log('drift', await until('Math.abs(D.P.psi) > 0.38 && !D.P.hold', 60)); await snap('drift');
  console.log('pass', await until('D.P.hold && D.P.lat < -0.6 && D.TRAF.list.some(c => c.dir > 0 && Math.abs(c.s - D.P.s) < 3)', 60)); await snap('pass');
  console.log('passonc', await until('D.P.lat > 1.2 && D.TRAF.list.some(c => c.dir < 0 && Math.abs(c.s - D.P.s) < 6)', 60)); await snap('meet');
  // a crash: stop swinging out, so the next slow car is hit
  await pg.evaluate(() => { window.__mini.GAME.auto = 'none'; });
  console.log('crash', await until("D.GAME.st === 'over' && D.GAME.overT > 0.25", 60)); await snap('crash');
  console.log('card', await until("D.GAME.st === 'card' && D.GAME.cardT > 0.8", 10)); await snap('card');
  console.log(errs.length ? 'ERRORS ' + errs.join(' | ') : 'no page errors');
  await b.close();
})();
