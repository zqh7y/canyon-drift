// Fuel and gas stations (8 Dec 2026). Node: NODE_PATH=$(npm root -g) node tests/fuel/gas.js MODE SEED [OUT] [N]
//   gen   SEED…: lays 120,000 px of road on each seed (comma-separated) and lists the stations (s, stage, side), the px
//         between them, why the rest weren't laid (SPUR.why g:…)
//   stop  SEED OUT N: the car put 1,500 px before the Nth station ahead with the tank at LVL (env, default 0.3) and CASH
//         (env, default 20000), the AI driving: logs the way in, the fill, out and back on the road (SHOTS=1 stills,
//         TRAF=0 no traffic; W, H the window; CLIP=1 JPEG frames at 30 a second into OUT as f0000.jpg…, then
//         ffmpeg -framerate 30 -i OUT/f%04d.jpg -vf scale=540:-2 -pix_fmt yuv420p OUT.mp4)
//   limp  SEED: the tank empty on the road: the speed and slide for 20 s, then the stop at the next station
const { chromium } = require('playwright'), fs = require('fs');
const MODE = process.argv[2] || 'stop', SEEDS = String(process.argv[3] || '7').split(',').map(Number), OUT = process.argv[4] || '/tmp/gas', N = +(process.argv[5] || 0);
const port = process.env.PORT || 8765, SHOTS = !!process.env.SHOTS, LVL = +(process.env.LVL || 0.3), CASH = process.env.CASH === undefined ? 20000 : +process.env.CASH;
const W = +(process.env.W || 412), H = +(process.env.H || 868), CLIP = !!process.env.CLIP;
async function open(B, SEED) {
  const pg = await (await B.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: SHOTS || CLIP ? 2 : 1 })).newPage();
  const errs = []; pg.on('pageerror', e => errs.push(String(e.stack || e)));
  await pg.addInitScript(sd => { let a = (sd * 2654435761) >>> 0;
    Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    try { localStorage.clear(); } catch (_) {} }, SEED);
  await pg.goto(`http://localhost:${port}/index.html?seed=${SEED}`);
  await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
  await pg.evaluate(() => { window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.advance(2); D.setQ(1); });
  return [pg, errs];
}
const findGas = (pg, n, ahead) => pg.evaluate(([n, ahead]) => {
  const D = window.__drift, s0 = D.carS(D.car);
  for (let k = 0; k < 60; k++) {
    D.ensure(D.road.pts[D.road.fin - 1].y - 3000);
    const c = D.SPUR.list.filter(sp => sp.kind === 'gas' && sp.s0 - 30 > s0 + ahead);
    if (c.length > n) return { s: c[n].s0 - 30, id: c[n].id, side: c[n].side };
  }
  return null;
}, [n, ahead]);
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  if (MODE === 'gen') {
    const tot = { n: 0, len: 0, why: {} };
    for (const SEED of SEEDS) {
      const [pg, errs] = await open(B, SEED);
      const r = await pg.evaluate(() => {
        const D = window.__drift, y0 = D.car.y, kinds = {};
        for (let k = 0; k < 200 && D.road.pts[D.road.fin - 1].y > y0 - 120000; k++) D.ensure(D.road.pts[D.road.fin - 1].y - 3000);
        const P = D.road.pts, L = D.SPUR.list.filter(sp => sp.kind === 'gas').map(sp => { const p = P[sp.i0]; return { s: Math.round(sp.s0), sk: p.sk > 0.5 ? 'sak' : 'tar', side: sp.side }; });
        const why = {}; for (const [k, v] of Object.entries(D.SPUR.why)) if (k.startsWith('g:') || k.startsWith('gas:')) why[k] = v;
        return { L, len: Math.round(P[D.road.fin - 1].s - P[0].s), why, trimmed: D.road.trimmed || 0 };
      });
      const gaps = r.L.slice(1).map((o, k) => o.s - r.L[k].s);
      console.log('seed', SEED, 'stations', r.L.length, 'in', r.len, 'px', JSON.stringify(r.L.map(o => o.s + o.sk[0] + (o.side > 0 ? 'R' : 'L'))), 'gaps', JSON.stringify(gaps), 'why', JSON.stringify(r.why), errs.length ? 'ERR ' + errs[0] : '');
      tot.n += r.L.length; tot.len += r.len; for (const [k, v] of Object.entries(r.why)) tot.why[k] = (tot.why[k] || 0) + v;
      await pg.context().close();
    }
    console.log('total', tot.n, 'stations in', tot.len, 'px: one every', Math.round(tot.len / Math.max(1, tot.n)), 'px', JSON.stringify(tot.why));
    await B.close(); return;
  }
  const SEED = SEEDS[0], [pg, errs] = await open(B, SEED);
  await pg.evaluate(([cash, traf]) => { const D = window.__drift; D.TEST.noFuel = false; D.SCORE.total = D.SCORE.odo = cash; if (!traf) D.TRAF.cars.forEach(c => { c.live = false; }); }, [CASH, process.env.TRAF !== '0']);
  const at = await findGas(pg, N, MODE === 'limp' ? 4000 : 2500);
  if (!at) { console.log('no station found'); await B.close(); return; }
  console.log('station', JSON.stringify(at));
  await pg.evaluate(([s, lvl, limp, traf]) => { const D = window.__drift; if (!traf) D.TRAF.cars.forEach(c => { c.live = false; }); D.place(s - (limp ? 3000 : 1500), 0, 300); D.FUEL.lvl = limp ? 0 : lvl; D.FUEL.warned = true; D.advance(0.05); }, [at.s, LVL, MODE === 'limp', process.env.TRAF !== '0']);
  let last = '', shot = 0, fr = 0, t = 0, vmax = 0, slipMax = 0, cash0 = await pg.evaluate(() => window.__drift.SCORE.total), back = -1;
  const step = CLIP ? 1 / 30 : 0.1;
  for (; t < 60; t += step) {
    await pg.evaluate(dt => window.__drift.advance(dt), step);
    if (CLIP) await pg.screenshot({ path: `${OUT}/f${String(fr++).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 82 });
    const st = await pg.evaluate(() => { const D = window.__drift, ri = D.roadInfoAt(D.car.x, D.car.y, D.car.hint);
      return { sd: D.SD.st, want: D.SD.want ? D.SD.want.kind : '', v: Math.round(D.car.speed), slip: +Math.abs(D.car.slip).toFixed(2), d: D.SD.path ? Math.round(D.SD.d) + '/' + Math.round(D.SD.path.total) : '', lat: Math.round(ri.lat), hw: Math.round(ri.hw),
        lvl: +D.FUEL.lvl.toFixed(3), lim: +D.FUEL.lim.toFixed(2), cash: Math.round(D.SCORE.total), lit: +D.PARK.lit.toFixed(2), n: D.FUEL.n, sdn: D.SD.n.gas, go: D.SD.go }; });
    const key = st.sd + st.want;
    if (MODE === 'limp' && !st.sd && !st.want) { vmax = Math.max(vmax, st.v); slipMax = Math.max(slipMax, st.slip); }
    if (key !== last || Math.round(t * 10) % 10 === 0) console.log(t.toFixed(1), JSON.stringify(st));
    if (SHOTS && key !== last) await pg.screenshot({ path: `${OUT}/s${SEED}_${String(shot++).padStart(2, '0')}_${st.sd || st.want || 'road'}.png` });
    if (SHOTS && (st.sd === 'in' || st.sd === 'out') && Math.round(t * 10) % 4 === 0) await pg.screenshot({ path: `${OUT}/s${SEED}_${String(shot++).padStart(2, '0')}_${st.sd}.png` });
    if (SHOTS && st.sd === 'fill' && Math.round(t * 10) % 10 === 0) await pg.screenshot({ path: `${OUT}/s${SEED}_${String(shot++).padStart(2, '0')}_fill.png` });
    if (last && !key && st.sdn) back = t;
    last = key;
    if (back >= 0 && t > back + 3) break;
  }
  const end = await pg.evaluate(() => { const D = window.__drift; return { lvl: +D.FUEL.lvl.toFixed(3), cash: Math.round(D.SCORE.total), n: D.FUEL.n, hits: D.stats ? D.stats.hits : null }; });
  console.log('end', JSON.stringify(end), 'spent', cash0 - end.cash, MODE === 'limp' ? 'limp vmax ' + vmax + ' slipMax ' + slipMax : '');
  console.log('errors', errs.length ? errs.slice(0, 3).join('\n') : 'none');
  await B.close();
})();
