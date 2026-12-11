// Runs the game's own road + car + driver code in Node (no rendering) for fast tuning.
// usage: node harness.js <index.html> <seed> <seconds> [jsonOut] [overridesJS]
const fs = require('fs');
const [,, page, seedS, secsS, out, over] = process.argv;
const html = fs.readFileSync(page, 'utf8');
let src = html.match(/<script>([\s\S]*)<\/script>/)[1];
src = src.replace(/requestAnimationFrame\(frame\);\s*start\(\)\.catch[\s\S]*$/, '');   // drops the IIFE's tail too: closed again below
const stubFns = ['manageChunks', 'updateNature', 'blowLeaves', 'emitEffects', 'updateParticles', 'updateAmbience', 'updateCamera', 'shakeTreesNear', 'dropLeaves', 'emitDust', 'emitSpark'];
src += '\n' + stubFns.map(n => `function ${n}(){}`).join('\n');
src += `\nfunction forChunksInRect(){}\n`;
src += `\nglobalThis.SH = typeof SOLID_HIT !== 'undefined' ? SOLID_HIT : null; globalThis.CR_ = typeof CROSS !== 'undefined' ? CROSS : null; globalThis.IS_ = road;\nglobalThis.X = { roadAt, padHalfWidth, playerRoad, offScreen, SOLID_HIT: typeof SOLID_HIT !== 'undefined' ? SOLID_HIT : null };
globalThis.H = { COP, DIRT, ALWAYS, geneSet, PRO, GENES, LAB, car, road, update, STATS, TGT, CTL, PH, PCTL, AI, AI_K, DRIFT, ORBIT, TRAF, DODGE, AVOID, roadInfo, ensureRoad, rStartRoad, TEST, DBG, START_BACK, DS, get T(){return T;}, padAt };\n})();\n`;
const dummy = new Proxy(function () {}, { get: (t, k) => (k === 'canvas' ? dummyCanvas : k === Symbol.toPrimitive ? () => 0 : dummy), apply: () => dummy, set: () => true });
const dummyCanvas = { width: 1, height: 1, style: {}, getContext: () => dummy, addEventListener() {}, setPointerCapture() {}, getBoundingClientRect: () => ({ left: 0, top: 0, width: 1, height: 1 }) };
globalThis.document = { getElementById: () => dummyCanvas, createElement: () => ({ ...dummyCanvas, style: {}, getContext: () => dummy, appendChild() {} }), addEventListener() {}, body: { appendChild() {} }, hidden: false };
globalThis.window = globalThis; globalThis.addEventListener = () => {};
globalThis.location = { search: '?seed=' + seedS };
globalThis.innerWidth = 390; globalThis.innerHeight = 844; globalThis.devicePixelRatio = 1;
globalThis.Image = class { set src(v) {} };
globalThis.requestAnimationFrame = () => {};
{ let a = (+seedS * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
new Function(src)();
const { car, road, update, STATS, TGT, CTL, AI, TEST, DBG } = H;
if (over) new Function('H', over)(H);
H.ensureRoad(-4000); H.rStartRoad();
const i0 = Math.round(H.START_BACK / H.DS), p0 = road.pts[i0];
car.x = p0.x; car.y = p0.y; car.a = 0; car.hint = i0;
TEST.dbg = !!out;
const secs = +secsS, dt = 1 / (+process.env.FPS || 60);
for (const k in STATS) STATS[k] = 0;
let lastDonut = -99, lastHold = false, lastDir = 1, lastHoldChange = 0; const hitInfo = [];
const hitsAt = [], trace = [], Q = { t: 0, err: 0, on: 0, spin: 0, over: 0 };

const A = { tr: { t: 0, offroad: 0, wrong: 0, stuck: 0, spin: 0, wobble: 0, popIn: 0, popOut: 0, edge: 0, tightPass: 0 }, cop: { t: 0, offroad: 0, wrong: 0, stuck: 0, spin: 0, popIn: 0, popOut: 0, ram: 0, linger: 0, reach: [], unreached: 0 }, ev: [] };
const prev = new Map(), seenTr = new Set(), copSeen = new Map();
const VIEW = 440, VH = 782;
const inView = (x, y, m) => { const cx = car.x + car.vx * 0.2, cy = car.y + car.vy * 0.2 - 250; return Math.abs(x - cx) < VIEW + (m || 0) && Math.abs(y - cy) < VH + (m || 0); };
const note = (k, o) => { if (A.ev.length < 400) A.ev.push([k, +H.T.toFixed(1), o]); };
let carHits0 = 0, copHitT = -9;
for (let n = 0; n < secs / dt; n++) {
  H.ensureRoad(car.y - 2400);
  const liveBefore = new Set(H.TRAF.cars.filter(c => c.live));
  const copsBefore = new Set(H.COP.cars);
  const ch0 = STATS.carHits;
  update(dt);
  const ri = H.roadInfo(car.x, car.y, car.hint), sP = ri.p.s;
  // traffic
  for (const tc of H.TRAF.cars) {
    if (!tc.live) { if (liveBefore.has(tc) && inView(tc.x, tc.y, -20)) { A.tr.popOut++; note('trPopOut', [Math.round(tc.s - sP), Math.round(tc.lat)]); } prev.delete(tc); continue; }
    if (!liveBefore.has(tc) && inView(tc.x, tc.y, 30)) { A.tr.popIn++; note('trPopIn', [Math.round(tc.s - sP), Math.round(tc.lat), tc.state]); }
    A.tr.t += dt;
    const r = X.roadAt(tc.s), inLot = X.padHalfWidth(tc.s) > 0, driving = tc.state === 'drive';
    if (!inLot && Math.abs(tc.lat) > r.hw + 4 && driving) { A.tr.offroad += dt; if (Math.random() < 0.02) note('trOff', [Math.round(tc.s - sP), Math.round(tc.lat), Math.round(r.hw), tc.hitT > 0]); }
    if (!inLot && driving && Math.abs(tc.lat) > r.hw - tc.W / 2 + 3) A.tr.edge += dt;
    const he = Math.abs(((tc.a - (r.a + (tc.dir < 0 ? Math.PI : 0))) % (2 * Math.PI) + 3 * Math.PI) % (2 * Math.PI) - Math.PI);
    if (driving && !inLot && tc.v > 20 && he > 0.9) { A.tr.wrong += dt; if (Math.random() < 0.02) note('trWrong', [Math.round(tc.s - sP), +he.toFixed(2), tc.hitT > 0]); }
    const pv = prev.get(tc);
    if (pv) {
      const yr = Math.abs(((tc.a - pv.a) % (2 * Math.PI) + 3 * Math.PI) % (2 * Math.PI) - Math.PI) / dt;
      if (yr > 1.8 && !(tc.hitT > 0)) { A.tr.spin += dt; if (Math.random() < 0.05) note('trSpin', [Math.round(tc.s - sP), +yr.toFixed(1), Math.round(tc.v), tc.state]); }
      if (Math.sign(tc.steer) !== Math.sign(pv.steer) && Math.abs(tc.steer - pv.steer) > 0.06) A.tr.wobble++;
    }
    prev.set(tc, { a: tc.a, steer: tc.steer });
    if (driving && tc.v < 2 && !(tc.hitT > 0) && !inLot) {
      let why = false;
      for (const o of H.TRAF.cars.concat(H.COP.cars)) { if (o === tc || !o.live) continue; const d = (o.s - tc.s) * tc.dir; if (d > 0 && d < 220 && Math.abs(o.lat - tc.lat) < (o.W + tc.W) / 2 + 6) why = true; }
      const dP = (sP - tc.s) * tc.dir; if (dP > -40 && dP < 320 && Math.abs(ri.lat - tc.lat) < 60) why = true;
      if (!why) { A.tr.stuck += dt; if (Math.random() < 0.01) note('trStuck', [Math.round(tc.s - sP), Math.round(tc.lat), tc.blockT ? +tc.blockT.toFixed(1) : 0]); }
    }
  }
  // two cars passing each other too close (oncoming, side by side)
  { const L = H.TRAF.cars.filter(c => c.live && c.state === 'drive');
    for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) { const a = L[i], b = L[j]; if (a.dir === b.dir) continue; if (Math.abs(a.s - b.s) < (a.L + b.L) / 2 && Math.abs(a.lat - b.lat) < (a.W + b.W) / 2 + 3) A.tr.tightPass += dt; } }
  // police
  for (const c of H.COP.cars) {
    if (!copsBefore.has(c)) { copSeen.set(c, { born: H.T, reached: false, quitT: null, visQ: 0 }); if (inView(c.x, c.y, 30)) { A.cop.popIn++; note('copPopIn', [c.state, Math.round(c.s - sP)]); } }
    const st = copSeen.get(c) || {};
    A.cop.t += dt;
    const r = X.roadAt(c.s), inLot = X.padHalfWidth(c.s) > 0;
    if ((c.state === 'chase' || c.state === 'oncoming') && !inLot && Math.abs(c.lat) > r.hw + 4) { A.cop.offroad += dt; if (Math.random() < 0.03) note('copOff', [c.state, Math.round(c.lat), Math.round(r.hw), c.quit]); }
    if (c.state === 'chase' && !c.quit && c.v > 30) { const he = Math.abs(((c.a - r.a) % (2 * Math.PI) + 3 * Math.PI) % (2 * Math.PI) - Math.PI); if (he > 0.9) { A.cop.wrong += dt; if (Math.random() < 0.03) note('copWrong', [+he.toFixed(2), Math.round(c.v)]); } }
    const pv = prev.get(c);
    if (pv && c.state !== 'turn') { const yr = Math.abs(((c.a - pv.a) % (2 * Math.PI) + 3 * Math.PI) % (2 * Math.PI) - Math.PI) / dt; if (yr > 2.5) { A.cop.spin += dt; if (Math.random() < 0.05) note('copSpin', [c.state, +yr.toFixed(1), Math.round(c.v)]); } }
    prev.set(c, { a: c.a, steer: c.steer });
    const d = Math.hypot(c.x - car.x, c.y - car.y);
    if (c.state === 'chase' && !c.quit && c.v < 3 && d > 320 && !(H.COP.pullT > 0)) { A.cop.stuck += dt; if (Math.random() < 0.02) note('copStuck', [Math.round(c.s - sP), Math.round(c.lat), Math.round(d)]); }
    if (!st.reached && d < 300 && c.state === 'chase') { st.reached = true; A.cop.reach.push(+(H.T - st.born).toFixed(1)); }
    if (c.quit) { if (st.quitT == null) st.quitT = H.T; if (inView(c.x, c.y, 0) && H.T - st.quitT > 4) A.cop.linger += dt; }
  }
  for (const c of copsBefore) if (!H.COP.cars.includes(c)) { const st = copSeen.get(c) || {}; if (inView(c.x, c.y, -20)) { A.cop.popOut++; note('copPopOut', [c.state, c.quit, Math.round(c.s - sP)]); } if (!st.reached && c.state !== 'parked') A.cop.unreached++; }
  if (STATS.carHits > ch0) { for (const c of H.COP.cars) if (Math.hypot(c.x - car.x, c.y - car.y) < 90) { A.cop.ram++; break; } }
}
const m = STATS.t / 60;
const res = { seed: +seedS, hits: +(STATS.hits / m).toFixed(2), big: +(STATS.big / m).toFixed(2), drift: Math.round(100 * STATS.driftT / STATS.t), angle: Math.round(57.3 * STATS.angSum / Math.max(0.01, STATS.driftT)), speed: Math.round(STATS.dist / STATS.t), links: +(STATS.links / m).toFixed(1), wall: +(100 * STATS.wallT / STATS.t).toFixed(1), serr: Math.round(57.3 * Q.err / Math.max(0.01, Q.t)), onT: Math.round(100 * Q.on / Math.max(0.01, Q.t)), over: +(100 * Q.over / STATS.t).toFixed(1), spun: +(100 * Q.spin / STATS.t).toFixed(1), car: +(STATS.carHits / m).toFixed(2), carBig: +(STATS.carBig / m).toFixed(2), pass: +(STATS.passes / m).toFixed(1), slow: +(100 * STATS.slowT / STATS.t).toFixed(1) };
if (hitsAt.length) res.hitsAt = hitsAt.slice(0, 8);
if (process.env.HITINFO) for (const h of hitInfo) console.log('HIT', seedS, JSON.stringify(h));
if (process.env.TSTAT && globalThis.TS) { const TS = globalThis.TS; res.laneErr = +(TS.err / TS.n).toFixed(2); res.laneErrMax = +TS.errMax.toFixed(1); res.steerFlips = TS.steerFlip; res.samples = TS.n; }
res.cop = H.COP.stats; res.audit = A; res.bumps = X.SOLID_HIT; if (globalThis.OV) res.ov = globalThis.OV; if (globalThis.PK) res.pk = globalThis.PK; if (globalThis.SLOW) res.slow = globalThis.SLOW; res.hitby = globalThis.HITBY || {}; if (globalThis.CRN) res.crn = globalThis.CRN; res.jumps = [STATS.jumps || 0, STATS.clean || 0, +(STATS.airT || 0).toFixed(1)]; if (globalThis.SH) res.bumps = globalThis.SH; res.chases = (globalThis.CH || { list: [] }).list; console.log(JSON.stringify(res));
if (out) {
  const rd = []; for (let i = 0; i < road.fin; i += 2) { const p = road.pts[i]; if (p.s < -1e8) continue; rd.push([+p.x.toFixed(1), +p.y.toFixed(1), +p.nx.toFixed(4), +p.ny.toFixed(4), +p.wl.toFixed(1), +p.wr.toFixed(1), +(p.ks || 0).toFixed(5), +p.hw.toFixed(1)]); }
  fs.writeFileSync(out, JSON.stringify({ dbg: DBG, trace, road: rd, hitsAt }));
}
