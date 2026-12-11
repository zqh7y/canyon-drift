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
src += `\nglobalThis.H = { car, road, update, STATS, TGT, CTL, PH, PCTL, AI, AI_K, DRIFT, ORBIT, TRAF, DODGE, AVOID, LAB, labStart, labStop, labUpdate, GENES, geneNow, geneSet, PRO, labReset, labCost, newGhost, labStepGhost, makeTrack, labUpdate, setReady(){ READY = true; }, getT(){ return T; }, LABW, roadInfo, ensureRoad, rStartRoad, TEST, DBG, START_BACK, DS, get T(){return T;}, padAt };\n})();\n`;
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
// ---- run the in-game lab headless for GENS generations; count driving tests and upgrades
const GENS = +(process.env.GENS || 120);
H.TEST.noTraffic = true;
H.labStart();
const LAB = H.LAB; LAB.speed = 999;
let exams = 0, wasExam = false, ver0 = LAB.ver, g0 = LAB.gen, t0 = Date.now(), maxForm = 0;
while (LAB.gen - g0 < GENS && Date.now() - t0 < 600000) {
  H.labUpdate(1 / 60);
  if (LAB.exam && !wasExam) exams++;
  wasExam = !!LAB.exam; maxForm = Math.max(maxForm, LAB.streak);
}
// how good is the AI it ended with? the same 16 roads far ahead, for every version: its cost vs the brain we started from
H.labStop && H.labStop();
const champ = LAB.champ || H.PRO, start = JSON.parse(process.env.START || 'null');
let tk = H.makeTrack(200000), val = [];
for (let i = 0; i < 16; i++) { val.push(tk); tk = H.makeTrack(tk.sEnd + 700); }
const cost = x => { let c = 0, hits = 0, outs = 0; for (const t of val) { const g = H.newGhost(x.slice(), 'test', t); for (let k = 0; k < 45 * 60 && !g.done && !g.out; k++) H.labStepGhost(g, 1 / 60); c += H.labCost(g); hits += g.hits; outs += g.out ? 1 : 0; } return { c: +(c / val.length).toFixed(3), hits, outs }; };
const vc = cost(champ), vs = start ? cost(start) : null;
console.log(JSON.stringify({ tag: process.env.TAG, seed: +seedS, gens: LAB.gen - g0, exams, upgrades: LAB.ver - ver0, champ: vc, start: vs, gain: vs ? +((vs.c - vc.c) / vs.c * 100).toFixed(2) : null, mins: +((Date.now() - t0) / 60000).toFixed(1) }));
process.exit(0);
