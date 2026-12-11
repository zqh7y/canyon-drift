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
src += `\nglobalThis.H = { car, road, update, STATS, TGT, CTL, PH, PCTL, AI, AI_K, DRIFT, ORBIT, TRAF, DODGE, AVOID, LAB, labStart, labStop, labUpdate, GENES, geneNow, geneSet, PRO, labReset, labCost, newGhost, labStepGhost, makeTrack, setReady(){ READY = true; }, getT(){ return T; }, LABW, roadInfo, ensureRoad, rStartRoad, TEST, DBG, START_BACK, DS, get T(){return T;}, padAt };\n})();\n`;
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
// ---- several brains on the same N fresh roads (all stage kinds): cost and what went wrong
H.LAB.on = true; H.LAB.T0 = H.getT(); H.TEST.noTraffic = true;
const N = +(process.env.N || 100), BR = JSON.parse(process.env.BRAINS);   // { name: [14 numbers], ... }
const W = { hit: 5, big: 40, spin: 3, near: 15, risk: 60, side: 0.45, out: 60 };
const roads = []; let trk = H.makeTrack(H.road.pts[car.hint].s + 400);
for (let i = 0; i < N; i++) { roads.push(trk); trk = H.makeTrack(trk.sEnd + 700); }
const res = {};
for (const [name, x] of Object.entries(BR)) {
  let c = 0, t = 0, hits = 0, big = 0, outs = 0, spin = 0, near = 0, risk = 0, ang = 0, per = [];
  for (const tk of roads) {
    const g = H.newGhost(x.slice(), 'test', tk);
    for (let step = 0; step < 45 * 60 && !g.done && !g.out; step++) H.labStepGhost(g, 1 / 60);
    hits += g.hits; big += g.big; spin += g.spin; near += g.near; risk += g.risk; ang += g.ang;
    let ci;
    if (g.done) { t += g.t; ci = g.t + W.hit * g.hits + W.big * g.big + W.spin * g.spin + W.near * g.near + W.risk * g.risk - W.side * g.ang; }
    else { outs++; t += 40; ci = W.out + 40 * (1 - Math.min(1, Math.max(0, (g.maxS - tk.s0) / (tk.sEnd - tk.s0)))); }
    c += ci; per.push(+ci.toFixed(3));
  }
  res[name] = { cost: +(c / N).toFixed(3), time: +(t / N).toFixed(3), hits, big, outs, spin: +spin.toFixed(2), near: +near.toFixed(2), risk: +risk.toFixed(3), angT: +(ang / Math.max(1, t)).toFixed(3), per };
}
// paired: how often each beats v2 on the same road
const base = res.v2 && res.v2.per;
for (const [name, r] of Object.entries(res)) { if (base && name !== 'v2') r.winsVsV2 = r.per.filter((v, i) => v < base[i]).length; delete r.per; }
console.log(JSON.stringify({ seed: +seedS, N, res }));
process.exit(0);
