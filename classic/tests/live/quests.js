//   NODE_PATH=$(npm root -g) node tests/live/quests.js "seeds" "c.k c.k ..." [MAX]     (env CFG: JS against D; SK=1: fire the skills when ready)
// the career's quests (7 Dec 2026): each one picked in turn, on the road (no main screen), run till it's done or failed
// (or MAX s more than its own limit); per quest: done or not, why, how long it took, its figure
const { chromium } = require('playwright');
const SEEDS = (process.argv[2] || '1').split(' ').map(Number), LIST = (process.argv[3] || '0.0 0.1 0.2 0.3').split(' '), MAX = +(process.argv[4] || 150), port = process.env.PORT || 8765;
(async () => {
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const tot = {};
  for (const SEED of SEEDS) {
    const pg = await (await B.newContext({ viewport: { width: 412, height: 868 } })).newPage();
    const errs = []; pg.on('pageerror', e => errs.push(String(e)));
    await pg.addInitScript(sd => { let a = (sd * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; try { localStorage.clear(); } catch (_) {} }, SEED);
    await pg.goto(`http://localhost:${port}/index.html?seed=${SEED}`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
    const r = await pg.evaluate(([LIST, MAX, CFG, SKON, TR]) => {
      window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.TEST.autoStop = false; D.ASKSET.on = false; D.LAB.newsT = 0; D.advance(3); if (CFG) eval(CFG);
      const out = [];
      for (const ck of LIST) {
        const [c, k] = ck.split('.').map(Number), q = D.CHAPS[c][k];
        D.questArm(c, k);
        const lim = (q.t || 60) + MAX; let f = 0, minGap = 1e9, extra = ''; const modes = {};
        for (; f < lim * 30; f++) {
          D.advance(1 / 30);
          if (SKON && (SKON !== '2' || q.k !== 'cam' || (D.QST.camI > 0 && D.QST.camI < 1e8 && D.road.pts[D.QST.camI].s - D.carS(D.car) < 900))) for (let i = 0; i < 5; i++) if (D.skCan(i)) D.skFire(i);   // (SK=2: on a camera quest, only with a camera coming)
          if (D.QST.tc) minGap = Math.min(minGap, Math.round(D.QST.gap));
          if (f % 30 === 0) { const p = D.road.pts[D.car.hint], m = (D.COP.chase ? D.COP.stars + (D.COP.mode || 'on') : '-') + (D.SD.st || '') + (p.hwy > 0.5 ? 'H' : p.dirt > 0.5 ? 'D' : p.sk > 0.5 ? 'S' : 'T'); modes[m] = (modes[m] || 0) + 1; }
          if (D.QST.over) break;
        }
        const L = D.QST.log[D.QST.log.length - 1];
        if (TR && !(D.QST.over && D.QST.over.ok)) extra += ' log ' + JSON.stringify(D.QST.log.slice(-3)) + ' modes ' + JSON.stringify(modes);
        if (q.k === 'time') extra = ' par ' + D.QST.par;
        if (q.k === 'bty') extra = ' minGap ' + minGap;
        out.push(ck + ' ' + q.k + ' ' + (D.QST.over ? (D.QST.over.ok ? 'DONE' : 'FAIL ' + D.QST.over.why) : 'NOT OVER') + ' t=' + (L ? L[4] : '?') + ' fig=' + (D.QST.over ? D.QST.over.fig : '') + extra);
        D.questDriveOn(); D.chaseStop(); D.advance(4);   // (as from the chapter screen: no chase left over)
      }
      return out;
    }, [LIST, MAX, process.env.CFG || '', process.env.SK || '', !!process.env.TR]);
    for (const l of r) { console.log(SEED, l); const k = l.split(' ')[1], key = l.split(' ')[0] + ' ' + k; tot[key] = tot[key] || [0, 0]; tot[key][1]++; if (l.includes('DONE')) tot[key][0]++; }
    if (errs.length) console.log('ERR', errs.slice(0, 3).join(' | '));
    await pg.close();
  }
  console.log('TOTAL', JSON.stringify(tot));
  await B.close();
})();
