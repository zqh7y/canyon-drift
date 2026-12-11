// The main screen and a Police chase run: stills of the main screen (fresh and with racers beaten), the seal on the
// road, a chase run (its clock bottom right), the run's card when busted; then real clicks on the see-through buttons
// (Continue, Start, Again, Main screen, the seal) and the keys (Enter, Esc). Prints what each did.
//   NODE_PATH=$(npm root -g) node tests/live/menu.js OUT [seed]   (env W, H, PORT; ONLY=1: the main screen alone; NOART=1:
//   without Gemini's tile photos, so the code-drawn tiles show)
const { chromium } = require('playwright'), fs = require('fs');
const OUT = process.argv[2] || '/tmp/menu', SEED = +(process.argv[3] || 7), W = +(process.env.W || 412), H = +(process.env.H || 868), port = process.env.PORT || 8765;
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const pg = await (await B.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 2 })).newPage();
  const errs = []; pg.on('pageerror', e => errs.push(String(e)));
  await pg.addInitScript(sd => { let a = (sd * 2654435761) >>> 0;
    Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    try { localStorage.clear(); } catch (_) {} }, SEED);
  if (process.env.NOART) await pg.route('**/menu_*.webp', r => r.abort());
  await pg.goto(`http://localhost:${port}/index.html?seed=${SEED}`);
  await pg.waitForFunction(() => window.__drift && window.__drift.ready && window.__drift.rivalsIn >= 24, null, { timeout: 60000 });
  await pg.evaluate(() => { window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.TEST.autoStop = false; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.advance(3); D.setQ(2); });
  const adv = s => pg.evaluate(s => window.__drift.advance(s), s);
  const shot = async n => { await pg.screenshot({ path: `${OUT}/${n}.png` }); console.log('shot', n); };
  const st = () => pg.evaluate(() => { const D = window.__drift; return { lot: D.CP.state, menu: D.MENU.on, chase: D.CHASE.on, over: !!D.CHASE.over, cop: D.COP.chase, stars: D.COP.stars, t: +D.CHASE.t.toFixed(1), esc: D.CHASE.esc, sealOn: D.menuSealShown(), skills: D.SKX.a }; });
  const click = async label => { const b = pg.locator(`button[aria-label^="${label}"]`).filter({ visible: true }).first(); await b.click(); await adv(0.05); };
  // the main screen, fresh
  await pg.evaluate(() => window.__drift.menuOpen()); await adv(1.6); await shot('menu');
  const L = await pg.evaluate(() => window.__drift.menuLayout()); console.log('layout', JSON.stringify(L));
  // with some racers beaten and a best run
  await pg.evaluate(() => { const D = window.__drift; D.ECON.beat.push(0, 1, 2, 5, 7); D.ECON.rivalN = 9; D.CHASE.best = { t: 154, esc: 3 }; D.MENU.t = 0; }); await adv(1.6); await shot('menu2');
  console.log('labels', JSON.stringify(await pg.evaluate(() => [...document.querySelectorAll('button')].filter(b => b.style.display === 'block' && b.getAttribute('aria-label')).map(b => b.getAttribute('aria-label')))));
  if (process.env.ONLY) { console.log('errors', errs.length ? errs.slice(0, 3).join(' | ') : 'none'); await B.close(); return; }   // (ONLY=1: the main screen's stills alone)
  // Enter: Continue (the tile grows to fill the screen, then the car starts up in the lot it's parked in and pulls out)
  await pg.keyboard.press('Enter'); await adv(1); console.log('after Enter', JSON.stringify(await st()));
  await adv(4); console.log('pulled out', JSON.stringify(await st())); await shot('road');
  // the seal (a real click)
  await click('Main screen'); await adv(1.3); console.log('after seal', JSON.stringify(await st()));
  // Start (a real click on the chase tile)
  await click('Police chase'); await adv(1); console.log('after Start', JSON.stringify(await st()));
  let t = 0, shotC = false;
  for (; t < 400; t += 1) {
    await adv(1); const s = await st();
    if (!shotC && s.cop && t > 8) { await shot('chase'); shotC = true; }
    if (s.over) break;
  }
  console.log('run over at', t, 's', JSON.stringify(await st()), 'cash kept?', await pg.evaluate(() => window.__drift.COP.resSub));
  await adv(2.5); await shot('over');
  await click('Again'); await adv(0.5); console.log('after Again', JSON.stringify(await st()));
  await adv(5); await pg.keyboard.press('Escape'); await adv(1.3); console.log('after Esc (in a run)', JSON.stringify(await st()));
  await click('Continue career'); await adv(1); console.log('after Continue', JSON.stringify(await st()));
  console.log('best', JSON.stringify(await pg.evaluate(() => [window.__drift.CHASE.best, localStorage.getItem('canyonDriftChase')])));
  console.log('errors', errs.length ? errs.slice(0, 3).join(' | ') : 'none');
  await B.close();
})();
