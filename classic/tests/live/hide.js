// Hiding: puts the car before the next hiding place (hide: a dark side road; bay: the bridge's dark bay; cut: a shortcut)
//   NODE_PATH=$(npm root -g) node tests/live/hide.js SEED hide|bay|cut [OUT] [N]   (env SHOTS=1, V speed, STARS, PORT)
// hide: put the car before the next hiding place (hide | bay | cut), chase in its cooldown, and log the way in, hiding,
// out (SHOTS=1: stills into OUT)
const { chromium } = require('playwright'), fs = require('fs');
const SEED = +(process.argv[2] || 7), KIND = process.argv[3] || 'hide', OUT = process.argv[4] || '/tmp/hide', N = +(process.argv[5] || 0), port = process.env.PORT || 8765, SHOTS = !!process.env.SHOTS, V = +(process.env.V || 300), STARS = +(process.env.STARS || 1);
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const pg = await (await B.newContext({ viewport: { width: 412, height: 868 }, deviceScaleFactor: SHOTS ? 2 : 1 })).newPage();
  const errs = []; pg.on('pageerror', e => errs.push(String(e.stack || e)));
  await pg.addInitScript(sd => { let a = (sd * 2654435761) >>> 0;
    Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    try { localStorage.clear(); } catch (_) {} }, SEED);
  await pg.goto(`http://localhost:${port}/index.html?seed=${SEED}`);
  await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
  await pg.evaluate(() => { window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.advance(2); D.setQ(1); });
  // find one ahead (generating road as needed)
  const at = await pg.evaluate(([kind, n]) => {
    const D = window.__drift, s0 = D.carS(D.car);
    for (let k = 0; k < 40; k++) {
      D.ensure(D.road.pts[D.road.fin - 1].y - 3000);
      const L = kind === 'bay' ? D.BAY.list.map(b => ({ s: b.sc - D.BAY.hl - 160, b })) : D.SPUR.list.filter(sp => sp.kind === kind).map(sp => ({ s: sp.s0 - 30, sp }));
      const c = L.filter(o => o.s > s0 + 2500);
      if (c.length > n) return { s: c[n].s, id: c[n].sp ? c[n].sp.id : -1 };
    }
    return null;
  }, [KIND, N]);
  if (!at) { console.log('none found'); await B.close(); return; }
  console.log('target', JSON.stringify(at));
  await pg.evaluate(([s, v, stars, kind]) => { const D = window.__drift; D.TRAF.cars.forEach(c => { c.live = false; }); D.place(s - 1500, kind === 'bay' ? -150 : 0, v); D.copChase(stars); D.COP.seen = true; if (kind !== 'cut') D.coolStart(); D.advance(0.05); }, [at.s, V, STARS, KIND]);
  let last = '', shot = 0, t = 0;
  for (; t < 40; t += 0.1) {
    await pg.evaluate(() => window.__drift.advance(0.1));
    const st = await pg.evaluate(() => { const D = window.__drift, ri = D.roadInfoAt(D.car.x, D.car.y, D.car.hint); return { sd: D.SD.st, want: D.SD.want ? D.SD.want.kind : '', v: Math.round(D.car.speed), d: D.SD.path ? Math.round(D.SD.d) + '/' + Math.round(D.SD.path.total) : '', lat: Math.round(ri.lat), hw: Math.round(ri.hw), toIn: D.SD.want ? Math.round(D.SD.want.sIn - D.playerRoad().s) : '', mode: D.COP.mode, cd: +D.COP.cd.toFixed(2), chase: D.COP.chase, lit: +D.PARK.lit.toFixed(2), n: D.SD.n, cars: D.COP.cars.length, hid: D.sdHidden() }; });
    const key = st.sd + st.want;
    if (key !== last || Math.round(t * 10) % 10 === 0) console.log(t.toFixed(1), JSON.stringify(st));
    if (SHOTS && key !== last) { await pg.screenshot({ path: `${OUT}/${KIND}_${String(shot++).padStart(2, '0')}_${st.sd || st.want || 'road'}.png` }); }
    if (SHOTS && st.sd === 'in' && Math.round(t * 10) % 8 === 0) await pg.screenshot({ path: `${OUT}/${KIND}_${String(shot++).padStart(2, '0')}_in.png` });
    if (SHOTS && st.sd === 'hid' && Math.round(t * 10) % 20 === 0) await pg.screenshot({ path: `${OUT}/${KIND}_${String(shot++).padStart(2, '0')}_hid.png` });
    if (SHOTS && (st.sd === 'out' || st.sd === 'cut') && Math.round(t * 10) % 4 === 0) await pg.screenshot({ path: `${OUT}/${KIND}_${String(shot++).padStart(2, '0')}_${st.sd}.png` });
    last = key;
    if (!st.chase && !st.sd && t > 2 && last === '') break;
    if (KIND === 'cut' && st.n.cut && !st.sd) break;
  }
  console.log('errors', errs.length ? errs.slice(0, 2).join('\n') : 'none');
  await B.close();
})();
