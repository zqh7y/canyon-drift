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
globalThis.SC_ = SCORE; globalThis.H = { COP, DIRT, ALWAYS, geneSet, PRO, GENES, LAB, car, road, update, STATS, TGT, CTL, PH, PCTL, AI, AI_K, DRIFT, ORBIT, TRAF, DODGE, AVOID, roadInfo, ensureRoad, rStartRoad, TEST, DBG, START_BACK, DS, get T(){return T;}, padAt };\n})();\n`;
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

const secs = +secsS, dt = 1 / 60;
for (const k in STATS) STATS[k] = 0;
const SC = globalThis.SC_;
let prevChain = 0, prevCombo = 1, banks = [], near = 0, maxCombo = 1, lastPops = 0, samples = [];
const comboHist = {};
for (let n = 0; n < secs / dt; n++) {
  H.ensureRoad(car.y - 2400);
  const pc = SC.chain, pk = SC.combo;
  update(dt);
  if (pc > 0 && SC.chain === 0 && SC.fly && SC.fly.t < 0.02) { banks.push([Math.round(pc), pk]); comboHist[pk] = (comboHist[pk] || 0) + 1; }
  maxCombo = Math.max(maxCombo, SC.combo);
  for (const p of SC.pops) if (p.t === 0 || (p.t > 0 && p.t <= dt * 1.01)) { if (/Near miss/.test(p.text)) near++; }
  if (n % 3600 === 0) samples.push([Math.round(H.T), Math.round(SC.total)]);
}
samples.push([Math.round(H.T), Math.round(SC.total)]);
const dist = STATS.dist, avgV = dist / H.T;
const big = banks.slice().sort((a, b) => b[0] - a[0]).slice(0, 5);
console.log(JSON.stringify({ seed: +seedS, total: Math.round(SC.total), perMin: Math.round(SC.total / (H.T / 60)), avgV: Math.round(avgV), banks: banks.length, maxCombo, comboHist, near, big, samples, crashes: STATS.crashes, hits: STATS.carHits, busted: H.COP.stats.busted, escaped: H.COP.stats.escaped, lots: road.pads.filter(p => p.s < road.pts[car.hint].s).length }));
