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
src += `\nglobalThis.H = { car, road, update, STATS, TGT, CTL, PH, PCTL, AI, AI_K, DRIFT, ORBIT, TRAF, DODGE, AVOID, LAB, labStart, labStop, labUpdate, GENES, geneNow, geneSet, PRO, labReset, labNewTrack, labCost, setReady(){ READY = true; }, roadInfo, ensureRoad, rStartRoad, TEST, DBG, START_BACK, DS, get T(){return T;}, padAt };\n})();\n`;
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
H.LAB.speed = 1; H.LAB.n = +(process.env.POP || 14);
if (process.env.SEEDPOP) { H.LAB.seeds = JSON.parse(process.env.SEEDPOP); H.LAB.champ = process.env.CHAMP ? JSON.parse(process.env.CHAMP) : null; }
H.labStart();
const t0 = Date.now(); let lastGen = H.LAB.gen, beatAt = -1, lastMsg = '', genLog = [];
const maxGen = +(process.env.GENS || 1e9);
for (let n = 0; n < secs / dt; n++) {
  H.labUpdate(dt);
  const L = H.LAB;
  if (L.msg + L.sub !== lastMsg) {
    lastMsg = L.msg + L.sub;
    if (L.msgP >= 2 || /RECORD|FIRST|TRACK/.test(L.msg)) console.log('   >>', 'gen', L.gen, L.msg, '|', L.sub, L.msg.includes('TEST') || L.msg.includes('BEAT') || L.msg.includes('SMARTER') ? JSON.stringify(L.lastExam, (k, v) => typeof v === 'number' ? +v.toFixed(3) : v) : '');
    if (L.msg.startsWith('AI BEAT') && beatAt < 0) beatAt = L.gen;
  }
  if (L.gen !== lastGen) {
    lastGen = L.gen;
    if (!process.env.QUIET || L.gen % 5 === 0) console.log('gen', String(L.gen).padStart(3), 'trk', L.tracks, 'best', L.best < 100 ? L.best.toFixed(2) : '  -  ', 'genBest', L.hist[L.hist.length - 1] === null || L.hist[L.hist.length - 1] === undefined ? '  -  ' : L.hist[L.hist.length - 1].toFixed(2),
      'bar', L.bar < 100 ? L.bar.toFixed(2) : L.bar.toFixed(1), 'sig', L.sigma.toFixed(3), 'stall', L.stall, 'simT', (n * dt).toFixed(0), 'ms/simsec', ((Date.now() - t0) / (n * dt)).toFixed(1), L.genStats ? L.genStats.fin + '/' + L.genStats.n + ' fin ' + L.genStats.crashed + ' out' : '');
    if (L.gen >= maxGen) break;
  }
}
console.log('beatAt', beatAt);
const champ = H.LAB.champ || H.LAB.seeds[0];
console.log('CHAMP', JSON.stringify(champ.map(v => +v.toFixed(4))));
console.log('SEEDS', JSON.stringify(H.LAB.seeds.map(x => x.map(v => +v.toFixed(4)))));
console.log('genes', H.GENES.map(([nm, o, k, lo, hi], i) => k + '=' + +(lo + (hi - lo) * champ[i]).toPrecision(3) + '(pro ' + +(lo + (hi - lo) * H.PRO[i]).toPrecision(3) + ')').join(' '));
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
