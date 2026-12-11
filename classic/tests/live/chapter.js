// The career's chapter screen and its quests on the road: stills of the chapter screen (fresh; part done; the boss open;
// every boss beaten), a real click on a quest row and on DRIVE, the quest's HUD bottom right, its banner, the wanted car's
// tag, and the quest's card (done, failed, the boss just opened) with a real click on its buttons. Prints what each did.
//   NODE_PATH=$(npm root -g) node tests/live/chapter.js OUT [seed]   (env W, H, PORT; ONLY=1: the chapter screen alone)
const { chromium } = require('playwright'), fs = require('fs');
const OUT = process.argv[2] || '/tmp/chapter', SEED = +(process.argv[3] || 7);
const W = +(process.env.W || 412), H = +(process.env.H || 868), port = process.env.PORT || 8765;
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const pg = await (await B.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 2 })).newPage();
  const errs = []; pg.on('pageerror', e => errs.push(String(e)));
  await pg.addInitScript(sd => { let a = (sd * 2654435761) >>> 0;
    Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    try { localStorage.clear(); } catch (_) {} }, SEED);
  await pg.goto(`http://localhost:${port}/index.html?seed=${SEED}`);
  await pg.waitForFunction(() => window.__drift && window.__drift.ready && window.__drift.rivalsIn >= 24, null, { timeout: 60000 });
  await pg.evaluate(() => { window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.TEST.autoStop = false; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.advance(4); D.setQ(2); });
  const adv = s => pg.evaluate(s => window.__drift.advance(s), s);
  const shot = async n => { await pg.screenshot({ path: `${OUT}/${n}.png` }); console.log('shot', n); };
  const st = () => pg.evaluate(() => { const D = window.__drift, Q = D.QST; return { menu: D.MENU.on, page: D.MENU.page, go: D.MENU.go && (D.MENU.go.key || D.MENU.go.k), q: Q.on ? Q.c + '.' + Q.k + ' ' + Q.st : '', over: Q.over ? (Q.over.ok ? 'done' : 'fail ' + Q.over.why) + (Q.over.boss ? ' boss' : '') : '', say: Q.say && Q.say[0], bnr: Q.bnr && Q.bnr.title, cp: D.CP.state, v: Math.round(D.car.speed), chap: D.chapNow(), open: D.bossOpen(D.chapNow()) }; });
  const prog = (beat, done) => pg.evaluate(([beat, done]) => { const D = window.__drift; D.ECON.beat.length = 0; D.ECON.beat.push(...beat); D.QDONE.clear(); for (const k of done) D.QDONE.add(k); }, [beat, done]);
  const click = async (label, mid) => {
    const b = pg.locator(`button[aria-label^="${label}"]`).filter({ visible: true }).first(), bb = await b.boundingBox();
    if (!bb) { console.log('NO BUTTON', label); return; }
    await pg.mouse.move(bb.x + bb.width * (mid || 0.5), bb.y + bb.height / 2); await pg.mouse.down(); await adv(0.1); await pg.mouse.up(); await adv(1 / 60);
  };
  // the home screen to the chapter screen with a real click on Career
  await pg.evaluate(() => window.__drift.menuOpen()); await adv(2.2);
  await click('Continue career', 0.5); console.log('career clicked', JSON.stringify(await st()));
  await adv(0.3); await shot('home_go');
  await adv(0.4); await shot('chap_in020'); await adv(0.35); await shot('chap_in055'); await adv(1.2); await shot('chap_fresh');
  console.log('labels', JSON.stringify(await pg.evaluate(() => [...document.querySelectorAll('[aria-label="Chapter"] button')].filter(b => b.style.display !== 'none').map(b => b.getAttribute('aria-label')))));
  // part done; the boss open; chapter 3 with one quest done; every boss beaten
  for (const [n, beat, done] of [['chap_part', [0, 1], ['0.0', '0.2']], ['chap_boss', [0, 1, 2], ['0.0', '0.1', '0.2', '0.3']], ['chap_3', [0, 1, 2, 3, 4, 5, 6, 7, 8], ['0.0', '0.1', '0.2', '0.3', '1.0', '1.1', '1.2', '1.3', '2.1']], ['chap_all', [...Array(24).keys()], []]]) {
    await prog(beat, done); await pg.evaluate(() => window.__drift.menuOpen('chap')); await adv(2.0); await shot(n); console.log(n, JSON.stringify(await st()));
  }
  // the boss open on the home screen's career tile
  await prog([0, 1, 2], ['0.0', '0.1', '0.2', '0.3']); await pg.evaluate(() => window.__drift.menuOpen()); await adv(2.4); await shot('home_boss');
  // Esc back, Enter in, then Esc again
  await pg.evaluate(() => window.__drift.menuOpen('chap')); await adv(1.5);
  await pg.keyboard.press('Escape'); await adv(0.1); console.log('esc', JSON.stringify(await st()));
  if (process.env.ONLY) { console.log('errors', errs.length ? errs.slice(0, 3) : 'none'); await B.close(); return; }
  // a quest's stop picked (ch1: the bounty), PLAY on the strip, out of the lot, the quest starting
  await prog([], []); await pg.evaluate(() => window.__drift.menuOpen('chap')); await adv(1.6);
  await click('Wanted: Night Crow'); await adv(0.4); await shot('stop_picked'); console.log('stop picked', JSON.stringify(await pg.evaluate(() => window.__drift.CHAPUI.sel)));
  await click('Play:'); await adv(0.25); await shot('row_go'); console.log('play clicked', JSON.stringify(await st()));
  for (let k = 0; k < 40; k++) { await adv(0.25); const s = await st(); if (s.q.endsWith('run')) break; }
  console.log('started', JSON.stringify(await st())); await adv(0.6); await shot('bty_banner');
  for (let k = 0; k < 60; k++) { await adv(0.25); if (await pg.evaluate(() => { const D = window.__drift, tc = D.QST.tc; return tc && !D.offScreen(tc.x, tc.y) && Math.hypot(tc.x - D.car.x, tc.y - D.car.y) < 500; })) break; }
  await adv(0.3); await shot('bty_tag'); console.log('tag', JSON.stringify(await st()), await pg.evaluate(() => Math.round(window.__drift.QST.gap)));
  for (let k = 0; k < 90 && !(await st()).over; k++) await adv(0.5);
  console.log('bounty', JSON.stringify(await st())); await adv(2.2); await shot('card_bty');
  // a drift quest, done by hand: its card (Chapter / Drive on), then a failed one (Again / Chapter)
  await pg.evaluate(() => { const D = window.__drift; D.QST.over = null; D.questDriveOn(); D.questArm(0, 0); }); await adv(1.5); await shot('hud_drift');
  await pg.evaluate(() => { const D = window.__drift; D.SCORE.chain = D.QST.c0 + 3200; }); await adv(0.1); await shot('hud_drift2');
  await pg.evaluate(() => window.__drift.questEnd(true)); await adv(2.4); await shot('card_done'); console.log('done card', JSON.stringify(await st()), JSON.stringify(await pg.evaluate(() => window.__drift.questOverActs().map(a => a[0]))));
  await click("Drive on:"); console.log('drive on', JSON.stringify(await st()));
  await pg.evaluate(() => { const D = window.__drift; D.questArm(0, 2); }); await adv(1.5); await shot('hud_cam');
  await pg.evaluate(() => window.__drift.questEnd(false, 'Best 79 km/h')); await adv(2.4); await shot('card_fail');
  await click("Again:"); await adv(0.5); console.log('again', JSON.stringify(await st()));
  // the last quest of chapter 1 done with the racers beaten: the boss opens
  await prog([0, 1, 2], ['0.0', '0.1', '0.2']); await pg.evaluate(() => { const D = window.__drift; D.questStop(); D.questArm(0, 3); }); await adv(1.5); await shot('hud_esc');
  await pg.evaluate(() => window.__drift.questEnd(true)); await adv(2.4); await shot('card_boss'); console.log('boss card', JSON.stringify(await st()));
  await click("Chapter:"); await adv(1.6); await shot('chap_after'); console.log('chapter', JSON.stringify(await st()));
  // DRIVE from the chapter screen with the boss open: who waits is said once out
  await click('Boss'); await adv(0.3); await click('Race the boss'); await adv(0.7); console.log('boss tapped', JSON.stringify(await st()));
  for (let k = 0; k < 40; k++) { await adv(0.25); if ((await st()).bnr) break; }
  await adv(0.5); await shot('boss_say'); console.log('said', JSON.stringify(await st()));
  console.log('errors', errs.length ? errs.slice(0, 3) : 'none');
  await B.close();
})();
