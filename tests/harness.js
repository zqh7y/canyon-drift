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
src += `\nglobalThis.H = { car, road, update, STATS, TGT, CTL, PH, PCTL, AI, AI_K, DRIFT, ORBIT, roadInfo, ensureRoad, rStartRoad, TEST, DBG, START_BACK, DS, get T(){return T;}, padAt };\n})();\n`;
const dummy = new Proxy(function () {}, { get: (t, k) => (k === 'canvas' ? dummyCanvas : k === Symbol.toPrimitive ? () => 0 : dummy), apply: () => dummy, set: () => true });
const dummyCanvas = { width: 1, height: 1, style: {}, getContext: () => dummy, addEventListener() {}, setPointerCapture() {}, getBoundingClientRect: () => ({ left: 0, top: 0, width: 1, height: 1 }) };
globalThis.document = { getElementById: () => dummyCanvas, createElement: () => ({ ...dummyCanvas, getContext: () => dummy }), addEventListener() {}, body: { appendChild() {} }, hidden: false };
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
  const h0 = STATS.hits, orb0 = !!car.orbit;
  const pre = [car.hold ? car.dir : 0, +(car.slip * 57.3).toFixed(0), +(TGT.slip * 57.3).toFixed(0), Math.round(car.speed), Math.round(TGT.v), +TGT.lat.toFixed(0), +TGT.latV.toFixed(0)];
  update(dt);
  if (orb0 && !car.orbit) lastDonut = H.T;
  if (STATS.hits > h0) { hitsAt.push(+H.T.toFixed(2)); hitInfo.push([+H.T.toFixed(1), ...pre, +(H.T - lastDonut).toFixed(1), +(H.T - lastHoldChange).toFixed(2)]); }
  if (car.hold !== lastHold || car.dir !== lastDir) { lastHold = car.hold; lastDir = car.dir; lastHoldChange = H.T; }
  if (car.hold && Math.abs(TGT.slip) > 0.2 && car.speed > 90) { Q.t += dt; Q.err += Math.abs(car.slip - TGT.slip) * dt; if (Math.sign(car.slip) === Math.sign(TGT.slip) && Math.abs(car.slip) > 0.6 * Math.abs(TGT.slip)) Q.on += dt; }
  if (Math.abs(car.slip) > 1.25 && car.speed > 60) Q.spin += dt;
  if (Math.abs(car.slip) > Math.abs(TGT.slip) + 0.3 && car.speed > 60) Q.over += dt;
  if (out && n % 2 === 0) trace.push([+car.x.toFixed(1), +car.y.toFixed(1), car.hold ? car.dir : 0, Math.round(car.speed), +car.a.toFixed(3)]);
}
const m = STATS.t / 60;
const res = { seed: +seedS, hits: +(STATS.hits / m).toFixed(2), big: +(STATS.big / m).toFixed(2), drift: Math.round(100 * STATS.driftT / STATS.t), angle: Math.round(57.3 * STATS.angSum / Math.max(0.01, STATS.driftT)), speed: Math.round(STATS.dist / STATS.t), links: +(STATS.links / m).toFixed(1), wall: +(100 * STATS.wallT / STATS.t).toFixed(1), serr: Math.round(57.3 * Q.err / Math.max(0.01, Q.t)), onT: Math.round(100 * Q.on / Math.max(0.01, Q.t)), over: +(100 * Q.over / STATS.t).toFixed(1), spun: +(100 * Q.spin / STATS.t).toFixed(1) };
if (hitsAt.length) res.hitsAt = hitsAt.slice(0, 8);
if (process.env.HITINFO) for (const h of hitInfo) console.log('HIT', seedS, JSON.stringify(h));
console.log(JSON.stringify(res));
if (out) {
  const rd = []; for (let i = 0; i < road.fin; i += 2) { const p = road.pts[i]; if (p.s < -1e8) continue; rd.push([+p.x.toFixed(1), +p.y.toFixed(1), +p.nx.toFixed(4), +p.ny.toFixed(4), +p.wl.toFixed(1), +p.wr.toFixed(1), +(p.ks || 0).toFixed(5), +p.hw.toFixed(1)]); }
  fs.writeFileSync(out, JSON.stringify({ dbg: DBG, trace, road: rd, hitsAt }));
}
