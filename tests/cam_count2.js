const fs = require('fs');
let src = fs.readFileSync(process.argv[2], 'utf8').match(/<script>([\s\S]*)<\/script>/)[1];
src = src.replace(/requestAnimationFrame\(frame\);\s*start\(\)\.catch[\s\S]*$/, '');
src += `\nglobalThis.H = { road, ensureRoad, rStartRoad, camOf, COP };\n})();\n`;
const dummy = new Proxy(function () {}, { get: (t, k) => (k === 'canvas' ? dummyCanvas : k === Symbol.toPrimitive ? () => 0 : dummy), apply: () => dummy, set: () => true });
const dummyCanvas = { width: 1, height: 1, style: {}, getContext: () => dummy, addEventListener() {}, setPointerCapture() {}, getBoundingClientRect: () => ({ left: 0, top: 0, width: 1, height: 1 }) };
globalThis.document = { getElementById: () => dummyCanvas, createElement: () => ({ ...dummyCanvas, style: {}, getContext: () => dummy, appendChild() {} }), addEventListener() {}, body: { appendChild() {} }, hidden: false };
globalThis.window = globalThis; globalThis.addEventListener = () => {}; globalThis.location = { search: '?seed=' + process.argv[3] };
globalThis.innerWidth = 390; globalThis.innerHeight = 844; globalThis.devicePixelRatio = 1; globalThis.Image = class { set src(v) {} }; globalThis.requestAnimationFrame = () => {};
new Function(src)();
const { road, ensureRoad, rStartRoad, camOf, COP } = H;
ensureRoad(-4000); rStartRoad();
while (road.pts[road.fin - 1].s < 52000) ensureRoad(road.pts[road.pts.length - 1].y - 3000);
let n = 0, ss = [];
for (let b = 0; road.pts[(b + 1) * COP.block] && road.pts[(b + 1) * COP.block].s < 50000; b++) { const c = camOf(b); if (c) { n++; ss.push(Math.round(c.p.s)); } }
console.log('cameras in 50,000 px:', n, 'at', ss.join(' '));
