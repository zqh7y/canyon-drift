// how many cameras stand along the first 50,000 px of road, and why candidates were turned down
const fs = require('fs');
const src0 = fs.readFileSync(process.argv[2], 'utf8');
let src = src0.match(/<script>([\s\S]*)<\/script>/)[1];
src = src.replace(/requestAnimationFrame\(frame\);\s*start\(\)\.catch[\s\S]*$/, '');
src += `\nglobalThis.H = { road, ensureRoad, rStartRoad, camAt, COP, padAt, padHalfWidth, nh, TORII, START_BACK };\n})();\n`;
const dummy = new Proxy(function () {}, { get: (t, k) => (k === 'canvas' ? dummyCanvas : k === Symbol.toPrimitive ? () => 0 : dummy), apply: () => dummy, set: () => true });
const dummyCanvas = { width: 1, height: 1, style: {}, getContext: () => dummy, addEventListener() {}, setPointerCapture() {}, getBoundingClientRect: () => ({ left: 0, top: 0, width: 1, height: 1 }) };
globalThis.document = { getElementById: () => dummyCanvas, createElement: () => ({ ...dummyCanvas, style: {}, getContext: () => dummy, appendChild() {} }), addEventListener() {}, body: { appendChild() {} }, hidden: false };
globalThis.window = globalThis; globalThis.addEventListener = () => {}; globalThis.location = { search: '?seed=' + process.argv[3] };
globalThis.innerWidth = 390; globalThis.innerHeight = 844; globalThis.devicePixelRatio = 1; globalThis.Image = class { set src(v) {} }; globalThis.requestAnimationFrame = () => {};
new Function(src)();
const { road, ensureRoad, rStartRoad, camAt, COP, padAt, padHalfWidth, nh } = H;
ensureRoad(-4000); rStartRoad();
while (road.pts[road.fin - 1].s < 52000) ensureRoad(road.pts[road.pts.length - 1].y - 3000);
const why = { cand: 0, k: 0, dirt: 0, pad: 0, early: 0, torii: 0, ok: 0 };
for (let i = COP.at; i < road.fin; i += COP.block) {
  const p = road.pts[i], blk = (i / COP.block) | 0;
  if (p.s > 50000) break;
  if (nh(blk, 611) > COP.camP) continue;
  why.cand++;
  if (p.s < H.START_BACK + 3500) why.early++; else if (p.k > 0.0025) why.k++; else if (p.dirt > 0.5) why.dirt++; else if (padHalfWidth(p.s) || padAt(p.x, p.y, 260)) why.pad++; else if (!camAt(i)) why.torii++; else why.ok++;
}
console.log(JSON.stringify(why));
