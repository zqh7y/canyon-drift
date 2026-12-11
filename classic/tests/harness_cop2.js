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
src += `\nglobalThis.SH = typeof SOLID_HIT !== 'undefined' ? SOLID_HIT : null; globalThis.CR_ = typeof CROSS !== 'undefined' ? CROSS : null; globalThis.IS_ = road;\nglobalThis.H = { COP, DIRT, ALWAYS, geneSet, PRO, GENES, LAB, car, road, update, STATS, TGT, CTL, PH, PCTL, AI, AI_K, DRIFT, ORBIT, TRAF, DODGE, AVOID, roadInfo, ensureRoad, rStartRoad, TEST, DBG, START_BACK, DS, get T(){return T;}, padAt };\n})();\n`;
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
  update(dt);
  { const pt = road.pts[car.hint], kd = [0, 2, 1][((pt && pt.stage || 1) - 1) % 3];
    globalThis.PK = globalThis.PK || { t: [0, 0, 0, 0], hits: [0, 0, 0, 0], drift: [0, 0, 0, 0], v: [0, 0, 0, 0], car: [0, 0, 0, 0] };
    const PK = globalThis.PK; PK.t[kd] += dt; PK.v[kd] += car.speed * dt; if (Math.abs(car.slip) > 0.2 && car.speed > 110) PK.drift[kd] += dt;
    if (STATS.hits > h0) { PK.hits[kd]++; if (process.env.FEATHIT) { const js = H.road.jumps.map(j => Math.round(pt.s - j.s)).filter(d => Math.abs(d) < 1200); console.log('FEATHIT', seedS, kd, H.T.toFixed(1), pt && pt.feat, Math.round(car.speed), (pt && pt.k || 0).toFixed(4), 'air', !!car.air, 'slip', car.slip.toFixed(2), 'w', car.w.toFixed(2), 'dJump', JSON.stringify(js), 'hold', car.hold); } } if (STATS.carHits > c0) PK.car[kd]++; }
  if (globalThis.CR_) { globalThis.CRN = globalThis.CRN || { max: 0, frames: 0, isects: 0 }; globalThis.CRN.max = Math.max(globalThis.CRN.max, globalThis.CR_.cars.length); if (globalThis.CR_.cars.length) globalThis.CRN.frames++; globalThis.CRN.isects = Math.max(globalThis.CRN.isects, globalThis.IS_.isects.length); }
  { const pt = road.pts[car.hint];
    if (pt && pt.city > 0.5) { const S = (globalThis.SLOW = globalThis.SLOW || { t: 0, stop: 0, capLow: 0, tgtLow: 0, nearCars: 0, nCars: 0 });
      S.t += dt; if (car.speed < 40) S.stop += dt; if (H.DODGE.on && H.DODGE.vCap < 150) S.capLow += dt; if (H.TGT.v < 150) S.tgtLow += dt;
      S.nCars += H.TRAF.cars.filter(c => c.live).length * dt; S.tgt = (S.tgt || 0) + Math.min(H.TGT.v, 600) * dt; S.v = (S.v || 0) + car.speed * dt; S.slip = (S.slip || 0) + Math.abs(car.slip) * dt; S.cops = (S.cops || 0) + (H.COP.chase ? dt : 0); S.cm = (S.cm || 0) + car.cruiseMul * dt; const b = car.speed < 100 ? 0 : car.speed < 200 ? 1 : car.speed < 300 ? 2 : 3; (S.hist = S.hist || [0,0,0,0])[b] += dt; } }
  if (process.env.STUCKLOG && car.speed < 5 && n % 60 === 0) { const ri = H.roadInfo(car.x, car.y, car.hint), sP = ri.p.s;
    const near = H.TRAF.cars.filter(c => c.live && Math.abs(c.s - sP) < 300).map(c => ['T', Math.round(c.s - sP), Math.round(c.lat), Math.round(c.v), c.dir, c.state[0], c.hitT > 0 ? 'hit' : '', c.blockT ? +c.blockT.toFixed(1) : 0]);
    const cr = (globalThis.CR_ ? globalThis.CR_.cars : []).filter(c => Math.hypot(c.x - car.x, c.y - car.y) < 300).map(c => ['X', Math.round(c.u), Math.round(c.v), c.plan ? Math.round(c.plan.s - sP) : null, c.plan ? Math.round(c.plan.lat) : null]);
    console.log('STUCK', H.T.toFixed(1), 'lat', Math.round(ri.lat), 'hw', Math.round(ri.p.hw), 'dodge', H.DODGE.on, Math.round(Math.min(999, H.DODGE.vCap)), Math.round(Math.max(-999, H.DODGE.lo)), Math.round(Math.min(999, H.DODGE.hi)), 'tgt', Math.round(H.TGT.v), 'hold', car.hold, 'orbit', !!car.orbit, 'pull', +H.COP.pullT.toFixed(1), 'city', ri.p.city, JSON.stringify(near), JSON.stringify(cr)); }
  if (process.env.OVL) {
    const L = H.TRAF.cars.filter(c => c.live).concat(H.COP.cars);
    globalThis.OV = globalThis.OV || { frames: 0, hits: 0, max: 0, cc: 0, ct: 0, tt: 0, deep: 0 };
    const OV = globalThis.OV; OV.frames++;
    for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) {
      const A = L[i], B = L[j], dx = B.x - A.x, dy = B.y - A.y;
      if (dx * dx + dy * dy > ((A.L + B.L) / 2 + 4) ** 2) continue;
      const af = [Math.sin(A.a), -Math.cos(A.a)], bf = [Math.sin(B.a), -Math.cos(B.a)];
      const ax = [af, [-af[1], af[0]], bf, [-bf[1], bf[0]]]; let pen = 1e9;
      for (const [ux, uy] of ax) {
        const ra = A.L / 2 * Math.abs(af[0] * ux + af[1] * uy) + A.W / 2 * Math.abs(-af[1] * ux + af[0] * uy);
        const rb = B.L / 2 * Math.abs(bf[0] * ux + bf[1] * uy) + B.W / 2 * Math.abs(-bf[1] * ux + bf[0] * uy);
        pen = Math.min(pen, ra + rb - Math.abs(dx * ux + dy * uy));
      }
      if (pen > 1.5) { OV.hits++; OV.max = Math.max(OV.max, pen); if (pen > 6) OV.deep++; if (A.cop && B.cop) OV.cc++; else if (A.cop || B.cop) OV.ct++; else OV.tt++; }
    }
  }
  { const C = H.COP; globalThis.CH = globalThis.CH || { on: false, list: [], cur: null };
    const CH = globalThis.CH;
    if (C.chase && !CH.on) { CH.on = true; CH.cur = { t0: +H.T.toFixed(1), stars: 0, sightT: 0, nearT: 0, units: 0, spd: 0, n: 0 }; }
    if (CH.on) { const c = CH.cur; c.stars = Math.max(c.stars, C.stars); if (C.sightNow) c.sightT += dt; c.units = Math.max(c.units, C.cars.filter(x => !x.quit).length); c.spd += car.speed; c.n++; }
    if (process.env.CLOG && H.T >= +process.env.CFROM && H.T <= +process.env.CTO && n % 15 === 0) {
      const ri = H.roadInfo(car.x, car.y, car.hint);
      console.log('T', H.T.toFixed(2), 'chase', C.chase, 'st', C.stars, 'esc', C.esc.toFixed(2), 'bust', C.bust.toFixed(2), 'sight', C.sightNow, 'seen', C.seen, 'v', Math.round(car.speed), 'cars', JSON.stringify(C.cars.map(c => [c.state, Math.round(ri.p.s - c.s), Math.round(Math.hypot(c.x - car.x, c.y - car.y)), Math.round(c.v), c.dark ? 'D' : '', c.quit || '', process.env.CX ? [Math.round(c.x), Math.round(c.y), +c.a.toFixed(2), Math.round(c.lat), Math.round(c.goal), Math.round(c.s), +c.steer.toFixed(2)] : 0])), process.env.CX ? ['me', Math.round(car.x), Math.round(car.y), Math.round(ri.lat), !!car.orbit, Math.round(ri.p.s)] : '');
    }
    if (!C.chase && CH.on) { CH.on = false; const c = CH.cur; CH.list.push([c.t0, +(H.T - c.t0).toFixed(1), c.stars, C.res, Math.round(c.sightT), c.units, Math.round(c.spd / c.n)]); }
  }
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
res.cop = H.COP.stats; if (globalThis.OV) res.ov = globalThis.OV; if (globalThis.PK) res.pk = globalThis.PK; if (globalThis.SLOW) res.slow = globalThis.SLOW; res.hitby = globalThis.HITBY || {}; if (globalThis.CRN) res.crn = globalThis.CRN; res.jumps = [STATS.jumps || 0, STATS.clean || 0, +(STATS.airT || 0).toFixed(1)]; if (globalThis.SH) res.bumps = globalThis.SH; res.chases = (globalThis.CH || { list: [] }).list; console.log(JSON.stringify(res));
if (out) {
  const rd = []; for (let i = 0; i < road.fin; i += 2) { const p = road.pts[i]; if (p.s < -1e8) continue; rd.push([+p.x.toFixed(1), +p.y.toFixed(1), +p.nx.toFixed(4), +p.ny.toFixed(4), +p.wl.toFixed(1), +p.wr.toFixed(1), +(p.ks || 0).toFixed(5), +p.hw.toFixed(1)]); }
  fs.writeFileSync(out, JSON.stringify({ dbg: DBG, trace, road: rd, hitsAt }));
}
