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
src += `\nglobalThis.SH = typeof SOLID_HIT !== 'undefined' ? SOLID_HIT : null; globalThis.FEAT_ = FEAT; globalThis.GEN_ = gen;\nglobalThis.H = { COP, DIRT, ALWAYS, geneSet, PRO, GENES, LAB, car, road, update, STATS, TGT, CTL, PH, PCTL, AI, AI_K, DRIFT, ORBIT, TRAF, DODGE, AVOID, roadInfo, ensureRoad, rStartRoad, TEST, DBG, START_BACK, DS, get T(){return T;}, padAt };\n})();\n`;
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

const { road } = H;
H.ensureRoad(-(+process.env.LEN || 60000));
const OUTP = [];
for (let i = 0; i < H.road.fin; i += 3) { const p = H.road.pts[i]; OUTP.push([Math.round(p.x), Math.round(p.y), p.stage || 1, +(p.k || 0).toFixed(5)]); }
{ const P = H.road.pts; let cur = null, st = null, seq = {}; for (let i = 0; i < H.road.fin; i++) { const p = P[i]; if (p.feat !== cur || p.stage !== st) { cur = p.feat; st = p.stage; (seq[st] = seq[st] || []).push([cur, Math.round(p.s)]); } } console.log(JSON.stringify(seq)); console.log(JSON.stringify(globalThis.FEATLOG.slice(0, 60).map(x => x.slice(0, 2).concat([x[4]])))); } require('fs').writeFileSync(out_path(), JSON.stringify({ pts: OUTP, pads: H.road.pads.map(pd => [Math.round(pd.x), Math.round(pd.y)]), jumps: H.road.jumps.map(j => Math.round(j.s)), bounds: H.road.pts.filter((p, i) => i > 0 && p.stage !== H.road.pts[i - 1].stage).map(p => [Math.round(p.s), p.stage]) }));
function out_path() { return process.argv[4] || '/tmp/phys/road_dump.json'; }
