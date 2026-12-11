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


// ------------------------------------------------------------------ the cloud trainer
// Every brain drives K roads per generation (the same K for everyone, a fresh K every generation, out of a pool of
// training roads); its score is the mean over those roads. Mistakes cost a lot. The best by a held-out set of
// validation roads it never trains on is kept as the answer.
const SEED = +seedS, GENS = +process.argv[4], OUT = process.argv[5] || '/tmp/phys/train_out.json';
const POP = +(process.env.POP || 24), K = +(process.env.K || 8), NTRAIN = +(process.env.NTRAIN || 100), NVAL = +(process.env.NVAL || 50);
const W = Object.assign({ hit: 5, big: 40, spin: 3, near: 15, risk: 60, side: 0.45, out: 60 }, JSON.parse(process.env.W || '{}'));
H.LAB.on = true; H.LAB.T0 = H.getT();
let rnd = (() => { let a = (SEED * 7919 + 13) >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; })();
const gauss = () => Math.sqrt(-2 * Math.log(1 - rnd())) * Math.cos(2 * Math.PI * rnd());
const reflect = v => Math.min(1, Math.max(0, v < 0 ? -v : v > 1 ? 2 - v : v));
// the roads
const t0 = Date.now();
const roads = [];
let trk = H.makeTrack(H.road.pts[car.hint].s + 400);
for (let i = 0; i < NTRAIN + NVAL; i++) { roads.push(trk); trk = H.makeTrack(trk.sEnd + 700); }
const train = roads.slice(0, NTRAIN), val = roads.slice(NTRAIN);
console.log('roads ready', roads.length, 'points', H.road.pts.length, 'in', Date.now() - t0, 'ms');
// one brain on one road
const V0 = +(process.env.V0 || 170);
function drive(x, tk) {
  const g = H.newGhost(x, 'test', tk);
  if (V0 !== 170) { const k = V0 / 170; g.car.vx *= k; g.car.vy *= k; g.car.speed = V0; }   // a flying start, like arriving in normal play
  for (let step = 0; step < 45 * 60 && !g.done && !g.out; step++) H.labStepGhost(g, 1 / 60);
  return g;
}
function score(x, list) {
  let c = 0, t = 0, hits = 0, big = 0, outs = 0, spin = 0, near = 0, risk = 0, ang = 0;
  for (const tk of list) {
    const g = drive(x, tk);
    hits += g.hits; big += g.big; spin += g.spin; near += g.near; risk += g.risk; ang += g.ang;
    if (g.done) { t += g.t; c += g.t + W.hit * g.hits + W.big * g.big + W.spin * g.spin + W.near * g.near + W.risk * g.risk - W.side * g.ang; }
    else { outs++; t += 40; c += W.out + 40 * (1 - Math.min(1, Math.max(0, (g.maxS - tk.s0) / (tk.sEnd - tk.s0)))); }
  }
  const n = list.length;
  return { c: c / n, t: t / n, hits, big, outs, spin, near, risk, angT: ang / Math.max(1, t), n };
}
const fmt = r => `cost ${r.c.toFixed(3)} t ${r.t.toFixed(3)} hits ${r.hits} big ${r.big} outs ${r.outs} spin ${r.spin.toFixed(2)} near ${r.near.toFixed(2)} risk ${r.risk.toFixed(3)} ang ${r.angT.toFixed(3)}`;
// start: random brains (it knows nothing), plus the given seeds if any
let pop = [];
const seeds = process.env.SEEDS ? JSON.parse(process.env.SEEDS) : [];
for (const x of seeds) pop.push(x.slice());
while (pop.length < POP) pop.push(H.GENES.map(() => rnd()));
let sigma = +(process.env.SIGMA || 0.2), best = null, hall = [];
const proVal = score(H.PRO, val);
console.log('v1 on validation roads:', fmt(proVal));
const V2 = process.env.V2 ? JSON.parse(process.env.V2) : null, v2Val = V2 ? score(V2, val) : null;
if (v2Val) console.log('v2 on validation roads:', fmt(v2Val));
for (let gen = 1; gen <= GENS; gen++) {
  const sub = []; while (sub.length < K) { const tk = train[(rnd() * train.length) | 0]; if (!sub.includes(tk)) sub.push(tk); }
  const res = pop.map(x => ({ x, r: score(x, sub) }));
  res.sort((a, b) => a.r.c - b.r.c);
  // the next generation: 4 elites, children of the top third (rank-weighted), 2 newcomers
  const par = res.slice(0, Math.max(4, Math.round(POP / 3)));
  const pick = () => par[Math.floor(Math.pow(rnd(), 1.5) * par.length)].x;
  const next = res.slice(0, 4).map(e => e.x.slice());
  while (next.length < POP - 2) {
    const a = pick(), b = pick(), c = rnd() < 0.5 ? a.map((v, i) => (rnd() < 0.5 ? v : b[i])) : a.slice();
    let any = false;
    for (let i = 0; i < c.length; i++) if (rnd() < 0.35) { c[i] = reflect(c[i] + sigma * gauss()); any = true; }
    if (!any) { const i = (rnd() * c.length) | 0; c[i] = reflect(c[i] + sigma * gauss()); }
    next.push(c);
  }
  next.push(H.GENES.map(() => rnd()), H.GENES.map(() => rnd()));
  pop = next;
  sigma = Math.max(0.03, sigma * 0.992);
  // every 10 generations: the top 3 sit the validation roads; the best of those is kept
  if (gen % (+(process.env.VEVERY || 10)) === 0 || gen === GENS) {
    for (const e of res.slice(0, 3)) {
      const v = score(e.x, val);
      hall.push({ gen, x: e.x.map(q => +q.toFixed(5)), v });
      if (!best || v.c < best.v.c) best = { gen, x: e.x.map(q => +q.toFixed(5)), v };
    }
    console.log(`gen ${gen} train-best ${fmt(res[0].r)} | sigma ${sigma.toFixed(3)} | best-val g${best.gen} ${fmt(best.v)} | ${((Date.now() - t0) / 60000).toFixed(1)} min`);
    fs.writeFileSync(OUT, JSON.stringify({ seed: SEED, gen, W, proVal, v2Val, best, hall: hall.slice().sort((a, b) => a.v.c - b.v.c).slice(0, 40) }));
  }
}
console.log('DONE best', JSON.stringify(best));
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
