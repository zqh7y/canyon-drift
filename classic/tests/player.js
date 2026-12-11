// a scripted "player": AI off; holds when a bend is close (like a person pressing), lets go on straights
const fs = require('fs');
const [,, page, seedS, secsS] = process.argv;
let src = fs.readFileSync(page, 'utf8').match(/<script>([\s\S]*)<\/script>/)[1];
src = src.replace(/requestAnimationFrame\(frame\);\s*start\(\)\.catch[\s\S]*$/, '');
src += '\n' + ['manageChunks', 'updateNature', 'blowLeaves', 'emitEffects', 'updateParticles', 'updateAmbience', 'updateCamera', 'shakeTreesNear', 'dropLeaves', 'emitDust', 'emitSpark'].map(n => `function ${n}(){}`).join('\n');
src += `\nfunction forChunksInRect(){}\nglobalThis.H = { car, road, update, STATS, TGT, CTL, PH, PCTL, AI, TEST, ensureRoad, rStartRoad, START_BACK, DS, setHold, roadInfo, avgK, pointers, get T(){return T;} };\n})();\n`;
const dummy = new Proxy(function () {}, { get: (t, k) => (k === Symbol.toPrimitive ? () => 0 : dummy), apply: () => dummy, set: () => true });
const cnv = { width: 1, height: 1, style: {}, getContext: () => dummy, addEventListener() {} };
globalThis.document = { getElementById: () => cnv, createElement: () => ({ ...cnv }), addEventListener() {}, body: { appendChild() {} } };
globalThis.window = globalThis; globalThis.addEventListener = () => {}; globalThis.location = { search: '?seed=' + seedS };
globalThis.innerWidth = 390; globalThis.innerHeight = 844; globalThis.Image = class { set src(v) {} }; globalThis.requestAnimationFrame = () => {};
{ let a = (+seedS * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
new Function(src)();
const { car, road, STATS, TEST, AI } = H;
H.ensureRoad(-4000); H.rStartRoad();
const i0 = Math.round(H.START_BACK / H.DS), p0 = road.pts[i0];
car.x = p0.x; car.y = p0.y; car.a = 0; car.hint = i0;
TEST.noAI = process.env.NOAI === "1";
for (const k in STATS) STATS[k] = 0;
let holding = false, hits = [], flips = 0;
for (let n = 0; n < +secsS * 60; n++) {
  H.ensureRoad(car.y - 2400);
  const ri = H.roadInfo(car.x, car.y, car.hint), step = Math.max(60, car.speed) / H.DS;
  const k = H.avgK(ri.i + 2, ri.i + Math.round(step * 0.5));
  // a decent player: presses as a bend comes, lets go when it's done (reaction ~0.15 s)
  if (n % 9 === 0) {
    const want = Math.abs(k) > 0.0012;
    if (want !== holding) { holding = want; if (want) H.pointers.add(1); else H.pointers.delete(1); H.setHold(want); }
    else if (holding && Math.sign(k) !== car.dir && Math.abs(k) > 0.0025) { H.pointers.delete(1); H.setHold(false); H.pointers.add(1); H.setHold(true); flips++; }   // S-bend: lift and press again
  }
  const h0 = STATS.hits; H.update(1 / 60); if (STATS.hits > h0) hits.push(+H.T.toFixed(1));
}
const m = STATS.t / 60;
console.log(JSON.stringify({ seed: +seedS, hits: +(STATS.hits / m).toFixed(2), big: +(STATS.big / m).toFixed(2), drift: Math.round(100 * STATS.driftT / STATS.t), angle: Math.round(57.3 * STATS.angSum / Math.max(0.01, STATS.driftT)), speed: Math.round(STATS.dist / STATS.t), wall: +(100 * STATS.wallT / STATS.t).toFixed(1), hitsAt: hits.slice(0, 6) }));
