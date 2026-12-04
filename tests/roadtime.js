// how long the road builder blocks, per call, across many random maps (the game builds road ahead as you drive)
const fs = require('fs');
const [,, page, s0, s1, secsS] = process.argv;
let src0 = fs.readFileSync(page, 'utf8').match(/<script>([\s\S]*)<\/script>/)[1];
src0 = src0.replace(/requestAnimationFrame\(frame\);\s*start\(\)\.catch[\s\S]*$/, '');
src0 += '\n' + ['manageChunks', 'updateNature', 'blowLeaves', 'emitEffects', 'updateParticles', 'updateAmbience', 'updateCamera', 'shakeTreesNear', 'dropLeaves', 'emitDust', 'emitSpark'].map(n => `function ${n}(){}`).join('\n');
src0 += `\nfunction forChunksInRect(){}\nglobalThis.H = { car, road, update, ensureRoad, rStartRoad, START_BACK, DS, trimRoad, get T(){return T;} };\n})();\n`;
const dummy = new Proxy(function () {}, { get: (t, k) => (k === Symbol.toPrimitive ? () => 0 : dummy), apply: () => dummy, set: () => true });
const cnv = { width: 1, height: 1, style: {}, getContext: () => dummy, addEventListener() {} };
globalThis.document = { getElementById: () => cnv, createElement: () => ({ ...cnv }), addEventListener() {}, body: { appendChild() {} } };
globalThis.window = globalThis; globalThis.addEventListener = () => {};
globalThis.innerWidth = 390; globalThis.innerHeight = 844; globalThis.Image = class { set src(v) {} }; globalThis.requestAnimationFrame = () => {};
const worst = [];
for (let seed = +s0; seed <= +s1; seed++) {
  globalThis.location = { search: '?seed=' + seed };
  new Function(src0)();
  const { car, road } = H;
  let t = process.hrtime.bigint();
  H.ensureRoad(-4000); H.rStartRoad();
  let first = Number(process.hrtime.bigint() - t) / 1e6, mx = 0, over16 = 0, tot = 0;
  const i0 = Math.round(H.START_BACK / H.DS), p0 = road.pts[i0];
  car.x = p0.x; car.y = p0.y; car.a = 0; car.hint = i0;
  for (let n = 0; n < +secsS * 60; n++) {
    t = process.hrtime.bigint(); H.ensureRoad(car.y - 2400); if (n % 600 === 0) H.trimRoad && H.trimRoad();
    const ms = Number(process.hrtime.bigint() - t) / 1e6; tot += ms; if (ms > mx) mx = ms; if (ms > 16) over16++;
    H.update(1 / 60);
  }
  worst.push([seed, +first.toFixed(1), +mx.toFixed(1), over16, +tot.toFixed(0)]);
}
worst.sort((a, b) => b[2] - a[2]);
console.log('seed, first build ms, worst single call ms, calls over 16ms, total ms');
for (const w of worst.slice(0, 12)) console.log(JSON.stringify(w));
const firsts = worst.map(w => w[1]).sort((a, b) => b - a);
console.log('first-build worst:', firsts.slice(0, 5));
