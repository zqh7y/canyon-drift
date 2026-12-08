// A clip through a fork or an O: the car put FROM px before it (traffic on, police off), the AI driving, a JPEG every
// 1/FPS s for SECS s (env W, H, DPR, FPS, KIND fork|eye|y|loop (fork: either kind), CLS small|mid|big|long: an O of that size, THRU=1|0 a Y with your road through a tunnel | not,
// N: which one, FROM, PASS U|L for an O: which pass it starts
// before; CFG: JS against D). Then: ffmpeg -framerate 30 -i OUT/f%04d.jpg -pix_fmt yuv420p OUT.mp4
//   NODE_PATH=$(npm root -g) node tests/roads/clip.js SEED OUT SECS
const { chromium } = require('playwright'), fs = require('fs');
const SEED = +(process.argv[2] || 3), OUT = process.argv[3] || '/tmp/roadclip', SECS = +(process.argv[4] || 10), port = process.env.PORT || 8765;
const W = +(process.env.W || 412), H = +(process.env.H || 868), FPS = +(process.env.FPS || 30), KIND = process.env.KIND || 'fork', N = +(process.env.N || 0), FROM = +(process.env.FROM || 700);
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const B = await chromium.launch({ args: ['--use-gl=swiftshader'] });
  const pg = await (await B.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: +(process.env.DPR || 1) })).newPage();
  const errs = []; pg.on('pageerror', e => errs.push(String(e)));
  await pg.addInitScript(sd => { let a = (sd * 2654435761) >>> 0;
    Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    try { localStorage.clear(); } catch (_) {} }, SEED);
  await pg.goto(`http://localhost:${port}/index.html?seed=${SEED}`);
  await pg.waitForFunction(() => window.__drift && window.__drift.ready, null, { timeout: 60000 });
  await pg.evaluate(() => { window.requestAnimationFrame = () => 0; const D = window.__drift; D.TEST.noTier = true; D.TEST.autoStop = false; D.ASKSET.on = false; D.LAB.newsT = 0; D.LAB.cloudNews = false; D.advance(2); D.COP.off = true; });
  if (process.env.CFG) await pg.evaluate(c => { const D = window.__drift; eval(c); }, process.env.CFG);
  const s0 = await pg.evaluate(([kind, n, from, pass, cls, thru]) => {
    const D = window.__drift; D.ensureRoadTo(200000);
    const J = D.JN.list.filter(j => kind === 'loop' ? j.kind === 'loop' && (!cls || j.cls === cls) : j.kind === 'fork' && (kind === 'fork' || j.type === kind) && (thru === '' || !!j.tu === (thru === '1')))[n]; if (!J) return null;
    const s = (kind === 'loop' ? (pass === 'U' ? J.sU : J.sL) : J.sF) - from;
    D.place(s, 0, 220); for (let k = 0; k < 20; k++) { D.place(s, 0, 220); D.advance(0.2); }   // (the ground baked, traffic about)
    D.place(s, 0, 240); D.STUCK.me.s = null; D.STUCK.me.t = 0; D.car.jnLost = 0; return s;   // (the stuck clock from now: the warm-up held it still)
  }, [KIND, N, FROM, process.env.PASS || 'L', process.env.CLS || '', process.env.THRU || '']);
  if (s0 === null) { console.log('none'); await B.close(); return; }
  for (let f = 0; f < SECS * FPS; f++) {
    await pg.evaluate(dt => window.__drift.advance(dt), 1 / FPS);
    await pg.screenshot({ path: `${OUT}/f${String(f).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 88 });
  }
  console.log('frames', SECS * FPS, 'errors', errs.length ? errs.slice(0, 3).join(' | ') : 'none');
  await B.close();
})();
