// The skill bar: stills of it (ready, burning, recharging) and of each skill on the car, and a tap on each seal.
//   NODE_PATH=$(npm root -g) node tests/live/skills.js OUT_PREFIX   (env W, H, SEED, PORT)
const { chromium } = require('playwright');
const out = process.argv[2] || '/tmp/skills', sd = +(process.env.SEED || 3), port = process.env.PORT || 8765, W = +(process.env.W || 412), H = +(process.env.H || 868);
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const pg = await B.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 2 });
  const errs = []; pg.on('pageerror', e => errs.push(String(e)));
  await pg.addInitScript(sd => {
    let a = (sd * 2654435761) >>> 0;
    Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    try { localStorage.clear(); } catch (_) {}
  }, sd);
  await pg.goto(`http://localhost:${port}/index.html?seed=${sd}`);
  await pg.waitForFunction(() => window.__drift && window.__drift.ready && window.__drift.rivalsIn >= 24, null, { timeout: 60000 });
  await pg.evaluate(() => { window.requestAnimationFrame = () => 0; }); await pg.waitForTimeout(100);
  await pg.evaluate(() => { const D = window.__drift; D.TEST.noTier = true; D.TEST.autoStop = false; D.ASKSET.on = false; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.advance(4); });
  const car = async () => pg.evaluate(() => { const D = window.__drift, v = D.view, c = D.car; return { x: (c.x - D.cam.x - D.cam.sx) * v[0] * D.cam.z / v[1] + v[2] / v[1] / 2, y: (c.y - D.cam.y - D.cam.sy) * v[0] * D.cam.z / v[1] + v[3] / v[1] / 2 }; });
  const shot = async (n, clip) => pg.screenshot({ path: out + '_' + n + '.png', clip });
  const bar = { x: 0, y: H - 100, width: W, height: 100 };
  const near = async () => { const c = await car(); return { x: Math.max(0, Math.min(W - 200, c.x - 100)), y: Math.max(0, Math.min(H - 200, c.y - 100)), width: 200, height: 200 }; };
  await shot('ready', bar); await shot('full');
  // tap each seal in turn (a real click), see it fire
  const L = await pg.evaluate(() => window.__drift.skLayout());
  const res = [];
  for (const i of [2, 0, 3, 4, 1]) {
    await pg.mouse.click(L.xs[i], L.cy);
    await pg.evaluate(() => window.__drift.advance(0.4));
    res.push(await pg.evaluate(i => ({ id: window.__drift.SKILLS[i].id, t: +window.__drift.SK[i].t.toFixed(2), n: window.__drift.SK[i].n }), i));
    if (i === 2) { await shot('nitro_car', await near()); }
  }
  console.log('fired', JSON.stringify(res));
  await pg.evaluate(() => window.__drift.advance(1 / 60));
  await shot('burning', bar); await shot('burning_full');
  await shot('ghost_car', await near());
  await pg.evaluate(() => window.__drift.advance(4));
  await shot('mixed', bar);
  console.log('state', JSON.stringify(await pg.evaluate(() => window.__drift.SK.map(s => [+s.t.toFixed(1), +s.cd.toFixed(1)]))));
  // keys 1-5
  await pg.evaluate(() => { for (const s of window.__drift.SK) { s.t = 0; s.cd = 0; } });
  await pg.keyboard.press('Digit2'); await pg.evaluate(() => window.__drift.advance(0.1));
  console.log('key 2 ->', await pg.evaluate(() => window.__drift.SK[1].t > 0));
  console.log('errors', errs.length ? errs.join('\n') : 'none');
  await B.close();
})();
