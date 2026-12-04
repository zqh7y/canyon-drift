// steady drift on an open circle: does the car hold the angle? usage: node circle.js page ctl slipDeg v R
const fs = require('fs');
const [,, page, ctl, slipD, vS, RS] = process.argv;
let src = fs.readFileSync(page, 'utf8').match(/<script>([\s\S]*)<\/script>/)[1];
src = src.replace(/requestAnimationFrame\(frame\);\s*start\(\)\.catch[\s\S]*$/, '');
if (ctl === 'grid') src = src.replace('=== 0) ctl2(', '=== 0) bestControls(');
src += '\n' + ['manageChunks', 'updateNature', 'blowLeaves', 'emitEffects', 'updateParticles', 'updateAmbience', 'updateCamera', 'shakeTreesNear', 'dropLeaves', 'emitDust', 'emitSpark'].map(n => `function ${n}(){}`).join('\n');
src += `\nfunction forChunksInRect(){}\nglobalThis.H = { car, road, update, updateCar, STATS, TGT, CTL, PH, PCTL, AI, TEST, ensureRoad, rStartRoad, START_BACK, DS };\n})();\n`;
const dummy = new Proxy(function () {}, { get: (t, k) => (k === Symbol.toPrimitive ? () => 0 : dummy), apply: () => dummy, set: () => true });
const cnv = { width: 1, height: 1, style: {}, getContext: () => dummy, addEventListener() {} };
globalThis.document = { getElementById: () => cnv, createElement: () => ({ ...cnv }), addEventListener() {}, body: { appendChild() {} } };
globalThis.window = globalThis; globalThis.addEventListener = () => {}; globalThis.location = { search: '?seed=1' };
globalThis.innerWidth = 390; globalThis.innerHeight = 844; globalThis.Image = class { set src(v) {} }; globalThis.requestAnimationFrame = () => {};
new Function(src)();
const { car, TGT, CTL, TEST, AI } = H;
H.ensureRoad(-4000); H.rStartRoad();
AI.on = false; TEST.noAI = true;
const R = +RS, v0 = +vS, slip = +slipD / 57.3;
car.x = 0; car.y = 0; car.a = 0; car.vx = 0; car.vy = -v0; car.hold = true; car.dir = 1;
// travel direction turns at v/R (right), then a correction toward the circle centre at (R, 0)
TEST.fix = { slip, v: v0, thd: () => { const dx = car.x - R, dy = car.y, d = Math.hypot(dx, dy); const sp = Math.hypot(car.vx, car.vy); return sp / R * (1 + 1.2 * (d - R) / R); } };
let last = 0;
for (let n = 0; n < 60 * 8; n++) {
  if (n === 60) TEST.fix.slip = slip;
  H.planDrive(1 / 60); const nn = Math.max(2, Math.ceil(H.PH.hz / 60 - 0.01)); for (let k = 0; k < nn; k++) H.updateCar(1 / 60 / nn);
  if (n % 15 === 0) console.log((n / 60).toFixed(2), 'v', Math.round(car.speed), 'slip', (car.slip * 57.3).toFixed(1), 'w', car.w.toFixed(2), 'thdA', car.thdA.toFixed(2), 'steer', (CTL.d * 57.3).toFixed(0), 'spin', Math.round(CTL.spin), 'r', Math.round(Math.hypot(car.x - R, car.y)));
}
