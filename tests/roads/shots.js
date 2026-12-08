// Stills of the forks and O's: the car put on the road before one (traffic and police off unless TRAF=1), the map
// baked, then stills at points along it (env W, H, DPR; Z: the camera's zoom, <1 to see more; KIND loop|fork|eye|y (fork: either
// kind); N: which one; END: 0 the split F, 1 an eye's rejoin M; AT: "s offsets from the feature's crossing / that end's split,
// comma-separated"; PASS: U (upper) | L (lower) for loops; DIRT=1 only forks on dirt; THRU=1|0 only Y's with your road through a tunnel | not; CLS small|mid|big|long only O's of that size;
// DRIVE=secs: let the AI drive on)
//   NODE_PATH=$(npm root -g) node tests/roads/shots.js SEED OUT
const { chromium } = require('playwright'), fs = require('fs');
const SEED = +(process.argv[2] || 3), OUT = process.argv[3] || '/tmp/roads', W = +(process.env.W || 412), H = +(process.env.H || 868), port = process.env.PORT || 8765;
const KIND = process.env.KIND || 'loop', END = +(process.env.END || 0), DIRT = !!process.env.DIRT, CLS = process.env.CLS || '', N = +(process.env.N || 0), AT = (process.env.AT || '-300,-150,0').split(',').map(Number), PASS = process.env.PASS || 'U', Z = +(process.env.Z || 1);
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
  const J = await pg.evaluate(([kind, n, end, dirt, cls, thru]) => { const D = window.__drift;
    const ok = j => kind === 'loop' ? j.kind === 'loop' && (!cls || j.cls === cls) : j.kind === 'fork' && (kind === 'fork' || j.type === kind) && j.ends.length > end && (!dirt || j.br.pts[5].dirt) && (thru === '' || !!j.tu === (thru === '1'));
    for (let s = 20000; s < 600000; s += 20000) { D.ensureRoadTo(s); const L = D.JN.list.filter(ok); if (L.length > n) { const j = L[n];
      return { s0: j.s0, s1: j.s1, sU: j.sU, sL: j.sL, sF: j.sF, sM: j.sM, type: j.type, cls: j.cls, R: j.R, L: j.L, shape: j.shape, sd: j.sd, sJ: j.ends ? j.ends[end].sJ : null, ro: j.ends ? j.ends[end].ro : 1, tu: j.tu }; } } return null; }, [KIND, N, END, DIRT, CLS, process.env.THRU || '']);
  if (!J) { console.log('none found'); await B.close(); return; }
  console.log('feature', JSON.stringify(J));
  const base = KIND === 'loop' ? (PASS === 'U' ? J.sU : J.sL) : J.sJ, dir = KIND === 'loop' ? 1 : J.ro;   // (offsets run into the split at both ends: at an eye's M, + is back before it)
  for (const o of AT) { const off = o * dir;
    for (let k = 0; k < 40; k++) await pg.evaluate(([s, z]) => { const D = window.__drift; D.place(s, 0, 0); D.cam.z = z; D.advance(0.25); }, [base + off, Z]);   // (held there: the AI would drive off)
    await pg.evaluate(([s, z]) => { const D = window.__drift; D.place(s, 0, 0); D.cam.z = z; D.advance(1 / 60); }, [base + off, Z]);
    const f = `${OUT}/${KIND}${N}${KIND === 'loop' ? '_' + PASS : '_e' + END}${o}.png`; await pg.screenshot({ path: f }); console.log('shot', f);
  }
  if (process.env.DRIVE) {
    await pg.evaluate(s => { const D = window.__drift; D.TEST.noAI = false; D.place(s, 0, 200); }, base - 700);
    const n = +process.env.DRIVE * 4;
    for (let k = 0; k < n; k++) { await pg.evaluate(() => window.__drift.advance(0.25)); if (k % 2 === 0) { const f = `${OUT}/${KIND}${N}_drive${String(k).padStart(3, '0')}.png`; await pg.screenshot({ path: f }); } }
    console.log('drive frames', n / 2);
  }
  console.log('errors', errs.length ? errs.slice(0, 5).join(' | ') : 'none');
  await B.close();
})();
