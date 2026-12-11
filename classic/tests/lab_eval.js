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
src += `\nglobalThis.H = { car, road, update, STATS, TGT, CTL, PH, PCTL, AI, AI_K, DRIFT, ORBIT, TRAF, DODGE, AVOID, LAB, labStart, labStop, labUpdate, GENES, geneNow, geneSet, PRO, labReset, labCost, newGhost, labStepGhost, makeTrack, setReady(){ READY = true; }, roadInfo, ensureRoad, rStartRoad, TEST, DBG, START_BACK, DS, get T(){return T;}, padAt };\n})();\n`;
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


for (let n = 0; n < 3 / dt; n++) { H.ensureRoad(car.y - 2400); update(dt); }    // get going first
H.setReady();

// evaluate brains on the same N roads, one after another along the road
const brains = JSON.parse(process.env.BRAINS), N = +(process.env.ROADS || 30);
const tot = brains.map(() => ({ t: 0, hits: 0, big: 0, near: 0, risk: 0, ang: 0, out: 0, cost: 0, n: 0 }));
let trk = H.makeTrack(H.road.pts[car.hint].s);
H.LAB.T0 = H.T; H.LAB.on = true;
for (let r = 0; r < N; r++) {
  const gs = brains.map((x, i) => H.newGhost(x, 'test', trk));
  for (let step = 0; step < 40 * 60; step++) {
    let alive = 0;
    for (const g of gs) if (!g.done && !g.out) { H.labStepGhost(g, 1 / 60); alive++; }
    if (!alive) break;
  }
  if (process.env.WHY) console.log("road", r, gs.map(g => (g.done ? "ok " + g.t.toFixed(1) : (g.why || "TIME") + "@" + Math.round((g.maxS - trk.s0)))).join("  |  "));
  gs.forEach((g, i) => { const T = tot[i]; T.n++; T.t += g.t; T.hits += g.hits; T.big += g.big; T.near += g.near; T.risk += g.risk || 0; T.ang += g.ang; T.out += g.out ? 1 : 0; T.cost += H.labCost(g); });
  trk = H.makeTrack(trk.sEnd);
}
tot.forEach((T, i) => console.log(JSON.stringify({ i, perMin: { hits: +(60 * T.hits / T.t).toFixed(3), big: +(60 * T.big / T.t).toFixed(3), near: +(60 * T.near / T.t).toFixed(3), risk: +(60 * T.risk / T.t).toFixed(3) }, out: T.out, angPerT: +(T.ang / T.t).toFixed(3), avgT: +(T.t / T.n).toFixed(3), avgCost: +(T.cost / T.n).toFixed(3) })));
process.exit(0);
const m = STATS.t / 60;
const res = { seed: +seedS, hits: +(STATS.hits / m).toFixed(2), big: +(STATS.big / m).toFixed(2), drift: Math.round(100 * STATS.driftT / STATS.t), angle: Math.round(57.3 * STATS.angSum / Math.max(0.01, STATS.driftT)), speed: Math.round(STATS.dist / STATS.t), links: +(STATS.links / m).toFixed(1), wall: +(100 * STATS.wallT / STATS.t).toFixed(1), serr: Math.round(57.3 * Q.err / Math.max(0.01, Q.t)), onT: Math.round(100 * Q.on / Math.max(0.01, Q.t)), over: +(100 * Q.over / STATS.t).toFixed(1), spun: +(100 * Q.spin / STATS.t).toFixed(1), car: +(STATS.carHits / m).toFixed(2), carBig: +(STATS.carBig / m).toFixed(2), pass: +(STATS.passes / m).toFixed(1), slow: +(100 * STATS.slowT / STATS.t).toFixed(1) };
if (hitsAt.length) res.hitsAt = hitsAt.slice(0, 8);
if (process.env.HITINFO) for (const h of hitInfo) console.log('HIT', seedS, JSON.stringify(h));
if (process.env.TSTAT && globalThis.TS) { const TS = globalThis.TS; res.laneErr = +(TS.err / TS.n).toFixed(2); res.laneErrMax = +TS.errMax.toFixed(1); res.steerFlips = TS.steerFlip; res.samples = TS.n; }
console.log(JSON.stringify(res));
if (out) {
  const rd = []; for (let i = 0; i < road.fin; i += 2) { const p = road.pts[i]; if (p.s < -1e8) continue; rd.push([+p.x.toFixed(1), +p.y.toFixed(1), +p.nx.toFixed(4), +p.ny.toFixed(4), +p.wl.toFixed(1), +p.wr.toFixed(1), +(p.ks || 0).toFixed(5), +p.hw.toFixed(1)]); }
  fs.writeFileSync(out, JSON.stringify({ dbg: DBG, trace, road: rd, hitsAt }));
}
