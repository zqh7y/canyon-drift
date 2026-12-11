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
src += `\nglobalThis.H = { AI_K, padAt, AI, avgK, ALWAYS, DIRT, geneSet, PRO, GENES, LAB, car, road, update, STATS, TGT, CTL, PH, PCTL, AI, AI_K, DRIFT, ORBIT, TRAF, DODGE, AVOID, roadInfo, ensureRoad, rStartRoad, TEST, DBG, START_BACK, DS, get T(){return T;}, padAt };\n})();\n`;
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
for (let n = 0; n < secs / dt; n++) {
  H.ensureRoad(car.y - 2400);
  const h0 = STATS.hits, orb0 = !!car.orbit, c0 = STATS.carHits;
  const riPre = H.roadInfo(car.x, car.y, car.hint), sPre = riPre.p.s, latPre = riPre.lat;
  const snap = H.TRAF.cars.filter(c => c.live).map(c => ({ ds: Math.round(c.s - sPre), lat: Math.round(c.lat), v: Math.round(c.v), dir: c.dir, st: c.state, W: Math.round(c.W) })).filter(o => Math.abs(o.ds) < 160);
  const dpre = H.DODGE.on ? [Math.round(H.DODGE.lo), Math.round(H.DODGE.hi), +H.DODGE.tIn.toFixed(2), Math.round(Math.min(999, H.DODGE.vCap))] : null;
  const ppre = [Math.round(car.speed), Math.round(latPre), Math.round(car.slip * 57.3), Math.round(TGT.slip * 57.3), car.hold ? car.dir : 0, !!car.orbit];
  const pre = [car.hold ? car.dir : 0, +(car.slip * 57.3).toFixed(0), +(TGT.slip * 57.3).toFixed(0), Math.round(car.speed), Math.round(TGT.v), +TGT.lat.toFixed(0), +TGT.latV.toFixed(0)];
  const hb = STATS.hits; update(dt); globalThis.DS2 = globalThis.DS2 || { t: 0, td: 0, hd: 0, side: 0, sideD: 0 }; { const D = globalThis.DS2, onD = (car.dirt || 0) > 0.5, onH = ((road.pts[car.hint] || {}).hb || 0) > 0.5; if (onH) { D.th = (D.th || 0) + dt; if (STATS.hits > hb) D.hh = (D.hh || 0) + 1; } D.t += dt; if (onD) { D.td += dt; if (Math.abs(car.slip) > 0.2 && car.speed > 110) D.sideD += dt; if (STATS.hits > hb) D.hd++; } const sp = Math.abs(car.slip) > 1.25 && car.speed > 60; if (sp) { if (onD) D.spinD = (D.spinD || 0) + dt; else D.spinA = (D.spinA || 0) + dt; } const big = Math.abs(car.slip) > 2.0 && car.speed > 40; if (big && !D.inBig) { D.inBig = true; if (onD) D.bigD = (D.bigD || 0) + 1; else D.bigA = (D.bigA || 0) + 1; } if (!big) D.inBig = false; }
  { globalThis.SQ = globalThis.SQ || { st: [0, 0, 0, 0], bd: [0, 0, 0, 0] };
    const k = Math.abs(H.avgK(car.hint - 4, car.hint + 8)), b = k < 0.0008 ? SQ.st : SQ.bd;
    if (car.speed > 110 && !H.padAt(car.x, car.y, 60)) { b[0] += dt; if (car.hold) b[1] += dt; if (Math.abs(car.slip) > 0.2) b[2] += dt; b[3] += Math.abs(car.slip) * dt; } }
  if (process.env.TSTAT && n % 3 === 0) {
    for (const c of H.TRAF.cars) if (c.live && c.state === 'drive' && !c.trans && c.v > 60) {
      globalThis.TS = globalThis.TS || { n: 0, err: 0, errMax: 0, steerFlip: 0, last: new Map(), yawErr: 0 };
      const TS = globalThis.TS, e = Math.abs(c.lat - c.goal);
      TS.n++; TS.err += e; TS.errMax = Math.max(TS.errMax, e);
      const l = TS.last.get(c) || 0; if (Math.sign(c.steer) !== Math.sign(l) && Math.abs(c.steer - l) > 0.05) TS.steerFlip++; TS.last.set(c, c.steer);
    }
  }
  if (process.env.TLOG && n % (+process.env.TLOGN || 30) === 0 && H.T >= (+process.env.TFROM || 0) && H.T <= (+process.env.TTO || 1e9)) {
    const ps = H.PS || null;
    const near = H.TRAF.cars.filter(c => c.live).map(c => { const ri = H.roadInfo(car.x, car.y, car.hint); const sP = ri.p.s; return [Math.round(c.s - sP), Math.round(c.lat), Math.round(c.v), c.dir, c.state[0], Math.round(c.L)]; }).filter(a => Math.abs(a[0]) < 900).sort((a, b) => a[0] - b[0]);
    const ri = H.roadInfo(car.x, car.y, car.hint);
    const pd0 = H.road.pads.find(pd => Math.abs(pd.s - ri.p.s) < 600); console.log('T', H.T.toFixed(2), 'pad', pd0 ? Math.round(ri.p.s - pd0.s) : '-', 'padCars', pd0 ? JSON.stringify(H.TRAF.cars.filter(c => c.live && Math.abs(c.s - pd0.s) < 400).map(c => [Math.round(c.s - pd0.s), Math.round(c.lat), c.state])) : '-', 'v', Math.round(car.speed), 'tv', Math.round(TGT.v), 'lat', ri.lat.toFixed(0), 'slip', (car.slip * 57.3).toFixed(0), 'dodge', H.DODGE.on ? [H.DODGE.lo.toFixed(0), H.DODGE.hi.toFixed(0), H.DODGE.tIn.toFixed(2), Math.round(Math.min(H.DODGE.vCap, 999))].join('/') : '-', 'orbit', !!car.orbit, JSON.stringify(near));
  }
  if (orb0 && !car.orbit) lastDonut = H.T;
  if (process.env.CARINFO && STATS.carHits > c0) console.log('CARHIT', seedS, H.T.toFixed(1), 'me[v,lat,slip,tslip,hold,orbit]', JSON.stringify(ppre), 'dodge', JSON.stringify(dpre), 'cars', JSON.stringify(snap));
  if (STATS.hits > h0) { hitsAt.push(+H.T.toFixed(2)); hitInfo.push([+H.T.toFixed(1), ...pre, +(H.T - lastDonut).toFixed(1), +(H.T - lastHoldChange).toFixed(2)]); }
  if (car.hold !== lastHold || car.dir !== lastDir) { lastHold = car.hold; lastDir = car.dir; lastHoldChange = H.T; }
  if (car.hold && Math.abs(TGT.slip) > 0.2 && car.speed > 90) { Q.t += dt; Q.err += Math.abs(car.slip - TGT.slip) * dt; if (Math.sign(car.slip) === Math.sign(TGT.slip) && Math.abs(car.slip) > 0.6 * Math.abs(TGT.slip)) Q.on += dt; }
  if (Math.abs(car.slip) > 1.25 && car.speed > 60) Q.spin += dt;
  if (Math.abs(car.slip) > Math.abs(TGT.slip) + 0.3 && car.speed > 60) Q.over += dt;
  if (out && n % 2 === 0) trace.push([+car.x.toFixed(1), +car.y.toFixed(1), car.hold ? car.dir : 0, Math.round(car.speed), +car.a.toFixed(3)]);
}
const m = STATS.t / 60;
const res = { seed: +seedS, hits: +(STATS.hits / m).toFixed(2), big: +(STATS.big / m).toFixed(2), drift: Math.round(100 * STATS.driftT / STATS.t), angle: Math.round(57.3 * STATS.angSum / Math.max(0.01, STATS.driftT)), speed: Math.round(STATS.dist / STATS.t), links: +(STATS.links / m).toFixed(1), wall: +(100 * STATS.wallT / STATS.t).toFixed(1), serr: Math.round(57.3 * Q.err / Math.max(0.01, Q.t)), onT: Math.round(100 * Q.on / Math.max(0.01, Q.t)), over: +(100 * Q.over / STATS.t).toFixed(1), spun: +(100 * Q.spin / STATS.t).toFixed(1), car: +(STATS.carHits / m).toFixed(2), carBig: +(STATS.carBig / m).toFixed(2), pass: +(STATS.passes / m).toFixed(1), slow: +(100 * STATS.slowT / STATS.t).toFixed(1) };
if (hitsAt.length) res.hitsAt = hitsAt.slice(0, 8);
if (process.env.HITINFO) for (const h of hitInfo) console.log('HIT', seedS, JSON.stringify(h));
if (process.env.TSTAT && globalThis.TS) { const TS = globalThis.TS; res.laneErr = +(TS.err / TS.n).toFixed(2); res.laneErrMax = +TS.errMax.toFixed(1); res.steerFlips = TS.steerFlip; res.samples = TS.n; }
if (globalThis.SQ) { const f = b => ({ t: +b[0].toFixed(0), hold: +(100 * b[1] / b[0]).toFixed(1), side: +(100 * b[2] / b[0]).toFixed(1), slipDeg: +(57.3 * b[3] / b[0]).toFixed(1) }); res.straights = f(SQ.st); res.bends = f(SQ.bd); } { const P = road.pts, rs = []; let a = null; for (let i = 0; i < road.fin; i++) { const d = (P[i].dirt || 0) > 0.5; if (d && a === null) a = P[i].s; if (!d && a !== null) { rs.push([Math.round(a), Math.round(P[i].s)]); a = null; } } res.dirtRanges = rs.slice(0, 6); { const hs = []; let b = null; for (let i = 0; i < road.fin; i++) { const d = (P[i].hb || 0) > 0.5; if (d && b === null) b = P[i].s; if (!d && b !== null) { hs.push([Math.round(b), Math.round(P[i].s)]); b = null; } } if (b !== null) hs.push([Math.round(b), 'open']); res.harbRanges = hs.slice(0, 4); } res.dirt = globalThis.DS2; }
console.log(JSON.stringify(res));
if (out) {
  const rd = []; for (let i = 0; i < road.fin; i += 2) { const p = road.pts[i]; if (p.s < -1e8) continue; rd.push([+p.x.toFixed(1), +p.y.toFixed(1), +p.nx.toFixed(4), +p.ny.toFixed(4), +p.wl.toFixed(1), +p.wr.toFixed(1), +(p.ks || 0).toFixed(5), +p.hw.toFixed(1)]); }
  fs.writeFileSync(out, JSON.stringify({ dbg: DBG, trace, road: rd, hitsAt }));
}
