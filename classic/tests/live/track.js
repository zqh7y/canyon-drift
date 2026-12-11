// The circuits (drift loop, speed ring): from the chapter screen a drift or camera quest loads its circuit (the load screen:
// the map drawing in, what to do, LOADING then READY, START), the grid and 3-2-1-Go, laps with the AI driving, the quest
// done or failed, its card, and back to the road (the road as it was, the car parked in a lot). Stills and what each did.
//   NODE_PATH=$(npm root -g) node tests/live/track.js OUT [seed] [quest c.k] [secs]   (env W, H, PORT; SK=1 fire skills when
//   ready, SK=2 on a camera quest only with a camera coming; NOSHOT=1 no stills; LOG=N the state every N s; CAMLOG=1 the
//   speed at each camera; CFG: JS against D before the start)
const { chromium } = require('playwright'), fs = require('fs');
const OUT = process.argv[2] || '/tmp/track', SEED = +(process.argv[3] || 7), QK = (process.argv[4] || '0.0').split('.').map(Number), SECS = +(process.argv[5] || 150);
const W = +(process.env.W || 412), H = +(process.env.H || 868), port = process.env.PORT || 8765, SHOTS = !process.env.NOSHOT;
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const pg = await (await B.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: SHOTS ? 2 : 1 })).newPage();
  const errs = []; pg.on('pageerror', e => errs.push(String(e))); pg.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await pg.addInitScript(sd => { let a = (sd * 2654435761) >>> 0;
    Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    try { localStorage.clear(); } catch (_) {} }, SEED);
  await pg.goto(`http://localhost:${port}/index.html?seed=${SEED}`);
  await pg.waitForFunction(() => window.__drift && window.__drift.ready && window.__drift.rivalsIn >= 24, null, { timeout: 60000 });
  await pg.evaluate(() => { window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.TEST.autoStop = false; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.advance(4); D.setQ(2); });
  if (process.env.CFG) await pg.evaluate(c => { const D = window.__drift; eval(c); }, process.env.CFG);
  const adv = s => pg.evaluate(s => window.__drift.advance(s), s);
  const shot = async n => { if (SHOTS) { await pg.screenshot({ path: `${OUT}/${n}.png` }); console.log('shot', n); } };
  const st = () => pg.evaluate(() => { const D = window.__drift, Q = D.QST, T = D.TRK, p = D.road.pts[D.car.hint] || {};
    return { menu: D.MENU.on, a: +D.MENU.a.toFixed(2), page: D.MENU.page, trk: T.on ? T.kind + ' ' + T.st + (T.hold ? ' held' : '') : '', lap: T.on ? Math.floor(D.car.hint / T.G.N) - T.lap0 : 0, q: Q.on ? Q.c + '.' + Q.k + ' ' + Q.st : '',
      over: Q.over ? (Q.over.ok ? 'done' : 'fail ' + Q.over.why) + ' ' + Q.over.fig : '', bnr: Q.bnr && Q.bnr.title, cp: D.CP.state, v: Math.round(D.car.speed), kmh: Math.round(D.car.speed * 0.27), hint: D.car.hint, s: Math.round(p.s || 0), fin: D.road.fin, best: Q.best, t: +Q.t.toFixed(1), chain: Math.round(D.SCORE.chain) }; });
  const click = async (label, mid) => {
    const b = pg.locator(`button[aria-label^="${label}"]`).filter({ visible: true }).first(), bb = await b.boundingBox();
    if (!bb) { console.log('NO BUTTON', label); return false; }
    await pg.mouse.move(bb.x + bb.width * (mid || 0.5), bb.y + bb.height / 2); await pg.mouse.down(); await adv(0.1); await pg.mouse.up(); await adv(1 / 60); return true;
  };
  const road0 = await pg.evaluate(() => { const D = window.__drift; return { fin: D.road.fin, x: Math.round(D.car.x), y: Math.round(D.car.y), pads: D.road.pads.length }; });
  console.log('road before', JSON.stringify(road0));
  // the chapter screen, a real click on the quest's row
  await pg.evaluate(() => window.__drift.menuOpen('chap')); await adv(2.0);
  const row = await pg.evaluate(([c, k]) => { const D = window.__drift, q = D.CHAPS[c][k], t = D.QTXT[q.k](q); return t[2] + ': ' + t[1]; }, QK);
  if (QK[0] === 0) { if (!(await click(row))) await pg.evaluate(([c, k]) => window.__drift.chapPick({ key: 'r' + k, k: 'quest', c, q: k }), QK); }
  else await pg.evaluate(([c, k]) => window.__drift.chapPick({ key: 'r' + k, k: 'quest', c, q: k }), QK);
  await adv(0.3); console.log('row', row, JSON.stringify(await st()));
  await adv(0.5); await shot('load_030'); await adv(0.5); await shot('load_080');
  let lt = 0; for (; lt < 60 && !(await pg.evaluate(() => window.__drift.trkReady())); lt++) await adv(0.25);
  console.log('ready after', (lt * 0.25 + 1.3).toFixed(2), 's', JSON.stringify(await st()));
  await adv(0.6); await shot('load_ready');
  console.log('labels', JSON.stringify(await pg.evaluate(() => [...document.querySelectorAll('[aria-label="Track"] button')].filter(b => b.style.display !== 'none').map(b => b.getAttribute('aria-label')))));
  if (!(await click('Start:'))) await pg.evaluate(() => window.__drift.trkGo());
  await adv(0.3); await shot('start_go'); console.log('start', JSON.stringify(await st()));
  await adv(0.7); await shot('grid'); console.log('grid', JSON.stringify(await st()));
  await adv(0.6); await shot('count'); console.log('count', JSON.stringify(await st()));
  for (let k = 0; k < 40 && (await st()).trk.includes('held'); k++) await adv(0.1);
  await adv(0.2); await shot('go'); console.log('go', JSON.stringify(await st()));
  // drive: laps, the quest
  const sk = process.env.SK;
  const hits0 = await pg.evaluate(() => { const D = window.__drift; return { w: D.stats ? D.stats.wallHits : 0 }; });
  let t = 0, lastLap = 0; const cams = [];
  for (; t < SECS; t += 0.5) {
    if (sk) await pg.evaluate(k => { const D = window.__drift; for (let i = 0; i < 5; i++) if (D.skCan(i)) { if (k === '2' && D.QST.q && D.QST.q.k === 'cam') { const ci = D.QST.camI, P = D.road.pts; if (!(ci < 1e8 && P[ci] && P[ci].s - P[D.car.hint].s < 700)) continue; } D.skFire(i); } }, sk);
    if (process.env.CAMLOG) { const c = await pg.evaluate(() => { const D = window.__drift, out = []; for (let f = 0; f < 30; f++) { const n0 = D.QST.n; D.advance(1 / 60); if (D.QST.n !== n0) out.push(Math.round(D.car.speed * 0.27)); } return out; }); for (const v of c) { cams.push(v); console.log('  cam', t.toFixed(1), v, 'km/h'); } }
    else await adv(0.5);
    const s = await st();
    if (s.lap !== lastLap) { lastLap = s.lap; console.log('t', t.toFixed(1), JSON.stringify(s)); if (lastLap === 1) await shot('lap1'); }
    if (t === 6 || t === 14) await shot('run_' + t);
    if (process.env.LOG && Math.round(t * 2) % (2 * +process.env.LOG) === 0) console.log('  t', t.toFixed(1), 'lap', s.lap, 'v', s.kmh, 'chain', s.chain, 'best', Math.round(s.best), 'q', s.q, s.over);
    if (s.over) break;
  }
  const S = await st(); console.log('end', t.toFixed(1), JSON.stringify(S)); if (cams.length) console.log('cams', cams.length, JSON.stringify(cams));
  console.log('stats', JSON.stringify(await pg.evaluate(() => { const D = window.__drift; return D.stats ? { wall: D.stats.wallHits, big: D.stats.bigHits, car: D.stats.carHits } : null; })));
  if (!S.over) await pg.evaluate(() => window.__drift.questEnd(false, 'Out of time'));
  await adv(2.4); await shot('card');
  console.log('card acts', JSON.stringify(await pg.evaluate(() => window.__drift.questOverActs().map(a => a[0]))));
  // Again (if failed) puts it back on the grid
  if (!(await pg.evaluate(() => window.__drift.QST.over.ok))) {
    await click('Again:'); await adv(0.2); console.log('again', JSON.stringify(await st())); await adv(0.5); await shot('again');
    for (let k = 0; k < 40 && (await st()).trk.includes('held'); k++) await adv(0.1);
    await adv(3); console.log('again run', JSON.stringify(await st()));
    await pg.evaluate(() => window.__drift.questEnd(false, 'Out of time')); await adv(2.4);
  }
  // back to the chapter screen: the road as it was
  await click('Chapter:'); await adv(1.5); console.log('chapter', JSON.stringify(await st()));
  const road1 = await pg.evaluate(() => { const D = window.__drift; return { fin: D.road.fin, x: Math.round(D.car.x), y: Math.round(D.car.y), pads: D.road.pads.length, cp: D.CP.state, trk: D.TRK.on }; });
  console.log('road after', JSON.stringify(road1));
  await pg.evaluate(() => window.__drift.chapPick({ key: 'drive', say: null })); await adv(1.2); await adv(3); await shot('road_after');
  console.log('driving on', JSON.stringify(await st()));
  await adv(6); console.log('road 6 s on', JSON.stringify(await st()));
  console.log('errors', errs.length ? errs.slice(0, 5) : 'none');
  await B.close();
})();
