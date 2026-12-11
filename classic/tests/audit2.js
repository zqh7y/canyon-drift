// Runs the game's own road + car + driver code in Node (no rendering) for fast tuning.
// usage: node harness.js <index.html> <seed> <seconds> [jsonOut] [overridesJS]
const fs = require('fs');
const [,, page, seedS, secsS, out, over] = process.argv;
const html = fs.readFileSync(page, 'utf8');
let src = html.match(/<script>([\s\S]*)<\/script>/)[1];
src = src.replace('if (!tc.touch) { onCarHit(cx, cy, -vn, nx, ny);', "if (!tc.touch) { if (-vn >= 25) { const ps = playerRoad(); (globalThis.PHITS = globalThis.PHITS || []).push([+T.toFixed(1), (tc.cop ? 'cop:' : '') + tc.state + (tc.quit ? '/' + tc.quit : '') + (tc.dir < 0 ? '<' : '>'), Math.round(-vn), Math.round(tc.lat), Math.round(ps.lat), Math.round(tc.s - ps.s), Math.round(tc.v), Math.round(car.speed), tc.yieldT > 0 ? 'Y' : '', tc.blockT > 0 ? 'B' + tc.blockT.toFixed(1) : '']); } onCarHit(cx, cy, -vn, nx, ny);");
if (process.env.DBGW) src = src.replace("  goal = clamp(goal, -lim, lim);\n  // (over a stretch", "  if (T > +process.env.DBGW && T < +process.env.DBGW + 0.5 && c.wing === -1) console.log('DBG', T.toFixed(2), 'lat', c.lat.toFixed(0), 'goal', goal.toFixed(0), 'cgoal', c.goal.toFixed(0), 'COPW', COPW.map(o => [o.cop ? 'cop' : o.state, Math.round(o._d), Math.round(o.lat)]), 'B', JSON.stringify(COPB.map(b => b.map(Math.round))));\n  goal = clamp(goal, -lim, lim);\n  // (over a stretch");
src = src.replace('SOLID_HIT.n++;', "SOLID_HIT.n++; { const tag = c => (c.cop ? 'cop:' : '') + c.state + (c.quit ? '/' + c.quit : '') + (c.dir < 0 ? '<' : '>'); const ps = playerRoad(); (globalThis.BUMPS = globalThis.BUMPS || []).push([+T.toFixed(1), tag(A), tag(B), Math.round(-vn), Math.round(A.s - ps.s), Math.round(A.lat), Math.round(B.lat), offScreen(cx, cy) ? 'off' : 'ON']); }");
src = src.replace(/requestAnimationFrame\(frame\);\s*start\(\)\.catch[\s\S]*$/, '');   // drops the IIFE's tail too: closed again below
const stubFns = ['manageChunks', 'updateNature', 'blowLeaves', 'emitEffects', 'updateParticles', 'updateAmbience', 'updateCamera', 'shakeTreesNear', 'dropLeaves', 'emitDust', 'emitSpark'];
src += '\n' + stubFns.map(n => `function ${n}(){}`).join('\n');
src += `\nfunction forChunksInRect(){}\n`;
src += `\nglobalThis.SH = typeof SOLID_HIT !== 'undefined' ? SOLID_HIT : null; globalThis.CR_ = typeof CROSS !== 'undefined' ? CROSS : null; globalThis.IS_ = road;\nglobalThis.X = { roadAt, padHalfWidth, padAt, playerRoad, offScreen, SOLID_HIT: typeof SOLID_HIT !== 'undefined' ? SOLID_HIT : null, boxOv: (A, B) => { const dx = B.x - A.x, dy = B.y - A.y; if (dx * dx + dy * dy > ((A.L + B.L) / 2 + 2) ** 2) return 0; const afx = Math.sin(A.a), afy = -Math.cos(A.a), bfx = Math.sin(B.a), bfy = -Math.cos(B.a); let best = 1e9; for (let k = 0; k < 4; k++) { const ux = k === 0 ? afx : k === 1 ? -afy : k === 2 ? bfx : -bfy, uy = k === 0 ? afy : k === 1 ? afx : k === 2 ? bfy : bfx; const ra = A.L / 2 * Math.abs(afx * ux + afy * uy) + A.W / 2 * Math.abs(afx * uy - afy * ux), rb = B.L / 2 * Math.abs(bfx * ux + bfy * uy) + B.W / 2 * Math.abs(bfx * uy - bfy * ux); const o = ra + rb - Math.abs(dx * ux + dy * uy); if (o <= 0) return 0; best = Math.min(best, o); } return best; } };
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

let ARs = 12345; const AR = () => { ARs = (ARs * 1103515245 + 12345) & 0x7fffffff; return ARs / 0x7fffffff; };
const A = { tr: { t: 0, offroad: 0, wrong: 0, wrongLane: 0, stuck: 0, spin: 0, wobble: 0, popIn: 0, popOut: 0, edge: 0, hardBrake: 0, overlap: 0, parkOverlap: 0, leaveBump: 0 },
  cop: { t: 0, offroad: 0, wrong: 0, stuck: 0, stuckLot: 0, spin: 0, snap: 0, popIn: 0, popOut: 0, ram: 0, linger: 0, fastBend: 0, reach: [], unreached: 0, blockSpawn: 0 }, ev: [] };
const prev = new Map(), copSeen = new Map();
const VIEW = 440, VH = 782;
const inView = (x, y, m) => { const cx = car.x + car.vx * 0.2, cy = car.y + car.vy * 0.2 - 250; return Math.abs(x - cx) < VIEW + (m || 0) && Math.abs(y - cy) < VH + (m || 0); };
const note = (k, o) => { if (A.ev.length < 600) A.ev.push([k, +H.T.toFixed(1), o]); };
const ang = d => Math.abs(((d % (2 * Math.PI)) + 3 * Math.PI) % (2 * Math.PI) - Math.PI);
const TRW = (process.env.TRW || '').split(':').map(Number), TRACE = [];
for (let n = 0; n < secs / dt; n++) {
  H.ensureRoad(car.y - 2400);
  const liveBefore = new Set(H.TRAF.cars.filter(c => c.live));
  const copsBefore = new Set(H.COP.cars);
  const ch0 = STATS.carHits;
  update(dt);
  const ri = H.roadInfo(car.x, car.y, car.hint), sP = ri.p.s;
  if (TRW.length === 2 && H.T >= TRW[0] && H.T <= TRW[1] && n % 2 === 0) {
    const fr = { t: +H.T.toFixed(2), p: [+car.x.toFixed(1), +car.y.toFixed(1), +car.a.toFixed(3)], ps: Math.round(sP), pl: Math.round(ri.lat), pv: Math.round(car.speed), dodge: [H.DODGE.on ? 1 : 0, Math.round(H.DODGE.vCap > 1e8 ? -1 : H.DODGE.vCap)], c: [] };
    for (const c of H.TRAF.cars.filter(c => c.live).concat(H.COP.cars)) { if (!c.id) c.id = (++globalThis.IDN || (globalThis.IDN = 1)).toString(36); fr.c.push([c.id, +c.x.toFixed(1), +c.y.toFixed(1), +c.a.toFixed(3), c.L, +c.W.toFixed(1), c.cop ? 1 : 0, c.state, Math.round(c.v), c.quit || '', c.dark ? 1 : 0, Math.round(c.goal), Math.round(c.lat), Math.round(c.latT === undefined ? -999 : c.latT), c.trans ? [Math.round(c.trans.s0 - c.s), Math.round(c.trans.lat0), Math.round(c.trans.lat1), Math.round(c.trans.len)] : null, Math.round(c.s), +(c.steer || 0).toFixed(3), +(c.yawV || 0).toFixed(3), +(c.sx || 0).toFixed(1), +(c.sy || 0).toFixed(1), c.heldT ? +c.heldT.toFixed(2) : 0]); }
    TRACE.push(fr);
  }
  // traffic
  for (const tc of H.TRAF.cars) {
    if (!tc.live) { if (liveBefore.has(tc) && inView(tc.x, tc.y, -20)) { A.tr.popOut++; note('trPopOut', [Math.round(tc.s - sP), Math.round(tc.lat)]); } prev.delete(tc); continue; }
    if (!liveBefore.has(tc) && inView(tc.x, tc.y, 30)) { A.tr.popIn++; note('trPopIn', [Math.round(tc.s - sP), Math.round(tc.lat), tc.state]); }
    A.tr.t += dt;
    const r = X.roadAt(tc.s), hw = r.hw, ra = r.a, inLot = X.padHalfWidth(tc.s) > 0, driving = tc.state === 'drive';
    if (!inLot && Math.abs(tc.lat) > hw + 4 && driving) { A.tr.offroad += dt; if (AR() < 0.02) note('trOff', [Math.round(tc.s - sP), Math.round(tc.lat), Math.round(hw), tc.hitT > 0]); }
    if (!inLot && driving && Math.abs(tc.lat) > hw - tc.W / 2 + 3) A.tr.edge += dt;
    if (!inLot && driving && tc.lat * tc.dir < -6 && !(tc.blockT > 2.5) && !(tc.hitT > 0)) { A.tr.wrongLane += dt; if (AR() < 0.01) note('trWrongLane', [Math.round(tc.s - sP), Math.round(tc.lat), tc.dir, +(r.k * 1000).toFixed(1)]); }
    const he = ang(tc.a - (ra + (tc.dir < 0 ? Math.PI : 0)));
    if (driving && !inLot && tc.v > 20 && he > 0.9) { A.tr.wrong += dt; if (AR() < 0.02) note('trWrong', [Math.round(tc.s - sP), +he.toFixed(2), tc.hitT > 0]); }
    const pv = prev.get(tc);
    if (pv) {
      const yr = ang(tc.a - pv.a) / dt;
      if (yr > 1.8 && !(tc.hitT > 0)) { A.tr.spin += dt; if (AR() < 0.05) note('trSpin', [Math.round(tc.s - sP), +yr.toFixed(1), Math.round(tc.v), tc.state, inLot ? 'lot' : 'road', +(r.k * 1000).toFixed(1), +tc.yawV.toFixed(2)]); }
      if (Math.sign(tc.steer) !== Math.sign(pv.steer) && Math.abs(tc.steer - pv.steer) > 0.06) A.tr.wobble++;
      if ((pv.v - tc.v) / dt > 260 && !(tc.hitT > 0)) { A.tr.hardBrake += dt; if (AR() < 0.05) note('trHardBrake', [Math.round(tc.s - sP), Math.round(pv.v), tc.state]); }
    }
    prev.set(tc, { a: tc.a, steer: tc.steer, v: tc.v });
    if (driving && tc.v < 2 && !(tc.hitT > 0) && !inLot) {
      let why = false;
      for (const o of H.TRAF.cars.concat(H.COP.cars)) { if (o === tc || !o.live) continue; const d = (o.s - tc.s) * tc.dir; if (d > 0 && d < 220 && Math.abs(o.lat - tc.lat) < (o.W + tc.W) / 2 + 6) why = true; }
      const dP = (sP - tc.s) * tc.dir; if (dP > -40 && dP < 320 && Math.abs(ri.lat - tc.lat) < 60) why = true;
      if (!why) { A.tr.stuck += dt; if (AR() < 0.01) note('trStuck', [Math.round(tc.s - sP), Math.round(tc.lat), Math.round(dP), Math.round(ri.lat), tc.blockT ? +tc.blockT.toFixed(1) : 0, !!car.orbit]); }
    }
  }
  // a car pulling in (or out) that takes too long about it
  for (const tc of H.TRAF.cars) {
    if (!tc.live || (tc.state !== 'toPark' && tc.state !== 'leave')) { tc._pk = 0; continue; }
    tc._pk = (tc._pk || 0) + dt;
    if (tc._pk > 6 && !tc._pkN) { tc._pkN = 1; const sS = tc.pad ? tc.pad.s + (tc.spot ? tc.spot.u : 0) : 0; (globalThis.SLOWPK = globalThis.SLOWPK || []).push([+H.T.toFixed(1), tc.state, Math.round(tc.v), Math.round((sS - tc.s) * tc.dir), Math.round(tc.lat), tc.spot ? Math.round(tc.spot.side * (tc.pad.hw - 32)) : null, Math.round(tc.s - sP), !!car.orbit, tc.blockT ? +tc.blockT.toFixed(1) : 0]); }
    if (tc.state === 'parked') tc._pkN = 0;
  }
  // overlaps between AI cars left after the solid pass
  { const L = H.TRAF.cars.filter(c => c.live).concat(H.COP.cars);
    for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) { const o = X.boxOv(L[i], L[j]); if (o > 3) { A.tr.overlap += dt; if (L[i].state === 'parked' && L[j].state === 'parked') A.tr.parkOverlap += dt; if (AR() < 0.02) note('overlap', [L[i].state + (L[i].cop ? '*' : ''), L[j].state + (L[j].cop ? '*' : ''), +o.toFixed(1), Math.round(L[i].s - sP)]); } } }
  // police: the spin-round, corner by corner against the rails
  for (const c of H.COP.cars) {
    if (c.state !== 'turn') continue;
    const r = X.roadAt(c.s), fx = Math.sin(c.a), fy = -Math.cos(c.a);
    let worst = -1e9;
    for (const s1 of [-1, 1]) for (const s2 of [-1, 1]) {
      const px = c.x + fx * c.L / 2 * s1 - fy * c.W / 2 * s2, py = c.y + fy * c.L / 2 * s1 + fx * c.W / 2 * s2;
      const lat = (px - r.x) * r.nx + (py - r.y) * r.ny, rail = lat < 0 ? -r.wl : r.wr;
      worst = Math.max(worst, Math.abs(lat) - Math.abs(rail));
    }
    (globalThis.TURNS = globalThis.TURNS || {});
    const k = c.id || (c.id = 'c' + (++globalThis.IDN || (globalThis.IDN = 1)));
    const e = globalThis.TURNS[k] || (globalThis.TURNS[k] = { t0: +H.T.toFixed(1), lat0: Math.round(c.lat), dir: c.turnDir, worst: -1e9, lat1: 0, wl: Math.round(r.wl) });
    e.worst = Math.max(e.worst, +worst.toFixed(1)); e.lat1 = Math.round(c.lat);
  }
  // police
  const act = H.COP.cars.filter(c => !c.quit && !(c.state === 'parked' && c.dark));
  for (const c of H.COP.cars) {
    if (!copsBefore.has(c)) { copSeen.set(c, { born: H.T, reached: false, quitT: null }); if (inView(c.x, c.y, 30)) { A.cop.popIn++; note('copPopIn', [c.state, Math.round(c.s - sP)]); } }
    const st = copSeen.get(c) || {};
    A.cop.t += dt;
    const r = X.roadAt(c.s), hw = r.hw, ra = r.a, k = r.k, inLot = X.padHalfWidth(c.s) > 0;
    if ((c.state === 'chase' || c.state === 'oncoming') && !c.quit && !inLot && Math.abs(c.lat) > hw + 4) { A.cop.offroad += dt; if (AR() < 0.03) note('copOff', [c.state, Math.round(c.lat), Math.round(hw), c.quit]); }
    if (c.state === 'chase' && !c.quit && c.v > 30) { const he = ang(c.a - ra); if (he > 0.9) { A.cop.wrong += dt; if (AR() < 0.03) note('copWrong', [+he.toFixed(2), Math.round(c.v)]); } }
    if ((c.state === 'chase' || c.state === 'oncoming') && k > 0 && c.v * c.v * k > 2.2 * (166 + 15 * H.COP.stars)) { A.cop.fastBend += dt; if (AR() < 0.03) note('copFastBend', [c.state, Math.round(c.v), Math.round(1 / k)]); }
    const pv = prev.get(c);
    if (pv) { const da = ang(c.a - pv.a); if (c.state !== 'turn' && pv.st !== 'turn' && da / dt > 2.5) { A.cop.spin += dt; if (AR() < 0.05) note('copSpin', [c.state, +(da / dt).toFixed(1), Math.round(c.v), Math.round(1 / Math.max(1e-4, k))]); } if (da > 0.25) { A.cop.snap++; note('copSnap', [pv.st, c.state, +da.toFixed(2)]); } }
    prev.set(c, { a: c.a, st: c.state });
    const d = Math.hypot(c.x - car.x, c.y - car.y);
    if (c.state === 'chase' && !c.quit && c.v < 3 && d > 320 && !(H.COP.pullT > 0)) { if (inLot) A.cop.stuckLot += dt; else A.cop.stuck += dt; if (AR() < 0.02) note('copStuck', [Math.round(c.s - sP), Math.round(c.lat), Math.round(d), inLot ? 'lot' : 'road']); }
    if (!st.reached && d < 300 && c.state === 'chase') { st.reached = true; A.cop.reach.push(+(H.T - st.born).toFixed(1)); }
    if (c.quit) { if (st.quitT == null) st.quitT = H.T; if (inView(c.x, c.y, 0) && H.T - st.quitT > 4) A.cop.linger += dt; }
  }
  if (H.COP.chase && act.length && act.every(c => c.v < 3 && c.state === 'chase' && Math.hypot(c.x - car.x, c.y - car.y) > 600)) A.cop.blockSpawn += dt;
  for (const c of copsBefore) if (!H.COP.cars.includes(c)) { const st = copSeen.get(c) || {}; if (inView(c.x, c.y, -20)) { A.cop.popOut++; note('copPopOut', [c.state, c.quit, Math.round(c.s - sP)]); } if (!st.reached && c.state !== 'parked') A.cop.unreached++; }
  if (STATS.carHits > ch0) { for (const c of H.COP.cars) if (Math.hypot(c.x - car.x, c.y - car.y) < 90) { A.cop.ram++; break; } }
}
if (TRACE.length) require('fs').writeFileSync(process.env.TRF || '/tmp/phys/trace.json', JSON.stringify({ road: road.pts.filter((p, i) => i >= (road.trimmed || 0)).map(p => [+p.x.toFixed(1), +p.y.toFixed(1), +p.nx.toFixed(3), +p.ny.toFixed(3), +(p.wl || 0).toFixed(1), +(p.wr || 0).toFixed(1)]), pads: road.pads.map(pd => [pd.x, pd.y, pd.tx, pd.ty, pd.hl, pd.hw]), frames: TRACE }));
const m = STATS.t / 60;
const res = { seed: +seedS, hits: +(STATS.hits / m).toFixed(2), big: +(STATS.big / m).toFixed(2), drift: Math.round(100 * STATS.driftT / STATS.t), angle: Math.round(57.3 * STATS.angSum / Math.max(0.01, STATS.driftT)), speed: Math.round(STATS.dist / STATS.t), links: +(STATS.links / m).toFixed(1), wall: +(100 * STATS.wallT / STATS.t).toFixed(1), serr: Math.round(57.3 * Q.err / Math.max(0.01, Q.t)), onT: Math.round(100 * Q.on / Math.max(0.01, Q.t)), over: +(100 * Q.over / STATS.t).toFixed(1), spun: +(100 * Q.spin / STATS.t).toFixed(1), car: +(STATS.carHits / m).toFixed(2), carBig: +(STATS.carBig / m).toFixed(2), pass: +(STATS.passes / m).toFixed(1), slow: +(100 * STATS.slowT / STATS.t).toFixed(1) };
if (hitsAt.length) res.hitsAt = hitsAt.slice(0, 8);
if (process.env.HITINFO) for (const h of hitInfo) console.log('HIT', seedS, JSON.stringify(h));
if (process.env.TSTAT && globalThis.TS) { const TS = globalThis.TS; res.laneErr = +(TS.err / TS.n).toFixed(2); res.laneErrMax = +TS.errMax.toFixed(1); res.steerFlips = TS.steerFlip; res.samples = TS.n; }
res.cop = H.COP.stats; res.bumpList = globalThis.BUMPS || []; res.phits = globalThis.PHITS || []; res.turns = globalThis.TURNS || {}; res.slowpk = globalThis.SLOWPK || []; res.audit = A; res.bumps = X.SOLID_HIT; if (globalThis.OV) res.ov = globalThis.OV; if (globalThis.PK) res.pk = globalThis.PK; if (globalThis.SLOW) res.slow = globalThis.SLOW; res.hitby = globalThis.HITBY || {}; if (globalThis.CRN) res.crn = globalThis.CRN; res.jumps = [STATS.jumps || 0, STATS.clean || 0, +(STATS.airT || 0).toFixed(1)]; if (globalThis.SH) res.bumps = globalThis.SH; res.chases = (globalThis.CH || { list: [] }).list; console.log(JSON.stringify(res));
if (out) {
  const rd = []; for (let i = 0; i < road.fin; i += 2) { const p = road.pts[i]; if (p.s < -1e8) continue; rd.push([+p.x.toFixed(1), +p.y.toFixed(1), +p.nx.toFixed(4), +p.ny.toFixed(4), +p.wl.toFixed(1), +p.wr.toFixed(1), +(p.ks || 0).toFixed(5), +p.hw.toFixed(1)]); }
  fs.writeFileSync(out, JSON.stringify({ dbg: DBG, trace, road: rd, hitsAt }));
}
