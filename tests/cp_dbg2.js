// Runs the game's own road + car + driver code in Node (no rendering) for fast tuning.
// usage: node harness.js <index.html> <seed> <seconds> [jsonOut] [overridesJS]
const fs = require('fs');
const [,, page, seedS, secsS, out, over] = process.argv;
const html = fs.readFileSync(page, 'utf8');
let src = html.match(/<script>([\s\S]*)<\/script>/)[1];
src = src.replace('if (!tc.touch) { onCarHit(cx, cy, -vn, nx, ny);', "if (!tc.touch) { if (-vn >= 25) { const ps = playerRoad(); (globalThis.PHITS = globalThis.PHITS || []).push([+T.toFixed(1), (tc.cop ? 'cop:' : '') + tc.state + (tc.quit ? '/' + tc.quit : '') + (tc.dir < 0 ? '<' : '>'), Math.round(-vn), Math.round(tc.lat), Math.round(ps.lat), Math.round(tc.s - ps.s), Math.round(tc.v), Math.round(car.speed), tc.yieldT > 0 ? 'Y' : '', tc.blockT > 0 ? 'B' + tc.blockT.toFixed(1) : '']); } onCarHit(cx, cy, -vn, nx, ny);");
if (process.env.DBGW) src = src.replace("  goal = clamp(goal, -lim, lim);\n  // (over a stretch", "  if (T > +process.env.DBGW && T < +process.env.DBGW + 0.5 && c.wing === -1) console.log('DBG', T.toFixed(2), 'lat', c.lat.toFixed(0), 'goal', goal.toFixed(0), 'cgoal', c.goal.toFixed(0), 'COPW', COPW.map(o => [o.cop ? 'cop' : o.state, Math.round(o._d), Math.round(o.lat)]), 'B', JSON.stringify(COPB.map(b => b.map(Math.round))));\n  goal = clamp(goal, -lim, lim);\n  // (over a stretch");
src = src.replace('SOLID_HIT.n++;', "SOLID_HIT.n++; { const tag = c => (c.cop ? 'cop:' : '') + c.state + (c.quit ? '/' + c.quit : '') + (c.dir < 0 ? '<' : '>'); const ps = playerRoad(); (globalThis.BUMPS = globalThis.BUMPS || []).push([+T.toFixed(1), tag(A), tag(B), Math.round(-vn), Math.round(A.s - ps.s), Math.round(A.lat), Math.round(B.lat), offScreen(cx, cy) ? 'off' : 'ON']); }");
src = src.replace("if (cpStart()) return true;", "if (cpStart()) return true; console.log('startFail', T.toFixed(1), Math.round(car.speed), (Math.abs(wrapAngle(Math.atan2(car.vx, -car.vy) - Math.atan2(CP.pd.tx, -CP.pd.ty)))).toFixed(2), TRAF.cars.filter(tc => tc.live && tc.v > 5 && Math.abs(tc.s - (CP.pd.s + CP.sp.u)) < 330).length, COP.chase);");
src = src.replace("function cpDrop() {", "function cpDrop() { if (CP.pd && !CP.state) console.log('drop', T.toFixed(1), Math.round(road.pts[car.hint].s - CP.pd.s), COP.chase, new Error().stack.split('\\n')[2].trim());");
src = src.replace("    if (COP.chase || !anyAffordable() || COP.cars.some(c => c.pad === pd)) continue;   // (asked again next frame)", "    if (COP.chase || !anyAffordable() || COP.cars.some(c => c.pad === pd)) { if (!pd._why) { pd._why = 1; console.log('skip', T.toFixed(1), Math.round(d), 'chase', COP.chase, 'copInLot', COP.cars.some(c => c.pad === pd)); } continue; }");
src = src.replace("    const sp = cpBay(pd);\n    if (!sp) continue;", "    const sp = cpBay(pd);\n    if (!sp) { if (!pd._why2) { pd._why2 = 1; console.log('nobay', T.toFixed(1), JSON.stringify(padSpots(pd).map(q => [q.u, q.side, !!q.car]))); } continue; }");
src = src.replace("if (!tc.touch) { if (-vn >= 25)", "if (!tc.touch) { if (CP.state || T - (globalThis.LASTOUT || -99) < 6) console.log('HIT', T.toFixed(1), CP.state, Math.round(-vn), tc.state, Math.round(tc.lat), Math.round(tc.v), tc.dir, Math.round(tc.s - road.pts[car.hint].s)); if (-vn >= 25)");
src = src.replace("function cpHandBack(v, th) {", "function cpHandBack(v, th) { globalThis.LASTOUT = T;");
src = src.replace(/requestAnimationFrame\(frame\);\s*start\(\)\.catch[\s\S]*$/, '');   // drops the IIFE's tail too: closed again below
const stubFns = ['manageChunks', 'updateNature', 'blowLeaves', 'emitEffects', 'updateParticles', 'updateAmbience', 'updateCamera', 'shakeTreesNear', 'dropLeaves', 'emitDust', 'emitSpark'];
src += '\n' + stubFns.map(n => `function ${n}(){}`).join('\n');
src += `\nfunction forChunksInRect(){}\n`;
src += `\nglobalThis.SH = typeof SOLID_HIT !== 'undefined' ? SOLID_HIT : null; globalThis.CR_ = typeof CROSS !== 'undefined' ? CROSS : null; globalThis.IS_ = road;\nglobalThis.X = { roadAt, padHalfWidth, padAt, playerRoad, offScreen, SOLID_HIT: typeof SOLID_HIT !== 'undefined' ? SOLID_HIT : null, boxOv: (A, B) => { const dx = B.x - A.x, dy = B.y - A.y; if (dx * dx + dy * dy > ((A.L + B.L) / 2 + 2) ** 2) return 0; const afx = Math.sin(A.a), afy = -Math.cos(A.a), bfx = Math.sin(B.a), bfy = -Math.cos(B.a); let best = 1e9; for (let k = 0; k < 4; k++) { const ux = k === 0 ? afx : k === 1 ? -afy : k === 2 ? bfx : -bfy, uy = k === 0 ? afy : k === 1 ? afx : k === 2 ? bfy : bfx; const ra = A.L / 2 * Math.abs(afx * ux + afy * uy) + A.W / 2 * Math.abs(afx * uy - afy * ux), rb = B.L / 2 * Math.abs(bfx * ux + bfy * uy) + B.W / 2 * Math.abs(bfx * uy - bfy * ux); const o = ra + rb - Math.abs(dx * ux + dy * uy); if (o <= 0) return 0; best = Math.min(best, o); } return best; } };
globalThis.SC_ = SCORE; globalThis.CPX = { CP, ECON, UPG, buyUpg, cpGo, applyTune, TUNE, padSpots, spotLat, carTap, rebirthTap, get carIdx() { return carIdx; } }; globalThis.H = { COP, DIRT, ALWAYS, geneSet, PRO, GENES, LAB, car, road, update, STATS, TGT, CTL, PH, PCTL, AI, AI_K, DRIFT, ORBIT, TRAF, DODGE, AVOID, roadInfo, ensureRoad, rStartRoad, TEST, DBG, START_BACK, DS, get T(){return T;}, padAt };\n})();\n`;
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

