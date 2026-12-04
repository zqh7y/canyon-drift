// The skills (a column of five at the left, SKS) and each skill's effects: stills of the column (ready, burning,
// recharging), a real click on every tile, the keys (1–5, N), then a still of each skill burning (all 14, in use or not) (the whole screen, and close round
// the car), fired one at a time on the same road.
//   NODE_PATH=$(npm root -g) node tests/live/skills.js OUT_PREFIX [ids]   (env W, H, SEED, PORT; ids: e.g. "bullet,over")
const { chromium } = require('playwright');
const out = process.argv[2] || '/tmp/skills', only = process.argv[3] ? process.argv[3].split(',') : null;
const sd = +(process.env.SEED || 3), port = process.env.PORT || 8765, W = +(process.env.W || 412), H = +(process.env.H || 868);
const AT = { bullet: 1.2, part: 0.5, empty: 0.35, smoke: 1.6, decoy: 1.1, over: 1.5, sticky: 1.2, line: 1, cut: 2, send: 1.5, nitro: 0.8, rocket: 0.5, slip: 2, ghost: 0.8 };   // (s after firing for its still)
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
  const L = await pg.evaluate(() => window.__drift.skLayout());
  const bar = { x: 0, y: Math.max(0, L.top - 30), width: W, height: Math.min(H, L.top + L.h + 30) - Math.max(0, L.top - 30) };
  const near = async () => { const c = await car(); return { x: Math.max(0, Math.min(W - 260, c.x - 130)), y: Math.max(0, Math.min(H - 260, c.y - 150)), width: 260, height: 260 }; };
  const reset = () => pg.evaluate(() => { for (const s of window.__drift.SK) { s.t = 0; s.cd = 0; } });
  if (!only) {
    await shot('bar_ready', bar); await shot('full_ready');
    const res = [];                    // a real click on each tile
    for (let i = 0; i < L.xs.length; i++) {
      await reset();
      await pg.mouse.click(L.xs[i], L.ys[i]);
      await pg.evaluate(() => window.__drift.advance(0.05));
      res.push(await pg.evaluate(i => window.__drift.SK[i].t > 0 ? 1 : 0, L.idx[i]));
    }
    console.log('clicks fired', res.join(''), '(of', L.xs.length + ')');
    await reset();
    for (const i of [L.idx[0], L.idx[3]]) await pg.evaluate(i => window.__drift.skFire(i), i);
    await pg.evaluate(L => { const D = window.__drift; D.advance(0.6); D.SK[L.idx[2]].cd = 14; D.SK[L.idx[4]].cd = 6; D.advance(1 / 60); }, L);
    await shot('bar_mixed', bar); await shot('full_mixed');
    await reset(); await pg.evaluate(() => window.__drift.advance(5));
    const keys = [];
    for (const [k, i] of [['Digit1', L.idx[0]], ['Digit3', L.idx[2]], ['Digit5', L.idx[4]], ['KeyN', await pg.evaluate(() => window.__drift.SKI.nitro)]]) { await reset(); await pg.keyboard.press(k); await pg.evaluate(() => window.__drift.advance(0.05)); keys.push(k + (await pg.evaluate(i => window.__drift.SK[i].t > 0, i) ? ' ok' : ' NO')); }
    console.log('keys', keys.join(', '));
  }
  // each skill burning, on its own (the effects need something to act on: police for Smoke and Decoy, traffic ahead for Part and Empty)
  const ids = only || await pg.evaluate(() => window.__drift.SKILLS.map(q => q.id));
  for (const id of ids) {
    await reset(); await pg.evaluate(() => window.__drift.advance(2.5));
    const info = await pg.evaluate(([id, at]) => {
      const D = window.__drift, i = D.SKI[id];
      if (id === 'smoke' || id === 'decoy') { D.COP.cool = 0; D.offence(); D.advance(3); }
      D.skFire(i, true); D.advance(at);
      if (id === 'cut') for (let k = 0; k < 60; k++) { const r = D.roadInfoAt(D.car.x, D.car.y, D.car.hint), p = D.road.pts[r.i]; if (Math.abs(r.lat) > (r.lat > 0 ? p.wr : p.wl) + 12) break; D.advance(0.1); }   // (Shortcut: when it's out over the verge)
      return { id, t: +D.SK[i].t.toFixed(2), v: Math.round(D.car.speed), bt: +D.BT.k.toFixed(2), cops: D.COP.cars.length, chase: D.COP.chase, n: D.SKX.n };
    }, [id, AT[id] || 1]);
    console.log(JSON.stringify(info));
    await shot('fx_' + id); await shot('fx_' + id + '_near', await near());
  }
  console.log('errors', errs.length ? errs.join('\n') : 'none');
  await B.close();
})();
