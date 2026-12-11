// The police helicopter: a chase at 3+ stars with it called in; logs where it is, whether it sees you, refuelling (stills into OUT)
//   NODE_PATH=$(npm root -g) node tests/live/heli.js SEED [OUT]   (env AT, PORT)
const { chromium } = require('playwright'), fs = require('fs');
const SEED = +(process.argv[2] || 11), OUT = process.argv[3] || '/tmp/heli', AT = +(process.env.AT || 20);
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const pg = await (await B.newContext({ viewport: { width: +(process.env.W || 412), height: +(process.env.H || 868) }, deviceScaleFactor: 2 })).newPage();
  const errs = []; pg.on('pageerror', e => errs.push(String(e.stack || e)));
  await pg.addInitScript(sd => { let a = (sd * 2654435761) >>> 0;
    Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    try { localStorage.clear(); } catch (_) {} }, SEED);
  await pg.goto(`http://localhost:${process.env.PORT || 8765}/index.html?seed=${SEED}`);
  await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
  await pg.evaluate(at => { window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.TEST.autoStop = false; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.advance(at); D.setQ(1); D.copChase(4); D.COP.seen = true; D.heliStart(); }, AT);
  let n = 0;
  for (let t = 0; t < 40; t += 0.25) {
    await pg.evaluate(() => { const D = window.__drift; D.COP.bust = 0; D.advance(0.25); });
    const st = await pg.evaluate(() => { const D = window.__drift, H = D.HELI; return { on: H.on, out: H.out, sees: H.sees, k: +H.k.toFixed(2), d: Math.round(Math.hypot(H.x - D.car.x, H.y - D.car.y)), sd: Math.round(Math.hypot(H.sx - D.car.x, H.sy - D.car.y)), fuel: +H.fuel.toFixed(1), v: Math.round(D.car.speed), esc: +D.COP.esc.toFixed(2), mode: D.COP.mode, chase: D.COP.chase }; });
    if (Math.round(t * 4) % 4 === 0) console.log(t.toFixed(2), JSON.stringify(st));
    if ([2, 2.5, 6, 12].includes(t)) await pg.screenshot({ path: `${OUT}/h_${n++}.png` });
    if (!st.on && t > 3) break;
  }
  console.log('errors', errs.length ? errs.slice(0, 2).join('\n') : 'none');
  await B.close();
})();
