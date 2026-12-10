// Stills of hills: the car held at offsets AT (px from the hill's top, or a dip's bottom) on the Nth hill of KIND
// (hill|jump|dip, any if unset); with DRIVE=secs the AI drives over it from 700 px before, a still every 1/4 s (env STEP).
//   NODE_PATH=$(npm root -g) node tests/hills/shots.js SEED OUT   (env W, H, DPR, KIND, N, ID (a hill's id), AT "-400,0,300", TRAF=1, DRIVE, STEP, CFG)
// With DRIVE, OUT/xy.json has the car's place on the screen each frame (for cropping a clip round it).
const { chromium } = require('playwright'), fs = require('fs');
const SEED = +(process.argv[2] || 3), OUT = process.argv[3] || '/tmp/hills', W = +(process.env.W || 412), H = +(process.env.H || 868), port = process.env.PORT || 8765;
const KIND = process.env.KIND || '', N = +(process.env.N || 0), AT = (process.env.AT || '-400,0,300').split(',').filter(Boolean).map(Number);
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const pg = await (await B.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: +(process.env.DPR || 1) })).newPage();
  const errs = []; pg.on('pageerror', e => errs.push(String(e))); pg.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await pg.addInitScript(sd => { let a = (sd * 2654435761) >>> 0;
    Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    try { localStorage.clear(); } catch (_) {} }, SEED);
  await pg.goto(`http://localhost:${port}/index.html?seed=${SEED}`);
  await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
  await pg.evaluate(t => { window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.TEST.autoStop = false; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.advance(2); D.setQ(2); if (!t) D.TEST.noTraffic = true; D.COP.off = true; }, !!process.env.TRAF);
  if (process.env.CFG) await pg.evaluate(c => { const D = window.__drift; eval(c); }, process.env.CFG);
  const h = await pg.evaluate(([kind, n, id]) => { const D = window.__drift;
    for (let s = 20000; s < 400000; s += 20000) { D.ensureRoadTo(s); const L = D.HILL.list.filter(h => (!kind || h.kind === kind) && (id == null || h.id === id)); if (L.length > n) { const h = L[n], P = D.road.pts, p = P[Math.max(0, Math.min(P.length - 1, Math.round((h.sc - P[0].s) / (P[1].s - P[0].s))))]; return { id: h.id, kind: h.kind, s0: h.s0, sc: h.sc, s1: h.s1, H: h.H, ga: h.ga, gb: h.gb, side: h.side, stage: p && p.stage, dirt: p && p.dirt }; } } return null; }, [KIND, N, process.env.ID == null ? null : +process.env.ID]);
  if (!h) { console.log('none found'); await B.close(); return; }
  console.log('hill', JSON.stringify(h));
  for (const o of AT) {
    for (let k = 0; k < 40; k++) await pg.evaluate(s => { const D = window.__drift; D.place(s, 0, 0); D.advance(0.25); }, h.sc + o);   // (held there)
    await pg.evaluate(s => { const D = window.__drift; D.place(s, 0, 0); D.advance(1 / 60); }, h.sc + o);
    const f = `${OUT}/${h.kind}${N}_${o}.png`; await pg.screenshot({ path: f }); console.log('shot', f, 'zoom', await pg.evaluate(() => window.__drift.cam.z.toFixed(3)));
  }
  if (process.env.DRIVE) {
    await pg.evaluate(s => { const D = window.__drift; D.TEST.noAI = false; D.place(s, 0, 260); D.STUCK.me.s = null; }, h.s0 - 700);
    const st = +(process.env.STEP || 0.25), n = Math.round(+process.env.DRIVE / st);
    const xy = [];
    for (let k = 0; k < n; k++) { xy.push(await pg.evaluate(dt => { const D = window.__drift; D.advance(dt); const c = D.car, q = D.toScreen(c.x, c.y); return [Math.round(q[0]), Math.round(q[1]), +(c.za || 0).toFixed(1), c.air ? 1 : 0]; }, st)); const f = `${OUT}/${h.kind}${N}_d${String(k).padStart(3, '0')}.png`; await pg.screenshot({ path: f }); }
    fs.writeFileSync(`${OUT}/xy.json`, JSON.stringify(xy));   // the car on the screen each frame (CSS px), its height and whether it's in the air
    console.log('drive frames', n);
  }
  console.log('errors', errs.length ? errs.slice(0, 5).join(' | ') : 'none');
  await B.close();
})();
