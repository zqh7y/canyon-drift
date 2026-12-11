// frame-by-frame smoothness of what is drawn: the car's heading and position at 60 fps.
// residual = difference from a smooth curve through neighbouring frames (what the eye sees as shake)
const fs = require('fs');
const [,, page, seedS, secsS] = process.argv;
let src = fs.readFileSync(page, 'utf8').match(/<script>([\s\S]*)<\/script>/)[1];
src = src.replace(/requestAnimationFrame\(frame\);\s*start\(\)\.catch[\s\S]*$/, '');
src += '\n' + ['manageChunks', 'updateNature', 'blowLeaves', 'emitEffects', 'updateParticles', 'updateAmbience', 'shakeTreesNear', 'dropLeaves', 'emitDust', 'emitSpark'].map(n => `function ${n}(){}`).join('\n');
src += `\nfunction forChunksInRect(){}\nglobalThis.H = { car, road, cam, update, STATS, TEST, ensureRoad, rStartRoad, START_BACK, DS, get T(){return T;} };\n})();\n`;
const dummy = new Proxy(function () {}, { get: (t, k) => (k === Symbol.toPrimitive ? () => 0 : dummy), apply: () => dummy, set: () => true });
const cnv = { width: 1, height: 1, style: {}, getContext: () => dummy, addEventListener() {} };
globalThis.document = { getElementById: () => cnv, createElement: () => ({ ...cnv }), addEventListener() {}, body: { appendChild() {} } };
globalThis.window = globalThis; globalThis.addEventListener = () => {}; globalThis.location = { search: '?seed=' + seedS };
globalThis.innerWidth = 390; globalThis.innerHeight = 844; globalThis.Image = class { set src(v) {} }; globalThis.requestAnimationFrame = () => {};
{ let a = (+seedS * 2654435761) >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
new Function(src)();
const { car, road, cam } = H;
H.ensureRoad(-4000); H.rStartRoad();
const i0 = Math.round(H.START_BACK / H.DS), p0 = road.pts[i0];
car.x = p0.x; car.y = p0.y; car.a = 0; car.hint = i0;
const A = [], X = [], Y = [], CX = [], CY = [];
for (let n = 0; n < +secsS * 60; n++) { H.ensureRoad(car.y - 2400); H.update(1 / 60); A.push(car.a); X.push(car.x); Y.push(car.y); CX.push(car.x - cam.x); CY.push(car.y - cam.y); }
// second difference = frame-to-frame change of the per-frame step (acceleration of what is drawn)
function jerkRms(v, k) { let s = 0, n = 0, big = 0; for (let i = 120; i < v.length - 1; i++) { const d2 = (v[i + 1] - 2 * v[i] + v[i - 1]) * k; s += d2 * d2; n++; if (Math.abs(d2) > (k === 57.3 ? 0.6 : 1.2)) big++; } return [Math.sqrt(s / n).toFixed(3), (100 * big / n).toFixed(1) + '%']; }
console.log(page.split('/').pop().padEnd(22), 'heading 2nd-diff deg/frame² rms,spiky:', jerkRms(A, 57.3).join(' '), '| car on screen 2nd-diff px:', jerkRms(CX, 1).join(' '), jerkRms(CY, 1).join(' '));
