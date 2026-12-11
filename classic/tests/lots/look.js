// The lots' looks, one per area (8 Dec 2026). Node: NODE_PATH=$(npm root -g) node tests/lots/look.js SEED OUT [kinds] [AT]
//   For each kind (0 Tarmac, 1 Offroad, 2 Sakura, 3 the bridge's parking area; default "0 1 2 3") finds the first lot of
//   that area ahead, holds your car on the road AT px past the lot's middle (default "-60": a list, one still each) and
//   takes a still. Prints every lot laid (s, area, beside the bridge). Env W, H, DPR (default 2), TRAF=1 traffic on.
const { chromium } = require('playwright'), fs = require('fs');
const SEED = +(process.argv[2] || 3), OUT = process.argv[3] || '/tmp/lots', KINDS = String(process.argv[4] || '0 1 2 3').split(/[ ,]+/).map(Number);
const AT = String(process.argv[5] || '-60').split(/[ ,]+/).map(Number);
const port = process.env.PORT || 8765, W = +(process.env.W || 412), H = +(process.env.H || 868), DPR = +(process.env.DPR || 2);
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const pg = await (await B.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: DPR })).newPage();
  const errs = []; pg.on('pageerror', e => errs.push(String(e.stack || e)));
  await pg.addInitScript(sd => { let a = (sd * 2654435761) >>> 0;
    Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    try { localStorage.clear(); } catch (_) {} }, SEED);
  await pg.goto(`http://localhost:${port}/index.html?seed=${SEED}`);
  await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
  await pg.evaluate(t => { window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.TEST.autoStop = false; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.advance(2); D.setQ(1); if (!t) D.TEST.noTraffic = true; D.COP.off = true; D.TEST.noStuck = true; }, !!process.env.TRAF);
  const lots = await pg.evaluate(() => {
    const D = window.__drift, y0 = D.car.y, s0 = D.carS(D.car);
    for (let k = 0; k < 120 && D.road.pts[D.road.fin - 1].y > y0 - 90000; k++) D.ensure(D.road.pts[D.road.fin - 1].y - 3000);
    const P = D.road.pts, at = s => P.find(q => q.s >= s) || {};      // (an older build has no pd.st: read the area off the road)
    return D.road.pads.filter(pd => pd.s > s0 + 900).map(pd => ({ s: Math.round(pd.s), st: pd.st !== undefined ? pd.st : pd.off ? 3 : at(pd.s).sk > 0.5 ? 2 : at(pd.s).dirt > 0.5 ? 1 : 0, off: pd.off || 0 }));
  });
  console.log('lots', JSON.stringify(lots.map(l => l.s + ':' + l.st + (l.off ? 'PA' : ''))));
  const todo = KINDS.map(kind => [kind, lots.find(l => l.st === kind && (kind === 3) === !!l.off)]).sort((A, Bq) => (A[1] ? A[1].s : 0) - (Bq[1] ? Bq[1].s : 0));   // (in order up the road: the road behind is dropped)
  for (const [kind, pd] of todo) {
    if (!pd) { console.log('kind', kind, 'none'); continue; }
    for (const at of AT) {
      const lat = pd.off ? pd.off * 0.7 : 0;     // (the bridge's: beside the lanes)
      for (let k = 0; k < 24; k++) await pg.evaluate(([s, lat]) => { const D = window.__drift; D.place(s, lat, 0); D.advance(0.25); }, [pd.s + at, lat]);
      await pg.evaluate(([s, lat]) => { const D = window.__drift; D.place(s, lat, 0); D.advance(1 / 60); }, [pd.s + at, lat]);
      const f = `${OUT}/lot${SEED}_k${kind}_${at}.png`; await pg.screenshot({ path: f }); console.log('kind', kind, 'lot', pd.s, 'at', at, f, 'bakes [n, ms, longest slice]', JSON.stringify(await pg.evaluate(() => window.__drift.bakes)));
    }
  }
  if (errs.length) console.log('ERR', errs.slice(0, 3).join('\n'));
  await B.close();
})();