const secs = +secsS, dt = 1 / 60, SC = globalThis.SC_, X = globalThis.CPX, CP = X.CP;
for (const k in STATS) STATS[k] = 0;
SC.total = +(process.env.CASH || 1e9);
if (process.env.LV) { const lv = JSON.parse(process.env.LV); Object.assign(X.ECON.lv, lv); X.applyTune(); }
let prev = '', ev = [], cur = null, waitT = 0, after = null, hits0 = 0, wall0 = 0;
const OUT = { stops: [], missed: 0 };
for (let n = 0; n < secs / dt; n++) {
  H.ensureRoad(car.y - 2400);
  update(dt);
  const st = CP.state;
  if (st !== prev) {
    if (st === 'park') { const pd = CP.pd, sp = CP.sp; cur = { t: +H.T.toFixed(1), v0: Math.round(CP.v0), D: +CP.D.toFixed(2), len: Math.round(CP.len.total), maxSlip: 0, maxV: 0, side: sp.side, u: sp.u, hits: STATS.hits, carHits: STATS.carHits }; }
    if (st === 'wait' && cur) { const pd = CP.pd, sp = CP.sp, bv = X.spotLat(pd, sp), bx = pd.x + pd.tx * sp.u + pd.nx * bv, by = pd.y + pd.ty * sp.u + pd.ny * bv; cur.err = +Math.hypot(car.x - bx, car.y - by).toFixed(2); cur.aErr = +Math.abs(car.a - Math.atan2(pd.tx, -pd.ty)).toFixed(3); waitT = 0; }
    if (st === '' && prev === 'leave' && cur) { cur.out = +H.T.toFixed(1); cur.vOut = Math.round(car.speed); after = { t0: H.T, minV: 1e9, maxSlip: 0, hits: STATS.hits, wallT: STATS.wallT, carHits: STATS.carHits }; OUT.stops.push(cur); cur.after = after; cur = null; }
    prev = st;
  }
  if (st === 'park' && cur) { cur.maxSlip = Math.max(cur.maxSlip, Math.abs(car.slip)); }
  if (st === 'wait') { waitT += dt; if (waitT > 1.5) X.cpGo(); }
  if (after && H.T - after.t0 < 6) { after.minV = Math.min(after.minV, car.speed); after.maxSlip = Math.max(after.maxSlip, Math.abs(car.slip)); after.dHits = STATS.hits - after.hits; after.dWall = +(STATS.wallT - after.wallT).toFixed(2); after.dCar = STATS.carHits - after.carHits; }
}
const pads = road.pads.filter(p => p.s < road.pts[car.hint].s);
console.log(JSON.stringify({ seed: +seedS, T: Math.round(H.T), stops: OUT.stops.length, lotsPassed: pads.length, avgV: Math.round(STATS.dist / H.T), hits: STATS.hits, wallT: +STATS.wallT.toFixed(2), carHits: STATS.carHits, cash: Math.round(SC.total), list: OUT.stops.map(s => ({ t: s.t, v0: s.v0, D: s.D, len: s.len, slip: +s.maxSlip.toFixed(2), err: s.err, aErr: s.aErr, side: s.side, u: s.u, out: s.out, vOut: s.vOut, after: { minV: Math.round(s.after.minV), slip: +s.after.maxSlip.toFixed(2), hits: s.after.dHits, wall: s.after.dWall, car: s.after.dCar } })) }));
