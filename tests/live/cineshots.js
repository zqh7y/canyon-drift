//   NODE_PATH=$(npm root -g) node tests/live/cineshots.js OUT [seed] [kinds]   (env W, H, DPR, CLIP=1 frames at 30/s,
//   STYLE=frame|lines|iris|panel|cuts one look only (busted: frame|iris|lines); the files get its name)
// the close-ups (CINE): a chase starting (the first police car), the helicopter coming, a roadblock ahead (with spikes,
// a lone strip), and the busted cutscene (the officers walking up). Stills going in, held and coming out, plus what it did
const { chromium } = require('playwright'), fs = require('fs');
const OUT = process.argv[2] || '/tmp/cine', SEED = +(process.argv[3] || 3), KINDS = (process.argv[4] || 'chase heli block spikes lone bust').split(' ');
const STYLE = process.env.STYLE || '', TAG = STYLE ? '_' + STYLE : '', W = +(process.env.W || 412), H = +(process.env.H || 868), DPR = +(process.env.DPR || 1), CLIP = !!process.env.CLIP, port = process.env.PORT || 8765;
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  for (const K of KINDS) {
    const pg = await (await B.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: DPR })).newPage();
    const errs = []; pg.on('pageerror', e => errs.push(String(e.stack || e)));
    await pg.addInitScript(sd => { let a = (sd * 2654435761) >>> 0;
      Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      try { localStorage.clear(); } catch (_) {} }, SEED);
    await pg.goto(`http://localhost:${port}/index.html?seed=${SEED}`);
    await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
    await pg.evaluate(STYLE => { window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.TEST.autoStop = false; D.TEST.cine = true; D.CINE.force = STYLE; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.advance(12); D.setQ(1); }, STYLE);
    // set it up
    const ok = await pg.evaluate(async K => {
      const D = window.__drift;
      if (K === 'chase') { D.chaseStart(); return true; }
      D.copChase(K === 'heli' ? 3 : K === 'block' ? 3 : 4); D.COP.seen = true; if (K !== 'bust') Object.assign(D.COP, { rbT: -999, spT: -999, backT: -999 }); D.HELI.cool = 999;
      D.advance(9); D.COP.esc = 0;                                      // (the chase's own close-up done)
      if (K === 'heli') { D.HELI.cool = 0; D.heliStart(); return true; }
      if (K === 'bust') return true;
      for (let k = 0; k < 120; k++) { if (!D.COP.chase) D.copChase(4); D.COP.esc = 0; if (D.rbPlace(K === 'lone')) return true; D.advance(0.5); }
      return false;
    }, K);
    if (!ok) { console.log(K, 'could not set up'); await pg.close(); continue; }
    let shots = 0, was = false, f = 0, t = 0, last = '';
    const marks = { in: false, hold: false, out: false };
    for (; t < (K === 'bust' ? 240 : K === 'chase' ? 60 : 40); t += 1 / 30) {
      const st = await pg.evaluate(([K]) => { const D = window.__drift; if (D.COP.chase) { if (K !== 'bust') D.COP.bust = 0; D.COP.esc = 0; }
        if (K === 'bust' && !D.COP.res) D.car.cruiseMul = 0.3;          // (the car slowed right down: the police catch it the usual way)
        D.advance(1 / 30); const C = D.CINE;
        return { on: C.on, kind: C.kind, style: C.style, t: +C.t.toFixed(2), k: +C.k.toFixed(2), z: +D.cam.z.toFixed(2), crew: D.BCREW.length, res: D.COP.res, resT: +D.COP.resT.toFixed(2), v: Math.round(D.car.speed) }; }, [K]);
      if (process.env.DBG && Math.round(t * 30) % 30 === 0) console.log(t.toFixed(1), JSON.stringify(st), await pg.evaluate(() => { const D = window.__drift; return [D.COP.chase, D.COP.cars.map(c => c.state + (c.quit ? "q" : "") + (c.dark ? "d" : "") + Math.round(Math.hypot(c.x - D.car.x, c.y - D.car.y))).join(" ")].join(" "); }));
      const desc = `${st.kind}/${st.style} t${st.t} k${st.k} z${st.z} crew${st.crew} res${st.res}/${st.resT} v${st.v}`;
      if (CLIP && (st.on || was)) await pg.screenshot({ path: `${OUT}/${K}${TAG}_f${String(f++).padStart(4, '0')}.jpg`, quality: 85 });
      if (st.on && (K !== 'bust' || st.kind === 'bust')) {
        const P = st.kind === 'bust' ? { in: 0.3, hold: 1.4, out: 3.1 } : { in: 0.2, hold: 0.85, out: 1.7 };
        for (const m of ['in', 'hold', 'out']) if (!marks[m] && st.t >= P[m]) { marks[m] = true; if (!CLIP) await pg.screenshot({ path: `${OUT}/${K}${TAG}_${m}.png` }); console.log(K, m, desc); shots++; }
        last = desc;
      }
      if (was && !st.on) { console.log(K, 'ended', last); if (K !== 'bust' || /^bust/.test(last)) break; }
      was = st.on;
    }
    if (!shots) console.log(K, 'no close-up in', t.toFixed(1), 's');
    const n = await pg.evaluate(() => JSON.stringify(window.__drift.CINE.n));
    console.log(K, 'count', n, 'errors', errs.length ? errs.slice(0, 2).join('\n') : 'none');
    await pg.close();
  }
  await B.close();
})();
