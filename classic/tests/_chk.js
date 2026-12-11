
(() => {
'use strict';

/* =========================================================================
   Canyon Drift — v1
   Top-down endless forest-canyon drift. Hold anywhere to drift.
   Art: Gemini-generated sprites/textures in ./assets
   ========================================================================= */

// ---------------------------------------------------------------- helpers
const TAU = Math.PI * 2;
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const lerp = (a, b, t) => a + (b - a) * t;
const smooth = t => t * t * (3 - 2 * t);
let rand = Math.random;
const RAND0 = rand;
let arand = Math.random;               // the driver's dice (each ghost in the AI lab has its own)
function mulberry32(a) {
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
function hash2(x, y, s) {
  let h = (s ^ Math.imul(x | 0, 374761393) ^ Math.imul(y | 0, 668265263)) | 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  h ^= h >>> 16;
  return h >>> 0;
}
function noise1(x, s) {
  const i = Math.floor(x), f = x - i;
  return lerp(hash2(i, 0, s) / 4294967296, hash2(i + 1, 0, s) / 4294967296, smooth(f)) * 2 - 1;
}
function noise2(x, y, s) {
  const ix = Math.floor(x), iy = Math.floor(y), fx = smooth(x - ix), fy = smooth(y - iy);
  const h = (a, b) => hash2(a, b, s) / 4294967296;
  return lerp(lerp(h(ix, iy), h(ix + 1, iy), fx), lerp(h(ix, iy + 1), h(ix + 1, iy + 1), fx), fy);
}
function wrapAngle(a) { a = (a + Math.PI) % TAU; if (a < 0) a += TAU; return a - Math.PI; }
let MK_N = 0;
function mk(w, h) { MK_N++; const c = document.createElement('canvas'); c.width = Math.max(1, Math.round(w)); c.height = Math.max(1, Math.round(h)); return c; }

// ---------------------------------------------------------------- config
const VIEW_W = 880;          // world units across the screen (camera distance)
const CAM_H = 2400;          // virtual camera height (perspective strength)
const WALL_H = 80;           // canyon wall height
const ROAD_HW = 58;          // road half width
const CURB_W = 9;
const SHOULDER = 22;
const EDGE = ROAD_HW + SHOULDER;   // road centre to guardrail / foot of the cut slope
const DS = 8;                // road sample spacing
const CS = 512;              // chunk size (world units)
const GN = CS / 32;          // 32-unit grid cells per chunk side
const BLEED = 2;             // px of overlap between chunk canvases
const SUN_X = 0.80, SUN_Y = 0.60;   // direction shadows fall
const SHADOW_K = 1.15;       // shadow length per unit of height
const CRUISE = 390;
const CAR_L = 60, CAR_H = 16, CAR_R = 20;   // car length (world units); width comes from the sprite
const FOG_H = 260;
const SEED = (/seed=(\d+)/.exec(location.search) || [])[1] ? +(/seed=(\d+)/.exec(location.search)[1]) : (rand() * 2147483647) | 0;
const persp = h => CAM_H / (CAM_H - h);
const DEBUG = /debug/.test(location.search);

// leaf sprite groups (indices into the 4x4 Gemini leaf sheet)
const ROAD_LEAVES = [0, 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 14, 15, 0, 1, 2, 4, 5, 9, 10, 7];
const TREE_LEAVES = [[7, 13, 6, 12], [7, 13, 6, 12, 2], [2, 6, 8, 12, 15], [0, 1, 4, 9, 10, 14]];
const BUSH_LEAVES = [7, 13, 7, 6];

// ---------------------------------------------------------------- canvas
const cv = document.getElementById('game');
const ctx = cv.getContext('2d', { alpha: false });
let DPR = 1, SW = 1, SH = 1, ZOOM = 1, RES = 0, PX = 1, QUALITY = 1, GW = 1, GH = 1;
const TIERS = [0.42e6, 0.26e6, 0.16e6];   // canvas pixels per tier (lighter tiers also drop extras)
let TIER = 0, MAX_PIX = TIERS[0];
const CAN_FILTER = typeof mk(2, 2).getContext('2d').filter === 'string';

// ---------------------------------------------------------------- assets
const IMG = {}, SIL = new Map();
let SMOKE_NIGHT, SMOKE_LAMP, AMBER, FLAME;
let PINES, TREES, BUSHES, ROCKS, BLDS, LEAVES, CARS, SMOKE, SMOKE_WARM, DUST, FOG, GLOW, BEAM, TAIL;
let SAKURA = null, SAK_TEX = null, PETALS = null, PETAL_PILES = null, PINK_GLOW = null, RED_GLOW = null, BLUE_GLOW = null, FLASH = null;
let carIdx = 0;                        // the red one, unless you picked another (C key / two fingers)
try { const k = +localStorage.getItem('canyonDriftCar'); if (k >= 0 && k < 3) carIdx = k | 0; } catch (e) {}
const NAMES = ['canopy', 'gravel', 'asphalt', 'concrete'];
for (let i = 0; i < 4; i++) NAMES.push('pine_' + i, 'tree_' + i, 'bush_' + i, 'rock_' + i);
for (let i = 0; i < 3; i++) NAMES.push('car_' + i);
for (let i = 0; i < 5; i++) NAMES.push('traffic_' + i);
for (let i = 0; i < 16; i++) NAMES.push('leaf_' + i);
for (let i = 0; i < 8; i++) NAMES.push('bld_' + i);
for (let i = 0; i < 6; i++) NAMES.push('offroad_' + i);
for (let i = 0; i < 6; i++) NAMES.push('sakura_' + i);
for (let i = 0; i < 3; i++) NAMES.push('police_' + i);
NAMES.push('sakura_canopy');

const MAP_ART = /^(canopy|gravel|asphalt|concrete|pine_\d|tree_\d|bush_\d|rock_\d|bld_\d|sakura_\d|sakura_canopy)$/;   // the night touge set
function loadImg(n) {
  return new Promise((res, rej) => {
    const im = new Image();
    im.onload = () => res(im);
    im.onerror = () => rej(new Error('Missing asset: ' + n));
    im.src = (MAP_ART.test(n) ? 'assets_night/' : 'assets/') + n + '.png';
  });
}
function scaled(img, max) {
  const k = Math.min(1, max / Math.max(img.width, img.height));
  const c = mk(img.width * k, img.height * k), g = c.getContext('2d');
  g.imageSmoothingQuality = 'high';
  g.drawImage(img, 0, 0, c.width, c.height);
  return c;
}
function silhouette(src, color, blur) {
  const pad = Math.ceil(blur * 2) + 1;
  const t = mk(src.width + pad * 2, src.height + pad * 2), tg = t.getContext('2d');
  tg.drawImage(src, pad, pad);
  tg.globalCompositeOperation = 'source-in';
  tg.fillStyle = color; tg.fillRect(0, 0, t.width, t.height);
  let out = t;
  if (blur && CAN_FILTER) {
    out = mk(t.width, t.height);
    const g = out.getContext('2d'); g.filter = 'blur(' + blur + 'px)'; g.drawImage(t, 0, 0);
  }
  out.k = out.width / src.width;      // silhouette size relative to its sprite
  return out;
}
function radial(size, stops) {
  const c = mk(size, size), g = c.getContext('2d');
  const gr = g.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
  for (const [o, col] of stops) gr.addColorStop(o, col);
  g.fillStyle = gr; g.fillRect(0, 0, size, size);
  return c;
}
async function prepAssets() {
  const imgs = await Promise.all(NAMES.map(loadImg));
  NAMES.forEach((n, i) => { IMG[n] = imgs[i]; });
  PINES = [0, 1, 2, 3].map(i => scaled(IMG['pine_' + i], 170));
  TREES = [0, 1, 2, 3].map(i => scaled(IMG['tree_' + i], 150));
  BUSHES = [0, 1, 2, 3].map(i => scaled(IMG['bush_' + i], 72));
  ROCKS = [0, 1, 2, 3].map(i => scaled(IMG['rock_' + i], 100));
  LEAVES = [];
  for (let i = 0; i < 16; i++) if (IMG['leaf_' + i]) LEAVES.push(scaled(IMG['leaf_' + i], 24));
  for (const s of [...PINES, ...TREES, ...BUSHES, ...ROCKS]) SIL.set(s, silhouette(s, '#05070c', 3));
  BLDS = [0, 1, 2, 3, 4, 5, 6, 7].map(i => scaled(IMG['bld_' + i], 240));
  for (const s of BLDS) SIL.set(s, silhouette(s, '#05070c', 0));
  SAKURA = [0, 1, 2, 3, 4, 5].map(i => scaled(IMG['sakura_' + i], 200));
  for (const s of SAKURA) SIL.set(s, silhouette(s, '#05070c', 3));
  SAK_TEX = scaled(IMG.sakura_canopy, 640);
  makePetals();
  PINK_GLOW = radial(64, [[0, 'rgba(255,176,212,1)'], [0.45, 'rgba(255,150,196,0.42)'], [1, 'rgba(255,140,190,0)']]);
  // each car: a few pre-shrunk copies, so the per-frame draw never shrinks more than 2x (no shimmer while it spins)
  // every car (yours and the traffic): sizes for each zoom, a moonlit and a lamp-lit version, a shadow
  const tint = (q, col) => { const c = mk(q.width, q.height), g = c.getContext('2d'); g.drawImage(q, 0, 0); g.globalCompositeOperation = 'multiply'; g.fillStyle = col; g.fillRect(0, 0, c.width, c.height); g.globalCompositeOperation = 'destination-in'; g.drawImage(q, 0, 0); return c; };
  const carArt = (src, len, night) => {
    const mips = [];
    for (let h = src.height; h >= 14; h = Math.round(h / 2)) mips.push(scaled(src, h));
    const s64 = scaled(src, 64), sh = silhouette(s64, '#1b0f2f', 2);
    return { mips, dark: mips.map(q => tint(q, night || '#8c96bc')), lit: mips.map(q => tint(q, '#fff1de')), sh, w: len * src.width / src.height, kx: sh.width / s64.width, ky: sh.height / s64.height };
  };
  CARS = [0, 1, 2].map(i => carArt(IMG['car_' + i], CAR_L, '#d9dbe6'));
  TRAFFIC_ART = TRAF_LEN.map((len, i) => carArt(i >= POLICE_KINDS[0] ? IMG['police_' + (i - POLICE_KINDS[0])] : i < CAR_KINDS.length ? IMG['traffic_' + i] : IMG['offroad_' + (i - CAR_KINDS.length)], len));
  SMOKE = radial(64, [[0, 'rgba(255,253,248,1)'], [0.45, 'rgba(255,250,242,0.55)'], [1, 'rgba(255,250,240,0)']]);
  SMOKE_NIGHT = radial(64, [[0, 'rgba(206,215,238,1)'], [0.45, 'rgba(196,206,232,0.55)'], [1, 'rgba(188,200,228,0)']]);
  SMOKE_LAMP = radial(64, [[0, 'rgba(255,236,212,1)'], [0.45, 'rgba(255,230,202,0.55)'], [1, 'rgba(255,224,192,0)']]);
  SMOKE_WARM = radial(64, [[0, 'rgba(255,212,168,1)'], [0.45, 'rgba(255,198,150,0.5)'], [1, 'rgba(255,190,140,0)']]);
  DUST = radial(64, [[0, 'rgba(170,140,102,1)'], [0.5, 'rgba(160,130,96,0.5)'], [1, 'rgba(150,122,90,0)']]);
  FOG = radial(256, [[0, 'rgba(255,246,232,1)'], [0.42, 'rgba(255,240,222,0.55)'], [1, 'rgba(255,236,215,0)']]);
  GLOW = radial(32, [[0, 'rgba(255,244,210,1)'], [0.3, 'rgba(255,222,165,0.55)'], [1, 'rgba(255,205,130,0)']]);
  BEAM = radial(64, [[0, 'rgba(236,240,255,0.9)'], [0.35, 'rgba(214,224,255,0.42)'], [1, 'rgba(200,214,255,0)']]);
  TAIL = radial(32, [[0, 'rgba(255,70,60,1)'], [0.35, 'rgba(255,40,40,0.5)'], [1, 'rgba(255,20,20,0)']]);
  FLAME = radial(32, [[0, 'rgba(255,250,220,1)'], [0.25, 'rgba(255,200,90,0.9)'], [0.6, 'rgba(255,110,30,0.45)'], [1, 'rgba(255,60,10,0)']]);
  AMBER = radial(32, [[0, 'rgba(255,214,120,1)'], [0.35, 'rgba(255,170,50,0.55)'], [1, 'rgba(255,140,20,0)']]);
  RED_GLOW = radial(64, [[0, 'rgba(255,70,60,1)'], [0.35, 'rgba(255,40,40,0.5)'], [1, 'rgba(255,20,20,0)']]);
  BLUE_GLOW = radial(64, [[0, 'rgba(120,170,255,1)'], [0.35, 'rgba(60,120,255,0.5)'], [1, 'rgba(40,90,255,0)']]);
  FLASH = radial(64, [[0, 'rgba(255,255,255,1)'], [0.3, 'rgba(240,246,255,0.55)'], [1, 'rgba(225,238,255,0)']]);
}
function pattern(g, img, unitsPerTexel) {
  const p = g.createPattern(img, 'repeat');
  p.setTransform(new DOMMatrix([unitsPerTexel, 0, 0, unitsPerTexel, 0, 0]));
  return p;
}

// ---------------------------------------------------------------- road
// The road is a dense polyline going "up" (−y) forever. Each sample stores
// tangent/normal, canyon floor half-widths (wl/wr) and rim offsets (rl/rr).
const road = { pts: [], pads: [], fin: 0 };
const START_BACK = 1400;     // straight road behind the start so nothing is empty below the car
const gen = { x: 0, y: START_BACK, a: 0, s: 0, rng: mulberry32(SEED ^ 0x9e3779b9), sincePad: 0, nextPad: 2400, first: true };
// stages: the road takes turns, a whole stage of tarmac, then a whole stage of cherry blossom (sakura: pink trees,
// paper lanterns, red torii gates, petals everywhere), then a whole stage of dirt (offroad: mud, ruts, puddles, no
// paint, hardly a lamp), and so on. A stage ends in a parking lot once it's at least `stage` px long (the first one sooner,
// `first`), and the next stage starts there on the other surface. On the dirt the tyres get less grip (mu), so everything
// slides more; ang: the drift angle there (less: with so little grip a big angle is hard to catch); plan: the share of
// that grip the drivers count on when they pick their speed (a little margin); ramp: the change-over
const DIRT = { mu: 0.72, ang: 0.8, plan: 0.92, first: 2000, stage: 8000, ramp: 150, toastT: 0, seen: 0 };
const STAGE_ORDER = [0, 2, 1], STAGE_NAMES = ['Tarmac', 'Offroad', 'Sakura'];
const STAGE_SUBS = ['Asphalt, full grip', 'Dirt and mud: less grip, more slide', 'Cherry blossom night, full grip'];
const STAGE_COLS = ['#cfe3ff', '#e0a45e', '#ff9fcb'];          // (the stage banner's title)
const stageKind = n => STAGE_ORDER[(n - 1) % STAGE_ORDER.length];
gen.dirt = []; gen.sak = []; gen.bounds = []; gen.stageType = 0; gen.stageS = 0; gen.fStage = 0;
function dirtAt(s) { return rangeAt(gen.dirt, s); }
const sakAt = s => rangeAt(gen.sak, s);
function rangeAt(list, s) {
  let d = 0;
  for (let k = list.length - 1; k >= 0; k--) {
    const r = list[k];
    if (r[1] < s - 400) break;
    d = Math.max(d, smooth(clamp((s - r[0]) / DIRT.ramp, 0, 1)) * smooth(clamp((r[1] - s) / DIRT.ramp, 0, 1)));
  }
  return d;
}
// a lot just went in: if this stage has run long enough, it ends here and the next kind of stage starts
function stageLot() {
  const pd = road.pads[road.pads.length - 1];
  if (!pd || pd.s - gen.stageS < (gen.bounds.length ? DIRT.stage : DIRT.first)) return;
  const close = gen.stageType === 1 ? gen.dirt : gen.stageType === 2 ? gen.sak : null;
  if (close && close.length) close[close.length - 1][1] = pd.s;
  gen.bounds.push(pd.s); gen.stageS = pd.s;
  gen.stageType = stageKind(gen.bounds.length + 1);
  const open = gen.stageType === 1 ? gen.dirt : gen.stageType === 2 ? gen.sak : null;
  if (open) { open.push([pd.s, Infinity]); if (open.length > 8) open.shift(); }
}

function rpush() {
  const a = gen.a;
  road.pts.push({ x: gen.x, y: gen.y, s: gen.s, a, tx: Math.sin(a), ty: -Math.cos(a), nx: Math.cos(a), ny: Math.sin(a), wl: 0, wr: 0, rl: 0, rr: 0 });
}
function rstep(da) {
  gen.a += da * 0.5;
  gen.x += Math.sin(gen.a) * DS; gen.y -= Math.cos(gen.a) * DS;
  gen.a += da * 0.5; gen.s += DS;
  rpush();
}
function rStraight(len) { const n = Math.max(1, Math.round(len / DS)); for (let i = 0; i < n; i++) rstep(0); }
function rCurve(radius, ang) {
  // curvature eases in/out so corners feel smooth to drift through
  const n = Math.max(3, Math.round(Math.abs(ang) * radius / DS * 1.15));
  const w = []; let sum = 0;
  for (let i = 0; i < n; i++) { const t = (i + 0.5) / n; const v = smooth(Math.min(1, Math.min(t, 1 - t) / 0.24)); w.push(v); sum += v; }
  for (let i = 0; i < n; i++) rstep(ang * w[i] / sum);
}
function rPad() {
  // a mountain parking lot (drifters' spot) beside a short straight climb
  if (Math.abs(gen.a) > 0.06) rCurve(340, -gen.a * 0.9);
  rStraight(150);
  const HL = 250, HW = 140;
  rStraight(HL);
  const c = road.pts[road.pts.length - 1], off = 112;
  road.pads.push({
    s: c.s, x: c.x, y: c.y, tx: c.tx, ty: c.ty, nx: c.nx, ny: c.ny, hl: HL, hw: HW,
    circles: [{ x: c.x - c.tx * off, y: c.y - c.ty * off, r: 88 }, { x: c.x + c.tx * off, y: c.y + c.ty * off, r: 88 }]
  });
  rStraight(HL + 150);
}
const MAXA = 1.32;
// The road can wander anywhere (hairpins, switchbacks, hooks that dip back down the hill), so every
// new stretch is checked against everything built before: different stretches never come closer
// than MIN_SEP (centre to centre) unless they are close along the road anyway (SEP_ARC).
const MIN_SEP = 236, SEP_ARC = 400, DIP = 700;
const GG = new Map(), GGS = 128;
const ggk = (bx, by) => bx * 100003 + by;
function ggAdd(i) {
  const p = road.pts[i], k = ggk(Math.floor(p.x / GGS), Math.floor(p.y / GGS));
  let b = GG.get(k); if (!b) { b = []; GG.set(k, b); }
  b.push(i);
}
function ggRemoveFrom(n) {
  for (let i = road.pts.length - 1; i >= n; i--) {
    const p = road.pts[i], b = GG.get(ggk(Math.floor(p.x / GGS), Math.floor(p.y / GGS)));
    if (b && b[b.length - 1] === i) b.pop();
  }
}
function clashes(i) {
  const P = road.pts, p = P[i], bx = Math.floor(p.x / GGS), by = Math.floor(p.y / GGS);
  for (let yy = by - 3; yy <= by + 3; yy++) for (let xx = bx - 3; xx <= bx + 3; xx++) {
    const b = GG.get(ggk(xx, yy)); if (!b) continue;
    for (let k = 0; k < b.length; k++) {
      const q = P[b[k]];
      if (p.s - q.s < SEP_ARC) continue;
      const extra = Math.max(p.pw || 0, q.pw || 0), sep = extra > 0 ? MIN_SEP + extra - 70 : MIN_SEP;
      const dx = q.x - p.x, dy = q.y - p.y;
      if (dx * dx + dy * dy < sep * sep) return true;
    }
  }
  return false;
}
// build one feature; keep it only if it climbs overall, doesn't dip too far and touches nothing
function tryFeature(fn) {
  const P = road.pts, n0 = P.length, st = { x: gen.x, y: gen.y, a: gen.a, s: gen.s, pads: road.pads.length };
  fn();
  let ok = gen.y < st.y - 40;
  for (let i = n0; i < P.length; i++) P[i].pw = padHalfWidth(P[i].s);
  if (!ok) FEAT.why_climb = (FEAT.why_climb || 0) + 1;
  for (let i = n0; i < P.length && ok; i++) {
    if (P[i].y > st.y + DIP) { ok = false; FEAT.why_dip = (FEAT.why_dip || 0) + 1; }
    else if (clashes(i)) { ok = false; FEAT.why_clash = (FEAT.why_clash || 0) + 1; FEAT.clash_at = (FEAT.clash_at || 0) + (P[i].s - st.s); }
    else ggAdd(i);
  }
  if (!ok) {
    ggRemoveFrom(n0);
    P.length = n0; road.pads.length = st.pads;
    gen.x = st.x; gen.y = st.y; gen.a = st.a; gen.s = st.s;
  }
  return ok;
}
function pickSide(r) { return r() < 0.5 + clamp(-gen.x / 2400, -0.4, 0.4) ? 1 : -1; }   // drift back toward the middle
function switchbacks(r, sd) {            // a ladder of real hairpins: nearly flat legs stacked up the mountain
  let side = sd || pickSide(r);
  const n = 2 + ((r() * 3) | 0);
  const leg = () => side * (Math.PI / 2 - 0.04 - r() * 0.16);
  rCurve(115 + r() * 45, leg() - gen.a);
  for (let k = 0; k < n; k++) {
    rStraight(110 + r() * 260);
    side = -side;
    rCurve(124 + r() * 28, leg() - gen.a);          // ~170° hairpin, round through "up"
  }
  rStraight(90 + r() * 200);
  rCurve(115 + r() * 50, (r() - 0.5) * 0.4 - gen.a);
}
function hook(r, sd) {                   // up, round a hairpin, back DOWN the slope, round another, up again
  const side = sd || pickSide(r);
  if (Math.abs(gen.a) > 0.1) rCurve(200, -gen.a);
  rStraight(220 + r() * 220);                    // climb clear of the road below before dipping back
  rCurve(124 + r() * 26, side * (Math.PI - 0.06) - gen.a);
  const down = 40 + r() * 170;
  rStraight(down);
  rCurve(124 + r() * 26, (r() - 0.5) * 0.24 - gen.a);
  rStraight(down + 150 + r() * 160);
}
function steps(r, sd) {                  // sharp 90° corners with short straights between them
  let side = sd || pickSide(r);
  const n = 1 + ((r() * 2) | 0);
  if (Math.abs(gen.a) > 0.1) rCurve(220, -gen.a);
  for (let k = 0; k < n; k++) {
    rStraight(40 + r() * 120);
    rCurve(105 + r() * 55, side * (Math.PI / 2 - r() * 0.15) - gen.a);
    rStraight(70 + r() * 230);
    rCurve(105 + r() * 55, (r() - 0.5) * 0.3 - gen.a);
    if (r() < 0.45) side = -side;
  }
  rStraight(60 + r() * 140);
}
function kinks(r) {                      // quick little zig-zags
  let dir = pickSide(r);
  const n = 3 + ((r() * 4) | 0);
  if (Math.abs(gen.a) > 0.2) rCurve(200, -gen.a * 0.8);
  for (let k = 0; k < n; k++) {
    rCurve(85 + r() * 50, dir * (0.35 + r() * 0.45) - gen.a);
    if (r() < 0.4) rStraight(20 + r() * 60);
    dir = -dir;
  }
  rCurve(140, -gen.a);
}
function sweeper(r) {                    // the long flowing curves
  if (r() < 0.5) {
    const dir = gen.a > 0.3 ? -1 : gen.a < -0.3 ? 1 : pickSide(r);
    const start = -dir * (0.6 + r() * 0.4);
    if (Math.abs(start - gen.a) > 0.15) rCurve(280 + r() * 120, start - gen.a);
    rCurve(600 + r() * 420, dir * (0.7 + r() * 0.5) - gen.a);
  } else {
    let dir = gen.a > 0 ? -1 : 1;
    for (let k = 0, n = 2 + ((r() * 2) | 0); k < n; k++) { rCurve(480 + r() * 300, dir * (0.75 + r() * 0.45) - gen.a); dir = -dir; }
  }
  if (Math.abs(gen.a) > 0.35) rCurve(300, -gen.a * 0.8);
}
const FEAT = {};
function straightRun(r) { rStraight(260 + r() * 360); }
// ---- the drift road (sakura): one bend straight into the next, the other way, again and again
function esses(r) {
  let dir = gen.a > 0.25 ? -1 : gen.a < -0.25 ? 1 : pickSide(r);
  const n = 3 + ((r() * 3) | 0);
  for (let k = 0; k < n; k++) { rCurve(215 + r() * 150, dir * (0.6 + r() * 0.55) - gen.a); dir = -dir; }
  rCurve(280, -gen.a * 0.6);
}
function driftSweep(r) {                 // a long, fast bend (one way and back), held in one drift
  const dir = gen.a > 0.3 ? -1 : gen.a < -0.3 ? 1 : pickSide(r);
  rCurve(330 + r() * 200, dir * (0.9 + r() * 0.45) - gen.a);
  rCurve(330 + r() * 200, -dir * (0.5 + r() * 0.4) - gen.a);
  if (Math.abs(gen.a) > 0.3) rCurve(320, -gen.a * 0.7);
}
function bigHook(r, sd) {                // a big round U-turn back down the hill, and another back up
  const side = sd || pickSide(r);
  if (Math.abs(gen.a) > 0.1) rCurve(260, -gen.a);
  rStraight(120 + r() * 140);
  rCurve(215 + r() * 70, side * (Math.PI - 0.08) - gen.a);
  rStraight(20 + r() * 100);
  rCurve(215 + r() * 70, (r() - 0.5) * 0.3 - gen.a);
  rStraight(60 + r() * 120);
}
// which roads each kind of stage is made of, and how often (tarmac, dirt, sakura). Tarmac and dirt: the old mix.
const ROAD_MIX = [
  [[switchbacks, 0.26], [hook, 0.22], [steps, 0.18], [straightRun, 0.12], [sweeper, 0.22]],                    // tarmac: the old mix, minus the little zig-zags
  [[switchbacks, 0.26], [hook, 0.22], [steps, 0.18], [straightRun, 0.12], [sweeper, 0.22]],                    // dirt: the same
  [[esses, 0.38], [driftSweep, 0.27], [bigHook, 0.2], [sweeper, 0.15]],                                       // sakura: drift road
];
const SIDED = [hook, switchbacks, steps, bigHook];
function pickFeature(roll) {
  const mix = ROAD_MIX[gen.stageType] || ROAD_MIX[0];
  for (const [f, w] of mix) { if (roll < w) return f; roll -= w; }
  return mix[mix.length - 1][0];
}
function rFeature() {
  const r = gen.rng, s0 = gen.s;
  if (gen.sincePad > gen.nextPad && tryFeature(rPad)) { gen.sincePad = 0; gen.nextPad = 4200 + r() * 2800; stageLot(); return; }
  const first = gen.first; gen.first = false;
  let ok = false;
  for (let attempt = 0; attempt < 10 && !ok; attempt++) {
    const f = first && attempt === 0 ? sweeper : pickFeature(r());
    const sd = pickSide(r);
    ok = tryFeature(() => f(r, sd)) || (SIDED.includes(f) && tryFeature(() => f(r, -sd)));
    FEAT[f.name] = (FEAT[f.name] || 0) + (ok ? 1 : 0); FEAT[f.name + '_x'] = (FEAT[f.name + '_x'] || 0) + (ok ? 0 : 1);
  }
  if (!ok) {                             // boxed in: just climb straight up for a bit
    const n0 = road.pts.length;
    if (Math.abs(gen.a) > 0.05) rCurve(240, -gen.a);
    rStraight(240);
    for (let i = n0; i < road.pts.length; i++) { road.pts[i].pw = 0; ggAdd(i); }
  }
  gen.sincePad += gen.s - s0;
}
function padHalfWidth(s) {
  let w = 0;
  for (let k = road.pads.length - 1; k >= 0; k--) {
    const pd = road.pads[k];
    if (pd.s - s > 700) continue;
    if (s - pd.s > 700) break;
    const u = Math.abs(s - pd.s), R = pd.hw + 20, a = pd.hl - pd.hw;
    if (u <= a) w = Math.max(w, R);
    else if (u < a + R) { const q = u - a; w = Math.max(w, Math.sqrt(R * R - q * q)); }
  }
  return w;
}
function finalizeWidths() {
  const P = road.pts, head = gen.s - 760;
  while (road.fin < P.length && P[road.fin].s < head) {
    const p = P[road.fin], s = p.s, prev = road.fin > 0 ? P[road.fin - 1] : null;
    // the road climbs up the screen: the side facing north is the hillside (cut slope + gutter),
    // the other side drops away to the valley (guardrail)
    let up = prev ? prev.up : 1;
    if (p.ny < -0.25) up = 1; else if (p.ny > 0.25) up = -1;
    const pw = padHalfWidth(s);
    let tl = up < 0 ? 1 : 0, tr = up > 0 ? 1 : 0;
    if (pw > 0 || noise1(s / 900, SEED + 51) > 0.6) { tl = 0; tr = 0; }
    p.up = up;
    p.cl = prev ? lerp(prev.cl, tl, 0.09) : tl;
    p.cr = prev ? lerp(prev.cr, tr, 0.09) : tr;
    // signed curvature here (+ = turning right); tight corners get wider asphalt, like real hairpins
    const a0 = P[Math.max(0, road.fin - 3)].a, a1 = P[Math.min(P.length - 1, road.fin + 3)].a;
    p.ks = (a1 - a0) / (6 * DS); p.k = Math.abs(p.ks);
    const hwT = ROAD_HW + 18 * smooth(clamp((p.k - 0.0035) / 0.003, 0, 1));
    p.hw = prev ? lerp(prev.hw, hwT, 0.18) : hwT;
    p.wl = p.wr = Math.max(p.hw + SHOULDER, pw);
    p.rl = (30 + noise1(s / 140, SEED + 31) * 9) * p.cl;
    p.rr = (30 + noise1(s / 150, SEED + 41) * 9) * p.cr;
    const cap = MIN_SEP - 104;
    p.rl = Math.min(p.rl, Math.max(0, cap - p.wl)); p.rr = Math.min(p.rr, Math.max(0, cap - p.wr));
    if (p.k > 0.002) {
      const room = 0.9 / p.k;
      if (p.ks > 0) p.rr = Math.min(p.rr, Math.max(0, room - p.wr)); else p.rl = Math.min(p.rl, Math.max(0, room - p.wl));
    }
    p.conc = noise1(s / 650, SEED + 61) > 0.05;
    p.dirt = dirtAt(s); p.sk = sakAt(s);
    while (gen.fStage < gen.bounds.length && gen.bounds[gen.fStage] <= s) gen.fStage++;
    p.stage = gen.fStage + 1;                // which stage this bit of road is in (its kind: stageKind(p.stage))
    rgAdd(road.fin, p);
    road.fin++;
    if ((road.fin - 1) % COP.block === COP.block - 8) camOf(((road.fin - 1) / COP.block) | 0);   // a stretch is all built: its speed camera, decided now
  }
}
function ensureRoad(yTarget) {
  if (!road.pts.length) rStartRoad();
  while (road.fin < 2 || gen.y > yTarget) { rFeature(); finalizeWidths(); }
}
function rStartRoad() {
  if (road.pts.length) return;
  rpush(); rStraight(START_BACK + 320);
  for (let i = 0; i < road.pts.length; i++) { road.pts[i].pw = 0; ggAdd(i); }
}
function idxForY(y) {
  const P = road.pts; let lo = 0, hi = road.fin - 1;
  if (hi <= 0 || y >= P[0].y) return 0;
  if (y <= P[hi].y) return hi;
  while (hi - lo > 1) { const m = (lo + hi) >> 1; if (P[m].y > y) lo = m; else hi = m; }
  return lo;
}
const RG = new Map(), RGS = 96;
const rgk = (bx, by) => bx * 100003 + by;
function rgAdd(i, p) {
  const k = rgk(Math.floor(p.x / RGS), Math.floor(p.y / RGS));
  let b = RG.get(k);
  if (!b) { b = []; RG.set(k, b); }
  b.push(i);
}
function nearestGrid(x, y) {
  const P = road.pts, bx = Math.floor(x / RGS), by = Math.floor(y / RGS);
  let best = -1, bd = 1e18;
  for (let yy = by - 2; yy <= by + 2; yy++) for (let xx = bx - 2; xx <= bx + 2; xx++) {
    const b = RG.get(rgk(xx, yy));
    if (!b) continue;
    for (let k = 0; k < b.length; k++) { const q = P[b[k]], d = (q.x - x) ** 2 + (q.y - y) ** 2; if (d < bd) { bd = d; best = b[k]; } }
  }
  return best;
}
function roadRuns(x0, y0, x1, y1) {
  const idx = [], a = Math.floor(x0 / RGS), b = Math.floor(x1 / RGS), c = Math.floor(y0 / RGS), d = Math.floor(y1 / RGS);
  for (let by = c; by <= d; by++) for (let bx = a; bx <= b; bx++) { const L = RG.get(rgk(bx, by)); if (L) for (const i of L) idx.push(i); }
  if (!idx.length) return [];
  idx.sort((u, v) => u - v);
  const runs = [], last = road.fin - 1;
  let st = idx[0], en = idx[0];
  for (let k = 1; k < idx.length; k++) { const i = idx[k]; if (i <= en + 4) en = Math.max(en, i); else { runs.push([Math.max(0, st - 3), Math.min(last, en + 3)]); st = en = i; } }
  runs.push([Math.max(0, st - 3), Math.min(last, en + 3)]);
  return runs;
}
const DEAD_PT = Object.freeze({ x: 0, y: 1e9, s: -1e9, a: 0, tx: 0, ty: -1, nx: 1, ny: 0, wl: EDGE, wr: EDGE, rl: 0, rr: 0, hw: ROAD_HW, k: 0, ks: 0, cl: 0, cr: 0, up: 1, conc: false, pw: 0 });
function trimRoad() {
  const cut = Math.min(car.hint - 2600, road.fin - 3000);
  if (!(cut > (road.trimmed || 0))) return;
  for (let i = road.trimmed || 0; i < cut; i++) road.pts[i] = DEAD_PT;
  road.trimmed = cut;
  for (const M of [RG, GG]) for (const [key, list] of M) { if (!list.length || list[list.length - 1] < cut) M.delete(key); }
  // parking lots far behind are forgotten too
  const cs = road.pts[cut].s - 800;
  if (road.pads.length && road.pads[0].s < cs) { const keep = road.pads.filter(pd => pd.s >= cs); road.pads.length = 0; road.pads.push(...keep); }
}
const RI = { i: 0, lat: 0, p: null, far: false };
function roadInfo(x, y, hint) {
  const P = road.pts;
  let i = -1;
  if (hint !== undefined) {           // the car: search around where it was (never jumps to another leg)
    const last = road.fin - 1, a = Math.max(0, hint - 40), b = Math.min(last, hint + 40);
    let bd = 1e18;
    for (let j = a; j <= b; j++) { const d = (P[j].x - x) ** 2 + (P[j].y - y) ** 2; if (d < bd) { bd = d; i = j; } }
    if ((i === a && a > 0) || (i === b && b < last)) { const g = nearestGrid(x, y); if (g >= 0) i = g; }
  } else i = nearestGrid(x, y);
  if (i < 0) { i = idxForY(y); RI.i = i; RI.p = P[i]; RI.lat = 1e5; RI.far = true; return RI; }
  const p = P[i];
  RI.i = i; RI.p = p; RI.lat = (x - p.x) * p.nx + (y - p.y) * p.ny; RI.far = false;
  return RI;
}
function padAt(x, y, inflate) {
  for (let k = road.pads.length - 1; k >= 0; k--) {
    const pd = road.pads[k], dx = x - pd.x, dy = y - pd.y;
    if (dx * dx + dy * dy > 360000) continue;
    const u = dx * pd.tx + dy * pd.ty, v = dx * pd.nx + dy * pd.ny, a = pd.hl - pd.hw;
    const cu = clamp(u, -a, a);
    if (Math.hypot(u - cu, v) - pd.hw <= inflate) return pd;
  }
  return null;
}
function padsNear(x, y, r) { return road.pads.filter(pd => Math.abs(pd.x - x) < r && Math.abs(pd.y - y) < r); }
function stadiumSub(g, pd, inflate) {
  const a = pd.hl - pd.hw, r = pd.hw + inflate, ang = Math.atan2(pd.ty, pd.tx);
  const c1x = pd.x - pd.tx * a, c1y = pd.y - pd.ty * a, c2x = pd.x + pd.tx * a, c2y = pd.y + pd.ty * a;
  g.moveTo(c2x + Math.cos(ang - Math.PI / 2) * r, c2y + Math.sin(ang - Math.PI / 2) * r);
  g.arc(c2x, c2y, r, ang - Math.PI / 2, ang + Math.PI / 2);
  g.arc(c1x, c1y, r, ang + Math.PI / 2, ang + Math.PI * 1.5);
  g.closePath();
}
function stadium(g, pd, inflate) { g.beginPath(); stadiumSub(g, pd, inflate); }
function cutOf(p, side) { return side < 0 ? p.cl : p.cr; }
function jag(s, side, layer) {
  const sd = SEED + (side > 0 ? 100 : 200) + layer * 50;
  return layer ? noise1(s / 11, sd) * 3.5 + noise1(s / 29, sd + 1) * 6 : noise1(s / 17, sd) * 2.5;
}

// ---------------------------------------------------------------- chunks
const chunks = new Map();
const VIS = [];
function getChunk(cx, cy, create) {
  const k = cx * 1048576 + cy;
  let c = chunks.get(k);
  if (!c && create) { c = { cx, cy, k, x0: cx * CS, y0: cy * CS, gen: true, floor: null, leafC: null, fg: null, lg: null, trees: [], ftrees: [], bushes: [], rocks: [], birds: [], leaves: [], grid: null }; chunks.set(k, c); }
  return c;
}
function forChunksInRect(x0, y0, x1, y1, fn) {
  const a = Math.floor(x0 / CS), b = Math.floor(x1 / CS), c = Math.floor(y0 / CS), d = Math.floor(y1 / CS);
  for (let cy = c; cy <= d; cy++) for (let cx = a; cx <= b; cx++) { const ch = chunks.get(cx * 1048576 + cy); if (ch) fn(ch); }
}
const inChunk = (ch, x, y) => x >= ch.x0 && x < ch.x0 + CS && y >= ch.y0 && y < ch.y0 + CS;
const cellIdx = (ch, x, y) => clamp(Math.floor((y - ch.y0) / 32), 0, GN - 1) * GN + clamp(Math.floor((x - ch.x0) / 32), 0, GN - 1);

// ---------------------------------------------------------------- forest: one big repeating layout (3x3 chunks)
// Chunks with no road nearby all show one of 9 pre-drawn tiles, so most of the map costs nothing to build.
const FPER = 3;
let FOREST = null;
const TILES = [], TILEQ = [];
const fq = (cx, cy) => (((cx % FPER) + FPER) % FPER) + (((cy % FPER) + FPER) % FPER) * FPER;
function buildForest() {
  FOREST = [];
  for (let q = 0; q < FPER * FPER; q++) {
    const rnd = mulberry32(hash2(q % FPER, (q / FPER) | 0, SEED + 77)), list = [];
    for (let gy = 0; gy < GN; gy++) for (let gx = 0; gx < GN; gx++) {
      if (rnd() > 0.46) continue;
      const x = (gx + 0.1 + rnd() * 0.8) * 32, y = (gy + 0.1 + rnd() * 0.8) * 32;
      const kr = rnd();
      let img, size, h, set = -1;
      if (kr < 0.6) { const v = rnd(); size = 50 + v * 56; img = PINES[Math.min(3, (v * 4) | 0)]; h = 26 + v * 38 + rnd() * 8; }
      else { set = kr < 0.8 ? (rnd() < 0.5 ? 0 : 1) : (kr < 0.9 ? 2 : 3); img = TREES[set]; size = 60 + rnd() * 32; h = 22 + rnd() * 16; }
      list.push({ x, y, img, size, h, set, rot: (rnd() - 0.5) * 0.5 });
    }
    FOREST.push(list);
  }
}
function* bakeTileJob(q) {
  const qx = q % FPER, qy = (q / FPER) | 0, fake = { cx: qx, cy: qy, x0: qx * CS, y0: qy * CS };
  chunkGeom(fake);
  const c = mk(fake.S, fake.S); c.getContext('2d', { alpha: false }); c.shared = true;
  const g = c.getContext('2d'), X0 = fake.ox, Y0 = fake.oy, E = fake.ext;
  worldXf(g, fake);
  g.fillStyle = pattern(g, IMG.canopy, 1.0); g.fillRect(X0, Y0, E, E);
  g.fillStyle = 'rgba(255,214,150,0.10)'; g.fillRect(X0, Y0, E, E);
  const trees = [];
  for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
    const ox = (qx + dx) * CS, oy = (qy + dy) * CS;
    for (const f of FOREST[fq(qx + dx, qy + dy)]) {
      const x = ox + f.x, y = oy + f.y, r = f.size * 0.75 + f.h * SHADOW_K;
      if (x + r < X0 || x - r > X0 + E || y + r < Y0 || y - r > Y0 + E) continue;
      trees.push({ x, y, img: f.img, sh: SIL.get(f.img), size: f.size, h: f.h, rot: f.rot });
    }
  }
  trees.sort((a, b) => a.h - b.h || a.x - b.x || a.y - b.y);
  let n = 0;
  for (const t of trees) {
    const sl = t.h * SHADOW_K;
    drawSpriteWorld(g, fake, t.sh, t.x + SUN_X * sl, t.y + SUN_Y * sl, t.size * t.sh.k, t.rot, 0.5);
    if (++n % 20 === 0) yield;
  }
  for (const t of trees) { drawSpriteWorld(g, fake, t.img, t.x, t.y, t.size, t.rot, 1); if (++n % 20 === 0) yield; }
  g.setTransform(1, 0, 0, 1, 0, 0);
  TILES[q] = c;
}
function genChunk(ch) {
  if (ch.gen) return;
  ch.gen = true;
  ensureRoad(ch.y0 - 1300);
  const rnd = mulberry32(hash2(ch.cx, ch.cy, SEED));
  const P = road.pts;
  let near = false;
  for (const [iA, iB] of roadRuns(ch.x0 - 420, ch.y0 - 420, ch.x0 + CS + 420, ch.y0 + CS + 420)) for (let i = iA; i <= iB && !near; i++) {
    const p = P[i], m = Math.max(p.wl, p.wr) + 140;
    if (p.x > ch.x0 - m && p.x < ch.x0 + CS + m && p.y > ch.y0 - m && p.y < ch.y0 + CS + m) near = true;
  }
  ch.canyon = near;                 // "canyon" = the road corridor passes through this chunk
  ch.trees = []; ch.ftrees = []; ch.bushes = []; ch.rocks = []; ch.birds = []; ch.leaves = []; ch.grid = null;
  // forest on the plateaus (from the shared repeating layout)
  for (const f of FOREST[fq(ch.cx, ch.cy)]) {
    const x = ch.x0 + f.x, y = ch.y0 + f.y;
    if (ch.canyon) {
      const ri = roadInfo(x, y), p = ri.p, m = f.size * 0.18;
      if (ri.lat > -(p.wl + p.rl - m) && ri.lat < p.wr + p.rr - m) continue;
    }
    const t = newTree(x, y, f.img, f.size, f.h, rnd, f.set); t.rot = f.rot;
    ch.trees.push(t);
  }
  if (!ch.canyon) return;
  const inIdx = [];
  for (const [jA, jB] of roadRuns(ch.x0, ch.y0, ch.x0 + CS, ch.y0 + CS)) for (let j = jA; j <= jB; j++) inIdx.push(j);
  const pick = () => P[inIdx[(rnd() * inIdx.length) | 0]];
  for (let k = 0; k < 14 && inIdx.length; k++) {               // rocks at the foot of natural rock cuts
    const p = pick(), side = rnd() < 0.5 ? -1 : 1;
    if (cutOf(p, side) < 0.6 || p.conc) continue;
    const w = side < 0 ? p.wl : p.wr, lat = side * (w - 4 - rnd() * 8), x = p.x + p.nx * lat, y = p.y + p.ny * lat;
    if (!inChunk(ch, x, y) || padAt(x, y, 30)) continue;
    ch.rocks.push({ x, y, img: ROCKS[(rnd() * 4) | 0], size: 18 + rnd() * 16, rot: (rnd() - 0.5) * 0.6 });
  }
  for (let f = 0; f < 2 && inIdx.length; f++) {                // little flocks of birds resting on the road
    if (rnd() > 0.45) continue;
    const p = pick();
    if (p.s <= START_BACK + 320) continue;
    const lat = (rnd() - 0.5) * 90, x = p.x + p.nx * lat, y = p.y + p.ny * lat;
    if (!inChunk(ch, x, y)) continue;
    const flock = { birds: [] }, n = 3 + ((rnd() * 5) | 0);
    for (let k = 0; k < n; k++) {
      const b = { x: x + (rnd() - 0.5) * 40, y: y + (rnd() - 0.5) * 40, z: 0, a: rnd() * TAU, hop: rnd() * 2, peck: 0, t: rnd() * TAU, flock, ch, size: 1.7 + rnd() * 0.4 };
      flock.birds.push(b); ch.birds.push(b);
    }
  }
  // a light scatter of fallen leaves, mostly along the road edges
  ch.grid = []; for (let i = 0; i < GN * GN; i++) ch.grid.push([]);
  for (const [iA2, iB2] of roadRuns(ch.x0 - EDGE - 20, ch.y0 - EDGE - 20, ch.x0 + CS + EDGE + 20, ch.y0 + CS + EDGE + 20)) for (let i = iA2; i <= iB2; i++) {
    const p = P[i];
    if (p.x < ch.x0 - EDGE || p.x > ch.x0 + CS + EDGE || p.y < ch.y0 - EDGE || p.y > ch.y0 + CS + EDGE) continue;
    const patch = 0.3 + noise2(p.x / 110, p.y / 110, SEED + 7) * 1.15;
    for (let m = 0; m < 2; m++) {
      if (rnd() > 0.42 * patch) continue;
      const side = rnd() < 0.5 ? -1 : 1, w = side < 0 ? p.wl : p.wr;
      const lat = rnd() < 0.68 ? side * (p.hw - 22 + rnd() * (w - p.hw + 18)) : (rnd() * 2 - 1) * (p.hw - 6);
      const along = (rnd() - 0.5) * DS, x = p.x + p.nx * lat + p.tx * along, y = p.y + p.ny * lat + p.ty * along;
      if (!inChunk(ch, x, y)) continue;
      addLeaf(ch, x, y, rnd() * TAU, 18 + rnd() * 9, ROAD_LEAVES[(rnd() * ROAD_LEAVES.length) | 0]);
    }
  }
  for (const pd of padsNear(ch.x0 + CS / 2, ch.y0 + CS / 2, CS)) {
    for (let k = 0; k < 40; k++) {
      const u = (rnd() * 2 - 1) * pd.hl, v = (rnd() * 2 - 1) * pd.hw;
      const x = pd.x + pd.tx * u + pd.nx * v, y = pd.y + pd.ty * u + pd.ny * v;
      if (!inChunk(ch, x, y) || !padAt(x, y, -4)) continue;
      addLeaf(ch, x, y, rnd() * TAU, 18 + rnd() * 9, ROAD_LEAVES[(rnd() * ROAD_LEAVES.length) | 0]);
    }
  }
}
function newTree(x, y, img, size, h, rnd, set) {
  return { x, y, img, sh: SIL.get(img), size, h, rot: (rnd() - 0.5) * 0.5, set, sa: 0, sv: 0, px: 0, py: 1, cool: 0, ph: rnd() * TAU };
}

// ---------------------------------------------------------------- leaves (data + baked canvas)
function addLeaf(ch, x, y, r, s, t) {
  const L = { x, y, r, s, t, alive: true, ch };
  ch.leaves.push(L);
  ch.grid[cellIdx(ch, x, y)].push(L);
  return L;
}
function leafXform(g, ch, x, y, rot) {
  const c = Math.cos(rot) * ch.res, s = Math.sin(rot) * ch.res;
  g.setTransform(c, s, -s, c, (x - ch.ox) * ch.res, (y - ch.oy) * ch.res);
}
function drawLeafInto(ch, L) {
  const g = ch.lg, img = LEAVES[L.t], h = L.s / 2;
  if (ch.res >= 0.9) {
    const sh = SIL.get(img);
    g.globalAlpha = 0.32; leafXform(g, ch, L.x + 1.4, L.y + 1.2, L.r);
    g.drawImage(sh, -h * sh.k, -h * sh.k, L.s * sh.k, L.s * sh.k);
    g.globalAlpha = 1;
  }
  leafXform(g, ch, L.x, L.y, L.r);
  g.drawImage(img, -h, -h, L.s, L.s);
  markDirty(ch, L.x - L.s, L.y - L.s, L.x + L.s + 2, L.y + L.s + 2);
}
function eraseLeafFrom(ch, L) {
  const g = ch.lg, img = LEAVES[L.t], s = L.s * 1.22, h = s / 2;
  g.globalCompositeOperation = 'destination-out'; g.globalAlpha = 1;
  leafXform(g, ch, L.x, L.y, L.r); g.drawImage(img, -h, -h, s, s);
  leafXform(g, ch, L.x + 1.4, L.y + 1.2, L.r); g.drawImage(img, -h, -h, s, s);
  g.globalCompositeOperation = 'source-over';
  markDirty(ch, L.x - L.s, L.y - L.s, L.x + L.s + 2, L.y + L.s + 2);
}
// The floor of each canyon chunk is shown from one composite canvas (ground + leaves).
// Changes are collected as dirty rectangles and re-composited once per frame.
const DIRTY = new Set();
function markDirty(ch, x0, y0, x1, y1) {
  if (!ch.comp || ch.frozen || !ch.floor) return;      // night map: tyre marks go straight into the one image
  const r = ch.res, S = ch.comp.width;
  const a = clamp(Math.floor((x0 - ch.ox) * r) - 1, 0, S), b = clamp(Math.floor((y0 - ch.oy) * r) - 1, 0, S);
  const c = clamp(Math.ceil((x1 - ch.ox) * r) + 1, 0, S), d = clamp(Math.ceil((y1 - ch.oy) * r) + 1, 0, S);
  if (c <= a || d <= b) return;
  const D = ch.dirty;
  if (D) { if (a < D[0]) D[0] = a; if (b < D[1]) D[1] = b; if (c > D[2]) D[2] = c; if (d > D[3]) D[3] = d; }
  else { ch.dirty = [a, b, c, d]; DIRTY.add(ch); }
}
function flushDirty() {
  for (const ch of DIRTY) {
    const D = ch.dirty; ch.dirty = null;
    if (!ch.comp || !D || ch.frozen) continue;
    const w = D[2] - D[0], h = D[3] - D[1];
    ch.cg.drawImage(ch.floor, D[0], D[1], w, h, D[0], D[1], w, h);
    ch.cg.drawImage(ch.leafC, D[0], D[1], w, h, D[0], D[1], w, h);
    ch.cg.drawImage(ch.top, D[0], D[1], w, h, D[0], D[1], w, h);
  }
  DIRTY.clear();
}
function stampLeaf(L) { forChunksInRect(L.x - L.s, L.y - L.s, L.x + L.s, L.y + L.s, ch => { if (ch.lg) drawLeafInto(ch, L); }); }
function killLeaf(L) {
  if (!L.alive) return false;
  L.alive = false;
  const cell = L.ch.grid[cellIdx(L.ch, L.x, L.y)], k = cell.indexOf(L);
  if (k >= 0) { cell[k] = cell[cell.length - 1]; cell.pop(); }
  forChunksInRect(L.x - L.s, L.y - L.s, L.x + L.s, L.y + L.s, ch => { if (ch.lg) eraseLeafFrom(ch, L); });
  return true;
}
function leavesInCircle(x, y, r, fn) {
  const r2 = r * r;
  forChunksInRect(x - r, y - r, x + r, y + r, ch => {
    if (!ch.grid) return;
    const gx0 = clamp(Math.floor((x - r - ch.x0) / 32), 0, GN - 1), gx1 = clamp(Math.floor((x + r - ch.x0) / 32), 0, GN - 1);
    const gy0 = clamp(Math.floor((y - r - ch.y0) / 32), 0, GN - 1), gy1 = clamp(Math.floor((y + r - ch.y0) / 32), 0, GN - 1);
    for (let gy = gy0; gy <= gy1; gy++) for (let gx = gx0; gx <= gx1; gx++) {
      const cell = ch.grid[gy * GN + gx];
      for (let k = 0; k < cell.length; k++) {
        const L = cell[k], dx = L.x - x, dy = L.y - y;
        if (dx * dx + dy * dy < r2) fn(L);
      }
    }
  });
}

// ---------------------------------------------------------------- baking the canyon floor
// a polyline at a lateral offset, only where keep(p) is true (several runs)
function pathRuns(g, i0, i1, off, keep, dx = 0, dy = 0) {
  const P = road.pts;
  g.beginPath();
  let open = false;
  for (let i = i0; i <= i1; i++) {
    const p = P[i];
    if (!keep(p)) { open = false; continue; }
    const o = off(p), x = p.x + p.nx * o + dx, y = p.y + p.ny * o + dy;
    if (!open) { g.moveTo(x, y); open = true; } else g.lineTo(x, y);
  }
}
function pathRunsM(g, runs, off, keep, dx = 0, dy = 0) {
  const P = road.pts;
  g.beginPath();
  for (const [i0, i1] of runs) {
    let open = false;
    for (let i = i0; i <= i1; i++) {
      const p = P[i];
      if (!keep(p)) { open = false; continue; }
      const o = off(p), x = p.x + p.nx * o + dx, y = p.y + p.ny * o + dy;
      if (!open) { g.moveTo(x, y); open = true; } else g.lineTo(x, y);
    }
  }
}
function pathOffsetM(g, runs, f) {
  const P = road.pts;
  g.beginPath();
  for (const [i0, i1] of runs) for (let i = i0; i <= i1; i++) {
    const p = P[i], o = f(p), x = p.x + p.nx * o, y = p.y + p.ny * o;
    if (i === i0) g.moveTo(x, y); else g.lineTo(x, y);
  }
}
function pathOffset(g, i0, i1, f) {
  const P = road.pts;
  g.beginPath();
  for (let i = i0; i <= i1; i++) {
    const p = P[i], o = f(p), x = p.x + p.nx * o, y = p.y + p.ny * o;
    if (i === i0) g.moveTo(x, y); else g.lineTo(x, y);
  }
}
function drawCurbs(g, i0, i1) {
  const P = road.pts, off = ROAD_HW + CURB_W / 2;
  g.lineCap = 'butt'; g.lineJoin = 'round';
  for (const side of [-1, 1]) {
    g.lineWidth = CURB_W;
    pathOffset(g, i0, i1, () => side * off); g.strokeStyle = '#ebe5d8'; g.stroke();
    g.beginPath();
    let open = false;
    for (let i = i0; i < i1; i++) {
      const p = P[i], q = P[i + 1];
      if ((Math.floor((p.s + 0.01) / 16) & 1) === 0) { open = false; continue; }
      if (!open) { g.moveTo(p.x + p.nx * off * side, p.y + p.ny * off * side); open = true; }
      g.lineTo(q.x + q.nx * off * side, q.y + q.ny * off * side);
    }
    g.strokeStyle = '#c2453a'; g.stroke();
    g.lineWidth = 1.4;
    pathOffset(g, i0, i1, () => side * (ROAD_HW + CURB_W + 0.6)); g.strokeStyle = 'rgba(20,14,12,0.35)'; g.stroke();
  }
}
// the parking bays: two along each edge of the far half of the lot (the donut circle is in the near half), where
// the traffic and the police park, nose to tail, a car length and a half apart
const SPOT_U = [25, 125], SPOT_IN = 32;
function drawPadMarks(g, pd) {
  // parking lot: white border, the parking bays, old donut marks from local drifters
  stadium(g, pd, -6); g.lineWidth = 2.4; g.strokeStyle = 'rgba(236,232,222,0.7)'; g.stroke();
  g.lineWidth = 2.2; g.strokeStyle = 'rgba(236,232,222,0.65)';
  g.beginPath();
  const at = (u, v) => [pd.x + pd.tx * u + pd.nx * v, pd.y + pd.ty * u + pd.ny * v];
  for (const side of [-1, 1]) for (const u of SPOT_U) {      // each bay: its line on the lot side, and its two ends
    const vi = side * (pd.hw - SPOT_IN - 19), vo = side * (pd.hw - SPOT_IN + 12);
    const q = [at(u - 40, vo), at(u - 40, vi), at(u + 40, vi), at(u + 40, vo)];
    g.moveTo(q[0][0], q[0][1]); for (let m = 1; m < 4; m++) g.lineTo(q[m][0], q[m][1]);
  }
  g.stroke();
  for (const c of pd.circles) {
    for (let k = 0; k < 4; k++) {
      g.beginPath();
      g.ellipse(c.x + (k - 1.5) * 5, c.y + (k % 2 ? 4 : -3), c.r * (0.62 + k * 0.07), c.r * (0.58 + k * 0.08), k * 0.7, 0, TAU);
      g.lineWidth = 4.5; g.strokeStyle = 'rgba(18,16,20,0.09)'; g.stroke();
    }
  }
}
function drawWallShadows(g, i0, i1) {
  const P = road.pts, sx = SUN_X * WALL_H * SHADOW_K, sy = SUN_Y * WALL_H * SHADOW_K;
  for (const side of [-1, 1]) {
    for (const [k, a] of [[1.0, 0.15], [0.84, 0.14], [0.68, 0.12]]) {
      g.beginPath();
      for (let i = i0; i <= i1; i++) {
        const p = P[i], w = (side < 0 ? p.wl : p.wr) * side;
        if (i === i0) g.moveTo(p.x + p.nx * w, p.y + p.ny * w); else g.lineTo(p.x + p.nx * w, p.y + p.ny * w);
      }
      for (let i = i1; i >= i0; i--) {
        const p = P[i], w = (side < 0 ? p.wl + p.rl : p.wr + p.rr) * side, c = cutOf(p, side);
        g.lineTo(p.x + p.nx * w + sx * k * c, p.y + p.ny * w + sy * k * c);
      }
      g.closePath(); g.fillStyle = 'rgba(30,18,52,' + a + ')'; g.fill();
    }
  }
}
function drawSpriteWorld(g, ch, img, x, y, size, rot, alpha) {
  const c = Math.cos(rot) * ch.res, s = Math.sin(rot) * ch.res;
  g.setTransform(c, s, -s, c, (x - ch.ox) * ch.res, (y - ch.oy) * ch.res);
  g.globalAlpha = alpha;
  const w = size, h = size * img.height / img.width;
  g.drawImage(img, -w / 2, -h / 2, w, h);
  g.globalAlpha = 1;
}
// chunk canvases are reused (no new canvases while driving) and baked at exactly the screen's pixels per unit
const POOL = { o: [], a: [] };
function acquire(S, opaque) {
  const pool = opaque ? POOL.o : POOL.a;
  while (pool.length) {
    const c = pool.pop();
    if (c.width !== S || c.height !== S) continue;
    const g = c.getContext('2d');
    if (g.reset) g.reset();
    else {
      for (let i = 0; i < 6; i++) g.restore();
      g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
      g.setLineDash([]); g.lineJoin = 'miter'; g.lineCap = 'butt'; g.lineWidth = 1; g.clearRect(0, 0, S, S);
    }
    return c;
  }
  const c = mk(S, S); c.opaque = opaque;
  c.getContext('2d', { alpha: !opaque });
  return c;
}
function freeCanvas(c) { if (c && !c.shared) { c.width = 0; c.height = 0; } }   // gives the memory back right away
function releaseCanvas(c) {
  if (!c || c.shared) return;
  const pool = c.opaque ? POOL.o : POOL.a;
  if (pool.length < 28) pool.push(c); else freeCanvas(c);
}
function releaseChunk(ch) {
  releaseCanvas(ch.top); releaseCanvas(ch.floor); releaseCanvas(ch.leafC); releaseCanvas(ch.comp);
  ch.top = ch.floor = ch.leafC = ch.comp = null; ch.fg = ch.lg = ch.cg = null; ch.topDone = false; ch.dirty = null; ch.frozen = false; ch.crowns = null;
}
let RES_LOCKED = false;
function chunkGeom(ch) {
  RES_LOCKED = true;
  const res = RES, S = Math.round(CS * res) + BLEED * 2;
  ch.res = res; ch.ox = ch.x0 - BLEED / res; ch.oy = ch.y0 - BLEED / res; ch.ext = S / res; ch.S = S;
}
function worldXf(g, ch) { g.setTransform(ch.res, 0, 0, ch.res, -ch.ox * ch.res, -ch.oy * ch.res); }
// things from this chunk and its neighbours that reach into this chunk's canvas
function gather(ch, key, reach) {
  const out = [], X0 = ch.ox, Y0 = ch.oy, E = ch.ext;
  for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
    const n = getChunk(ch.cx + dx, ch.cy + dy, false);
    if (!n || !n[key]) continue;
    for (const t of n[key]) {
      const r = reach(t);
      if (t.x + r < X0 || t.x - r > X0 + E || t.y + r < Y0 || t.y - r > Y0 + E) continue;
      out.push(t);
    }
  }
  return out;
}
function bakeWalls(g, i0, i1) {
  const P = road.pts;
  for (const side of [-1, 1]) {
    const B = [], R = [], F = [], C = [], K = [];
    for (let i = i0; i <= i1; i += 2) {
      const p = P[i], w = side < 0 ? p.wl : p.wr, r = side < 0 ? p.rl : p.rr, c = cutOf(p, side);
      const ob = (w + jag(p.s, side, 0) * c) * side, orr = (w + r + jag(p.s, side, 1) * c) * side;
      B.push(p.x + p.nx * ob, p.y + p.ny * ob); R.push(p.x + p.nx * orr, p.y + p.ny * orr);
      F.push(clamp(0.5 - 0.62 * (-side * p.nx * SUN_X - side * p.ny * SUN_Y), 0, 1)); C.push(c); K.push(p.conc);
    }
    const n = F.length;
    let cur = '';
    g.beginPath();
    for (let q = 0; q < n - 1; q++) {
      if (C[q] + C[q + 1] < 0.04) continue;
      const col = (K[q] ? CONCC : WALLC)[Math.round((F[q] + F[q + 1]) * 12)];
      if (col !== cur) { if (cur) g.fill(); g.fillStyle = col; g.beginPath(); cur = col; }
      g.moveTo(B[q * 2], B[q * 2 + 1]); g.lineTo(B[q * 2 + 2], B[q * 2 + 3]);
      g.lineTo(R[q * 2 + 2], R[q * 2 + 3]); g.lineTo(R[q * 2], R[q * 2 + 1]); g.closePath();
    }
    if (cur) g.fill();
    // detail: rock strata, or the concrete lattice frame typical of Japanese mountain roads
    g.lineWidth = 1.6;
    for (const f of [0.34, 0.66]) {
      g.beginPath(); let open = false;
      for (let q = 0; q < n; q++) {
        if (C[q] < 0.3) { open = false; continue; }
        const ff = K[q] ? f : f + Math.sin(q * 0.7 + f * 9) * 0.05;
        const x = lerp(B[q * 2], R[q * 2], ff), y = lerp(B[q * 2 + 1], R[q * 2 + 1], ff);
        if (!open) { g.moveTo(x, y); open = true; } else g.lineTo(x, y);
      }
      g.strokeStyle = 'rgba(34,20,30,0.26)'; g.stroke();
    }
    g.beginPath();
    for (let q = 0; q < n; q += 1) {
      if (!K[q] || C[q] < 0.3) continue;
      g.moveTo(B[q * 2], B[q * 2 + 1]); g.lineTo(R[q * 2], R[q * 2 + 1]);
    }
    g.strokeStyle = 'rgba(60,62,66,0.35)'; g.stroke();
    g.lineWidth = 3; g.strokeStyle = 'rgba(18,10,22,0.4)';
    g.beginPath(); let open = false;
    for (let q = 0; q < n; q++) {
      if (C[q] < 0.3) { open = false; continue; }
      if (!open) { g.moveTo(B[q * 2], B[q * 2 + 1]); open = true; } else g.lineTo(B[q * 2], B[q * 2 + 1]);
    }
    g.stroke();
  }
}
// Layer 1 ("top"): forest, cliffs and floor plants. Transparent over the canyon floor.
function* bakeTopJob(ch) {
  for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
    const n = getChunk(ch.cx + dx, ch.cy + dy, true);
    if (!n.gen) { genChunk(n); yield 0; }
  }
  BAKES++;
  chunkGeom(ch);
  if (!ch.canyon) {
    const q = fq(ch.cx, ch.cy);
    if (!TILES[q]) yield* bakeTileJob(q);
    ch.top = TILES[q]; ch.topDone = true; return;
  }
  const top = acquire(ch.S, !ch.canyon), g = top.getContext('2d');
  const X0 = ch.ox, Y0 = ch.oy, E = ch.ext;
  worldXf(g, ch);
  g.fillStyle = pattern(g, IMG.canopy, 1.0); g.fillRect(X0, Y0, E, E);
  g.fillStyle = 'rgba(255,214,150,0.10)'; g.fillRect(X0, Y0, E, E);
  const trees = gather(ch, 'trees', t => t.size * 0.75 + t.h * SHADOW_K);
  trees.sort((a, b) => a.h - b.h || a.x - b.x || a.y - b.y);
  let n = 0;
  for (const t of trees) {
    const sl = t.h * SHADOW_K;
    drawSpriteWorld(g, ch, t.sh, t.x + SUN_X * sl, t.y + SUN_Y * sl, t.size * t.sh.k, t.rot, 0.5);
    if (++n % 20 === 0) yield;
  }
  worldXf(g, ch);
  if (ch.canyon) {
    const P = road.pts, runs = roadRuns(ch.ox - 360, ch.oy - 360, ch.ox + ch.ext + 360, ch.oy + ch.ext + 360).map(([u, v]) => [u - (u & 1), v]);
    const rimO = (p, side) => side * ((side < 0 ? p.wl + p.rl : p.wr + p.rr) + jag(p.s, side, 1) * cutOf(p, side));
    // open up the canyon (floor + cliffs), then paint the cliffs back in
    g.globalCompositeOperation = 'destination-out'; g.fillStyle = '#000';
    for (const [i0, i1] of runs) {
      g.beginPath();
      for (let i = i0; i <= i1; i += 2) { const p = P[i], o = rimO(p, -1); if (i === i0) g.moveTo(p.x + p.nx * o, p.y + p.ny * o); else g.lineTo(p.x + p.nx * o, p.y + p.ny * o); }
      for (let i = i1 - ((i1 - i0) & 1); i >= i0; i -= 2) { const p = P[i], o = rimO(p, 1); g.lineTo(p.x + p.nx * o, p.y + p.ny * o); }
      g.closePath(); g.fill();
    }
    g.globalCompositeOperation = 'source-over';
    yield;
    for (const [i0, i1] of runs) bakeWalls(g, i0, i1);
    yield;
    worldXf(g, ch);
    g.lineJoin = 'round';
    for (const side of [-1, 1]) {
      g.beginPath();
      for (const [i0, i1] of runs) for (let i = i0; i <= i1; i += 2) { const p = P[i], o = rimO(p, side); if (i === i0) g.moveTo(p.x + p.nx * o, p.y + p.ny * o); else g.lineTo(p.x + p.nx * o, p.y + p.ny * o); }
      g.lineWidth = 10; g.strokeStyle = 'rgba(8,16,10,0.26)'; g.stroke();
      g.beginPath();
      for (const [i0, i1] of runs) {
        let open = false;
        for (let i = i0; i + 2 <= i1; i += 2) {
          const p = P[i], q = P[i + 2];
          const bb = clamp(0.5 - 0.62 * (-side * p.nx * SUN_X - side * p.ny * SUN_Y), 0, 1);
          if (bb < 0.55 || cutOf(p, side) < 0.4) { open = false; continue; }
          const o1 = rimO(p, side), o2 = rimO(q, side);
          if (!open) { g.moveTo(p.x + p.nx * o1, p.y + p.ny * o1); open = true; }
          g.lineTo(q.x + q.nx * o2, q.y + q.ny * o2);
        }
      }
      g.lineWidth = 2.4; g.strokeStyle = 'rgba(255,224,170,0.55)'; g.stroke();
    }
    yield;
    worldXf(g, ch); g.lineJoin = 'round'; g.globalAlpha = 1;
    // white guardrails on the valley side (shadow, rail, posts)
    for (const side of [-1, 1]) {
      const keep = p => cutOf(p, side) < 0.5;
      const off = p => side * ((side < 0 ? p.wl : p.wr) - 3);
      pathRunsM(g, runs, off, keep, SUN_X * 3.5, SUN_Y * 3.5);
      g.lineWidth = 3.6; g.strokeStyle = 'rgba(18,12,30,0.4)'; g.stroke();
      pathRunsM(g, runs, off, keep);
      g.lineWidth = 3; g.strokeStyle = '#efede7'; g.stroke();
      g.setLineDash([2.6, 15]); g.lineWidth = 4.2; g.strokeStyle = '#77736d'; g.stroke(); g.setLineDash([]);
    }
    // red/white chevron boards along the outside of tight corners
    for (const side of [-1, 1]) {
      const keep = p => p.k > 0.0045 && side === -Math.sign(p.ks);
      pathRunsM(g, runs, p => side * ((side < 0 ? p.wl : p.wr) - 7), keep);
      g.lineWidth = 6; g.strokeStyle = '#f1ede4'; g.stroke();
      g.setLineDash([9, 9]); g.strokeStyle = '#cf3f36'; g.stroke(); g.setLineDash([]);
    }
    for (const t of gather(ch, 'bushes', t => t.size)) drawSpriteWorld(g, ch, t.img, t.x, t.y, t.size, 0, 1);
    for (const t of gather(ch, 'ftrees', t => t.size)) drawSpriteWorld(g, ch, t.img, t.x, t.y, t.size, 0, 1);
    yield;
  }
  for (const t of trees) {
    drawSpriteWorld(g, ch, t.img, t.x, t.y, t.size, t.rot, 1);
    if (++n % 20 === 0) yield;
  }
  g.setTransform(1, 0, 0, 1, 0, 0);
  ch.top = top; ch.topDone = true;
}
// Layer 0: canyon floor (ground, road, paint, shadows) + leaves, then the composite we draw.
function* bakeFloorJob(ch) {
  const S = ch.S, res = ch.res;
  ch.floor = acquire(S, true); ch.leafC = acquire(S, false);
  const g = ch.floor.getContext('2d');
  const X0 = ch.ox, Y0 = ch.oy, E = ch.ext, world = () => worldXf(g, ch);
  world();
  const P = road.pts;
  const runs = roadRuns(X0 - 320, Y0 - 320, X0 + E + 320, Y0 + E + 320);
  g.fillStyle = pattern(g, IMG.grass, 0.7); g.fillRect(X0, Y0, E, E);
  g.fillStyle = 'rgba(14,30,36,0.30)'; g.fillRect(X0, Y0, E, E);
  g.lineJoin = 'round'; g.lineCap = 'butt';
  for (const side of [-1, 1]) {
    pathOffsetM(g, runs, p => side * ((side < 0 ? p.wl : p.wr) - 8));
    g.lineWidth = 30; g.strokeStyle = 'rgba(66,50,38,0.32)'; g.stroke();
  }
  const pads = padsNear(ch.x0 + CS / 2, ch.y0 + CS / 2, CS + 500);
  const ribbon = (extra) => {
    g.beginPath();
    for (const [i0, i1] of runs) {
      for (let i = i0; i <= i1; i++) { const p = P[i], o = -(p.hw + extra); if (i === i0) g.moveTo(p.x + p.nx * o, p.y + p.ny * o); else g.lineTo(p.x + p.nx * o, p.y + p.ny * o); }
      for (let i = i1; i >= i0; i--) { const p = P[i], o = p.hw + extra; g.lineTo(p.x + p.nx * o, p.y + p.ny * o); }
      g.closePath();
    }
  };
  ribbon(7); g.fillStyle = 'rgba(38,32,28,0.34)'; g.fill();
  const asp = pattern(g, IMG.asphalt, 0.55);
  for (const pd of pads) {
    stadium(g, pd, CURB_W + 9); g.fillStyle = 'rgba(38,32,28,0.32)'; g.fill();
    stadium(g, pd, 0); g.fillStyle = asp; g.fill();
  }
  ribbon(1); g.fillStyle = asp; g.fill();
  g.fillStyle = 'rgba(22,26,44,0.10)'; g.fill();
  yield;
  world();
  // old drift marks left by other drifters through the tight corners
  g.lineWidth = 5; g.lineCap = 'round';
  for (const [f, a] of [[0.22, 0.08], [0.4, 0.07], [0.58, 0.05]]) {
    pathRunsM(g, runs, p => -Math.sign(p.ks) * p.hw * f, p => p.k > 0.0022 && !(p.dirt > 0.5));
    g.strokeStyle = 'rgba(16,14,18,' + a + ')'; g.stroke();
  }
  g.lineCap = 'butt';
  for (const pd of pads) { stadium(g, pd, 0); g.fillStyle = 'rgba(22,26,44,0.10)'; g.fill(); }
  g.save();
  if (pads.length) {
    g.beginPath(); g.rect(X0 - 10, Y0 - 10, E + 20, E + 20);
    for (const pd of pads) stadiumSub(g, pd, -2);
    g.clip('evenodd');
  }
  // Japanese mountain road paint: solid white edge lines, solid yellow centre line (no overtaking)
  g.lineWidth = 2.6;
  for (const side of [-1, 1]) { pathOffsetM(g, runs, p => side * (p.hw - 4)); g.strokeStyle = 'rgba(238,234,226,0.78)'; g.stroke(); }
  pathOffsetM(g, runs, () => 0);
  g.lineWidth = 3; g.strokeStyle = 'rgba(226,170,52,0.88)'; g.stroke();
  g.restore();
  yield;
  world();
  // concrete drain gutter at the foot of cut slopes
  for (const side of [-1, 1]) {
    pathRunsM(g, runs, p => side * ((side < 0 ? p.wl : p.wr) - 6), p => cutOf(p, side) > 0.5);
    g.lineWidth = 8; g.strokeStyle = '#9c9d96'; g.stroke();
    g.lineWidth = 1.8; g.strokeStyle = 'rgba(60,60,56,0.8)'; g.stroke();
  }
  for (const pd of pads) drawPadMarks(g, pd);
  yield;
  world();
  for (const [i0, i1] of runs) drawWallShadows(g, i0, i1);
  ch.maxI = runs.length ? runs[runs.length - 1][1] : -1;
  for (const r of gather(ch, 'rocks', r => r.size)) {
    const sh = SIL.get(r.img), sl = r.size * 0.38 * SHADOW_K;
    drawSpriteWorld(g, ch, sh, r.x + SUN_X * sl, r.y + SUN_Y * sl, r.size * sh.k, r.rot, 0.45);
    drawSpriteWorld(g, ch, r.img, r.x, r.y, r.size, r.rot, 1);
  }
  for (const t of gather(ch, 'bushes', t => t.size + t.h * SHADOW_K).concat(gather(ch, 'ftrees', t => t.size + t.h * SHADOW_K))) {
    const sl = t.h * SHADOW_K;
    drawSpriteWorld(g, ch, t.sh, t.x + SUN_X * sl, t.y + SUN_Y * sl, t.size * t.sh.k, 0, 0.42);
  }
  world();
  yield;
  ch.lg = ch.leafC.getContext('2d');
  let n = 0;
  for (const L of gather(ch, 'leaves', L => L.s)) {
    if (!L.alive) continue;
    drawLeafInto(ch, L);
    if (++n % 60 === 0) yield;
  }
  void res;
  ch.comp = acquire(S, true); ch.cg = ch.comp.getContext('2d');
  ch.cg.drawImage(ch.floor, 0, 0); ch.cg.drawImage(ch.leafC, 0, 0); ch.cg.drawImage(ch.top, 0, 0);
  ch.fg = g;
}
// ---------------------------------------------------------------- the night touge map
// One image per chunk, painted once: pine forest, a gravel clearing, the road and its paint, kerbs,
// guardrails, trees along the forest edge, and street lamps. Then the whole picture is lit: a moonlit
// blue everywhere, warm sodium light pooled under each lamp. Reflectors and lamp heads glow on top.
const NIGHT = { ambient: '#353f5c', lampGap: 300, lampR: 200, lampCol: 'rgba(255,186,105,', treeStep: 3 };
// how far inside the road's edge a tree's crown may hang over it (forest, sakura): over the kerb, the edge line and a
// little of the lane, never out into the middle
const TREE_OVER = { forest: 12, sak: 16 };
const nh = (i, k) => { let h = Math.imul(i ^ (k * 0x9e3779b1), 0x85ebca6b) ^ SEED; h ^= h >>> 13; h = Math.imul(h, 0xc2b2ae35); h ^= h >>> 16; return (h >>> 0) / 4294967296; };
// is (x, y) clear of every road (and parking lot) by at least `gap` beyond its walls?
function offRoad(x, y, gap) {
  const j = nearestGrid(x, y);
  if (j >= 0) {
    const q = road.pts[j], lat = (x - q.x) * q.nx + (y - q.y) * q.ny, along = (x - q.x) * q.tx + (y - q.y) * q.ty;
    if (Math.abs(along) < 40 && (lat > 0 ? lat < q.wr + gap : -lat < q.wl + gap)) return false;
    if (Math.hypot(x - q.x, y - q.y) < Math.max(q.wl, q.wr) + gap) return false;
  }
  return !padAt(x, y, gap + 10);
}
// buildings: now and then a house, a shed or a little shop back from the road in a clearing, sometimes a few
// together (a hamlet), so the forest isn't all trees. Each hangs off one road point, so whichever map piece draws it,
// it's the same one. step: road points between spots; hamlet: points per stretch that is or isn't a hamlet
const BLD = { step: 15, hamlet: 160, hamletP: 0.4, inP: 0.7, soloP: 0.05 };
// the 8 pictures (assets_night/bld_N.png, made in Gemini): how long each stands along the road (px), what it is
// (0 house, 1 shed, 2 shop, 3 shrine), how often it turns up, and a shop's light
const BLD_ART = [
  { L: 104, kind: 0, w: 3 },                          // blue tiled house
  { L: 100, kind: 0, w: 3 },                          // farmhouse, red tin roof
  { L: 96, kind: 1, w: 2 },                           // rusty shed
  { L: 126, kind: 2, w: 2, sign: '120,210,255' },     // convenience store
  { L: 112, kind: 2, w: 2, sign: '255,120,70' },      // noodle shop
  { L: 112, kind: 0, w: 3 },                          // two-storey house, blue roof
  { L: 118, kind: 1, w: 1.5 },                        // car workshop
  { L: 88, kind: 3, w: 1 }                            // shrine and its torii
];
const BLD_W = BLD_ART.reduce((t, a) => t + a.w, 0);
function bldBase(i) {                       // the dice for spot i (no checks yet)
  if (i < 0 || i % BLD.step || !BLDS || nh(i, 302) > (nh(Math.floor(i / BLD.hamlet), 301) < BLD.hamletP ? BLD.inP : BLD.soloP)) return null;
  let r = nh(i, 304) * BLD_W, k = 0;
  if (road.pts[i] && road.pts[i].sk > 0.5) { r = nh(i, 304); k = r < 0.5 ? 7 : r < 0.67 ? 0 : r < 0.84 ? 1 : 5; }   // the sakura: shrines, and houses
  else while (k < BLD_ART.length - 1 && r >= BLD_ART[k].w) { r -= BLD_ART[k].w; k++; }
  const art = BLD_ART[k], img = BLDS[k], L = art.L * 1.3 * (0.92 + nh(i, 305) * 0.16);
  return { side: nh(i, 303) < 0.5 ? -1 : 1, k, art, img, type: art.kind, L, D: L * img.height / img.width };
}
function bldGeo(i) {                        // spot i's building where it would stand (no checks yet)
  const P = road.pts, p = P[i], b = bldBase(i);
  if (!b || !p || p.stage === undefined) return null;
  const w = b.side < 0 ? p.wl : p.wr, off = w + 30 + nh(i, 307) * 60 + b.D / 2;
  const rot = Math.atan2(p.ty, p.tx) + (nh(i, 308) - 0.5) * 0.2;
  return Object.assign(b, { x: p.x + p.nx * b.side * off, y: p.y + p.ny * b.side * off, rot, c: Math.cos(rot), s: Math.sin(rot), i, R: Math.hypot(b.L, b.D) / 2 });
}
function buildingAt(i) {
  const b = bldGeo(i);
  if (!b) return null;
  for (const j of [i - BLD.step, i - 2 * BLD.step]) {        // never on top of the ones just before (bends squeeze them together)
    const q = j >= 0 ? bldGeo(j) : null;
    if (q && Math.hypot(q.x - b.x, q.y - b.y) < (q.R + b.R) * 0.85 + 10) return null;
  }
  for (const [u, v] of [[0, 0], [1, 1], [1, -1], [-1, 1], [-1, -1], [1, 0], [-1, 0], [0, 1], [0, -1]]) {   // clear of every road and lot
    const hx = u * (b.L / 2 + 8), hy = v * (b.D / 2 + 8);
    if (!offRoad(b.x + b.c * hx - b.s * hy, b.y + b.s * hx + b.c * hy, 12)) return null;
  }
  return Object.assign(b, { lit: nh(i, 309) < (b.type === 1 ? 0.5 : b.type === 0 ? 0.85 : 1), face: b.rot + (b.side > 0 ? Math.PI : 0) });   // the front faces the road
}
function buildingsIn(runs, X0, Y0, E) {
  const out = [];
  for (const [i0, i1] of runs) for (let i = i0 - (i0 % BLD.step); i <= i1; i += BLD.step) {
    const b = i >= 0 ? buildingAt(i) : null;
    if (b && b.x > X0 - 160 && b.y > Y0 - 160 && b.x < X0 + E + 160 && b.y < Y0 + E + 160) out.push(b);
  }
  return out;
}
function inBuilding(blds, x, y, m) {
  for (const b of blds) { const dx = x - b.x, dy = y - b.y, u = dx * b.c + dy * b.s, v = -dx * b.s + dy * b.c; if (Math.abs(u) < b.L / 2 + 14 + m && Math.abs(v) < b.D / 2 + 12 + m) return true; }
  return false;
}
// on the ground: the clearing and the yard, the shadow, the building (its front, the wall in the picture, to the road)
function drawBuildings(g, ch, blds) {
  for (const b of blds) {
    const l2 = b.L / 2, h2 = b.D / 2;
    g.save(); g.translate(b.x, b.y); g.rotate(b.rot);
    g.fillStyle = 'rgba(30,34,26,0.55)'; g.beginPath(); g.ellipse(0, 0, l2 + 30, h2 + 26, 0, 0, TAU); g.fill();      // the clearing
    g.fillStyle = 'rgba(96,88,70,0.75)'; g.fillRect(-l2 - 10, -h2 - 10, b.L + 20, b.D + 20);                     // the yard
    g.restore();
    const sh = SIL.get(b.img);
    drawSpriteWorld(g, ch, sh, b.x + 5, b.y + 6, b.L * sh.k, b.face, 0.6);
    drawSpriteWorld(g, ch, b.img, b.x, b.y, b.L, b.face, 1);
  }
  worldXf(g, ch);
}
// what shines at night (added on top after the light pass): warm windows along the front, a shop's sign, lanterns
function drawBuildingLights(g, blds) {
  for (const b of blds) {
    if (!b.lit) continue;
    const c = Math.cos(b.face), sn = Math.sin(b.face), L = b.L, fr = b.D * 0.42;     // picture frame: x along, +y = the front
    const at = (u, v) => [b.x + c * u - sn * v, b.y + sn * u + c * v];
    const glow = (u, v, r, a) => { const [x, y] = at(u, v); g.globalAlpha = a; g.drawImage(GLOW, x - r, y - r, r * 2, r * 2); };
    if (b.type === 2) {                       // a shop: its sign along the front, light from the windows
      const [x0, y0] = at(-L * 0.3, fr), [x1, y1] = at(L * 0.3, fr);
      g.globalAlpha = 1; g.lineCap = 'round';
      g.lineWidth = 8; g.strokeStyle = 'rgba(' + b.art.sign + ',0.22)'; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke();
      g.lineWidth = 2.6; g.strokeStyle = 'rgba(' + b.art.sign + ',0.9)'; g.stroke(); g.lineCap = 'butt';
      for (const u of [-0.25, 0, 0.25]) glow(u * L, fr + 4, 16, 0.55);
    } else if (b.type === 3) {                // the shrine: two lanterns by the torii
      for (const u of [-0.22, 0.22]) glow(u * L, fr + 10, 9, 0.9);
    } else {                                  // a house or a shed: a few lit windows
      const n = b.type === 1 ? 1 : 2 + ((nh(b.i, 313) * 2) | 0);
      for (let k = 1; k <= n; k++) glow(-L / 2 + k * L / (n + 1), fr + 2, 11, 0.75);
    }
  }
  g.globalAlpha = 1;
}
// ---------------------------------------------------------------- sakura
// tile: world px one tile of the blossom-canopy picture covers; tint: what the light map adds there (a pinker night);
// gap/r/k: the paper lanterns (bonbori) along both edges, how far apart, how far their light reaches, how bright
const SAK = { tile: 640, tint: [16, 6, 12], gap: 115, r: 110, k: 0.58, col: 'rgba(255,204,158,', up: 0.26 };
// petals, drawn here: a few pinks, each a rounded petal with the little notch at its tip; and piles of them
function makePetals() {
  PETALS = [];
  const cols = [[255, 214, 228], [255, 192, 214], [247, 170, 200], [255, 236, 243]];
  for (const [r, gr, b] of cols) {
    const c = mk(24, 24), g = c.getContext('2d');
    g.translate(12, 12);
    g.fillStyle = 'rgb(' + r + ',' + gr + ',' + b + ')';
    g.beginPath(); g.moveTo(-9, 0); g.bezierCurveTo(-9, -6.5, 2, -8, 8.5, -3.4); g.lineTo(5.8, 0); g.lineTo(8.5, 3.4); g.bezierCurveTo(2, 8, -9, 6.5, -9, 0); g.fill();
    g.fillStyle = 'rgba(' + (r - 50) + ',' + (gr - 80) + ',' + (b - 60) + ',0.4)';
    g.beginPath(); g.ellipse(-6.2, 0, 3, 1.7, 0, 0, TAU); g.fill();
    PETALS.push(c);
  }
  // the same petals in the dark, half in the dark, and lit by a lantern (for the ones in the air)
  const tintAll = col => PETALS.map(q => { const c = mk(24, 24), g = c.getContext('2d'); g.drawImage(q, 0, 0); g.globalCompositeOperation = 'multiply'; g.fillStyle = col; g.fillRect(0, 0, 24, 24); g.globalCompositeOperation = 'destination-in'; g.drawImage(q, 0, 0); return c; });
  PETALS.dark = tintAll('#c0a6c8'); PETALS.mid = tintAll('#e6cfdc'); PETALS.lit = tintAll('#fff4ea');
  const ground = tintAll('#f2b3cc');                  // on the ground: a deeper pink
  PETAL_PILES = [];
  for (let k = 0; k < 5; k++) {
    const N = 96, c = mk(N, N), g = c.getContext('2d'), rnd = mulberry32(911 + k * 7), n = 9 + k * 5;
    for (let j = 0; j < n; j++) {
      const a = rnd() * TAU, rr = Math.sqrt(rnd()) * N * 0.4, x = N / 2 + Math.cos(a) * rr, y = N / 2 + Math.sin(a) * rr, sz = 9 + rnd() * 6, ro = rnd() * TAU;
      g.setTransform(Math.cos(ro), Math.sin(ro), -Math.sin(ro), Math.cos(ro), x, y);
      g.globalAlpha = 0.75 + rnd() * 0.25; g.drawImage((rnd() < 0.7 ? ground : PETALS)[(rnd() * PETALS.length) | 0], -sz / 2, -sz / 2, sz, sz);
    }
    PETAL_PILES.push(c);
  }
}
// how much of a map piece is sakura: from the stage of the road around it (a small grid, smoothed when drawn).
// 0: none of it, 1: all of it, 2: some (SAKM holds the mask, SAKT what the light map adds there)
const SAKM = document.createElement('canvas'), SAKT = document.createElement('canvas'), SAKM_N = 18;
function sakuraMask(X0, Y0, E) {
  const P = road.pts, R = 900, xs = [], ys = [], ks = [];
  let any = false, all = true;
  for (const [i0, i1] of roadRuns(X0 - R, Y0 - R, X0 + E + R, Y0 + E + R)) for (let i = i0 - (i0 % 3); i <= i1; i += 3) {
    if (i < 0) continue;
    const q = P[i], v = q.sk || 0;
    xs.push(q.x); ys.push(q.y); ks.push(v);
    if (v > 0.003) any = true; if (v < 0.997) all = false;
  }
  if (!any) return 0;
  if (all) return 1;
  const n = SAKM_N, cell = E / (n - 2), gx = X0 - cell, gy = Y0 - cell;
  SAKM.width = SAKM.height = SAKT.width = SAKT.height = n;
  const mc = SAKM.getContext('2d'), tc = SAKT.getContext('2d'), md = mc.createImageData(n, n), td = tc.createImageData(n, n);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const cx = gx + (i + 0.5) * cell, cy = gy + (j + 0.5) * cell;
    let ws = 0, vs = 0;
    for (let m = 0; m < xs.length; m++) { const d2 = (xs[m] - cx) ** 2 + (ys[m] - cy) ** 2 + 3600, w = 1 / (d2 * d2); ws += w; vs += w * ks[m]; }
    const v = ws > 0 ? vs / ws : 0, o = (j * n + i) * 4;
    md.data[o] = md.data[o + 1] = md.data[o + 2] = 255; md.data[o + 3] = Math.round(255 * v);
    td.data[o] = SAK.tint[0] * v; td.data[o + 1] = SAK.tint[1] * v; td.data[o + 2] = SAK.tint[2] * v; td.data[o + 3] = 255;
  }
  mc.putImageData(md, 0, 0); tc.putImageData(td, 0, 0);
  SAKM.geo = [gx, gy, n * cell];
  return 2;
}
// the forest roof turns into blossom: tiles of the canopy picture (a hair overlapped, so no seams), masked where it's sakura
function drawSakuraGround(g, ch, X0, Y0, E, S, mode) {
  const T = SAK.tile, tmp = mode === 2 ? acquire(S, false) : null, tg = tmp ? tmp.getContext('2d') : g;
  worldXf(tg, ch);
  for (let y = Math.floor(Y0 / T) * T; y < Y0 + E; y += T) for (let x = Math.floor(X0 / T) * T; x < X0 + E; x += T) tg.drawImage(SAK_TEX, x - 0.75, y - 0.75, T + 1.5, T + 1.5);
  if (tmp) {
    tg.globalCompositeOperation = 'destination-in'; tg.imageSmoothingEnabled = true;
    const [mx, my, mw] = SAKM.geo; tg.drawImage(SAKM, mx, my, mw, mw);
    tg.globalCompositeOperation = 'source-over';
    g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(tmp, 0, 0); releaseCanvas(tmp);
  }
  worldXf(g, ch);
}
// paper lanterns on both edges, staggered
function bonboriIn(runs) {
  const P = road.pts, out = [];
  for (const [i0, i1] of runs) for (let i = Math.max(1, i0); i <= i1; i++) {
    const p = P[i];
    if (!(p.sk > 0.5) || padAt(p.x, p.y, 30)) continue;
    for (const side of [-1, 1]) {
      const o = side > 0 ? SAK.gap / 2 : 0;
      if (Math.floor((P[i - 1].s + o) / SAK.gap) === Math.floor((p.s + o) / SAK.gap)) continue;
      const d = side * ((side < 0 ? p.wl : p.wr) + 7), x = p.x + p.nx * d, y = p.y + p.ny * d;
      out.push({ px: x, py: y, lx: x, ly: y, r: SAK.r, k: SAK.k, col: SAK.col, bon: true });
    }
  }
  return out;
}
// torii: now and then one red gate over the road, and in some stretches a whole tunnel of them (senbon torii).
// Each stands on one road point (only where the road is gentle), so the map piece that draws its shadow and the
// frame that draws it overhead always agree. block: road points per stretch; H: height of the top beam
const TORII = { block: 64, tunnelP: 0.32, singleP: 0.55, from: 12, to: 52, gap: 4, H: 76, nuki: 52, post: 8, f: 0.42, kMax: 0.0018, cam: 1100 };
function toriiAt(i) {
  const P = road.pts, p = P[i];
  if (i < 3 || i >= road.fin || !(p.sk > 0.97) || p.k > TORII.kMax) return null;
  const blk = Math.floor(i / TORII.block), j = i - blk * TORII.block;
  const on = nh(blk, 521) < TORII.tunnelP ? j >= TORII.from && j <= TORII.to && (j - TORII.from) % TORII.gap === 0 : nh(blk, 522) < TORII.singleP && j === 32;
  if (!on || padHalfWidth(p.s) || padAt(p.x, p.y, 40)) return null;
  return p;
}
function toriiLights(gates) {
  const out = [];
  for (const p of gates) {
    const j = p.ti % TORII.block, single = j === 32 && nh(Math.floor(p.ti / TORII.block), 521) >= TORII.tunnelP;
    for (const side of [-1, 1]) {
      if (!single && ((j - TORII.from) / TORII.gap + (side > 0 ? 1 : 0)) % 2) continue;
      const d = side * ((side < 0 ? p.wl : p.wr) + 7), x = p.x + p.nx * d - p.tx * 12, y = p.y + p.ny * d - p.ty * 12;
      out.push({ px: x, py: y, lx: x, ly: y, r: 110, k: 0.72, col: SAK.col, bon: true });
    }
  }
  return out;
}
function toriiIn(runs) {
  const out = [];
  for (const [i0, i1] of runs) for (let i = Math.max(0, i0); i <= i1; i++) { const p = toriiAt(i); if (p) { p.ti = i; out.push(p); } }
  return out;
}
// a gate's pieces as polygons in road coordinates (u across, v ahead), with a colour key:
// 0 red, 1 darker red, 2 black, 3 the plaque, 4 the posts' black feet
function toriiPolys(p) {
  const L = p.wl - 3, R = p.wr - 3, f = TORII.f, vk = TORII.H * f, vs = (TORII.H - 8) * f, vn = TORII.nuki * f, out = [], pw = TORII.post / 2;
  for (const u of [-L, R]) { out.push([0, [[u - pw, 0], [u + pw, 0], [u + pw, vs], [u - pw, vs]]]); out.push([4, [[u - pw - 0.4, -1.2], [u + pw + 0.4, -1.2], [u + pw + 0.4, 3.2], [u - pw - 0.4, 3.2]]]); }
  out.push([1, [[-L - 9, vn - 2.3], [R + 9, vn - 2.3], [R + 9, vn + 2.3], [-L - 9, vn + 2.3]]]);           // tie beam
  out.push([3, [[-6, vn + 2.6], [6, vn + 2.6], [6, vs - 2.4], [-6, vs - 2.4]]]);                           // the plaque
  out.push([0, [[-L - 12, vs - 2.6], [R + 12, vs - 2.6], [R + 12, vs + 2.4], [-L - 12, vs + 2.4]]]);       // the red beam under the top
  const top = [], bot = [], n = 14;                                                                         // the top beam, its ends swept up
  for (let k = 0; k <= n; k++) {
    const u = -L - 20 + (R + L + 40) * k / n, out2 = u < 0 ? Math.max(0, (-u - L + 2) / 22) : Math.max(0, (u - R + 2) / 22);
    const lift = 6.5 * out2 * out2, th = 7.4 * (1 - 0.55 * out2 * out2);
    top.push([u, vk + 3.4 + lift]); bot.push([u, vk + 3.4 + lift - th]);
  }
  out.push([2, top.concat(bot.reverse())]);
  return out;
}
function toriiPath(g, p, poly, dx, dy) {
  g.beginPath();
  for (let m = 0; m < poly.length; m++) { const [u, v] = poly[m], x = p.x + p.nx * u + p.tx * v + dx, y = p.y + p.ny * u + p.ty * v + dy; if (m) g.lineTo(x, y); else g.moveTo(x, y); }
  g.closePath();
}
// its shadow on the road, a little off to the side
function drawToriiShadows(g, gates) {
  g.fillStyle = 'rgba(0,0,0,0.34)';
  for (const p of gates) for (const [, poly] of toriiPolys(p)) { toriiPath(g, p, poly, 5, 6); g.fill(); }
}

// ---------------------------------------------------------------- police
// Speed cameras (rare) and patrol cars parked in some of the lots (speed traps): go past either too fast and you are
// WANTED, one star. The police come at you from where you'd expect them: out of a lot up ahead (lights going, waiting
// for you), head-on from up the road (they spin round as you go by), or up from behind (never popping up in view).
// While they can see you the stars climb (every so often, and for every camera or trap you pass and every police car
// you hit): more of them, faster, better through the bends. Out of their sight long enough (longer, the more stars):
// ESCAPED. Let them sit on you: BUSTED.
// camP: chance a stretch has a camera; trapP: chance a lot has a patrol car in it; limit: km/h (kmh: per px/s);
// near: this close and they are on you; sight: this close (or on screen) and they can see you
const COP = { block: 64, camP: 0.06, trapP: 0.14, limit: 60, kmh: 0.27, near: 125, sight: 520, A: 330, B: 680,
  chase: false, stars: 0, starT: 0, starPop: 0, bust: 0, esc: 0, seen: false, t: 0, cars: [], lots: new Set(), lastI: -1, cool: 0,
  flash: 0, fx: 0, fy: 0, pullT: 0, spawnT: 0, res: '', resSub: '', resWin: false, resT: 0, showT: 0,
  stats: { flashes: 0, traps: 0, chases: 0, busted: 0, escaped: 0, stars: 0, fromLot: 0, headOn: 0, behind: 0 } };
const copVmax = () => 505 + 28 * COP.stars, copLat = () => 245 + 22 * COP.stars;   // (top speed; how hard it takes a bend)
const copWant = () => Math.min(4, COP.stars);
// ---- the cameras: a stretch's camera (or none), at its straightest point, decided once the whole stretch is built
const CAMC = new Map();
function camOf(blk) {
  if (CAMC.has(blk)) return CAMC.get(blk);
  const P = road.pts, i0 = blk * COP.block + 8, i1 = (blk + 1) * COP.block - 8;
  if (i1 >= road.fin) return null;
  let c = null;
  if (nh(blk, 611) < COP.camP) {
    let bi = -1, bk = 1e9;
    for (let i = i0; i <= i1; i += 2) if (P[i].k < bk) { bk = P[i].k; bi = i; }
    const p = P[bi];
    if (bk < 0.003 && p.s > START_BACK + 3500 && !(p.dirt > 0.5) && !padHalfWidth(p.s) && !padAt(p.x, p.y, 260) && !(p.sk > 0.5 && nh(blk, 521) < TORII.tunnelP))
      c = { i: bi, p, side: nh(blk, 612) < 0.5 ? -1 : 1 };
  }
  CAMC.set(blk, c);
  return c;
}
const camAt = i => { const c = camOf((i / COP.block) | 0); return c && c.i === i ? c : null; };
function camsIn(runs) {
  const out = [];
  for (const [i0, i1] of runs) for (let b = (i0 / COP.block) | 0; b <= ((i1 / COP.block) | 0); b++) { const c = camOf(b); if (c && c.i >= i0 && c.i <= i1 && !out.includes(c)) out.push(c); }
  return out;
}
const camPt = (c, lat, along) => { const p = c.p, w = c.side < 0 ? p.wl : p.wr; return [p.x + p.nx * c.side * (w + lat) + p.tx * along, p.y + p.ny * c.side * (w + lat) + p.ty * along]; };
// on the map: the limit sign a little before it, then a pole outside the rail with an arm over the edge of the road and
// a light grey camera on the end, looking back down the road at whoever is coming
function drawCams(g, cams) {
  g.lineCap = 'round';
  for (const c of cams) {
    const [sx, sy] = camPt(c, 11, -74);
    g.fillStyle = 'rgba(0,0,0,0.5)'; g.beginPath(); g.arc(sx + 2, sy + 2.5, 7.2, 0, TAU); g.fill();
    g.fillStyle = '#d9342b'; g.beginPath(); g.arc(sx, sy, 7.2, 0, TAU); g.fill();
    g.fillStyle = '#f3f2ec'; g.beginPath(); g.arc(sx, sy, 5, 0, TAU); g.fill();
    g.fillStyle = '#25262b'; g.fillRect(sx - 2.6, sy - 1.6, 1.6, 3.2); g.fillRect(sx + 0.6, sy - 1.6, 1.8, 3.2);   // "60", as much as shows
    const [px, py] = camPt(c, 10, 0), [ax, ay] = camPt(c, -18, 0);
    g.strokeStyle = 'rgba(0,0,0,0.5)'; g.lineWidth = 3.6; g.beginPath(); g.moveTo(px + 2, py + 3); g.lineTo(ax + 2, ay + 3); g.stroke();
    g.strokeStyle = '#b4bac4'; g.lineWidth = 3; g.beginPath(); g.moveTo(px, py); g.lineTo(ax, ay); g.stroke();
    g.fillStyle = '#5a5f68'; g.beginPath(); g.arc(px, py, 3.8, 0, TAU); g.fill();
    const box = (l0, l1, a0, a1) => { const q = [camPt(c, l0, a0), camPt(c, l1, a0), camPt(c, l1, a1), camPt(c, l0, a1)]; g.beginPath(); g.moveTo(q[0][0], q[0][1]); for (let m = 1; m < 4; m++) g.lineTo(q[m][0], q[m][1]); g.closePath(); };
    box(-26, -8, -11, 8); g.fillStyle = 'rgba(0,0,0,0.45)'; g.fill();
    box(-27, -9, -12, 7); g.fillStyle = '#d3d8e0'; g.fill();                 // a light grey box (it shows up at night)
    box(-27, -9, 2, 7); g.fillStyle = '#9aa1ac'; g.fill();
    box(-24, -12, -14, -12); g.fillStyle = '#0d0f13'; g.fill();              // the lens end
  }
  g.lineCap = 'butt';
}
const speeding = () => car.speed * COP.kmh > COP.limit;
function inView(x, y, m) { const cx = car.x + car.vx * 0.2, cy = car.y + car.vy * 0.2 - 250; return Math.abs(x - cx) < VIEW_W / 2 + m && Math.abs(y - cy) < VIEW_W * 8 / 9 + m; }
const trafficNear = (s, lat, ds, dl) => TRAF.cars.some(o => o.live && Math.abs(o.s - s) < ds && Math.abs(o.lat - lat) < dl) || COP.cars.some(o => Math.abs(o.s - s) < ds && Math.abs(o.lat - lat) < dl);
// the camera you just went past: too fast, and it flashes
function checkCams() {
  const h = car.hint;
  if (COP.lastI < 0 || h < COP.lastI || h - COP.lastI > 60 || car.orbit) { COP.lastI = h; return; }
  for (let i = COP.lastI + 1; i <= h; i++) { const c = camAt(i); if (c) camFire(c); }
  COP.lastI = h;
}
function camFire(c) {
  if (!speeding()) return;
  [COP.fx, COP.fy] = camPt(c, -18, -13);
  COP.flash = 1; COP.stats.flashes++;
  pop('Speed camera ' + Math.round(car.speed * COP.kmh) + ' km/h', 'bad', true);
  offence();
}
// you broke the law where they could see it: wanted (or more wanted)
function offence() {
  if (!COP.chase) {
    if (COP.cool > 0) return false;
    Object.assign(COP, { chase: true, stars: 1, starT: 0, starPop: 1, bust: 0, esc: 0, seen: false, t: 0, spawnT: 0.6, showT: 0 });
    COP.stats.chases++; COP.stats.stars = Math.max(COP.stats.stars, 1);
    return true;
  }
  addStar();
  return true;
}
function addStar() {
  if (COP.stars >= 5) return;
  COP.stars++; COP.starT = 0; COP.starPop = 1; COP.spawnT = Math.min(COP.spawnT, 0.8);
  COP.stats.stars = Math.max(COP.stats.stars, COP.stars);
  for (let i = SCORE.pops.length - 1; i >= 0; i--) if (SCORE.pops[i].text.startsWith('Wanted')) SCORE.pops.splice(i, 1);   // one at a time
  pop('Wanted level ' + COP.stars, 'warn');
}
function copHit() {                         // ramming the police: a star (once for one scrape), and nearer busted
  if (T - (COP.hitT || -9) < 3) return; COP.hitT = T;
  if (!COP.chase) offence(); else { addStar(); COP.bust = Math.min(0.9, COP.bust + 0.2); }
}
// a patrol car: like a traffic car, plus what the police need
function copNew(state, s, lat, dir, v, lights) {
  const c = newTraffic(), k = (rand() * POLICE_KINDS.length) | 0;
  Object.assign(c, { cop: true, live: true, kind: POLICE_KINDS[k], L: TRAF_LEN[POLICE_KINDS[k]], W: TRAF_W[POLICE_KINDS[k]], dir, state, v,
    ph: rand(), quit: '', qT: 0, dark: !lights, wing: 0, tT: 0, turnDir: 1, trap: false, ambush: false, pad: null, spot: null });
  c.wb = c.L * 0.6;
  setTrafficAt(c, s, lat);
  COP.cars.push(c);
  return c;
}
const copActive = c => !c.quit && !(c.state === 'parked' && c.dark);
// where the next one comes from: out of a lot up ahead, head-on from up the road, or up from behind; never in view
function copSpawn(force) {
  const P = road.pts, ps = playerRoad(), sEnd = P[road.fin - 1].s - 60, wings = [0, 1, -1, 0];
  const nAct = COP.cars.filter(copActive).length, wing = wings[nAct % 4], back = nAct % 4 === 3 ? 1 : 0;   // (a fourth sits behind the first)
  const r0 = rand(), tries = force ? [force] : r0 < 0.36 ? ['back', 'lot', 'head'] : r0 < 0.7 ? ['lot', 'head', 'back'] : ['head', 'back', 'lot'];
  for (const how of tries) {
    if (how === 'lot') {                       // a lot ahead: it waits there, lights going, and pulls out as you pass
      for (const pd of road.pads) {
        const d = pd.s - ps.s;
        if (d < 500 || d > 2900 || pd.s > sEnd || COP.cars.some(c => c.pad === pd)) continue;
        const sp = copSpot(pd);
        if (!sp) continue;
        const ss = pd.s + sp.u, lat = spotLat(pd, sp), r = roadAt(ss);
        if (!offScreen(r.x + r.nx * lat, r.y + r.ny * lat)) continue;
        const c = copNew('parked', ss, lat, 1, 0, true);
        c.ambush = true; c.pad = pd; c.spot = sp; sp.car = c; c.wing = wing; c.back = back; COP.stats.fromLot++;
        return c;
      }
    } else if (how === 'head') {               // head-on from up the road, on its side, slowing as it comes
      for (let k = 0, s0 = ps.s + 1700 + rand() * 200; k < 5; k++) {
        const s = s0 + k * 140;
        if (s > sEnd) break;
        const r = roadAt(s), lat = -Math.max(TRAF.lane, r.hw * 0.55);
        if (padAt(r.x, r.y, 80) || !offScreen(r.x + r.nx * lat, r.y + r.ny * lat) || trafficNear(s, lat, 160, 60)) continue;
        const c = copNew('oncoming', s, lat, -1, 300, true);
        c.wing = wing; c.back = back; COP.stats.headOn++;
        return c;
      }
    } else {                                   // from behind: far enough back to be out of view
      const lo = P[(road.trimmed || 0) + 3].s + 30;
      for (let back = 650; back <= 1300; back += 50) {
        const s = ps.s - back;
        if (s < lo) break;
        const r = roadAt(s);
        if (!offScreen(r.x, r.y) || trafficNear(s, 0, 130, 70)) continue;
        const c = copNew('chase', s, 0, 1, clamp(ps.vs + 120, 220, copVmax()), true);
        c.wing = wing; c.back = back; COP.stats.behind++;
        return c;
      }
    }
  }
  return null;
}
// the patrol cars waiting in some lots (speed traps): set up before you can see the lot
function copLots() {
  const ps = playerRoad();
  for (const pd of road.pads) {
    const d = pd.s - ps.s;
    if (d < 1300 || d > 2800 || COP.lots.has(pd)) continue;
    COP.lots.add(pd); if (COP.lots.size > 60) COP.lots.delete(COP.lots.values().next().value);
    if (nh(Math.round(pd.s), 701) > COP.trapP || pd.s > road.pts[road.fin - 1].s - 60) continue;
    const sp = copSpot(pd);
    if (!sp) continue;
    const ss = pd.s + sp.u, lat = spotLat(pd, sp), r = roadAt(ss);
    if (!offScreen(r.x + r.nx * lat, r.y + r.ny * lat)) continue;
    const c = copNew('parked', ss, lat, 1, 0, false);
    c.trap = true; c.pad = pd; c.spot = sp; sp.car = c;
  }
}
function copEnd(how) {
  COP.chase = false; COP.cool = 12; COP.bust = 0; COP.esc = 0;
  for (const c of COP.cars) if (!c.quit) { c.quit = how; c.qT = 0; if (c.state === 'parked' && c.dark) c.quit = 'gone'; }
}
function copBust() {
  const fine = Math.min(SCORE.total, Math.round((1000 * COP.stars * cashMult() + SCORE.total * 0.05) * (1 - 0.1 * upgLv('shadow')) / 100) * 100);
  SCORE.total -= fine; SCORE.chain = 0; SCORE.shown = 0; SCORE.combo = 1; SCORE.lastDir = 0;
  Object.assign(COP, { res: 'Busted', resSub: fine ? 'Fined ' + fmtMoney(fine) + ', combo lost' : 'Combo lost', resWin: false, resT: 2.8, pullT: 1.8 });
  COP.stats.busted++; cam.shake = Math.min(1, cam.shake + 0.35);
  copEnd('bust');
}
function copEscape() {
  const bonus = Math.round((2000 * COP.stars + 1000 * COP.stars * COP.stars) * cashMult() * (1 + 0.25 * upgLv('shadow')));
  SCORE.total += bonus; econEarn(bonus);
  Object.assign(COP, { res: 'Escaped', resSub: 'Bonus +' + fmtMoney(bonus), resWin: true, resT: 2.8 });
  COP.stats.escaped++;
  copEnd('gone');
}
function copRelease(c) { if (c.spot && c.spot.car === c) c.spot.car = null; c.spot = null; c.pad = null; }
// The cars on a patrol car's way (you are handled before this). Its line goes through the room left between them:
// the gap nearest the line it wants, counting each car where it is and where it is heading (so one coming the other
// way is passed on its own side, one pulled over to the edge on the inside). Another patrol car level with it keeps
// its side of it. It slows for a car its line will not have cleared by the time they meet (it gets across a little
// behind the line it plans, and a car coming the other way meets it sooner); held up behind one for a moment, it
// noses round at a crawl. (pass false: pulling over once it is all over, it keeps to its line and just slows.)
const COPW = [], COPB = [];
function copWay(c, v0, goal, hw, pass, dt) {
  const lim = pass ? hw - 12 : hw + 6;         // (pulling over: onto the verge)
  COPW.length = 0;
  for (const o of TRAF.cars) if (o.live) { const d = (o.s - c.s) * c.dir; if (d > -70 && d < 360) { o._d = d; COPW.push(o); } }
  for (const o of COP.cars) if (o !== c) { const d = (o.s - c.s) * c.dir; if (d > -70 && d < 360) { o._d = d; COPW.push(o); } }
  const vo = o => o.state === 'parked' ? 0 : o.dir === c.dir ? o.v : -o.v;
  if (pass) {
    COPB.length = 0;
    for (const o of COPW) {
      if (o._d < 5) continue;
      const dd = o._d - (o.L + c.L) / 2, vc = c.v - vo(o);
      if (dd > 25 && !(vc > 5 && dd / vc < 1.2)) continue;               // only what it will be up with soon (a car pulling away from it is no bother)
      const w2 = (o.W + c.W) / 2 + 8, ol = o.latT === undefined ? o.lat : o.latT, sw = o.state === 'turn' ? o.L * 0.45 : 0;
      COPB.push([Math.min(o.lat, ol) - w2 - sw, Math.max(o.lat, ol) + w2 + sw]);
    }
    if (COPB.length) {
      COPB.sort((p, q) => p[0] - q[0]);
      let cur = -lim, best = null, bd = 1e9;
      const gapAt = (g0, g1) => { if (g1 < g0) return; const g = clamp(goal, g0, g1), d = Math.abs(g - goal); if (d < bd) { bd = d; best = g; } };
      for (const [a, b] of COPB) { gapAt(cur, Math.min(a, lim)); cur = Math.max(cur, b); }
      gapAt(cur, lim);
      if (best !== null) goal = best;                 // no room anywhere: it keeps its line and waits behind
    }
  }
  if (pass) for (const o of COPW) {                  // level with another patrol car: it stays on its own side of it
    if (!o.cop || o._d > 70 || o.state === 'parked') continue;
    const w2 = (o.W + c.W) / 2 + 10;
    goal = c.lat >= o.lat ? Math.max(goal, o.lat + w2) : Math.min(goal, o.lat - w2);
  }
  goal = clamp(goal, -lim, lim);
  // (over a stretch long enough not to jink across the road at speed: the swerve's sideways pull stays under ~700)
  if (Math.abs(goal - c.goal) > 4) steerTo(c, goal, Math.max(60, 40 + c.v * 0.45, c.v * Math.sqrt(6 * Math.abs(goal - c.lat) / 700)));
  let held = null;
  const lag = 0.5 * clamp(20 + 0.5 * c.v, 26, 130) + 20;
  for (const o of COPW) {
    if (o._d < 5) continue;
    const dd = o._d - (o.L + c.L) / 2 - 8;             // nose to tail
    if (dd > 300) continue;
    const u = vo(o), vc = c.v - u, w = (o.W + c.W) / 2 + 2;
    let hit;
    if (o.cop && o.state !== 'parked') { const sw = o.state === 'turn' ? o.L * 0.45 : 0; hit = Math.abs(c.lat - o.lat) < w + 2 + sw || Math.abs(c.latT - (o.latT === undefined ? o.lat : o.latT)) < w + sw; }   // another patrol car: no squeezing by (one spinning round takes more room)
    else {
      const go = vc > 5 ? Math.max(0, dd) * c.v / vc : 1e9;           // how far it goes before they meet
      const pl = go > 700 ? c.goal : pathLat(c, c.s + c.dir * Math.max(0, go - lag)), ol = o.latT === undefined ? o.lat : o.latT;
      hit = Math.abs(pl - ol) < w || (dd < 45 && Math.abs(c.lat - o.lat) < w);
    }
    if (!hit) continue;
    const vr = Math.max(0, u) + Math.sqrt(2 * COP.B * 0.6 * Math.max(0, dd - 18 - 0.12 * c.v));
    if (vr < v0) { v0 = vr; held = o; }
  }
  c.heldT = held && (c.v < 8 || c.heldT > 0.7) ? (c.heldT || 0) + dt : 0;
  if (pass && held && c.heldT > 0.7 && Math.abs(c.goal - held.lat) >= (held.W + c.W) / 2 + 2) {
    if (c.heldT < 0.7 + dt * 1.5) { c.trans = null; steerTo(c, c.goal, 50); }   // start the line again from here
    v0 = Math.max(v0, 45);
  }
  return v0;
}
// is its way across clear for the U-turn: nothing (traffic, another patrol car) where it will slide, now or by the
// time it gets there
function copTurnClear(c, hw) {
  const lat1 = Math.max(TRAF.lane, hw * 0.48) * -c.dir, lo = Math.min(c.lat, lat1) - 12, hi = Math.max(c.lat, lat1) + 30;
  for (const list of [TRAF.cars, COP.cars]) for (const o of list) {
    if (o === c || (list === TRAF.cars && !o.live)) continue;
    const vs = o.state === 'parked' ? 0 : o.dir * o.v;
    for (const ds of [0, vs * 0.75]) {
      const d = (o.s + ds - c.s) * c.dir;                     // how far up the way it's going
      if (d > -45 && d < 130 && o.lat + o.W / 2 > lo && o.lat - o.W / 2 < hi) return false;
    }
  }
  return true;
}
// a patrol car's tyres sliding (the U-turn) or spinning (pulling away): marks on the road off the back wheels (back)
// and the front ones (front), smoke off the back ones (dust on the dirt); vx, vy: how it's moving
function copTyres(c, back, front, vx, vy, dt) {
  const fx = Math.sin(c.a), fy = -Math.cos(c.a), rx = -fy, ry = fx, hb = c.wb / 2, hs = c.W * 0.36;
  const W = [c.x - fx * hb - rx * hs, c.y - fy * hb - ry * hs, c.x - fx * hb + rx * hs, c.y - fy * hb + ry * hs,
    c.x + fx * hb - rx * hs, c.y + fy * hb - ry * hs, c.x + fx * hb + rx * hs, c.y + fy * hb + ry * hs];
  const dirt = (road.pts[c.i] && road.pts[c.i].dirt || 0) > 0.5, pw = c.wPrev;
  if (pw && dt > 0) {
    if (back > 0) for (const k of [0, 2]) skid(pw[k], pw[k + 1], W[k], W[k + 1], back, !dirt);
    if (front > 0) for (const k of [4, 6]) skid(pw[k], pw[k + 1], W[k], W[k + 1], front, !dirt);
  }
  c.wPrev = W;
  c.smokeAcc = (c.smokeAcc || 0) + dt * 34 * back;
  while (c.smokeAcc >= 1) { c.smokeAcc -= 1; const k = rand() < 0.5 ? 0 : 2; if (dirt) emitDust(W[k], W[k + 1], 0.75); else emitSmoke(W[k], W[k + 1], 0.55, vx, vy); }
}
function updateCops(dt) {
  COP.flash = Math.max(0, COP.flash - dt * 2.6); COP.cool = Math.max(0, COP.cool - dt); COP.starPop = Math.max(0, COP.starPop - dt * 2.5);
  if (COP.resT > 0) COP.resT -= dt;
  if (LAB.on) { if (COP.cars.length || COP.chase) { for (const c of COP.cars) copRelease(c); COP.cars.length = 0; COP.chase = false; COP.stars = 0; } COP.pullT = 0; COP.lastI = -1; return; }
  checkCams(); copLots();
  if (COP.pullT > 0) { COP.pullT -= dt; car.cruiseMul = 0.02; }      // busted: pulled over for a moment
  if (COP.chase) { COP.spawnT -= dt; if (COP.spawnT <= 0) { COP.spawnT = 5; if (COP.esc < 0.25 && COP.cars.filter(copActive).length < copWant()) copSpawn(); } }   // (not while they're losing you)
  if (!COP.cars.length) { if (COP.chase) { COP.t += dt; if (COP.t > 15) copEscape(); } return; }
  const P = road.pts, ps = playerRoad(), lo = road.trimmed || 0, sTrim = P[lo].s + 40, sEnd = P[road.fin - 1].s - 40, vMax = copVmax(), aLat = copLat();
  let near = 1e9, sight = false, found = false, on = 0;
  for (let n = COP.cars.length - 1; n >= 0; n--) {
    const c = COP.cars[n], gap = ps.s - c.s;                         // + : you are ahead of it
    const parkedOff = c.state === 'parked' && c.dark;
    if (c.s < sTrim || c.s > sEnd || ((c.quit || parkedOff) && gap > 900 && offScreen(c.x, c.y)) || (c.quit && gap < -900 && offScreen(c.x, c.y))) { copRelease(c); COP.cars.splice(n, 1); continue; }
    const r = roadAt(c.s), hw = r.hw, i0 = r.i;
    // ---- waiting in a lot: a trap goes for you if you pass too fast; an ambush goes as soon as you pass
    if (c.state === 'parked') {
      c.v = 0; c.brake = 1;
      if (gap > 15 && gap < 500 && !c.quit) {
        let go = c.ambush && COP.chase;
        if (c.trap && speeding() && COP.cool <= 0) { if (offence()) { COP.stats.traps++; go = true; pop('Police!', 'bad', true); } }
        if (c.trap) c.trap = false;
        if (go) { c.state = 'chase'; c.dark = false; c.v = 30; copRelease(c); steerTo(c, clamp(ps.lat, -(hw - 16), hw - 16), 110); }
      }
      if (c.state === 'parked') {
        if (c.quit) { c.qT += dt; if (c.qT > 1.5) c.dark = true; }   // it's over: lights off
        else if (!c.dark && Math.hypot(c.x - car.x, c.y - car.y) < COP.sight) sight = found = true;
        continue;
      }
    }
    // ---- head-on: on its side of the road, slowing as you come; once you are by, it spins round after you
    let v0 = 0, goal = c.goal, pass = true;
    if (c.state === 'oncoming') {
      const dP = c.s - ps.s;                                           // how far up the road it still is
      if (c.quit) { goal = c.dir * (hw + 3); v0 = Math.abs(c.lat - goal) > 6 && c.qT < 6 ? 70 : 0; pass = false; }   // it's over: it pulls over onto the verge
      else {
        v0 = dP < 500 ? 170 : 300;
        goal = dP < 900 ? -(hw - c.W / 2 - 6) : laneLat(c, hw);
        if (Math.abs(ps.lat - c.lat) < c.W / 2 + halfAcross(ps.ang) + 8 && dP > 0 && dP < 260) v0 = 0;   // you are coming right at it: it stops
        if (gap > 10 && (gap > c.L || Math.hypot(c.x - car.x, c.y - car.y) > 140)) {      // you're clear of it: round it comes
          c.waitT = (c.waitT || 0) + dt;                                // (once nothing is in its way across, or it's waited long enough)
          if (copTurnClear(c, hw) || c.waitT > 1.2) { c.state = 'turn'; c.tT = 0; c.waitT = 0; } else v0 = Math.min(v0, 60);
        }
      }
    }
    if (c.state === 'turn') {
      // the turn: a handbrake U-turn across the road. The nose is thrown over toward the far lane and the tail swings
      // round; the car slides on the way it was going (the tyres scrubbing the speed off) while its path bends across
      // into the lane it will chase you in, and it comes out of it facing after you, already pulling away. Worked out
      // along the road (s, lat), so it keeps to the road on a bend. Black arcs off the tyres, smoke off the back ones.
      if (c.tT === 0) {
        const r0 = roadAt(c.s), base = r0.a + (c.dir < 0 ? Math.PI : 0);
        c.ts0 = c.s; c.tl0 = c.lat; c.tdir0 = c.dir; c.tv = clamp(c.v, 40, 240);
        c.tG = Math.max(TRAF.lane, hw * 0.48) * -c.dir - c.lat;                        // across into its lane the other way
        c.tOff = Math.atan2(Math.sin(c.a - base), Math.cos(c.a - base));               // (how far off the road's line it was pointing)
        c.turnDir = (Math.cos(c.a) * r0.nx + Math.sin(c.a) * r0.ny) * (c.tG >= 0 ? 1 : -1) > 0 ? 1 : -1;   // the nose goes over toward that lane
        c.tDur = 0.62 + 0.25 * clamp(1 - c.tv / 200, 0, 1); c.wPrev = null; c.smokeAcc = 0;
      }
      c.tT += dt;
      const D = c.tDur, u = Math.min(1, c.tT / D), vE = 70, ss = u * u * (3 - 2 * u);
      const f = D * (c.tv * (u - u * u / 2) - vE * u * u * u / 3);                   // on the way it was going, slowing, then back after you
      const hu = 0.45 * ss + 0.55 * (1 - Math.pow(1 - u, 2.4));                       // how far round: quick at first, settling at the end
      const lat = c.tl0 + c.tG * ss, rt = roadAt(c.ts0 + c.tdir0 * f), ox = c.x, oy = c.y;
      c.x = rt.x + rt.nx * lat; c.y = rt.y + rt.ny * lat;
      c.a = rt.a + (c.tdir0 < 0 ? Math.PI : 0) + c.tOff * (1 - hu) + c.turnDir * Math.PI * hu;
      c.v = 0; c.brake = 1; c.steer += clamp(c.turnDir * 0.55 * (1 - u) - c.steer, -6 * dt, 6 * dt); c.sx = c.sy = c.yawV = 0;
      copTyres(c, u < 0.94 ? 1 : 0, u < 0.8 ? 0.45 : 0, dt > 0 ? (c.x - ox) / dt : 0, dt > 0 ? (c.y - oy) / dt : 0, dt);
      trafficRoadPos(c); c.latT = c.lat;
      if (u >= 1) { c.state = 'chase'; c.dir = -c.tdir0; c.v = vE; c.trans = null; c.goal = c.lat; c.launchT = 0.55; }
      sight = found = true;
      continue;
    }
    if (c.launchT > 0) {
      c.launchT -= dt; const k = clamp(c.launchT / 0.55, 0, 1);
      copTyres(c, 0.85 * k, 0, Math.sin(c.a) * c.v, -Math.cos(c.a) * c.v, dt);
      if (c.launchT <= 0) c.wPrev = null;
    }
    if (c.state === 'chase') {
      // the speed it wants: close in fast, then sit on your tail (busted: box you in; once it is over, onto the verge)
      const G = (100 + 0.25 * Math.max(0, ps.vs)) * (c.wing ? 0.75 : 1) + (c.back ? 90 : 0);
      if (c.quit === 'bust' && COP.pullT > 0) { v0 = ps.vs + 2 * (gap - 130 - (c.back ? 90 : 0)); goal = ps.lat + c.wing * 58; }   // you're done: they box you in, each in its place
      else if (c.quit) {                              // over: it pulls over onto the verge and stops there (lights off)
        goal = c.dir * (hw + 3); pass = false;
        v0 = c.quit === 'bust' && c.qT < 2 ? 0 : Math.abs(c.lat - goal) > 6 && c.qT < 7 ? (c.quit === 'bust' ? 50 : 90) : 0;
      }
      else {
        v0 = gap > 0 ? ps.vs + clamp(1.4 * (gap - G), -220, 460) : ps.vs - 90;
        goal = gap > 260 ? -Math.sign(r.ks) * (hw - 22) * clamp((r.k - 0.0012) / 0.004, 0, 1) : ps.lat + c.wing * 58;
        if (gap < 20) goal = (ps.lat > 0 ? -1 : 1) * (hw - 16);       // got ahead of you: out of your way, and let you by
      }
    }
    if (c.state !== 'parked') {
      v0 = clamp(v0, 0, vMax);
      // slower for the bends ahead: no faster than it can take each one, and braking for it in time (by what it
      // takes to be down to that speed there, so it is not still running in too fast while easing off)
      let aBend = 1e9;
      for (let j = 1, m = Math.min(72, 10 + ((c.v * c.v / COP.B) / DS) | 0); j <= m; j++) {
        const k = P[clamp(i0 + c.dir * j, lo, road.fin - 1)].k || 0;
        if (k < 2e-4) continue;
        const vk2 = aLat / k, d = j * DS - 6;
        if (vk2 < v0 * v0 && d < 14) v0 = Math.sqrt(vk2);
        if (c.v * c.v > vk2) aBend = Math.min(aBend, (vk2 - c.v * c.v) / (2 * Math.max(10, d)));
      }
      const dPl = (ps.s - c.s) * c.dir, wP = c.W / 2 + halfAcross(ps.ang) + 6;   // never into the back of you
      if (dPl > -30 && dPl < 330 && Math.abs(ps.lat - c.lat) < wP) v0 = Math.min(v0, Math.max(0, ps.vs * c.dir) + Math.sqrt(2 * COP.B * 0.6 * Math.max(0, dPl - c.L / 2 - halfAlong(ps.ang) - 10 - 0.12 * c.v)));
      v0 = copWay(c, v0, goal, hw, pass, dt);
      const acc = clamp(Math.min((v0 - c.v) * 4, aBend * 1.15), -COP.B, COP.A + 20 * COP.stars);
      c.v = Math.max(0, c.v + acc * dt);
      c.brake += ((acc < -40 || c.v < 3 ? 1 : 0) - c.brake) * Math.min(1, dt * 10);
    }
    // steering, as the traffic does: at a point on its path a little way ahead
    const Ld = clamp(20 + 0.5 * c.v, 26, 130), st = c.s + c.dir * Ld, lt = pathLat(c, st), rt = roadAt(st);
    const dx = rt.x + rt.nx * lt - c.x, dy = rt.y + rt.ny * lt - c.y, dist = Math.hypot(dx, dy) || 1;
    const want = clamp(Math.atan(2 * c.wb * Math.sin(wrapAngle(Math.atan2(dx, -dy) - c.a)) / dist), -0.62, 0.62);
    c.steer += clamp(want - c.steer, -3 * dt, 3 * dt);
    c.a += (c.v * Math.tan(c.steer) / c.wb + c.yawV) * dt; c.yawV *= Math.exp(-3 * dt);
    c.x += (Math.sin(c.a) * c.v + c.sx) * dt; c.y += (-Math.cos(c.a) * c.v + c.sy) * dt;
    const kk = Math.exp(-4 * dt); c.sx *= kk; c.sy *= kk;
    trafficRoadPos(c);
    if (c.trans && (c.s - c.trans.s0) * c.dir > c.trans.len + 20) c.trans = null;
    c.latT = pathLat(c, c.s + c.dir * 40);
    if (c.quit) { c.qT += dt; if (c.qT > (c.quit === 'bust' ? 2.6 : 1.5)) c.dark = true; continue; }
    const d = Math.hypot(c.x - car.x, c.y - car.y);
    if (c.state === 'chase') { near = Math.min(near, d); if (d < COP.near) on++; }
    if (d < COP.sight) sight = found = true; else if (d < 950 && inView(c.x, c.y, -30)) sight = true;
  }
  if (!COP.chase) return;
  // in their sight the stars climb; out of it long enough (longer, the more stars) and you got away; on you: busted
  COP.t += dt; COP.sightNow = sight && COP.seen;
  if (found) COP.seen = true;
  if (COP.seen && sight) { COP.starT += dt; if (COP.starT > 25) addStar(); }
  // busted: slow with them on you (with more stars they box you in at higher speeds); ESCAPED: out of their sight long enough
  const vBox = 90 + 40 * COP.stars;
  if (on && car.speed < vBox) COP.bust += dt * (0.4 + 0.06 * COP.stars) * (1 + 0.5 * (on - 1)) * (car.speed < 60 ? 2 : 1);
  else if (car.speed < 40 && near < 300) COP.bust += dt * 0.5;
  else COP.bust = Math.max(0, COP.bust - dt * 0.25);
  if (COP.seen && !sight) COP.esc += dt / (3.5 + 2.2 * COP.stars) * (1 + 0.15 * upgLv('shadow'));
  else if (sight) COP.esc = Math.max(0, COP.esc - dt * 0.35);
  if (!COP.seen && COP.t > 20) COP.esc = 1;                           // they never even found you
  if (COP.bust >= 1) copBust(); else if (COP.esc >= 1) copEscape();
}
// the patrol cars: drawn like the traffic, then the light bar (red, blue: two flashes each) and its light all around
function drawCops(k0) {
  if (!COP.cars.length || !TRAFFIC_ART) return;
  const blinkOn = (T * 1.5) % 1 < 0.55;
  for (const c of COP.cars) {
    drawTrafficCar(c, k0, blinkOn);
    if (c.dark) continue;
    const sx = LCX + (c.x - LCAMX) * k0, sy = LCY + (c.y - LCAMY) * k0;
    if (sx < -220 || sy < -220 || sx > SW + 220 || sy > SH + 220) continue;
    const ph = (T * 2.1 + c.ph) % 1, on = p0 => (ph >= p0 && ph < p0 + 0.16) || (ph >= p0 + 0.22 && ph < p0 + 0.38);
    const A = COP_ART[c.kind - POLICE_KINDS[0]], Wd = TRAFFIC_ART[c.kind].w, ly = -c.L / 2 + A[2] * c.L;
    const cs = Math.cos(c.a) * k0, sn = Math.sin(c.a) * k0;
    ctx.setTransform(cs, sn, -sn, cs, sx, sy); ctx.globalCompositeOperation = 'lighter';
    for (const [lit, x, img] of [[on(0), -0.16 * Wd, RED_GLOW], [on(0.5), 0.16 * Wd, BLUE_GLOW]]) {
      ctx.globalAlpha = lit ? 1 : 0.35; ctx.drawImage(img, x - 9, ly - 9, 18, 18);
      if (lit) { ctx.globalAlpha = 0.62; ctx.drawImage(img, x - 95, ly - 95, 190, 190); }
    }
    ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  }
}
// on screen: the camera's flash, the police glow at the edge where they are coming from, the light bar, the chevrons, the verdict
function drawPoliceHud() {
  const u = PX, cx = SW / 2, k0 = LZ;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (COP.flash > 0) {
    const fx = LCX + (COP.fx - LCAMX) * k0, fy = LCY + (COP.fy - LCAMY) * k0, r = (180 + 120 * (1 - COP.flash)) * k0;
    ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = COP.flash; ctx.drawImage(FLASH, fx - r, fy - r, r * 2, r * 2);
    ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 0.42 * COP.flash * COP.flash; ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, SW, SH);
  }
  ctx.globalCompositeOperation = 'lighter';
  for (const c of COP.cars) {
    if (c.dark || c.quit) continue;
    const sx = LCX + (c.x - LCAMX) * k0, sy = LCY + (c.y - LCAMY) * k0;
    if (sx > 0 && sy > 0 && sx < SW && sy < SH) continue;
    const ex = clamp(sx, 0, SW), ey = clamp(sy, 0, SH), d = Math.hypot(sx - ex, sy - ey), r = 120 * u, red = (T * 2.1 + c.ph) % 1 < 0.5;
    ctx.globalAlpha = 0.65 * clamp(1 - d / (700 * k0), 0.15, 1); ctx.drawImage(red ? RED_GLOW : BLUE_GLOW, ex - r, ey - r, r * 2, r * 2);
  }
  ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
  // top right, the police corner; the verdict in the middle
  const showing = COP.chase || COP.resT > 0;
  COP.showT = clamp((COP.showT || 0) + (showing ? 0.08 : -0.04), 0, 1);
  if (COP.showT > 0 && COP.stars > 0) drawPoliceCorner(COP.showT);
  drawVerdict();
  hudReset();
}

function copClear() { for (const c of COP.cars) copRelease(c); COP.cars.length = 0; COP.chase = false; COP.stars = 0; COP.pullT = 0; COP.bust = COP.esc = 0; }

// the stretches of these runs that are dirt road
function dirtRuns(runs) {
  const P = road.pts, out = [];
  for (const [i0, i1] of runs) {
    let a = -1;
    for (let i = i0; i <= i1; i++) {
      const d = (P[i].dirt || 0) > 0.5;
      if (d && a < 0) a = i;
      if ((!d || i === i1) && a >= 0) { out.push([a, d ? i : i - 1]); a = -1; }
    }
  }
  return out;
}
// ---------------------------------------------------------------- puddles on the dirt
// Where they lie: in a rut, now and then, well inside a stretch of dirt (one road point in seven can have one), never in
// a parking lot. Each has an uneven edge of its own (an ellipse with a few bumps round it). The map piece paints its
// hollow (wet mud round it, darker mud down in it, rings of silt); the water in it is drawn on top every frame: shallow
// and muddy at the edge, dark and deep in the middle, the night sky shining in it (brighter where the moon is out), a
// lamp's light on the side nearest it, the odd glint, a leaf or two afloat, rings spreading over it. All of it takes the
// map piece's light there, so it sits in it as if painted there. Wheels splash through it (a sheet of spray fanned out
// from the tyre, drops thrown out and up, rings on the water), and each splash takes some of the water with it: a
// puddle you drive through goes down, what's left drawing in to the deepest part with the wet mud showing round it,
// till there's only mud. Where the drops come down the ground is wet (darker), and wheels out of the water leave wet
// tracks a little way. How much each has left is kept by where it is (lv), so it stays down.
const PUD = { cache: new Map(), vis: [], rings: [], drops: [], sheets: [], cand: [], lv: new Map(), pruneT: 0 };
const pudLevel = q => { const v = PUD.lv.get(q.i); return v === undefined ? 1 : v; };
const pudK = v => v < 0.03 ? 0 : Math.pow(v, 0.65);        // the water's size (to the hollow's) for how much is left
function pudDrain(q, d) { PUD.lv.set(q.i, Math.max(0, pudLevel(q) - d)); }
// painting onto the map pieces under a box (after their light, so as dark as it's painted), never onto a tree's crown
function groundPaint(x0, y0, x1, y1, cx, cy, fn) {
  forChunksInRect(x0 - 2, y0 - 2, x1 + 2, y1 + 2, ch => {
    if (!ch.fg) return;
    if (ch.crowns) for (const [x, y, r] of ch.crowns) if ((x - cx) * (x - cx) + (y - cy) * (y - cy) < r * r) return;
    const g = ch.fg; g.setTransform(ch.res, 0, 0, ch.res, -ch.ox * ch.res, -ch.oy * ch.res);
    fn(g); markDirty(ch, x0 - 3, y0 - 3, x1 + 3, y1 + 3);
  });
}
function wetSpot(x, y, r, mud) {          // a drop come down: the ground wet there (a speck of mud, if it was mud)
  groundPaint(x - r, y - r, x + r, y + r, x, y, g => { g.fillStyle = mud ? 'rgba(46,33,19,0.55)' : 'rgba(10,8,6,0.3)'; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill(); });
}
function wetMark(x1, y1, x2, y2, a) {     // a wet tyre's track
  groundPaint(Math.min(x1, x2), Math.min(y1, y2), Math.max(x1, x2), Math.max(y1, y2), x2, y2, g => {
    g.lineCap = 'butt'; g.lineWidth = 4.5; g.strokeStyle = 'rgba(12,9,6,' + a.toFixed(3) + ')';
    g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.stroke();
  });
}
const PUD_N = 36;                          // points round a puddle's edge
function puddleAt(i) {
  if (i < 4 || i % 7 || i + 4 >= road.fin || nh(i, 211) > 0.3) return null;
  let q = PUD.cache.get(i);
  if (q !== undefined) return q;
  const P = road.pts;
  q = null;
  let dirt = true;
  for (let j = i - 4; j <= i + 4; j++) if (!((P[j].dirt || 0) > 0.5)) { dirt = false; break; }
  if (dirt && (padHalfWidth(P[i].s) || padHalfWidth(P[i].s - 50) || padHalfWidth(P[i].s + 50))) dirt = false;   // (not in a parking lot)
  if (dirt) {
    const p = P[i], f = [-0.71, -0.29, 0.29, 0.71][(nh(i, 212) * 4) | 0], lat = f * p.hw + (nh(i, 213) - 0.5) * 8;
    q = { i, x: p.x + p.nx * lat, y: p.y + p.ny * lat, rx: 13 + nh(i, 214) * 20, ry: 6.5 + nh(i, 215) * 7, rot: Math.atan2(p.ty, p.tx), ph: nh(i, 216) * 10, stir: 0 };
    q.c = Math.cos(q.rot); q.s = Math.sin(q.rot);
    // its edge: the ellipse made uneven (a few bumps of its own round it), as a fraction of the ellipse every so far round
    const a = [nh(i, 231), nh(i, 232), nh(i, 233), nh(i, 234)].map(v => v * TAU);
    q.shR = []; q.shP = [];
    for (let k = 0; k < PUD_N; k++) {
      const th = k / PUD_N * TAU, r = Math.min(0.98, 0.86 + 0.07 * Math.sin(2 * th + a[0]) + 0.05 * Math.sin(3 * th + a[1]) + 0.035 * Math.sin(5 * th + a[2]) + 0.02 * Math.sin(7 * th + a[3]));
      q.shR.push(r); q.shP.push([Math.cos(th) * r, Math.sin(th) * r]);
    }
  }
  if (PUD.cache.size > 600) PUD.cache.clear();
  PUD.cache.set(i, q);
  return q;
}
// its edge as a path, k of its full size, in its own frame (x along the road, y across, the middle at 0, 0)
function pudOutline(g, q, k) {
  const S = q.shP, n = S.length, rx = q.rx * k, ry = q.ry * k;
  g.beginPath(); g.moveTo((S[n - 1][0] + S[0][0]) / 2 * rx, (S[n - 1][1] + S[0][1]) / 2 * ry);
  for (let j = 0; j < n; j++) { const c = S[j], d = S[(j + 1) % n]; g.quadraticCurveTo(c[0] * rx, c[1] * ry, (c[0] + d[0]) / 2 * rx, (c[1] + d[1]) / 2 * ry); }
  g.closePath();
}
// how far in a point is, as a fraction of the way out to the edge of the water (at k of the full size) that way: below 1
// it is in the water
function inWater(q, x, y, k) {
  if (!(k > 0)) return 9;
  const dx = x - q.x, dy = y - q.y, u = (dx * q.c + dy * q.s) / q.rx, v = (-dx * q.s + dy * q.c) / q.ry;
  const f = ((Math.atan2(v, u) / TAU) % 1 + 1) % 1 * PUD_N, j = Math.floor(f) % PUD_N, t = f - Math.floor(f);
  return Math.hypot(u, v) / (k * (q.shR[j] + (q.shR[(j + 1) % PUD_N] - q.shR[j]) * t));
}
// the puddles a few road points either side of road point i
function puddlesBy(i, n) {
  const out = PUD.cand; out.length = 0;
  for (let j = Math.max(0, i - n); j <= i + n; j++) { if (j % 7) { j += 6 - (j % 7); continue; } const q = puddleAt(j); if (q) out.push(q); }
  return out;
}
// a wheel through the water (x, y where it is, vx, vy how it's moving; s: how hard, 0..1): a sheet of spray fanned out
// from the tyre, a ring on the water from where it went in, and drops thrown out to the sides (a little forward, mostly
// sideways and up), some of them mud. The less water there is, the less of all that
function splash(q, x, y, vx, vy, s) {
  const sp = Math.hypot(vx, vy) || 1, ux = vx / sp, uy = vy / sp, lit = lampLight(x, y), wk = pudK(pudLevel(q));
  if (PUD.rings.length < 40) PUD.rings.push({ q, t: 0, max: 0.55 + 0.45 * s, s, d: inWater(q, x, y, 1), lx: (x - q.x) * q.c + (y - q.y) * q.s, ly: -(x - q.x) * q.s + (y - q.y) * q.c });
  if (PUD.sheets.length < 24 && s > 0.2) PUD.sheets.push({ x, y, ux, uy, t: 0, s: s * (0.45 + 0.55 * wk), lit, v: Array.from({ length: 16 }, rand) });
  q.stir = Math.min(1, q.stir + 0.5 * s + 0.15);
  for (let k = 0, n = Math.round((4 + 14 * s) * (0.35 + 0.65 * wk)); k < n && PUD.drops.length < 180; k++) {
    const side = rand() < 0.5 ? -1 : 1, out = (30 + rand() * 90) * (0.6 + s), fw = sp * (0.12 + rand() * 0.24);
    PUD.drops.push({ x: x + (rand() - 0.5) * 6, y: y + (rand() - 0.5) * 6, z: 1, vx: ux * fw - uy * side * out + (rand() - 0.5) * 30, vy: uy * fw + ux * side * out + (rand() - 0.5) * 30,
      vz: (60 + rand() * 140) * (0.5 + 0.7 * s), r: 1.8 + rand() * 2.8, mud: rand() < 0.22, lit });
  }
}
// a wheel through the wet mud where a puddle has gone: a fleck or two of mud thrown up
function mudFlick(x, y, vx, vy, s) {
  const sp = Math.hypot(vx, vy) || 1, ux = vx / sp, uy = vy / sp, lit = lampLight(x, y);
  for (let k = 0, n = 1 + Math.round(2 * s); k < n && PUD.drops.length < 160; k++) {
    const side = rand() < 0.5 ? -1 : 1, out = (20 + rand() * 50) * (0.6 + s);
    PUD.drops.push({ x, y, z: 1, vx: ux * sp * 0.15 - uy * side * out, vy: uy * sp * 0.15 + ux * side * out, vz: (40 + rand() * 80) * (0.5 + 0.5 * s), r: 1.8 + rand() * 1.8, mud: true, lit });
  }
}
// every frame: wheels in the water (yours, and the traffic's and the police's, roughly), the spray, the drops, the
// rings, the water going down, the wet tracks
function updatePuddles(dt) {
  for (let k = PUD.drops.length - 1; k >= 0; k--) {
    const d = PUD.drops[k], kd = Math.exp(-1.2 * dt);
    d.vz -= 640 * dt; d.vx *= kd; d.vy *= kd; d.x += d.vx * dt; d.y += d.vy * dt; d.z += d.vz * dt;
    if (d.z <= 0) { if (rand() < 0.7) wetSpot(d.x, d.y, d.r * (d.mud ? 0.6 : 0.8), d.mud); PUD.drops[k] = PUD.drops[PUD.drops.length - 1]; PUD.drops.pop(); }
  }
  for (let k = PUD.sheets.length - 1; k >= 0; k--) { const h = PUD.sheets[k]; h.t += dt; if (h.t >= 0.3) { PUD.sheets[k] = PUD.sheets[PUD.sheets.length - 1]; PUD.sheets.pop(); } }
  for (let k = PUD.rings.length - 1; k >= 0; k--) { const r = PUD.rings[k]; r.t += dt; if (r.t >= r.max) { PUD.rings[k] = PUD.rings[PUD.rings.length - 1]; PUD.rings.pop(); } }
  for (const q of PUD.vis) {           // (what's drawn follows the water down, not in jumps)
    q.stir = Math.max(0, q.stir - dt * 0.9);
    const v = pudLevel(q); q.show = q.show === undefined ? v : q.show + (v - q.show) * Math.min(1, dt * 5);
  }
  if ((PUD.pruneT += dt) > 3) { PUD.pruneT = 0; const lo = road.trimmed || 0; for (const i of PUD.lv.keys()) if (i < lo) PUD.lv.delete(i); }
  if (LAB.on) return;
  // your wheels: each splashes as it goes in, and keeps throwing a little while it runs through; each splash takes some
  // of the water (more, the faster you go). Through the mud where the water's gone: a fleck of mud now and then
  const W = wheels(), F = frontWheels(), pts = [F[0], F[1], F[2], F[3], W[0], W[1], W[2], W[3]];
  car.wet = car.wet || [0, 0, 0, 0]; car.wetT = car.wetT || [-9, -9, -9, -9]; car.mudT = car.mudT || [0, 0, 0, 0]; car.wetP = car.wetP || pts.slice();
  if (car.speed > 35) {
    const L = puddlesBy(car.hint, 14);
    if (L.length) {
      const s = clamp((car.speed - 35) / 300, 0.15, 1);
      for (let w = 0; w < 4; w++) {
        const x = pts[w * 2], y = pts[w * 2 + 1];
        let hit = null, hollow = null;
        for (const q of L) { if (inWater(q, x, y, pudK(pudLevel(q))) < 1) { hit = q; break; } if (inWater(q, x, y, 1) < 1) hollow = q; }
        if (!hit) {
          car.wet[w] = 0;
          if (hollow && T - car.mudT[w] > 0.09 && rand() < 0.6) { mudFlick(x, y, car.vx, car.vy, s); car.mudT[w] = T; }
          continue;
        }
        if (!car.wet[w] || T - car.wet[w] > 0.07) { splash(hit, x, y, car.vx, car.vy, car.wet[w] ? s * 0.55 : s); pudDrain(hit, 0.2 * s); car.wet[w] = car.wetT[w] = T; }
      }
    }
  }
  // the wet tracks: each wheel that has just been in the water leaves it on the ground a little way, fading (under the
  // water too: they show once it's gone)
  for (let w = 0; w < 4; w++) {
    const x = pts[w * 2], y = pts[w * 2 + 1], age = T - car.wetT[w], dx = x - car.wetP[w * 2], dy = y - car.wetP[w * 2 + 1], d2 = dx * dx + dy * dy;
    if (age < 0.9) { if (d2 < 9) continue; if (d2 < 900) wetMark(car.wetP[w * 2], car.wetP[w * 2 + 1], x, y, 0.34 * (1 - age / 0.9)); }
    car.wetP[w * 2] = x; car.wetP[w * 2 + 1] = y;
  }
  // the traffic and the police: their back wheels (or a bike's one), now and then (taking a little of the water too),
  // and their wet tracks out of it
  for (const list of [TRAF.cars, COP.cars]) for (const tc of list) {
    if (!(tc.live || tc.cop)) continue;
    const fx = Math.sin(tc.a), fy = -Math.cos(tc.a), bx = tc.x - fx * tc.L * 0.3, by = tc.y - fy * tc.L * 0.3, wd = isBike(tc.kind) ? 0 : tc.W * 0.38;
    const age = T - (tc.wetT || -9);
    if (age < 0.7) {
      const P0 = tc.wetP || (tc.wetP = [bx, by]), d2 = (bx - P0[0]) ** 2 + (by - P0[1]) ** 2;
      if (d2 > 16) {
        if (d2 < 900) for (const sd of wd ? [-1, 1] : [0]) wetMark(P0[0] - fy * wd * sd, P0[1] + fx * wd * sd, bx - fy * wd * sd, by + fx * wd * sd, 0.28 * (1 - age / 0.7));
        P0[0] = bx; P0[1] = by;
      }
    } else tc.wetP = null;
    if (tc.v < 40 || T - (tc.splT || 0) < 0.12) continue;
    const L = puddlesBy(tc.i, 8);
    if (!L.length) continue;
    for (const sd of wd ? [-1, 1] : [0]) {
      const x = bx - fy * wd * sd, y = by + fx * wd * sd;
      for (const q of L) if (inWater(q, x, y, pudK(pudLevel(q))) < 1) { const s = clamp(tc.v / 400, 0.15, 0.6); splash(q, x, y, fx * tc.v, fy * tc.v, s); pudDrain(q, 0.08 * s); tc.splT = tc.wetT = T; break; }
    }
  }
}
// The light the map piece has at the puddle (its light map: the moonlight there and its lamps), which everything in the
// water is lit by as the map piece's own paint is; the nearest lamp (its light shows on the water); the crowns of trees
// leaning over it (the water stays under them)
function pudLight(q) {
  const ch = getChunk(Math.floor(q.x / CS), Math.floor(q.y / CS), false), m = moonAt(q.x, q.y), I = lampLight(q.x, q.y);
  q.L = [Math.min(1, (28 + 58 * m + 255 * I) / 255), Math.min(1, (34 + 66 * m + 186 * I) / 255), Math.min(1, (54 + 92 * m + 105 * I) / 255)];
  q.m = m; q.I = I; q.lit = !!(ch && ch.lamps); q.spr = null;
  let best = null, bd = 1e18;
  if (ch && ch.lamps) for (const Lp of ch.lamps) { const d = (Lp.lx - q.x) ** 2 + (Lp.ly - q.y) ** 2; if (d < bd) { bd = d; best = Lp; } }
  if (best) { const dx = best.lx - q.x, dy = best.ly - q.y, d = Math.hypot(dx, dy) || 1; q.lampU = [(dx * q.c + dy * q.s) / d, (-dx * q.s + dy * q.c) / d]; } else q.lampU = null;
  q.crowns = ch && ch.crowns ? ch.crowns.filter(([x, y, r]) => Math.hypot(x - q.x, y - q.y) < r + q.rx + 4) : [];
}
// The still part of the water, painted once (into a little canvas, in the puddle's own frame). Deep in the middle it is
// the night sky it mirrors (near black: a mirror isn't lit by the lamps); toward the edge it's shallow and you see the
// mud through it (lit as the map piece is there); mud hanging in it here and there, the bank's shadow just inside the
// edge, a leaf or two afloat. It lies in a hollow lit from the moon's side, so the bank on that side throws a little
// shadow over the water near it and the far bank catches the light (a fine line where the water meets the mud; lit the
// other way round it would look like a stone); a soft band of the sky's light across it (it's glossy); a lamp near it:
// its light warm on the water and along the bank, on the side away from it
const MOON_DIR = [-0.55, -0.83];         // the way the moon's light comes from, on the screen
function pudPath(q) {                    // its edge as a Path2D, full size, in its own frame
  if (q.path) return q.path;
  const S = q.shP, n = S.length, P = new Path2D();
  P.moveTo((S[n - 1][0] + S[0][0]) / 2 * q.rx, (S[n - 1][1] + S[0][1]) / 2 * q.ry);
  for (let j = 0; j < n; j++) { const c = S[j], d = S[(j + 1) % n]; P.quadraticCurveTo(c[0] * q.rx, c[1] * q.ry, (c[0] + d[0]) / 2 * q.rx, (c[1] + d[1]) / 2 * q.ry); }
  P.closePath();
  return q.path = P;
}
function pudSprite(q) {
  const res = Math.max(0.75, Math.round(LZ * 4) / 4);
  if (q.spr && q.sprRes === res) return q.spr;
  const pad = 2, W = Math.ceil((2 * q.rx + 2 * pad) * res), H = Math.ceil((2 * q.ry + 2 * pad) * res);
  const c = document.createElement('canvas'); c.width = W; c.height = H;
  const g = c.getContext('2d'), rx = q.rx, ry = q.ry, L = q.L, m = q.m, P = pudPath(q);
  const lit = (r, gg, b, a) => 'rgba(' + Math.round(r * L[0]) + ',' + Math.round(gg * L[1]) + ',' + Math.round(b * L[2]) + ',' + a + ')';
  const deep = (f) => 'rgb(' + Math.round(f * (0.15 * 34 * L[0] + 0.85 * 10)) + ',' + Math.round(f * (0.15 * 28 * L[1] + 0.85 * 12)) + ',' + Math.round(f * (0.15 * 20 * L[2] + 0.85 * 16)) + ')';
  const box = () => g.fillRect(-rx - 2, -ry - 2, 2 * rx + 4, 2 * ry + 4);
  g.setTransform(res, 0, 0, res, W / 2, H / 2);
  g.save(); g.clip(P);
  g.save(); g.scale(1, ry / rx);                    // (round gradients stretched to the puddle)
  const gr = g.createRadialGradient(0, 0, 0, 0, 0, rx);
  gr.addColorStop(0, deep(0.75)); gr.addColorStop(0.55, deep(1)); gr.addColorStop(0.85, lit(48, 39, 28, 1)); gr.addColorStop(1, lit(70, 55, 38, 1));
  g.fillStyle = gr; g.fillRect(-rx - 2, -rx - 2, 2 * rx + 4, 2 * rx + 4);
  for (let k = 0; k < 3; k++) {                     // mud hanging in it
    const u = (nh(q.i, 251 + k) - 0.5) * 1.1 * rx, v = (nh(q.i, 254 + k) - 0.5) * 1.1 * rx, r = (0.25 + 0.25 * nh(q.i, 257 + k)) * rx;
    const mg = g.createRadialGradient(u, v, 0, u, v, r); mg.addColorStop(0, lit(96, 74, 48, 0.16)); mg.addColorStop(1, lit(96, 74, 48, 0));
    g.fillStyle = mg; g.fillRect(u - r, v - r, 2 * r, 2 * r);
  }
  g.restore();
  g.lineJoin = 'round';                             // toward the edge it's shallow: the mud shows through
  for (const [w, a] of [[1.2, 0.08], [0.7, 0.11], [0.32, 0.16]]) { g.lineWidth = w * ry; g.strokeStyle = lit(92, 72, 48, a); g.stroke(P); }
  g.lineWidth = 1.1; g.strokeStyle = 'rgba(6,5,4,0.4)'; g.save(); g.scale(0.985, 0.985); g.stroke(P); g.restore();   // the bank's shadow
  if (LEAVES.length && nh(q.i, 261) < 0.55) {      // a leaf or two afloat (lit as the mud is)
    for (let k = 0, n = nh(q.i, 262) < 0.4 ? 2 : 1; k < n; k++) {
      const img = LEAVES[ROAD_LEAVES[(nh(q.i, 263 + k) * ROAD_LEAVES.length) | 0] % LEAVES.length], sz = 7 + nh(q.i, 265 + k) * 3;
      if (!img || img.complete === false) continue;
      const lc = document.createElement('canvas'), n2 = Math.max(4, Math.ceil(sz * res)); lc.width = lc.height = n2;
      const l2 = lc.getContext('2d'); l2.drawImage(img, 0, 0, n2, n2);
      l2.globalCompositeOperation = 'multiply'; l2.fillStyle = lit(255, 255, 255, 1); l2.fillRect(0, 0, n2, n2);
      l2.globalCompositeOperation = 'destination-in'; l2.drawImage(img, 0, 0, n2, n2);
      const u = (nh(q.i, 267 + k) - 0.5) * 0.9 * rx, v = (nh(q.i, 269 + k) - 0.5) * 0.8 * ry;
      g.save(); g.translate(u, v); g.rotate(nh(q.i, 271 + k) * TAU); g.globalAlpha = 0.92; g.drawImage(lc, -sz / 2, -sz / 2, sz, sz); g.restore();
    }
  }
  // the light on it: the bank's shadow on the moon's side, a glossy band of sky across it, the far bank catching the light
  const lu = MOON_DIR[0] * q.c + MOON_DIR[1] * q.s, lv = -MOON_DIR[0] * q.s + MOON_DIR[1] * q.c, ex = -lu * rx, ey = -lv * ry;
  const sh = g.createLinearGradient(-ex, -ey, ex * 0.1, ey * 0.1); sh.addColorStop(0, 'rgba(2,3,5,0.3)'); sh.addColorStop(1, 'rgba(2,3,5,0)');
  g.fillStyle = sh; box();
  g.globalCompositeOperation = 'lighter';
  const gl = g.createLinearGradient(-rx, -ry * 0.6, rx, ry * 0.6), ga = 0.02 + 0.025 * m;
  gl.addColorStop(0, 'rgba(150,160,185,0)'); gl.addColorStop(0.42, 'rgba(150,160,185,' + ga.toFixed(3) + ')'); gl.addColorStop(0.52, 'rgba(170,180,205,' + (ga * 1.6).toFixed(3) + ')'); gl.addColorStop(0.62, 'rgba(150,160,185,' + ga.toFixed(3) + ')'); gl.addColorStop(1, 'rgba(150,160,185,0)');
  g.fillStyle = gl; box();
  const rim = g.createLinearGradient(ex, ey, -ex * 0.15, -ey * 0.15), ra = 0.22 + 0.24 * Math.max(m, q.I);
  rim.addColorStop(0, 'rgba(214,220,232,' + ra.toFixed(3) + ')'); rim.addColorStop(0.5, 'rgba(190,198,214,' + (ra * 0.3).toFixed(3) + ')'); rim.addColorStop(1, 'rgba(180,190,210,0)');
  g.strokeStyle = rim; g.lineWidth = 1.4; g.stroke(P);
  if (q.lampU && q.I > 0.04) {                      // a lamp near it
    const px = -q.lampU[0] * rx, py = -q.lampU[1] * ry, la = Math.min(0.28, 0.36 * q.I);
    const lg = g.createRadialGradient(px * 0.45, py * 0.45, 0, px * 0.45, py * 0.45, rx * 0.65);
    lg.addColorStop(0, 'rgba(255,178,100,' + la.toFixed(3) + ')'); lg.addColorStop(1, 'rgba(240,150,80,0)');
    g.fillStyle = lg; box();
    const lr = g.createLinearGradient(px, py, -px * 0.2, -py * 0.2);
    lr.addColorStop(0, 'rgba(255,196,128,' + Math.min(0.45, 0.7 * q.I).toFixed(3) + ')'); lr.addColorStop(1, 'rgba(255,196,128,0)');
    g.strokeStyle = lr; g.lineWidth = 2; g.stroke(P);
  }
  g.restore();
  // and its shape again, for the sky's shine laid over it (how much, by where it is on the screen: drawPuddles)
  const sc = document.createElement('canvas'); sc.width = W; sc.height = H;
  const s2 = sc.getContext('2d'); s2.setTransform(res, 0, 0, res, W / 2, H / 2); s2.fillStyle = 'rgb(126,140,170)'; s2.fill(P);
  q.spr = c; q.shn = sc; q.sprRes = res; q.sprW = W / res; q.sprH = H / res;
  return c;
}
// on the map, under the cars: the water left in each puddle in view (it moves, and takes the light), and its rings
function drawPuddles() {
  const [x0, y0, x1, y1] = visibleRange(40);
  PUD.vis.length = 0;
  for (const [i0, i1] of roadRuns(x0, y0, x1, y1)) for (let i = i0 + ((7 - (i0 % 7)) % 7); i <= i1; i += 7) {
    const q = puddleAt(i);
    if (q && q.x > x0 - q.rx && q.x < x1 + q.rx && q.y > y0 - q.rx && q.y < y1 + q.rx) PUD.vis.push(q);
  }
  if (!PUD.vis.length) return;
  setLayer(0);
  // It's a mirror: the sky shows in it brightest where the moon's reflection would be for this camera (a spot fixed on
  // the screen), so puddles shine as they slide under it and darken as they leave it; the moon itself shows in the
  // ones under that spot
  MREF.x = LCAMX - SW * 0.16 / LZ; MREF.y = LCAMY - SH * 0.2 / LZ; MREF.r = Math.max(SW, SH) * 0.42 / LZ;
  for (const q of PUD.vis) {
    if (q.show === undefined) q.show = pudLevel(q);
    const k = pudK(q.show);
    if (k <= 0) continue;
    if (!q.lit) pudLight(q);
    const spr = pudSprite(q), t = T + q.ph, st = q.stir, rx = q.rx * k, ry = q.ry * k, P = q.path;
    const dm = Math.hypot(q.x - MREF.x, q.y - MREF.y), mf = 0.45 + 0.55 * q.m, d = dm / MREF.r;
    const sky = mf * (d < 0.3 ? 0.07 - 0.04 * d / 0.3 : Math.max(0, 0.03 - 0.03 * (d - 0.3) / 0.7));
    ctx.save();
    if (q.crowns.length) { ctx.beginPath(); ctx.rect(q.x - q.rx - 8, q.y - q.rx - 8, 2 * q.rx + 16, 2 * q.rx + 16); for (const [cx, cy, r] of q.crowns) { ctx.moveTo(cx + r, cy); ctx.arc(cx, cy, r, 0, TAU, true); } ctx.clip(); }
    ctx.translate(q.x, q.y); ctx.rotate(q.rot);
    const w = q.sprW * k, h = q.sprH * k;
    ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1; ctx.drawImage(spr, -w / 2, -h / 2, w, h);
    if (q.show < 0.95) {                // the shallower it gets as it goes down, the more of the mud shows through
      ctx.save(); ctx.scale(k, k); ctx.globalAlpha = 0.32 * Math.pow(1 - q.show, 0.8); ctx.fillStyle = 'rgb(' + Math.round(70 * q.L[0]) + ',' + Math.round(54 * q.L[1]) + ',' + Math.round(37 * q.L[2]) + ')'; ctx.fill(P); ctx.restore();
    }
    ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = sky; ctx.drawImage(q.shn, -w / 2, -h / 2, w, h);
    // the light on it moving a little (more when it has just been stirred up), and now and then a ring spreading over it
    // (a drip from the trees, the wind)
    const lu = MOON_DIR[0] * q.c + MOON_DIR[1] * q.s, lv = -MOON_DIR[0] * q.s + MOON_DIR[1] * q.c;
    ctx.lineCap = 'round'; ctx.strokeStyle = '#a9bde6';
    const am = Math.atan2(-lv * ry, -lu * rx), a0 = am - 0.6 + 0.3 * Math.sin(t * 1.5) + st * 0.6 * Math.sin(t * 9), a1 = a0 + 1.1 + 0.25 * Math.sin(t * 2.1 + 1.3);
    ctx.globalAlpha = (0.2 + 0.08 * Math.sin(t * 2.7)) * (0.6 + 0.4 * Math.max(q.m, q.I)) + 0.25 * st; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.ellipse(0, 0, Math.max(1, rx * 0.66 - st * 1.5 * Math.sin(t * 11)), Math.max(1, ry * 0.6), 0, a0, a1); ctx.stroke();
    ctx.globalAlpha *= 0.5; ctx.beginPath(); ctx.ellipse(0, 0, Math.max(1, rx * 0.4), Math.max(1, ry * 0.34), 0, a0 + 0.4 + 0.2 * Math.sin(t * 1.7), a0 + 1.0); ctx.stroke();
    const u = (t * 0.27) % 1;
    if (u < 0.75) {
      const f = u / 0.75; ctx.globalAlpha = 0.16 * (1 - f) * Math.min(1, f * 10); ctx.strokeStyle = '#b4c6ea';
      ctx.beginPath(); ctx.ellipse(rx * 0.2 * Math.sin(q.ph), ry * 0.15 * Math.cos(q.ph), Math.max(0.5, rx * 0.62 * f), Math.max(0.5, ry * 0.55 * f), 0, 0, TAU); ctx.stroke();
    }
    // the moon in it (under that spot), the rings where a wheel went through (a light crest and the dark of the trough just
    // inside it, out to the edge and no further) and white water where it went in: kept to the water
    const moonIn = dm < q.rx + 14;
    let rings = false; for (const r of PUD.rings) if (r.q === q) { rings = true; break; }
    if (moonIn || rings) {
      ctx.save(); ctx.scale(k, k); ctx.clip(P); ctx.scale(1 / k, 1 / k);
      if (moonIn) {
        const ml = (MREF.x - q.x) * q.c + (MREF.y - q.y) * q.s, mv = -(MREF.x - q.x) * q.s + (MREF.y - q.y) * q.c, wob = st * 1.5 * Math.sin(t * 13);
        const mg = ctx.createRadialGradient(ml + wob, mv, 0, ml + wob, mv, 11);
        mg.addColorStop(0, 'rgba(240,246,255,' + (0.95 * mf).toFixed(3) + ')'); mg.addColorStop(0.18, 'rgba(214,228,255,' + (0.7 * mf).toFixed(3) + ')'); mg.addColorStop(0.4, 'rgba(150,175,230,' + (0.22 * mf).toFixed(3) + ')'); mg.addColorStop(1, 'rgba(120,150,220,0)');
        ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = 1; ctx.fillStyle = mg; ctx.fillRect(ml + wob - 11, mv - 11, 22, 22);
      }
      for (const r of PUD.rings) {
        if (r.q !== q) continue;
        const f = r.t / r.max, e = 1 - (1 - f) * (1 - f), R = Math.max(1, q.rx * k * Math.max(0.4, 1.3 - r.d / Math.max(0.3, k)) * e), a = (0.55 * r.s + 0.2) * (1 - f);
        pudRing(r.lx, r.ly, R, a, 1.4); if (f > 0.15) pudRing(r.lx, r.ly, R * 0.62, a * 0.6, 1);
        if (f < 0.35) {
          const fa = (1 - f / 0.35) * (0.25 + 0.35 * r.s), fr = 2.5 + 6 * r.s * (0.6 + f);
          const fg = ctx.createRadialGradient(r.lx, r.ly, 0, r.lx, r.ly, fr); fg.addColorStop(0, 'rgba(225,235,250,' + fa.toFixed(3) + ')'); fg.addColorStop(1, 'rgba(225,235,250,0)');
          ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = 1; ctx.fillStyle = fg; ctx.fillRect(r.lx - fr, r.ly - fr, 2 * fr, 2 * fr);
        }
      }
      ctx.restore();
    }
    ctx.restore();
  }
  ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1; ctx.lineCap = 'butt';
}
const MREF = { x: 0, y: 0, r: 300 };     // where the moon shows in a mirror on the ground, to this camera
function pudRing(x, y, R, a, w) {         // (in the puddle's frame, its edge already clipping)
  if (!(a > 0.004)) return;
  ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = a; ctx.strokeStyle = '#b4c6ea'; ctx.lineWidth = w;
  ctx.beginPath(); ctx.arc(x, y, R, 0, TAU); ctx.stroke();
  ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = a * 0.5; ctx.strokeStyle = '#05070a'; ctx.lineWidth = w * 0.9;
  ctx.beginPath(); ctx.arc(x, y, Math.max(0.3, R - w * 1.3), 0, TAU); ctx.stroke();
}
// over the cars: the spray (a sheet of water fanned out to each side of the tyre and back, thinning as it flies, a little
// mist where it came off), then the drops in the air (water, catching a lamp's light, and specks of mud)
function drawSplash() {
  if (!PUD.drops.length && !PUD.sheets.length) return;
  if (PUD.sheets.length) {
    // the spray: to each side of the tyre a fan of fine streaks of water thrown out and back, lengthening and thinning
    // as they fly, a little mist where it came off
    setLayer(0); ctx.lineCap = 'round';
    for (const h of PUD.sheets) {
      const f = h.t / 0.3, e = 1 - (1 - f) * (1 - f), S = 0.8 + 1.2 * h.s, nx = -h.uy, ny = h.ux, fade = (1 - f) * (1 - f), lit = 0.65 + 0.35 * Math.min(1, h.lit);
      for (let k = 0; k < 16; k++) {
        const sd = k < 8 ? -1 : 1, r = h.v[k], ph = 0.12 + 1.0 * ((k % 8) / 7) + 0.12 * (r - 0.5), c = Math.cos(ph), sn = Math.sin(ph);
        const dx = nx * sd * c - h.ux * sn, dy = ny * sd * c - h.uy * sn, len = (6 + 24 * e) * S * (0.55 + 0.45 * r), l0 = len * (0.25 + 0.35 * e);
        const x0 = h.x + dx * l0, y0 = h.y + dy * l0, x1 = h.x + dx * len, y1 = h.y + dy * len;
        ctx.globalAlpha = 0.5 * fade * lit * (0.6 + 0.4 * r); ctx.strokeStyle = '#eaf1fc'; ctx.lineWidth = 1.3 - 0.6 * f;
        ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke();
      }
      const mr = (4 + 13 * e) * S, mx0 = h.x - h.ux * 8 * e, my0 = h.y - h.uy * 8 * e;
      const mg = ctx.createRadialGradient(mx0, my0, 0, mx0, my0, mr); mg.addColorStop(0, 'rgba(214,226,244,' + (0.18 * fade * lit).toFixed(3) + ')'); mg.addColorStop(1, 'rgba(214,226,244,0)');
      ctx.globalAlpha = 1; ctx.fillStyle = mg; ctx.fillRect(mx0 - mr, my0 - mr, 2 * mr, 2 * mr);
    }
  }
  ctx.lineCap = 'round';
  for (const d of PUD.drops) {
    const k = kAir(d.z), sx = LCX + (d.x - LCAMX) * k, sy = LCY + (d.y - LCAMY) * k, r = d.r * k;
    if (sx < -10 || sy < -10 || sx > SW + 10 || sy > SH + 10) continue;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    const vl = Math.hypot(d.vx, d.vy) || 1, ln = Math.min(3.4, vl * 0.013) * r, x0 = sx - d.vx / vl * ln, y0 = sy - d.vy / vl * ln;     // a streak along the way it flies
    if (d.mud) { ctx.globalAlpha = 0.85; ctx.strokeStyle = '#3a2b1c'; ctx.lineWidth = Math.max(1, r * 1.3); ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(sx, sy); ctx.stroke(); continue; }
    const li = Math.min(1, d.lit);
    ctx.globalAlpha = 0.22 + 0.15 * li; ctx.strokeStyle = li > 0.3 ? '#c4d3ec' : '#8ea3c6'; ctx.lineWidth = Math.max(1, r * 1.15);
    ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(sx, sy); ctx.stroke();
    ctx.globalAlpha = 0.6 + 0.35 * li; ctx.strokeStyle = li > 0.3 ? '#ffffff' : '#dfe8f8'; ctx.lineWidth = Math.max(0.7, r * 0.55);
    ctx.beginPath(); ctx.moveTo((x0 + sx) / 2, (y0 + sy) / 2); ctx.lineTo(sx, sy); ctx.stroke();
  }
  ctx.globalAlpha = 1; ctx.lineCap = 'butt';
}
// a dirt track over the asphalt: brown and rutted, a strip of grass up the middle, stones, puddles holding the moonlight,
// broken asphalt where it starts and ends. Plain fills and strokes (no texture patterns: some graphics chips draw those slowly)
function drawDirtRoad(g, ch, druns) {
  const P = road.pts, X0 = ch.ox - 60, Y0 = ch.oy - 60, X1 = ch.ox + ch.ext + 60, Y1 = ch.oy + ch.ext + 60;
  const near = p => p.x > X0 - 80 && p.y > Y0 - 80 && p.x < X1 + 80 && p.y < Y1 + 80;
  const lo = p => p.hw + 3 + 5 * noise1(p.s / 37, SEED + 91), hi = p => p.hw + 3 + 5 * noise1(p.s / 41, SEED + 97);
  g.beginPath();
  for (const [i0, i1] of druns) {
    for (let i = i0; i <= i1; i++) { const p = P[i], o = -lo(p), x = p.x + p.nx * o, y = p.y + p.ny * o; if (i === i0) g.moveTo(x, y); else g.lineTo(x, y); }
    for (let i = i1; i >= i0; i--) { const p = P[i], o = hi(p); g.lineTo(p.x + p.nx * o, p.y + p.ny * o); }
    g.closePath();
  }
  g.fillStyle = '#7b5e41'; g.fill();
  const all = () => true;
  // mottled: patches of darker and paler earth
  { const dk = new Path2D(), lt = new Path2D();
    for (const [i0, i1] of druns) for (let i = i0 - (i0 % 2); i <= i1; i += 2) {
      const p = P[i];
      if (i < i0 || !near(p)) continue;
      for (let k = 0; k < 2; k++) {
        const j = i * 2 + k, lat = (nh(j, 241) - 0.5) * 2 * (p.hw - 6), al = (nh(j, 242) - 0.5) * 2 * DS, r = 5 + nh(j, 243) * 10;
        const x = p.x + p.nx * lat + p.tx * al, y = p.y + p.ny * lat + p.ty * al, path = nh(j, 244) < 0.55 ? dk : lt;
        path.moveTo(x + r, y); path.ellipse(x, y, r, r * (0.5 + nh(j, 245) * 0.4), nh(j, 246) * TAU, 0, TAU);
      }
    }
    g.fillStyle = 'rgba(58,42,27,0.32)'; g.fill(dk); g.fillStyle = 'rgba(150,120,86,0.22)'; g.fill(lt); }
  g.lineCap = 'round';
  // darker, wetter along the edges
  for (const side of [-1, 1]) { pathRunsM(g, druns, p => side * ((side < 0 ? lo(p) : hi(p)) - 5), all); g.lineWidth = 12; g.strokeStyle = 'rgba(26,18,10,0.32)'; g.stroke(); }
  // the wheel ruts (two each way) and the grass up the middle
  for (const f of [-0.71, -0.29, 0.29, 0.71]) {
    pathRunsM(g, druns, p => f * p.hw + 2.5 * noise1(p.s / 90, SEED + 101 + f * 10), all);
    g.lineWidth = 10; g.strokeStyle = 'rgba(54,39,25,0.30)'; g.stroke();
    g.lineWidth = 4; g.strokeStyle = 'rgba(38,27,16,0.26)'; g.stroke();
  }
  pathRunsM(g, druns, p => 1.5 * noise1(p.s / 70, SEED + 131), all); g.lineWidth = 7; g.strokeStyle = 'rgba(62,80,42,0.5)'; g.stroke();
  g.lineCap = 'butt';
  // grit and stones: two batches of tiny squares
  const lite = new Path2D(), dark = new Path2D();
  for (const [i0, i1] of druns) for (let i = i0; i <= i1; i++) {
    const p = P[i];
    if (!near(p)) continue;
    for (let k = 0; k < 4; k++) {
      const j = i * 4 + k, lat = (nh(j, 201) - 0.5) * 2 * (p.hw - 2), al = (nh(j, 202) - 0.5) * DS, sz = 1.6 + nh(j, 203) * 2.6;
      (nh(j, 204) < 0.45 ? lite : dark).rect(p.x + p.nx * lat + p.tx * al, p.y + p.ny * lat + p.ty * al, sz, sz);
    }
  }
  g.fillStyle = 'rgba(176,152,118,0.55)'; g.fill(lite);
  g.fillStyle = 'rgba(30,21,12,0.5)'; g.fill(dark);
  // puddles in the ruts: wet mud round the hollow (soft at its edge), darker mud down in it, darker toward the middle,
  // rings of silt where the water has stood at other times, a dull wet shine (the water in it, as much as is left, is
  // drawn on top: drawPuddles)
  for (const [i0, i1] of druns) for (let i = i0 - (i0 % 7); i <= i1; i += 7) {
    const q = puddleAt(i);
    if (!q || !near(P[i])) continue;
    g.save(); g.translate(q.x, q.y); g.rotate(q.rot); g.lineJoin = 'round';
    g.fillStyle = 'rgba(48,35,22,0.12)'; pudOutline(g, q, 1.22); g.fill();
    g.fillStyle = 'rgba(48,35,22,0.2)'; pudOutline(g, q, 1.08); g.fill();
    g.fillStyle = 'rgba(36,26,16,0.74)'; pudOutline(g, q, 1); g.fill();
    g.fillStyle = 'rgba(20,14,9,0.42)'; pudOutline(g, q, 0.7); g.fill();
    g.fillStyle = 'rgba(14,10,6,0.35)'; pudOutline(g, q, 0.42); g.fill();
    g.lineWidth = 0.8;
    for (const [k, a] of [[0.84, 0.1], [0.58, 0.07]]) { g.strokeStyle = 'rgba(112,90,62,' + a + ')'; pudOutline(g, q, k); g.stroke(); }
    // a hollow, lit from the moon's side: its bank on that side in shadow, the far side catching the light
    const lu = -0.55 * q.c - 0.83 * q.s, lv = 0.55 * q.s - 0.83 * q.c, ex = lu * q.rx * 1.1, ey = lv * q.ry * 1.1;
    g.save(); pudOutline(g, q, 1); g.clip();
    const hs = g.createLinearGradient(ex, ey, 0, 0); hs.addColorStop(0, 'rgba(8,6,4,0.32)'); hs.addColorStop(1, 'rgba(8,6,4,0)');
    g.fillStyle = hs; g.fillRect(-q.rx * 1.3, -q.rx * 1.3, q.rx * 2.6, q.rx * 2.6);
    const hl = g.createLinearGradient(-ex, -ey, 0, 0); hl.addColorStop(0, 'rgba(150,128,96,0.1)'); hl.addColorStop(1, 'rgba(150,128,96,0)');
    g.fillStyle = hl; g.fillRect(-q.rx * 1.3, -q.rx * 1.3, q.rx * 2.6, q.rx * 2.6);
    g.restore();
    g.lineWidth = 1.2; g.strokeStyle = 'rgba(178,168,156,0.12)'; pudOutline(g, q, 0.97); g.stroke();
    g.restore();
  }
  // where the asphalt breaks up: chunks of it out on the dirt, mud trodden onto it
  const chunksP = new Path2D(), mud = new Path2D();
  for (const [i0, i1] of druns) for (const [b, dir] of [[i0, 1], [i1, -1]]) {
    const pb = P[Math.max(0, b - dir)];
    if (!pb || (pb.dirt || 0) > 0.5 || !near(P[b])) continue;      // the run just ends at the edge of the map piece, not at the asphalt
    for (let k = 0; k < 34; k++) {
      const j = b * 31 + k, t = nh(j, 221), q = P[clamp(b + dir * Math.round(t * t * 7), i0, i1)], lat = (nh(j, 222) - 0.5) * 2 * (q.hw - 2), sz = 3 + nh(j, 223) * 7;
      chunksP.rect(q.x + q.nx * lat, q.y + q.ny * lat, sz, sz * (0.6 + nh(j, 224) * 0.6));
      const m = P[Math.max(0, b - dir * Math.round(nh(j, 225) * nh(j, 228) * 5))], ml = (nh(j, 226) - 0.5) * 2 * (m.hw + 2), mr = 5 + nh(j, 227) * 11;
      mud.moveTo(m.x + m.nx * ml + mr, m.y + m.ny * ml); mud.arc(m.x + m.nx * ml, m.y + m.ny * ml, mr, 0, TAU);
    }
  }
  g.fillStyle = '#7b5e41'; g.fill(mud);
  g.fillStyle = 'rgba(58,58,64,0.95)'; g.fill(chunksP);
}
function lampsIn(runs) {
  const P = road.pts, out = [];
  for (const [i0, i1] of runs) for (let i = Math.max(1, i0); i <= i1; i++) {
    const a = Math.floor(P[i - 1].s / NIGHT.lampGap), b = Math.floor(P[i].s / NIGHT.lampGap);
    if (a === b) continue;
    const p = P[i], side = nh(b, 7) < 0.5 ? -1 : 1, w = side < 0 ? p.wl : p.wr;
    if (padAt(p.x, p.y, 20) || (p.dirt > 0.3 && b % 3) || p.sk > 0.5) continue;   // out on the dirt only every third lamp; none in the sakura
    out.push({ px: p.x + p.nx * side * (w + 4), py: p.y + p.ny * side * (w + 4), lx: p.x + p.nx * side * (w - 22), ly: p.y + p.ny * side * (w - 22), r: NIGHT.lampR * (0.9 + nh(b, 3) * 0.25), k: 1 });
  }
  return out;
}
// moonlight: big soft patches where the moon gets through the clouds; value noise in world space, so chunk edges line up
function vnoise(x, y, sc, k) {
  const fx = x / sc, fy = y / sc, ix = Math.floor(fx), iy = Math.floor(fy), u = fx - ix, v = fy - iy;
  const su = u * u * (3 - 2 * u), sv = v * v * (3 - 2 * v);
  const h = (i, j) => nh(i * 7919 + j * 104729, k);
  const a = h(ix, iy), b = h(ix + 1, iy), c = h(ix, iy + 1), d = h(ix + 1, iy + 1);
  return a + (b - a) * su + (c - a) * sv + (a - b - c + d) * su * sv;
}
const MOONC = document.createElement('canvas'), MOON_G = 64;
function moonMap(X0, Y0, E) {
  const gx0 = Math.floor(X0 / MOON_G) - 1, gy0 = Math.floor(Y0 / MOON_G) - 1, n = Math.ceil(E / MOON_G) + 4;
  MOONC.width = n; MOONC.height = n;
  const c = MOONC.getContext('2d'), id = c.createImageData(n, n), d = id.data;
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const wx = (gx0 + i) * MOON_G, wy = (gy0 + j) * MOON_G;
    let m = 0.62 * vnoise(wx, wy, 560, 1) + 0.38 * vnoise(wx, wy, 210, 2);
    m = m * m * (3 - 2 * m);
    const o = (j * n + i) * 4;
    d[o] = 28 + 58 * m; d[o + 1] = 34 + 66 * m; d[o + 2] = 54 + 92 * m; d[o + 3] = 255;
  }
  c.putImageData(id, 0, 0);
  return [gx0 * MOON_G - MOON_G / 2, gy0 * MOON_G - MOON_G / 2, n * MOON_G];   // each pixel's centre on its grid point
}
// the moonlight the light map has at a point (0..1): its grid, smoothed between the points as it is drawn
function moonAt(x, y) {
  const gx = Math.floor(x / MOON_G), gy = Math.floor(y / MOON_G), fx = x / MOON_G - gx, fy = y / MOON_G - gy;
  const m = (i, j) => { const wx = i * MOON_G, wy = j * MOON_G; const v = 0.62 * vnoise(wx, wy, 560, 1) + 0.38 * vnoise(wx, wy, 210, 2); return v * v * (3 - 2 * v); };
  return (m(gx, gy) * (1 - fx) + m(gx + 1, gy) * fx) * (1 - fy) + (m(gx, gy + 1) * (1 - fx) + m(gx + 1, gy + 1) * fx) * fy;
}
// parking lots: four lamps along the long sides, and a pair of glowing vending machines at one edge
function padLights(pads) {
  const L = [], V = [];
  for (const pd of pads) {
    for (const a of [-1, 1]) for (const sd of [-1, 1]) {
      const al = a * 118, bx = pd.x + pd.tx * al, by = pd.y + pd.ty * al;
      L.push({ px: bx + pd.nx * sd * (pd.hw + 8), py: by + pd.ny * sd * (pd.hw + 8), lx: bx + pd.nx * sd * (pd.hw - 20), ly: by + pd.ny * sd * (pd.hw - 20), r: 200, k: 0.62 });
    }
    const sd = nh(Math.round(pd.s), 5) < 0.5 ? -1 : 1, off = pd.hw + 11;
    for (const k of [0, 1]) {
      const al = -10 + k * 19;
      V.push({ x: pd.x + pd.tx * al + pd.nx * sd * off, y: pd.y + pd.ty * al + pd.ny * sd * off, ax: pd.tx, ay: pd.ty, fx: -pd.nx * sd, fy: -pd.ny * sd, k });
    }
  }
  return [L, V];
}
function vendBox(g, v, inset) {        // the machine seen from above: 17 wide, 10 deep, front towards the lot
  const hw = 8.5 - inset, hd = 5 - inset;
  g.beginPath();
  g.moveTo(v.x - v.ax * hw - v.fx * hd, v.y - v.ay * hw - v.fy * hd);
  g.lineTo(v.x + v.ax * hw - v.fx * hd, v.y + v.ay * hw - v.fy * hd);
  g.lineTo(v.x + v.ax * hw + v.fx * hd, v.y + v.ay * hw + v.fy * hd);
  g.lineTo(v.x - v.ax * hw + v.fx * hd, v.y - v.ay * hw + v.fy * hd);
  g.closePath();
}
function* bakeNightJob(ch) {
  chunkGeom(ch);
  const S = ch.S, X0 = ch.ox, Y0 = ch.oy, E = ch.ext, P = road.pts;
  const comp = acquire(S, true), g = comp.getContext('2d'), world = () => worldXf(g, ch);
  const runs = roadRuns(X0 - 320, Y0 - 320, X0 + E + 320, Y0 + E + 320);
  const pads = padsNear(ch.x0 + CS / 2, ch.y0 + CS / 2, CS + 500);
  world();
  const sakM = SAK_TEX ? sakuraMask(X0, Y0, E) : 0;          // how much of this piece is sakura
  if (sakM !== 1) { g.fillStyle = pattern(g, IMG.canopy, 0.62); g.fillRect(X0, Y0, E, E); }
  if (sakM) { yield; drawSakuraGround(g, ch, X0, Y0, E, S, sakM); }
  g.lineJoin = 'round'; g.lineCap = 'butt';
  const ribbon = (lo, hi) => {
    g.beginPath();
    for (const [i0, i1] of runs) {
      for (let i = i0; i <= i1; i++) { const p = P[i], o = -lo(p); if (i === i0) g.moveTo(p.x + p.nx * o, p.y + p.ny * o); else g.lineTo(p.x + p.nx * o, p.y + p.ny * o); }
      for (let i = i1; i >= i0; i--) { const p = P[i], o = hi(p); g.lineTo(p.x + p.nx * o, p.y + p.ny * o); }
      g.closePath();
    }
  };
  // the clearing the road was cut through: forest shade at its edge, then gravel
  for (const side of [-1, 1]) { pathOffsetM(g, runs, p => side * ((side < 0 ? p.wl : p.wr) + 12)); g.lineWidth = 26; g.strokeStyle = 'rgba(4,8,6,0.45)'; g.stroke(); }
  ribbon(p => p.wl + 10, p => p.wr + 10); g.fillStyle = pattern(g, IMG.gravel, 0.42); g.fill();
  for (const pd of pads) { stadium(g, pd, CURB_W + 14); g.fillStyle = pattern(g, IMG.gravel, 0.42); g.fill(); }
  const blds = buildingsIn(runs, X0, Y0, E);
  if (blds.length) drawBuildings(g, ch, blds);
  yield;
  // trees and rocks along the forest edge (the same ones whichever chunk draws them). The trees stand just outside
  // the rail, and they are drawn after the road (further down), so a crown that reaches out over the rail and the edge
  // of the road hangs there whole instead of being cut off along the edge. No crown reaches further in than
  // TREE_OVER inside the road's edge (the lanes stay clear), and none hides a street lamp. The rocks sit at the foot of
  // the wall, under it all.
  world();
  const edge = [], rocks = [], roadLamps = lampsIn(runs);
  for (const [i0, i1] of runs) for (let i = i0 - (i0 % NIGHT.treeStep); i <= i1; i += NIGHT.treeStep) {
    if (i < 0) continue;
    const p = P[i];
    for (const side of [-1, 1]) {
      const r1 = nh(i, side + 11), r2 = nh(i, side + 23), r3 = nh(i, side + 37);
      const sak = p.sk > 0.5 && SAKURA;
      if (r1 > (sak ? 0.85 : 0.62)) continue;
      const w = side < 0 ? p.wl : p.wr, rock = r3 < 0.12;
      const kind = rock ? ROCKS : sak ? (r3 < 0.82 ? SAKURA : r3 < 0.93 ? PINES : BUSHES) : r3 < 0.62 ? PINES : r3 < 0.86 ? TREES : BUSHES;
      const size = rock ? 16 + r2 * 14 : kind === BUSHES ? 30 + r1 * 30 : kind === SAKURA ? 62 + r2 * 54 : 52 + r1 * 60;
      const rv = size * 0.46, reach = p.hw - (sak ? TREE_OVER.sak : TREE_OVER.forest);    // its crown's radius; how far in a crown may hang
      const off = rock ? w + 4 + r2 * 8 : Math.max(w + 6 + r2 * 40, reach + rv), x = p.x + p.nx * side * off, y = p.y + p.ny * side * off;
      if (x < X0 - 90 || y < Y0 - 90 || x > X0 + E + 90 || y > Y0 + E + 90) continue;
      if (!offRoad(x, y, rock ? 2 : Math.max(4, reach + rv - w))) continue;       // (on a hairpin: clear of the road on the other side too)
      if (blds.length && inBuilding(blds, x, y, rock ? 0 : 6)) continue;   // a house stands there
      if (!rock && roadLamps.some(L => Math.hypot(L.px - x, L.py - y) < rv + 4 || Math.hypot(L.lx - x, L.ly - y) < rv + 8)) continue;   // a street lamp stands there
      (rock ? rocks : edge).push({ x, y, img: kind[(nh(i, side + 51) * kind.length) | 0], size, rot: kind === PINES ? 0 : kind === SAKURA ? nh(i, side + 61) * TAU : (nh(i, side + 61) - 0.5) * (rock ? 2 : 0.8),
        up: kind === SAKURA && nh(i, side + 71) < SAK.up });
    }
  }
  rocks.sort((a, b) => a.size - b.size);
  for (const t of rocks) { const sh = SIL.get(t.img); drawSpriteWorld(g, ch, sh, t.x + 3, t.y + 4, t.size * sh.k * 1.08, t.rot, 0.55); }
  for (const t of rocks) drawSpriteWorld(g, ch, t.img, t.x, t.y, t.size, t.rot, 1);
  yield;
  // asphalt, parking lots, old rubber in the tight corners
  world();
  ribbon(p => p.hw + 3, p => p.hw + 3); g.fillStyle = 'rgba(12,12,14,0.55)'; g.fill();
  const asp = pattern(g, IMG.asphalt, 0.5);
  ribbon(p => p.hw, p => p.hw); g.fillStyle = asp; g.fill();
  const druns = dirtRuns(runs);
  if (druns.length) drawDirtRoad(g, ch, druns);
  for (const pd of pads) { stadium(g, pd, 0); g.fillStyle = pattern(g, IMG.concrete, 0.6); g.fill(); g.fillStyle = 'rgba(18,18,22,0.34)'; g.fill(); }
  g.lineWidth = 5; g.lineCap = 'round';
  for (const [f, a] of [[0.22, 0.10], [0.4, 0.09], [0.58, 0.06]]) {
    pathRunsM(g, runs, p => -Math.sign(p.ks) * p.hw * f, p => p.k > 0.0022 && !(p.dirt > 0.5));
    g.strokeStyle = 'rgba(8,8,10,' + a + ')'; g.stroke();
  }
  g.lineCap = 'butt';
  // paint (kept off the parking lots): white edge lines, the orange centre line of a Japanese mountain road
  g.save();
  if (pads.length) { g.beginPath(); g.rect(X0 - 10, Y0 - 10, E + 20, E + 20); for (const pd of pads) stadiumSub(g, pd, -2); g.clip('evenodd'); }
  g.lineWidth = 2.8;
  const paved = p => !(p.dirt > 0.5);
  for (const side of [-1, 1]) { pathRunsM(g, runs, p => side * (p.hw - 4), paved); g.strokeStyle = 'rgba(240,240,236,0.92)'; g.stroke(); }
  pathRunsM(g, runs, () => 0, paved); g.lineWidth = 3.2; g.strokeStyle = 'rgba(244,168,48,0.95)'; g.stroke();
  // red and white kerbs on the inside of the hairpins
  for (const side of [-1, 1]) {
    const keep = p => p.k > 0.0042 && side === Math.sign(p.ks) && !(p.dirt > 0.5);
    pathRunsM(g, runs, p => side * (p.hw + 3), keep); g.lineWidth = 8; g.strokeStyle = '#ece7dc'; g.stroke();
    g.setLineDash([10, 10]); g.strokeStyle = '#d23a30'; g.stroke(); g.setLineDash([]);
  }
  g.restore();
  for (const pd of pads) drawPadMarks(g, pd);
  yield;
  // fallen leaves: blown into the edges of the road and onto the gravel, now and then one out in the lane (more of them
  // in the forest; in the sakura and out on the dirt just a few)
  if (LEAVES.length) {
    for (const [i0, i1] of runs) for (let i = i0 - (i0 % 3); i <= i1; i += 3) {
      if (i < 0) continue;
      const p = P[i], forest = !(p.sk > 0.5) && !(p.dirt > 0.5);
      if (nh(i, 71) > (forest ? 0.26 : 0.09)) continue;
      const side = nh(i, 72) < 0.5 ? -1 : 1, u = nh(i, 73);
      const lat0 = side * (u < 0.7 ? p.hw - 4 - u * 24 : u < 0.8 ? (u - 0.7) * 300 : p.hw + 4 + (u - 0.8) * 60);
      for (let k = 0, n = (forest ? 3 : 2) + ((nh(i, 74) * (forest ? 5 : 4)) | 0); k < n; k++) {
        const j = i * 7 + k, a = nh(j, 75) * TAU, r = nh(j, 76) * (forest ? 20 : 15);
        const x = p.x + p.nx * lat0 + Math.cos(a) * r, y = p.y + p.ny * lat0 + Math.sin(a) * r;
        if (x < X0 - 20 || y < Y0 - 20 || x > X0 + E + 20 || y > Y0 + E + 20) continue;
        const img = forest ? LEAVES[ROAD_LEAVES[(nh(j, 77) * ROAD_LEAVES.length) | 0] % LEAVES.length] : LEAVES[(nh(j, 77) * LEAVES.length) | 0];
        drawSpriteWorld(g, ch, img, x, y, forest ? 9 + nh(j, 78) * 6 : 6 + nh(j, 78) * 4, nh(j, 79) * TAU, 0.92);
      }
    }
  }
  // sakura: petals drifted up against the edges of the road and on the verge, hardly any out in the lanes
  if (PETAL_PILES) {
    let np = 0;
    for (const [i0, i1] of runs) for (let i = i0 - (i0 % 2); i <= i1; i += 2) {
      if (i < 0 || !(P[i].sk > 0.05)) continue;
      const p = P[i];
      for (let k = 0; k < 5; k++) {
        const j = i * 11 + k;
        if (nh(j, 81) > p.sk * (k < 3 ? 0.42 : 0.07)) continue;   // a few (fewer where the stage fades out), hardly any out in the lanes
        const side = nh(j, 82) < 0.5 ? -1 : 1, w = side < 0 ? p.wl : p.wr, v = nh(j, 83), al = (nh(j, 84) - 0.5) * 16;
        const lat = k < 3 ? side * (p.hw - 4 + v * (w - p.hw + 8)) : (v * 2 - 1) * (p.hw - 8);
        const x = p.x + p.nx * lat + p.tx * al, y = p.y + p.ny * lat + p.ty * al;
        if (x < X0 - 40 || y < Y0 - 40 || x > X0 + E + 40 || y > Y0 + E + 40) continue;
        drawSpriteWorld(g, ch, PETAL_PILES[(nh(j, 85) * PETAL_PILES.length) | 0], x, y, (k < 3 ? 30 : 22) + nh(j, 86) * 12, nh(j, 87) * TAU, k < 3 ? 0.85 : 0.55);
        if (++np % 80 === 0) yield;
      }
    }
  }
  const gates = toriiIn(runs);
  world();
  if (gates.length) drawToriiShadows(g, gates);
  // guardrails at the walls (the car really stops there): shadow, rail, posts
  world();
  for (const side of [-1, 1]) {
    const keep = p => !padHalfWidth(p.s), metal = p => keep(p) && !(p.dirt > 0.5) && !(p.sk > 0.5), wood = p => keep(p) && p.dirt > 0.5, lacq = p => keep(p) && p.sk > 0.5;
    const off = p => side * ((side < 0 ? p.wl : p.wr) - 3);
    pathRunsM(g, runs, off, keep, 2.5, 3.5); g.lineWidth = 4; g.strokeStyle = 'rgba(0,0,0,0.5)'; g.stroke();
    pathRunsM(g, runs, off, metal); g.lineWidth = 3.2; g.strokeStyle = '#e9e8e2'; g.stroke();
    g.setLineDash([2.6, 16]); g.lineWidth = 4.4; g.strokeStyle = '#6f6c68'; g.stroke(); g.setLineDash([]);
    pathRunsM(g, runs, off, wood); g.lineWidth = 3.4; g.strokeStyle = '#7a5a3c'; g.stroke();          // out on the dirt: an old wooden fence
    g.setLineDash([3.2, 14]); g.lineWidth = 5.2; g.strokeStyle = '#4a3424'; g.stroke(); g.setLineDash([]);
    pathRunsM(g, runs, off, lacq); g.lineWidth = 3.2; g.strokeStyle = '#b8432c'; g.stroke();          // in the sakura: a red lacquered rail
    g.setLineDash([3.4, 16]); g.lineWidth = 5.4; g.strokeStyle = '#3a1d17'; g.stroke(); g.setLineDash([]);
  }
  // chevron boards on the outside of the tightest corners
  for (const side of [-1, 1]) {
    const keep = p => p.k > 0.0055 && side === -Math.sign(p.ks);
    pathRunsM(g, runs, p => side * ((side < 0 ? p.wl : p.wr) - 8), keep);
    g.lineWidth = 6; g.strokeStyle = '#f2efe6'; g.stroke();
    g.setLineDash([9, 9]); g.strokeStyle = '#d6392e'; g.stroke(); g.setLineDash([]);
  }
  yield;
  // the trees along the edge, over everything on the ground so far: whole crowns, hanging out over the rail and the
  // edge of the road where they reach it (in small batches, so no single frame waits long)
  edge.sort((a, b) => a.size - b.size);
  let nd = 0;
  for (const t of edge) { const sh = SIL.get(t.img); drawSpriteWorld(g, ch, sh, t.x + 3, t.y + 4, t.size * sh.k * 1.08, t.rot, 0.55); if (++nd % 36 === 0) yield; }
  for (const t of edge) { drawSpriteWorld(g, ch, t.img, t.x, t.y, t.size, t.rot, 1); if (++nd % 36 === 0) yield; }
  world();
  const [padLamps, vends] = padLights(pads), lamps = roadLamps.concat(padLamps, sakM ? bonboriIn(runs) : [], toriiLights(gates));
  for (const v of vends) {
    vendBox(g, v, -1.5); g.fillStyle = 'rgba(0,0,0,0.55)'; g.fill();
    vendBox(g, v, 0); g.fillStyle = v.k ? '#c8312b' : '#e9edf2'; g.fill();
    vendBox(g, v, 2.2); g.fillStyle = v.k ? '#a3241f' : '#c9d1db'; g.fill();
  }
  for (const L of lamps) {                      // lamp posts and the arm reaching over the road (a lantern: its little roof)
    if (L.bon) {
      g.fillStyle = 'rgba(0,0,0,0.5)'; g.beginPath(); g.arc(L.px + 2, L.py + 2.6, 5.2, 0, TAU); g.fill();
      g.fillStyle = '#2a1714'; g.beginPath(); g.arc(L.px, L.py, 5, 0, TAU); g.fill();
      g.fillStyle = '#efe2c8'; g.beginPath(); g.arc(L.px, L.py, 3.6, 0, TAU); g.fill();
      continue;
    }
    g.lineCap = 'round'; g.lineWidth = 3; g.strokeStyle = 'rgba(0,0,0,0.6)';
    g.beginPath(); g.moveTo(L.px + 2, L.py + 3); g.lineTo(L.lx + 2, L.ly + 3); g.stroke();
    g.lineWidth = 2.2; g.strokeStyle = '#4a4d55'; g.beginPath(); g.moveTo(L.px, L.py); g.lineTo(L.lx, L.ly); g.stroke();
    g.fillStyle = '#2b2d33'; g.beginPath(); g.arc(L.px, L.py, 3.4, 0, TAU); g.fill();
  }
  g.lineCap = 'butt';
  const cams = camsIn(runs);
  if (cams.length) drawCams(g, cams);
  yield;
  // light it: moonlit blue everywhere, warm pools under the lamps
  const lm = acquire(S, true), lg = lm.getContext('2d');
  lg.setTransform(1, 0, 0, 1, 0, 0); lg.fillStyle = NIGHT.ambient; lg.fillRect(0, 0, S, S);
  worldXf(lg, ch); lg.imageSmoothingEnabled = true;
  { const [mx, my, mw] = moonMap(X0, Y0, E); lg.drawImage(MOONC, mx, my, mw, mw); }
  yield;
  lg.globalCompositeOperation = 'lighter';
  if (sakM === 1) { lg.fillStyle = 'rgb(' + SAK.tint + ')'; lg.fillRect(X0, Y0, E, E); }
  else if (sakM === 2) { const [mx, my, mw] = SAKM.geo; lg.drawImage(SAKT, mx, my, mw, mw); }
  for (const L of lamps) {
    const col = L.col || NIGHT.lampCol, gr = lg.createRadialGradient(L.lx, L.ly, 0, L.lx, L.ly, L.r);
    gr.addColorStop(0, col + 0.95 * L.k + ')'); gr.addColorStop(0.35, col + 0.55 * L.k + ')'); gr.addColorStop(0.7, col + 0.16 * L.k + ')'); gr.addColorStop(1, col + '0)');
    lg.fillStyle = gr; lg.fillRect(L.lx - L.r, L.ly - L.r, L.r * 2, L.r * 2);
  }
  for (const c of cams) {                       // the camera has its own light, so you see it coming
    const [x, y] = camPt(c, -14, 4), r = 105, gr = lg.createRadialGradient(x, y, 0, x, y, r);
    gr.addColorStop(0, 'rgba(215,228,255,0.75)'); gr.addColorStop(0.4, 'rgba(200,218,255,0.3)'); gr.addColorStop(1, 'rgba(190,210,255,0)');
    lg.fillStyle = gr; lg.fillRect(x - r, y - r, r * 2, r * 2);
  }
  const uplit = edge.filter(t => t.up);
  if (uplit.length) yield;
  for (const t of uplit) {
    const r = t.size * 0.62, gr = lg.createRadialGradient(t.x, t.y, 0, t.x, t.y, r);
    gr.addColorStop(0, 'rgba(255,220,238,0.44)'); gr.addColorStop(0.6, 'rgba(255,208,230,0.2)'); gr.addColorStop(1, 'rgba(255,200,226,0)');
    lg.fillStyle = gr; lg.fillRect(t.x - r, t.y - r, r * 2, r * 2);
  }
  for (const b of blds) {
    if (!b.lit) continue;
    const r = Math.max(b.L, b.D) * 1.35, fx = b.x + b.s * b.side * b.D * 0.3, fy = b.y - b.c * b.side * b.D * 0.3;   // a little toward the road
    const col = b.k === 3 ? '205,222,255' : '255,184,112', gr = lg.createRadialGradient(fx, fy, 0, fx, fy, r);
    gr.addColorStop(0, 'rgba(' + col + ',0.9)'); gr.addColorStop(0.45, 'rgba(' + col + ',0.42)'); gr.addColorStop(1, 'rgba(' + col + ',0)');
    lg.fillStyle = gr; lg.fillRect(fx - r, fy - r, r * 2, r * 2);
  }
  for (const v of vends) {
    const cx = v.x + v.fx * 26, cy = v.y + v.fy * 26, r = 110, gr = lg.createRadialGradient(cx, cy, 0, cx, cy, r);
    gr.addColorStop(0, 'rgba(150,215,255,0.9)'); gr.addColorStop(0.45, 'rgba(130,200,255,0.3)'); gr.addColorStop(1, 'rgba(120,190,255,0)');
    lg.fillStyle = gr; lg.fillRect(cx - r, cy - r, r * 2, r * 2);
  }
  lg.globalCompositeOperation = 'source-over';
  yield;
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'multiply'; g.drawImage(lm, 0, 0); g.globalCompositeOperation = 'source-over';
  releaseCanvas(lm);
  yield;
  // things that shine by themselves: guardrail reflectors, the lamp heads
  world();
  g.globalCompositeOperation = 'lighter';
  for (const side of [-1, 1]) {                 // (one every so far along the rail, none under a tree's crown)
    g.fillStyle = side < 0 ? 'rgba(255,150,60,0.9)' : 'rgba(225,235,255,0.85)';
    for (const [i0, i1] of runs) for (let i = Math.max(1, i0); i <= i1; i++) {
      const p = P[i], o0 = side > 0 ? 23 : 0;
      if (Math.floor((P[i - 1].s + o0) / 46) === Math.floor((p.s + o0) / 46) || padHalfWidth(p.s) || p.sk > 0.5) continue;
      const o = side * ((side < 0 ? p.wl : p.wr) - 3), x = p.x + p.nx * o, y = p.y + p.ny * o;
      if (x < X0 - 4 || y < Y0 - 4 || x > X0 + E + 4 || y > Y0 + E + 4 || edge.some(t => (t.x - x) ** 2 + (t.y - y) ** 2 < (t.size * 0.42) ** 2)) continue;
      g.beginPath(); g.arc(x, y, 1.7, 0, TAU); g.fill();
    }
  }
  for (const v of vends) {
    g.lineCap = 'round'; g.lineWidth = 2.6; g.strokeStyle = 'rgba(225,248,255,0.95)';
    g.beginPath(); g.moveTo(v.x + v.fx * 5 - v.ax * 7, v.y + v.fy * 5 - v.ay * 7); g.lineTo(v.x + v.fx * 5 + v.ax * 7, v.y + v.fy * 5 + v.ay * 7); g.stroke();
    g.lineWidth = 7; g.strokeStyle = 'rgba(150,215,255,0.22)'; g.stroke();
  }
  g.lineCap = 'butt';
  if (blds.length) drawBuildingLights(g, blds);
  for (const c of cams) { const [x, y] = camPt(c, -18, -13); g.globalAlpha = 1; g.drawImage(TAIL, x - 7, y - 7, 14, 14); }
  for (const t of uplit) { const r = t.size * 0.6; g.globalAlpha = 0.12; g.drawImage(PINK_GLOW, t.x - r, t.y - r, r * 2, r * 2); }
  for (const L of lamps) {
    if (L.bon) {
      g.globalAlpha = 0.8; g.drawImage(GLOW, L.lx - 15, L.ly - 15, 30, 30);
      g.globalAlpha = 0.95; g.fillStyle = '#ffe9c6'; g.beginPath(); g.arc(L.lx, L.ly, 3.2, 0, TAU); g.fill();
      continue;
    }
    g.globalAlpha = 0.85; g.drawImage(GLOW, L.lx - 13, L.ly - 13, 26, 26);
    g.globalAlpha = 1; g.fillStyle = '#fff3d6'; g.beginPath(); g.arc(L.lx, L.ly, 2.6, 0, TAU); g.fill();
  }
  g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1;
  g.setTransform(1, 0, 0, 1, 0, 0);
  ch.maxI = runs.length ? runs[runs.length - 1][1] : -1;
  ch.comp = comp; ch.cg = g; ch.fg = g; ch.topDone = true; ch.lamps = lamps; ch.crowns = edge.map(t => [t.x, t.y, t.size * 0.46]);
}

let BAKES = 0, BAKE_MS = 0, JOB = null, JOBCH = null, JOBSTEP = 0, BAKE_MAX = [0, 0];
const BAKEQ = [];
const needsBake = ch => !ch.comp;
function pumpBakes(ms, maxSlices) {
  const t0 = performance.now();
  let slices = 0;
  for (let qi = 0; performance.now() - t0 < ms && slices < maxSlices;) {
    if (!JOB) {
      while (qi < BAKEQ.length && !needsBake(BAKEQ[qi])) qi++;
      if (qi >= BAKEQ.length) return;
      JOBCH = BAKEQ[qi];
      JOB = bakeNightJob(JOBCH); JOBSTEP = 0;
    }
    const bt = performance.now();
    const r = JOB.next();
    if (r.value !== 0) slices++;
    const bd = performance.now() - bt;
    BAKE_MS += bd; JOBSTEP++;
    if (bd > BAKE_MAX[0]) BAKE_MAX = [bd, JOBSTEP];    // the longest single slice, and which step it was
    if (r.done) { JOB = null; JOBCH = null; BAKES++; }
  }
}
// The plateau (forest ground, tree shadows, trees, cliff lip) is baked per chunk too,
// and drawn every frame as one image per chunk at the plateau's height.


// ---------------------------------------------------------------- car
let car = {
  x: 0, y: -40, vx: 0, vy: 0, a: 0, w: 0, hold: false, dir: 1, holdT: 0, slip: 0, speed: 0,
  driftT: 0, noDrift: 1, charge: 0, hint: 0, prevW: null, onAsphalt: true, dirt: 0,
  smokeAcc: 0, sparkAcc: 0, dustAcc: 0, grazeAcc: 0, cruiseMul: 1, orbit: null, sv: 0, feint: 0,
  axF: 0, rearSlide: 0, frontSlide: 0, prevF: null, apA: 0, thdA: 0, steerVis: 0
};
function chooseDir() {
  const moving = car.speed > 40;
  let ux = moving ? car.vx : Math.sin(car.a), uy = moving ? car.vy : -Math.cos(car.a);
  const ul = Math.hypot(ux, uy) || 1; ux /= ul; uy /= ul;
  const pd = padAt(car.x, car.y, 40);
  if (pd) {
    let best = pd.circles[0], bd = 1e9;
    for (const c of pd.circles) { const d = Math.hypot(c.x - car.x, c.y - car.y); if (d < bd) { bd = d; best = c; } }
    return ux * (best.y - car.y) - uy * (best.x - car.x) >= 0 ? 1 : -1;
  }
  const ri = roadInfo(car.x, car.y, car.hint), P = road.pts, last = road.fin - 1;
  const j = Math.min(last, ri.i + 29), tx = P[j].x - car.x, ty = P[j].y - car.y;
  const ang = Math.atan2(ux * ty - uy * tx, ux * tx + uy * ty);
  if (Math.abs(ang) > 0.09) return ang > 0 ? 1 : -1;
  const j1 = Math.min(last, ri.i + 19), j2 = Math.min(last, ri.i + 65);
  const da = wrapAngle(P[j2].a - P[j1].a);
  if (Math.abs(da) > 0.05) return da > 0 ? 1 : -1;
  return car.dir;
}
const TRACE = [];
const STATS = { angSum: 0, links: 0, donuts: 0, t: 0, hits: 0, big: 0, wallT: 0, presses: 0, holdT: 0, driftT: 0, dist: 0, carHits: 0, carBig: 0, passes: 0, slowT: 0 };
function setHold(v) {
  if (v && (CP.state || ECON.away)) return;
  if (v && !car.hold) { car.dir = chooseDir(); STATS.presses++; }
  car.hold = v;
}
// Real car physics. The car is a rigid body on four tyres: the front pair steers, the rear pair drives.
// A tyre's grip rises with slip to a peak and then settles to a lower sliding level, and the rear tyres
// share their grip between pushing the car forward and holding it sideways, so spinning them lets the
// tail step out (and easing off lets it grip again). Weight moves back under power and forward under
// braking. The driver (self-driving, or the drift assist while you hold) only works the steering,
// throttle and brakes; the slide itself (angle, momentum, the swing from side to side) is physics.
const PH = { g: 420, mu: 1, lf: 18, lr: 18, h: 9, iz: 360, B: 13, C: 1.3, vEps: 45, power: 200000, drag: 0.0006, roll: 12,
  steerMax: 1.15, steerRate: 9, spinMax: 1100, spinRate: 9000, hz: 120 };
PH.L = PH.lf + PH.lr;
// the driver: how hard it chases the line, the drift angle and the speed
const PCTL = { wn: 2.6, z: 0.85, pre: 0.12, preD: 0.42, ks: 3.5, sRate: 2.6, yawCap: 6, overK: 4, kw: 14, kv: 1.6, aBrk: 320, aAcc: 400, sP: 55, sM: 9, sV: 140,
  hold: 2.5, loose: 2.5, wSteer: 6, aDrift: 70, wdMax: 24, tau: 0.32, wall: 0.5, margin: 8, lat: 0.8, dec: 160, lead: 0.7, brakeFirst: 35, fastK: 1.5, donutLat: 0.72, donut: 0.9, edge: 44, maxRate: 4, aLat: 1.3, ctlHz: 90, exitT: 1.2, exitK: 2.5, a0: 0.5, aK: 60, aMin: 0.5, aMax: 0.85, feint: 0.5 };
function tyre(x) { const v = Math.sin(PH.C * Math.atan(PH.B * (x < 0 ? -x : x))); return x < 0 ? -v : v; }
const FF = { x: 0, y: 0, slide: 0 }, FR = { x: 0, y: 0, slide: 0 };
// force from the front tyres on the car (car frame: x forward, y right)
function frontForce(u, vl, w, d, brake, fz, o) {
  const vy = vl + w * PH.lf, cd = Math.cos(d), sd = Math.sin(d);
  const ul = u * cd + vy * sd, vt = vy * cd - u * sd;
  const fm = PH.mu * fz, fy = -fm * tyre(Math.atan(vt / Math.max(Math.abs(ul), PH.vEps))) * (brake > 0 ? Math.sqrt(1 - brake * brake) : 1);
  const fx = ul > 2 ? -brake * fm : ul < -2 ? brake * fm : 0;
  o.x = fx * cd - fy * sd; o.y = fx * sd + fy * cd; o.slide = Math.abs(vt);
}
// force from the rear tyres: spin = how much faster the wheels turn than the ground goes by
// (negative = braking, -speed = locked). The grip points against the way the rubber slides.
function rearForce(u, vl, w, spin, fz, o) {
  const sx = -spin, sy = vl - w * PH.lr, vw = u + spin;
  const den = Math.max(Math.abs(u), Math.abs(vw), PH.vEps), sl = Math.hypot(sx, sy), sig = sl / den;
  const k = sig > 1e-5 ? PH.mu * fz * tyre(sig) / sig : PH.mu * fz * PH.B * PH.C;
  o.x = -k * sx / den; o.y = -k * sy / den; o.slide = sl;
}
const SPINS = [-1, -0.45, -0.12, 0, 30, 80, 140, 220, 320, 450, 620, 850, 1100];
const spinOf = (j, uf) => (SPINS[j] < 0 ? SPINS[j] * uf : SPINS[j]);
let CTL = { d: 0, spin: 0, brake: 0, gd: 0, gs: 0, n: 0, cost: 0, acc: 1 };
let TGT = { thd: 0, slip: 0, v: 0, room: 1, wallP: 0, lat: 0, latV: 0, latHi: 60, latLo: -60, kRoad: 0, cosH: 1 };
const FT = new Float64Array(128), RT = new Float64Array(64), RB = new Uint8Array(32), DV = new Float64Array(64), SV = new Float64Array(32);
// the driver's hands and feet: the steering angle and wheel spin that best give the wanted turn of the
// travel direction, the wanted yaw (drift angle) and the wanted speed, from the tyres as they are right now
const CE = { sd: 0, cd: 0, iv: 0, wBase: 0, kwI: 0, apDes: 0, avDes: 0, iP: 0, iM: 0, iV: 0, hk: 0, d0: 0, s0: 0, l0: 0, hi2: 0, lo2: 0, th2: 0, rr: 0, v: 0, bj: 0, bd: 0, bs: 0, ib: 0 };
function evalSet(nd, ns) {                 // score every steering × throttle pair in the tables
  const c = CE, sd = c.sd, cd = c.cd;
  for (let a = 0; a < nd; a++) {
    const fxa = FT[a * 2] + DXB, fya = FT[a * 2 + 1] + DYB, ma = PH.lf * FT[a * 2 + 1], pd = DV[a] - c.d0;
    for (let b = 0; b < ns; b++) {
      if (RB[b]) continue;
      const Fx = fxa + RT[b * 2], Fy = fya + RT[b * 2 + 1], ap = Fx * sd + Fy * cd;
      const e1 = (ap - c.apDes) * c.iP, e3 = (Fx * cd - Fy * sd - c.avDes) * c.iV;
      let wt = c.wBase + c.kwI * ap * c.iv; wt = wt > PCTL.wdMax ? PCTL.wdMax : wt < -PCTL.wdMax ? -PCTL.wdMax : wt;
      const e2 = ((ma - PH.lr * RT[b * 2 + 1]) / PH.iz - wt) * c.iM;
      const lp = c.l0 + (ap - c.rr * c.v) * TGT.cosH * c.th2, ex = (lp > c.hi2 ? lp - c.hi2 : lp < c.lo2 ? c.lo2 - lp : 0) * PCTL.wall;
      const ps = (SV[b] - c.s0) / 300, j = e1 * e1 + e2 * e2 + e3 * e3 + ex * ex + c.hk * (pd * pd + ps * ps);
      if (j < c.bj) { c.bj = j; c.bd = DV[a]; c.bs = SV[b]; c.ib = b; }
    }
  }
}
let DXB = 0, DYB = 0;
// the driver's hands and feet: the steering angle and wheel spin that best give the wanted turn of the
// travel direction, the wanted yaw (drift angle) and the wanted speed, from the tyres as they are right now
function bestControls(u, vl, w, v, s, fzf, fzr, brake, dxb, dyb) {
  const c = CE, uf = Math.max(u, 0);
  c.sd = Math.sin(s); c.cd = Math.cos(s); c.iv = 1 / Math.max(v, 30); c.v = v; DXB = dxb; DYB = dyb;
  const slipT = TGT.slip * clamp((v - 50) / 110, 0, 1);              // no big angles at walking pace
  const es = slipT - s, sdot = Math.sign(es) * Math.min(PCTL.ks * Math.abs(es), Math.sqrt(2 * PCTL.yawCap * Math.abs(es)), PCTL.sRate);
  c.kwI = PCTL.kw; c.wBase = c.kwI * (sdot - w);                     // wanted yaw accel = kw·(θ̇ + ṡ* − ω)
  const over = Math.max(0, (s * Math.sign(slipT || s) - Math.abs(slipT)) - 0.1);   // swinging past the angle wanted: catching it comes first
  const drifting = Math.abs(slipT) > 0.2;
  // sliding, the throttle belongs to the angle: only ask the car for a little more speed
  c.apDes = v * TGT.thd; c.avDes = clamp(PCTL.kv * (TGT.v - v), -PCTL.aBrk, drifting ? PCTL.aDrift : PCTL.aAcc);
  const swing = clamp((Math.abs(slipT - s) - 0.15) / 0.3, 0, 1) * TGT.room;
  c.iP = 1 / (PCTL.sP * (1 + PCTL.loose * swing)); c.iM = (1 + PCTL.overK * Math.min(1, over / 0.2)) / PCTL.sM;
  c.iV = (1 + PCTL.fastK * clamp((v - TGT.v - 15) / 40, 0, 1)) / PCTL.sV;
  c.hk = PCTL.hold; c.d0 = CTL.d; c.s0 = CTL.spin;
  // the walls: where would this choice put the car across the road in a moment
  const tau = PCTL.tau; c.l0 = TGT.lat + TGT.latV * tau; c.hi2 = TGT.latHi; c.lo2 = TGT.latLo; c.th2 = 0.5 * tau * tau; c.rr = v * TGT.kRoad;
  c.bj = 1e18; c.bd = c.d0; c.bs = c.s0; c.ib = 3;
  const nd = 17, ns = SPINS.length, phi = Math.atan2(vl + w * PH.lf, Math.max(u, 1));
  for (let a = 0; a < nd; a++) { const d = DV[a] = clamp(phi - 0.3 + a * 0.0375, -PH.steerMax, PH.steerMax); frontForce(u, vl, w, d, brake, fzf, FF); FT[a * 2] = FF.x; FT[a * 2 + 1] = FF.y; }
  for (let b = 0; b < ns; b++) { const sp = SV[b] = spinOf(b, uf); rearForce(u, vl, w, sp, fzr, FR); RT[b * 2] = FR.x; RT[b * 2 + 1] = FR.y; RB[b] = FR.x > PH.power / Math.max(u + sp, 60) ? 1 : 0; }
  evalSet(nd, ns);
  // finer look around the best
  const ib = c.ib, lo = spinOf(Math.max(0, ib - 1), uf), hi = spinOf(Math.min(ns - 1, ib + 1), uf), cd0 = c.bd;
  for (let a = 0; a < 9; a++) { const d = DV[a] = clamp(cd0 - 0.02 + a * 0.005, -PH.steerMax, PH.steerMax); frontForce(u, vl, w, d, brake, fzf, FF); FT[a * 2] = FF.x; FT[a * 2 + 1] = FF.y; }
  for (let b = 0; b < 7; b++) { const sp = SV[b] = lo + (hi - lo) * b / 6; rearForce(u, vl, w, sp, fzr, FR); RT[b * 2] = FR.x; RT[b * 2 + 1] = FR.y; RB[b] = FR.x > PH.power / Math.max(u + sp, 60) ? 1 : 0; }
  evalSet(9, 7);
  CTL.gd = c.bd; CTL.gs = c.bs; CTL.cost = c.bj;
}
// one physics step
function drive(h) {
  const fx = Math.sin(car.a), fy = -Math.cos(car.a), rx = -fy, ry = fx;
  const u = car.vx * fx + car.vy * fy, vl = car.vx * rx + car.vy * ry, v = Math.hypot(u, vl), w = car.w;
  const s = v > 3 ? Math.atan2(-vl, u) : 0;                      // + when the nose points right of where the car is going
  const ax = car.axF, fmin = PH.g * 0.12;
  const fzf = Math.max(fmin, (PH.g * PH.lr - ax * PH.h) / PH.L), fzr = Math.max(fmin, (PH.g * PH.lf + ax * PH.h) / PH.L);
  const dr = PH.roll + PH.drag * v * v, dxb = v > 1 ? -dr * u / v : 0, dyb = v > 1 ? -dr * vl / v : 0;
  const brake = v > TGT.v + 8 ? clamp((v - TGT.v - 8) / (TGT.traffic ? 30 : 70), 0, Math.abs(TGT.slip) > 0.2 ? (TGT.traffic ? 0.6 : 0.3) : 0.85) : 0;
  CTL.brake = brake;
  CTL.acc += h;
  if (CTL.acc >= 1 / PCTL.ctlHz - 1e-6) { CTL.acc = 0; bestControls(u, vl, w, v, s, fzf, fzr, brake, dxb, dyb); }
  CTL.d += clamp(CTL.gd - CTL.d, -PH.steerRate * h, PH.steerRate * h);
  CTL.spin += clamp(CTL.gs - CTL.spin, -PH.spinRate * h, PH.spinRate * h);
  CTL.spin = clamp(CTL.spin, -Math.max(u, 0), PH.spinMax);
  frontForce(u, vl, w, CTL.d, brake, fzf, FF);
  rearForce(u, vl, w, CTL.spin, fzr, FR);
  for (let k = 0; k < 4 && FR.x > PH.power / Math.max(u + CTL.spin, 60); k++) { CTL.spin *= 0.75; rearForce(u, vl, w, CTL.spin, fzr, FR); }
  const Fx = FF.x + FR.x + dxb, Fy = FF.y + FR.y + dyb;
  car.axF += (Fx - car.axF) * Math.min(1, h / 0.07);
  car.apA = Fx * Math.sin(s) + Fy * Math.cos(s); car.thdA = car.apA / Math.max(v, 30);   // how fast the travel direction is turning
  car.w += (PH.lf * FF.y - PH.lr * FR.y) / PH.iz * h;
  car.vx += (Fx * fx + Fy * rx) * h; car.vy += (Fx * fy + Fy * ry) * h;
  car.a += car.w * h;
  car.x += car.vx * h; car.y += car.vy * h;
  car.rearSlide += (FR.slide - car.rearSlide) * Math.min(1, h / 0.05);
  car.frontSlide += (FF.slide - car.frontSlide) * Math.min(1, h / 0.05);
}
const aiDriving = () => AI.on && !TEST.noAI && !userHolding();
// how fast the travel direction should turn (rad/s) to follow the road on the chosen line
function pathRate(ri, v, th) {
  const P = road.pts, last = road.fin - 1, i = ri.i, p = ri.p, vv = Math.max(v, 50);
  const goal = AI.latT ? AI.latT : (AI.latOff || 0);
  let latT = clamp(goal, -(p.wl - PCTL.edge), p.wr - PCTL.edge);
  if (DODGE.on) {
    const inset = Math.min((DODGE.hi - DODGE.lo) / 2, 6 + 10 * clamp((1.6 - DODGE.tIn) / 1.2, 0, 1));
    latT = clamp(latT, DODGE.lo + inset, DODGE.hi - inset);
  }
  const n = Math.max(1, Math.round(vv * (car.hold && !car.orbit ? PCTL.preD : PCTL.pre) / DS));   // sliding in, the arc starts early
  let kf = 0;
  for (let j = 1; j <= n; j++) kf += P[Math.min(last, i + j)].ks || 0;
  kf /= n; kf /= Math.max(0.4, 1 - kf * ri.lat);                // tighter on the inside of the bend
  const he = wrapAngle(th - p.a), e = ri.lat - latT, ed = vv * Math.sin(he);
  if (AI.exitT > 0 && !car.hold && !DODGE.on) return clamp(-PCTL.exitK * (he + clamp(ri.lat / 250, -0.35, 0.35)), -2, 2);   // settle, angled back toward the road (traffic about: just take the line)
  if (Math.abs(he) > 1.8) {                                      // facing the wrong way: come round away from the nearer wall
    const goal = ri.lat > 0 ? -Math.PI / 2 : Math.PI / 2;
    return clamp(3 * wrapAngle(goal - he), -PCTL.maxRate, PCTL.maxRate);
  }
  // back to the line no faster than the tyres can stop the car there again (no weaving)
  const aLim = PCTL.aLat * PH.g * PH.mu * (DODGE.on ? 0.6 : 1), ae = Math.abs(e), wn = PCTL.wn * clamp(vv / 260, 0.55, 1);
  const edDes = -Math.sign(e) * Math.min(wn / (2 * PCTL.z) * ae, Math.sqrt(1.6 * aLim * ae));
  const acc = clamp(2 * PCTL.z * wn * (edDes - ed), -aLim, aLim);
  return clamp(vv * kf + acc / (vv * Math.max(0.3, Math.cos(he))), -PCTL.maxRate, PCTL.maxRate);
}
// a manji down a straight: the path curves the way the tail hangs out (car.dir) with the same gentle pull at any
// speed; sliding toward the wall on the far side faster than that pull can stop it short of it: pull harder
function manjiRate(ri, v, th) {
  const vv = Math.max(v, 60), he = wrapAngle(th - ri.p.a), latV = vv * Math.sin(he);
  if (Math.abs(he) > 1) return pathRate(ri, v, th);
  let a = ALWAYS.aM * PH.g * PH.mu;
  if (latV * car.dir < 0) {
    const room = (latV > 0 ? ri.p.wr - ri.lat : ri.p.wl + ri.lat) - CAR_R - PCTL.margin - 6;
    a = Math.max(a, latV * latV / (2 * Math.max(room, 4)));
  }
  return clamp(vv * (ri.p.ks || 0) + car.dir * a / (vv * Math.max(0.3, Math.cos(he))), -PCTL.maxRate, PCTL.maxRate);
}
// how far across a manji may swing here: the narrowest road just ahead, less the car and a margin
function manjiAmp(ri, i, step) {
  const P = road.pts, last = road.fin - 1;
  let w = Math.min(ri.p.wl, ri.p.wr);
  for (let j = i + 1, e = Math.min(last, i + Math.round(step * 0.6)); j <= e; j++) w = Math.min(w, P[j].wl, P[j].wr);
  return clamp(w - CAR_R - PCTL.margin - ALWAYS.inset, 6, ALWAYS.A);
}
// the sharpest point of the road between two points
function kPeak(i0, i1) {
  const P = road.pts, last = road.fin - 1;
  let m = 0;
  for (let j = Math.max(0, i0); j <= Math.min(last, i1); j++) { const k = Math.abs(P[j].ks || 0); if (k > m) m = k; }
  return m;
}
// holding: does the road bend the way the drift goes (then the assist follows it)?
function holdFollows(ri) {
  const kr = road.pts[Math.min(road.fin - 1, ri.i + ASSIST.kAhead)].ks || 0;
  return Math.sign(kr) === car.dir && Math.abs(kr) > ASSIST.kMin;
}
// the drift angle the driver is going for
function slipTarget(auto, ri) {
  if (AI.exitT > 0 && !car.hold) return AI.exitSlip * clamp((AI.exitT - PCTL.exitT + 0.6) / 0.6, 0, 1);
  if (!car.hold) return 0;
  let mag;
  if (car.orbit) mag = PCTL.donut;
  else if (auto) {
    const t = T + (AI.ph || 0);
    const c = AI.calm || 0;               // near traffic: a little less angle
    mag = clamp((lerp(PCTL.a0, 0.5, c) + PCTL.aK * (AI.kStyle || 0)) * (AI.styleAng || 1), lerp(PCTL.aMin, 0.5, c), lerp(PCTL.aMax, 0.85, c)) * (1 + 0.05 * Math.sin(t * 5.3) + 0.03 * Math.sin(t * 2.3 + 1.7));
    if (AI.straight) mag *= ALWAYS.ang;
    mag *= 1 - (1 - DIRT.ang) * (car.dirt || 0);          // on the dirt: a little less angle, it's harder to catch there
  } else mag = clamp(SAFE.a0 + SAFE.aK * Math.abs(road.pts[Math.min(road.fin - 1, ri.i + ASSIST.kAhead)].ks || 0), SAFE.aMin, SAFE.aMax);
  return car.dir * mag * (car.feint > 0 ? -PCTL.feint : 1);
}
// the fastest the car can go here and still make the bends ahead on the grip it has
function speedTarget(i) {
  const c = aiDriving() ? (AI.calm || 0) : 1;          // the learned speed on open road; near traffic, or when you hold, no wilder than v1
  const P = road.pts, last = road.fin - 1, top = CRUISE * TUNE.top * car.cruiseMul * lerp(LABP.vTop, Math.min(LABP.vTop, SAFE.vTop), c);
  const s0 = P[i].s + car.speed * lerp(PCTL.lead, Math.max(PCTL.lead, SAFE.lead), c), gl = lerp(PCTL.lat, Math.min(PCTL.lat, SAFE.lat), c) * PH.g * TUNE.grip;
  const dec = lerp(PCTL.dec, Math.min(PCTL.dec, SAFE.dec), c);
  let v = top;
  for (let j = i, e = Math.min(last, i + 72); j <= e; j++) {
    const k = P[j].k || 0;
    if (k < 1e-4) continue;
    const dj = P[j].dirt || 0, mj = (1 - (1 - DIRT.mu) * dj) * (1 - (1 - DIRT.plan) * dj), vl = gl * mj / k, d = Math.max(0, P[j].s - s0 - 16), vv = vl + 2 * dec * mj * d;   // less grip on dirt: slower there, and braking for it starts sooner
    if (vv < v * v) v = Math.sqrt(vv);
  }
  return Math.max(v, 80);
}
// what the driver is going for this frame: the turn of the travel direction, the drift angle, the speed
function planDrive(dt) {
  const ri = roadInfo(car.x, car.y, car.hint); car.hint = ri.i;
  const onPad = !!padAt(car.x, car.y, 0);
  car.onAsphalt = Math.abs(ri.lat) <= ri.p.hw + 4 || onPad;
  car.dirt = onPad ? 0 : (ri.p.dirt || 0); PH.mu = (1 - (1 - DIRT.mu) * car.dirt) * TUNE.grip;      // a dirt stage: less grip (the lots are concrete)
  const v = Math.hypot(car.vx, car.vy), th = v > 3 ? Math.atan2(car.vx, -car.vy) : car.a;
  const auto = aiDriving();
  trafficPlan(auto && !car.orbit);
  let thd;
  if (car.orbit && car.hold) thd = car.orbit.dir * orbitYaw();
  else if (auto && car.hold && AI.straight) thd = manjiRate(ri, v, th);   // a manji: curve the way the tail hangs out
  else if (auto || (car.hold && holdFollows(ri))) thd = pathRate(ri, v, th);
  else if (car.hold) thd = car.dir * Math.max(v, 60) * DRIFT.kFree;
  else thd = 0;
  TGT.thd = thd;
  TGT.room = clamp((Math.min(ri.p.wr - ri.lat, ri.p.wl + ri.lat) - CAR_R - 12) / 22, 0, 1);
  { const he = wrapAngle(th - ri.p.a); TGT.lat = ri.lat; TGT.latV = v * Math.sin(he); TGT.cosH = Math.cos(he); TGT.kRoad = ri.p.ks || 0;
    let wr = ri.p.wr, wl = ri.p.wl;
    for (let j = ri.i + 1, e = Math.min(road.fin - 1, ri.i + Math.round(v * PCTL.tau * 1.2 / DS)); j <= e; j++) { const q = road.pts[j]; if (q.wr < wr) wr = q.wr; if (q.wl < wl) wl = q.wl; }
    TGT.latHi = wr - CAR_R - PCTL.margin; TGT.latLo = -(wl - CAR_R - PCTL.margin); }
  if (DODGE.on && DODGE.tIn < AVOID.near) {                       // traffic right there: its side is a wall
    TGT.latLo = Math.max(TGT.latLo, DODGE.lo); TGT.latHi = Math.min(TGT.latHi, DODGE.hi);
    if (TGT.latLo > TGT.latHi) TGT.latLo = TGT.latHi = (TGT.latLo + TGT.latHi) / 2;
  }
  TGT.slip = slipTarget(auto, ri) * DODGE.slipK;
  TGT.v = car.orbit ? Math.sqrt(PCTL.donutLat * PH.g * PH.mu * car.orbit.r) : speedTarget(ri.i) * (car.onAsphalt ? 1 : 0.7);
  { const he = Math.abs(wrapAngle(th - ri.p.a)); if (!car.orbit && he > 1.1) TGT.v = Math.min(TGT.v, 230 - 70 * Math.min(1, (he - 1.1) / 0.8)); }   // turned round: slow enough to come back
  // parking-lot donuts: arrive at a speed it can circle at (not slide wide into the lot's edge), and coming out,
  // settle the slide before putting the power down (not slide into the exit wall)
  if (AI.pad && !car.orbit) { const pd = AI.pad, c = pd.circles[0]; if ((c.x - car.x) * pd.tx + (c.y - car.y) * pd.ty < 600) TGT.v = Math.min(TGT.v, Math.sqrt(PCTL.donutLat * PH.g * PH.mu * c.r) + 18); }
  if (AI.postT > 0) { AI.postT -= dt; if (Math.abs(car.slip) > 0.35) TGT.v = Math.min(TGT.v, Math.max(150, car.speed) + 15); }
  TGT.traffic = DODGE.vCap < TGT.v;
  if (TGT.traffic) { TGT.v = DODGE.vCap; STATS.slowT += dt; }
  if (car.feint > 0) car.feint -= dt;
  if (TEST.fix) { const f = TEST.fix; TGT.thd = typeof f.thd === 'function' ? f.thd() : f.thd; TGT.slip = f.slip; TGT.v = f.v; TGT.latHi = 1e9; TGT.latLo = -1e9; TGT.room = 1; TGT.lat = 0; TGT.latV = 0; }
}
function updateCar(dt) {
  drive(dt);
  if (!TEST.fix) { collideCar(dt); if (!LAB.ghost) collideTraffic(); }
  car.speed = Math.hypot(car.vx, car.vy);
  car.slip = car.speed > 3 ? wrapAngle(car.a - Math.atan2(car.vx, -car.vy)) : 0;
}
// donut steering: circle a centre point at a set radius (speed / radius, corrected toward the circle)
const ORBIT = { pull: 0.6, kErr: 1.2, lead: 70, side: 45, speed: 0.6 };
function orbitYaw() {
  const o = car.orbit, dx = car.x - o.x, dy = car.y - o.y, d = Math.hypot(dx, dy) || 1, rx = dx / d, ry = dy / d;
  const pull = clamp((d - o.r) / o.r, -0.6, 0.6) * ORBIT.pull;
  const tx = -ry * o.dir - rx * pull, ty = rx * o.dir - ry * pull;
  const err = wrapAngle(Math.atan2(tx, -ty) - Math.atan2(car.vx, -car.vy)) * o.dir;
  return clamp(Math.hypot(car.vx, car.vy) / o.r + err * ORBIT.kErr, 0.3, 3.6);
}
function collideCar(dt) {
  const ri = roadInfo(car.x, car.y, car.hint); car.hint = ri.i;
  const p = ri.p;
  let nx = 0, ny = 0, pen = 0;
  if (ri.lat > p.wr - CAR_R) { pen = ri.lat - (p.wr - CAR_R); nx = -p.nx; ny = -p.ny; }
  else if (ri.lat < -(p.wl - CAR_R)) { pen = -(p.wl - CAR_R) - ri.lat; nx = p.nx; ny = p.ny; }
  if (pen > 0) {
    STATS.wallT += dt;
    car.x += nx * pen; car.y += ny * pen;
    let tx = -ny, ty = nx;
    const fx = Math.sin(car.a), fy = -Math.cos(car.a), along = fx * tx + fy * ty;
    if (Math.abs(along) < 0.35 ? (tx * p.tx + ty * p.ty) < 0 : along < 0) { tx = -tx; ty = -ty; }
    const diff = wrapAngle(Math.atan2(tx, -ty) - car.a);
    car.a += clamp(diff, -5 * dt, 5 * dt); car.w *= Math.max(0, 1 - 6 * dt);
    if (car.speed < 120) { car.vx += tx * 260 * dt; car.vy += ty * 260 * dt; }
    const vn = car.vx * nx + car.vy * ny;
    if (vn < 0) {
      car.vx -= 1.32 * vn * nx; car.vy -= 1.32 * vn * ny;
      car.vx *= 0.9; car.vy *= 0.9;
      onWallHit(car.x - nx * CAR_R, car.y - ny * CAR_R, -vn, nx, ny);
    }
  }
  // brushing past the small trees at the cliff foot shakes them hard (no collision, so you can't get wedged)
  forChunksInRect(car.x - 60, car.y - 60, car.x + 60, car.y + 60, ch => {
    if (!ch.ftrees) return;
    for (const t of ch.ftrees) {
      const dx = t.x - car.x, dy = t.y - car.y, d = Math.hypot(dx, dy);
      if (d >= CAR_R + 10 || t.cool > 0) continue;
      t.px = dx / (d || 1); t.py = dy / (d || 1);
      t.sv += clamp(car.speed / 140, 0.8, 2.6); t.cool = 0.7; ACTIVE.add(t);
      dropLeaves(t, 5 + ((car.speed / 60) | 0), 0);
      for (let k = 0; k < 4; k++) emitDust(t.x + (rand() - 0.5) * 12, t.y + (rand() - 0.5) * 12, 0.5);
    }
  });
}
function onWallHit(x, y, imp, nx, ny) {
  if (imp < 30) return;
  if (LAB.ghost) {
    const g = LAB.ghost; g.hits++; if (imp > LABW.out) g.big++;
    car.w += (arand() < 0.5 ? -1 : 1) * imp * 0.006;
    if (g.kind !== 'test') for (let k = 0; k < 5; k++) emitSpark(x, y, (rand() - 0.5) * 320, (rand() - 0.5) * 320, rand() < 0.4);
    return;
  }
  STATS.hits++; if (imp > 120) STATS.big++;
  if (imp > 60) scoreCrash();
  if (TEST.trace) TRACE.push(['hit', +x.toFixed(1), +y.toFixed(1), Math.round(imp)]);
  cam.shake = Math.min(1, cam.shake + clamp(imp / 420, 0.08, 0.7));
  car.w += (arand() < 0.5 ? -1 : 1) * imp * 0.006;
  const n = clamp((imp / 12) | 0, 4, 28), tx = -ny, ty = nx;
  for (let k = 0; k < n; k++) {
    const sgn = rand() < 0.5 ? -1 : 1, sp = 120 + rand() * 280;
    emitSpark(x, y, (tx * sgn * (0.6 + rand()) + nx * (0.2 + rand() * 0.8)) * sp, (ty * sgn * (0.6 + rand()) + ny * (0.2 + rand() * 0.8)) * sp, rand() < 0.4);
  }
  for (let k = 0; k < 4 + n / 3; k++) emitDust(x - nx * 6 + (rand() - 0.5) * 20, y - ny * 6 + (rand() - 0.5) * 20, 0.8);
  shakeTreesNear(x - nx * 70, y - ny * 70, 140, clamp(imp / 160, 0.4, 2.2));
}

// ---------------------------------------------------------------- traffic
// Five everyday cars share the road. They keep right (one lane each way), drive from parking lot to parking
// lot and sometimes pull in and park for a while, slow down for whoever is in front of them (you included),
// move over to the edge of their lane when you come through sideways, and wait outside a lot while you spin
// donuts in it. They only ever appear and disappear off screen.
const TRAF = { n: 5, lane: 28, vMin: 135, vMax: 185, aLat: 105, A: 70, B: 125, s0: 12, T: 1.1, hard: 430, lot: 70,
  park: 0.4, stay: [6, 15], delay: [10, 24], ahead: 1700, cars: [] };
const TRAF_LEN = [52, 61, 65, 61, 47], TRAF_W = [29.6, 30.2, 33.8, 31.7, 26.8];
// on a dirt stage the traffic is offroad: two enduro bikes, a quad, an old jeep, a pickup and a buggy (Gemini's
// pictures, assets/offroad_N.png). len along, the width from the picture's shape, how often each turns up
const CAR_KINDS = [0, 1, 2, 3, 4], OFF_ART = [[36, 81 / 200, 1.5], [36, 80 / 200, 1.5], [36, 128 / 200, 1.5], [54, 104 / 200, 2], [64, 90 / 200, 2], [50, 122 / 200, 1.5]];
const OFF_KINDS = OFF_ART.map((a, i) => { TRAF_LEN.push(a[0]); TRAF_W.push(a[0] * a[1]); return CAR_KINDS.length + i; });
// the patrol cars (assets/police_N.png, made in Gemini): length, width per length, where the light bar is (from the front)
const COP_ART = [[60, 104 / 200, 0.612], [60, 100 / 200, 0.578], [63, 108 / 200, 0.427]];
const POLICE_KINDS = COP_ART.map(a => { TRAF_LEN.push(a[0]); TRAF_W.push(a[0] * a[1]); return TRAF_LEN.length - 1; });
const OFF_WSUM = OFF_ART.reduce((t, a) => t + a[2], 0);
const isBike = k => k === OFF_KINDS[0] || k === OFF_KINDS[1];
// what it drives: a car on tarmac, an offroad one out on the dirt
function trafKind(tc, s) {
  let k;
  if ((roadAt(s).dirt || 0) > 0.5) { let r = rand() * OFF_WSUM, j = 0; while (j < OFF_ART.length - 1 && r >= OFF_ART[j][2]) { r -= OFF_ART[j][2]; j++; } k = OFF_KINDS[j]; }
  else k = CAR_KINDS[(rand() * CAR_KINDS.length) | 0];
  tc.kind = k; tc.L = TRAF_LEN[k]; tc.W = TRAF_W[k]; tc.wb = tc.L * 0.6;
}
const CAR_W = 30;
let TRAFFIC_ART = null, S0 = null;
// the road at arc length s, between its sample points
const RP = { x: 0, y: 0, tx: 0, ty: -1, nx: 1, ny: 0, a: 0, hw: ROAD_HW, wl: EDGE, wr: EDGE, k: 0, ks: 0, i: 0 };
// how far apart two points really are along the road at a given offset from the centre line
function laneDist(s0, s1, lat) { const ks = roadAt((s0 + s1) / 2).ks; return (s1 - s0) * clamp(1 - lat * ks, 0.45, 1.6); }
function roadAt(s) {
  const P = road.pts, lo = road.trimmed || 0, hi = road.fin - 2;
  if (S0 === null) S0 = P[road.fin - 1].s - (road.fin - 1) * DS;
  let f = (s - S0) / DS;
  if (f < lo) f = lo; else if (f > hi + 0.999) f = hi + 0.999;
  const i = Math.floor(f), t = f - i, p = P[i], q = P[i + 1];
  RP.i = i; RP.x = p.x + (q.x - p.x) * t; RP.y = p.y + (q.y - p.y) * t;
  RP.a = p.a + wrapAngle(q.a - p.a) * t; RP.tx = Math.sin(RP.a); RP.ty = -Math.cos(RP.a); RP.nx = -RP.ty; RP.ny = RP.tx;
  RP.hw = p.hw + (q.hw - p.hw) * t; RP.wl = p.wl; RP.wr = p.wr; RP.k = p.k || 0; RP.ks = p.ks || 0; RP.dirt = p.dirt || 0;
  return RP;
}
// where you are along the road, how fast along and across it, how far the car is turned from it
const PS = { s: 0, lat: 0, vs: 0, vl: 0, ang: 0 };
function playerRoad() {
  const ri = roadInfo(car.x, car.y, car.hint), p = ri.p;
  PS.s = p.s + (car.x - p.x) * p.tx + (car.y - p.y) * p.ty; PS.lat = ri.lat;
  PS.vs = car.vx * p.tx + car.vy * p.ty; PS.vl = car.vx * p.nx + car.vy * p.ny;
  let ang = Math.abs(wrapAngle(car.a - p.a)); if (ang > Math.PI / 2) ang = Math.PI - ang; PS.ang = ang;
  return PS;
}
const halfAcross = ang => 0.5 * CAR_L * Math.sin(ang) + 0.5 * CAR_W * Math.cos(ang);   // your car, turned by ang
const halfAlong = ang => 0.5 * CAR_L * Math.cos(ang) + 0.5 * CAR_W * Math.sin(ang);
function offScreen(x, y) {          // the camera sits ahead of the car; wide margins cover tall phones
  const cx = car.x + car.vx * 0.2, cy = car.y + car.vy * 0.2 - 250;
  return Math.abs(x - cx) > 620 || Math.abs(y - cy) > 1080;
}
function newTraffic() {
  return { live: false, wait: 0, kind: 0, L: 52, W: 30, wb: 31, x: 0, y: 0, a: 0, v: 0, steer: 0, sx: 0, sy: 0, yawV: 0,
    s: 0, lat: 0, i: 0, dir: 1, cruise: 160, state: 'drive', t: 0, pad: null, spot: null, decided: null, trans: null, goal: 0,
    latT: 0, brake: 0, blink: 0, hazard: 0, flash: 0, flashCool: 0, hitT: 0, touch: 0, side: 0, ahead: true, blockT: 0, cheer: 2 };
}
const laneLat = (tc, hw) => tc.dir * Math.max(TRAF.lane, hw * 0.48);
// the parking bays (SPOT_U, painted in drawPadMarks), well away from the donut circle: two a side, far enough apart
// for a car to pull in and out of either
function padSpots(pd) {
  if (!pd.spots) pd.spots = [[SPOT_U[0], 1], [SPOT_U[1], 1], [SPOT_U[0], -1], [SPOT_U[1], -1]].map(([u, side]) => ({ u, side, car: null }));
  return pd.spots;
}
const spotLat = (pd, sp) => sp.side * (pd.hw - SPOT_IN);
// a free bay on that side for a car coming that way (dir): the far one while the near one is free too, so it never
// has to swing in past a parked car; the near one if only that is free; none if the near one is taken
function freeSpot(pd, side, dir) {
  const S = padSpots(pd), a = S.find(sp => sp.side === side && sp.u === SPOT_U[0]), b = S.find(sp => sp.side === side && sp.u === SPOT_U[1]);
  const near = (dir || 1) > 0 ? a : b, far = near === a ? b : a;
  return near.car ? null : far.car ? near : far;
}
// the bay a patrol car waits in (it pulls out going up the road): the far one, so nothing is parked in front of it
function copSpot(pd) { for (const side of [1, -1]) { const sp = padSpots(pd).find(q => q.side === side && q.u === SPOT_U[1]); if (!sp.car) return sp; } return null; }
// where across the road it wants to be at arc length s: a smooth S from one offset to another, like a driver
function pathLat(tc, s) {
  const tr = tc.trans;
  if (!tr) return tc.goal;
  const u = clamp(((s - tr.s0) * tc.dir) / tr.len, 0, 1);
  return tr.lat0 + (tr.lat1 - tr.lat0) * u * u * (3 - 2 * u);
}
function steerTo(tc, lat1, len) {          // start moving across to lat1 over len of road
  if (Math.abs(lat1 - tc.goal) < 3 && tc.trans) return;
  tc.trans = { s0: tc.s, lat0: tc.lat, lat1, len: Math.max(40, len) }; tc.goal = lat1;
}
// its place on the road (nearest centre-line point near the last one)
function trafficRoadPos(tc) {
  const P = road.pts, lo = road.trimmed || 0, hi = road.fin - 2;
  let i = clamp(tc.i, lo, hi), bd = 1e18, bi = i;
  for (let j = Math.max(lo, i - 6), e = Math.min(hi, i + 6); j <= e; j++) { const q = P[j], d = (q.x - tc.x) ** 2 + (q.y - tc.y) ** 2; if (d < bd) { bd = d; bi = j; } }
  const p = P[bi];
  tc.i = bi; tc.s = p.s + (tc.x - p.x) * p.tx + (tc.y - p.y) * p.ty; tc.lat = (tc.x - p.x) * p.nx + (tc.y - p.y) * p.ny;
}
function dropTraffic(tc) {
  tc.live = false; if (tc.spot) tc.spot.car = null; tc.spot = null; tc.pad = null;
  tc.wait = TRAF.delay[0] + rand() * (TRAF.delay[1] - TRAF.delay[0]);
}
function trafficInLot(pd) {         // a car moving about in this lot, or parked in it
  for (const tc of TRAF.cars) if (tc.live && Math.abs(tc.s - pd.s) < pd.hl + 30) return true;
  return false;
}
function setTrafficAt(tc, s, lat) {
  const r = roadAt(s);
  tc.x = r.x + r.nx * lat; tc.y = r.y + r.ny * lat; tc.a = r.a + (tc.dir < 0 ? Math.PI : 0); tc.i = r.i;
  tc.steer = 0; tc.sx = tc.sy = tc.yawV = 0; tc.trans = null; tc.goal = lat;
  trafficRoadPos(tc); tc.latT = lat;
}
function spawnTraffic(tc, sP, first) {
  const P = road.pts, sEnd = P[road.fin - 1].s - 300, sLo = sP + (first ? 450 : TRAF.ahead);
  if (sEnd - sLo < 150) return false;
  tc.kind = CAR_KINDS[(rand() * CAR_KINDS.length) | 0]; tc.L = TRAF_LEN[tc.kind]; tc.W = TRAF_W[tc.kind]; tc.wb = tc.L * 0.6;
  tc.dir = rand() < 0.6 ? -1 : 1; tc.cruise = TRAF.vMin + rand() * (TRAF.vMax - TRAF.vMin);
  tc.brake = 0; tc.hitT = 0; tc.touch = 0; tc.pad = null; tc.spot = null; tc.decided = null; tc.side = 0; tc.ahead = true;
  tc.blockT = 0; tc.blink = 0; tc.hazard = 0; tc.flash = 0; tc.flashCool = 0; tc.cheer = 2;
  if (rand() < 0.3) {               // parked in a lot up ahead, leaving soon
    for (const pd of road.pads) {
      if (pd.s < sLo || pd.s > sEnd) continue;
      const sp = freeSpot(pd, tc.dir, tc.dir); if (!sp) continue;
      trafKind(tc, pd.s);
      const ss = pd.s + sp.u, lat = spotLat(pd, sp), r = roadAt(ss);
      if (!offScreen(r.x + r.nx * lat, r.y + r.ny * lat)) continue;
      tc.v = 0; tc.state = 'parked'; tc.t = 1 + rand() * 8;
      tc.pad = pd; tc.spot = sp; sp.car = tc; tc.decided = pd; tc.live = true; setTrafficAt(tc, ss, lat);
      return true;
    }
  }
  for (let k = 0; k < 8; k++) {      // or already driving, somewhere up the road
    const ss0 = sLo + rand() * (sEnd - sLo);
    trafKind(tc, ss0);
    const ss = ss0, r = roadAt(ss);
    if (padAt(r.x, r.y, 60)) continue;
    const lat = laneLat(tc, r.hw);
    if (!offScreen(r.x + r.nx * lat, r.y + r.ny * lat)) continue;
    let near = false;
    for (const o of TRAF.cars) if (o !== tc && o.live && Math.abs(o.s - ss) < 280) near = true;
    for (const o of COP.cars) if (Math.abs(o.s - ss) < 280) near = true;
    if (near) continue;
    tc.v = tc.cruise * 0.8; tc.state = 'drive'; tc.live = true; setTrafficAt(tc, ss, lat);
    return true;
  }
  return false;
}
// how a driver picks the throttle and brake (the intelligent driver model): ease up to the speed it wants,
// keep a time gap to whatever is in front, close in on a stop point gently
function idm(v, v0, gap, dv) {
  const A = TRAF.A, free = 1 - Math.pow(v / Math.max(v0, 1), 4);
  if (gap > 1e8) return A * free;
  const ss = TRAF.s0 + Math.max(0, v * TRAF.T + v * dv / (2 * Math.sqrt(A * TRAF.B)));
  return A * (free - (ss / Math.max(gap, 0.5)) ** 2);
}
function updateTraffic(dt) {
  if (TEST.noTraffic || road.fin < 50) return;
  while (TRAF.cars.length < TRAF.n) { const tc = newTraffic(); tc.wait = 0.3 + TRAF.cars.length * 0.6; TRAF.cars.push(tc); }
  const P = road.pts, ps = playerRoad(), sP = ps.s, hp = halfAcross(ps.ang), haP = halfAlong(ps.ang);
  const sTrim = P[road.trimmed || 0].s + 40, sEnd = P[road.fin - 1].s - 40;
  let donut = car.orbit ? (AI.pad || padAt(car.x, car.y, 0)) : null;
  if (!donut && (AI.exitT > 0 || car.speed < 120 || ps.ang > 0.6)) donut = padAt(car.x, car.y, 30);
  for (const tc of TRAF.cars) {
    if (!tc.live) {
      tc.wait -= dt;
      if (tc.wait <= 0 && !spawnTraffic(tc, sP, T < 4)) tc.wait = 0.4;
      continue;
    }
    if (tc.s < sTrim || tc.s > sEnd || (tc.s < sP - 450 && offScreen(tc.x, tc.y))) { dropTraffic(tc); continue; }
    if (Math.abs(tc.s - sP) < 90) tc.minD = Math.min(tc.minD || 1e9, Math.hypot(tc.x - car.x, tc.y - car.y));
    if (tc.ahead && tc.s < sP - 40) { tc.ahead = false; STATS.passes++; if ((tc.minD || 1e9) < (tc.W + CAR_W) / 2 + 22 && !tc.touch) scoreNearMiss(); tc.minD = 1e9; }
    const r = roadAt(tc.s), hw = r.hw, i0 = r.i, lane = laneLat(tc, hw);
    if (r.dirt > 0.5 && tc.v > 70 && !LAB.on) {           // a dust trail on the dirt
      tc.dustAcc = (tc.dustAcc || 0) + dt * (isBike(tc.kind) ? 6 : 9) * Math.min(1, tc.v / 200);
      while (tc.dustAcc >= 1) { tc.dustAcc -= 1; emitDust(tc.x - Math.sin(tc.a) * tc.L * 0.5, tc.y + Math.cos(tc.a) * tc.L * 0.5, 0.45); }
    }
    // the speed it wants: its own pace, slower for the bends ahead, crawling in a lot
    let v0 = tc.cruise;
    for (let j = 2, n = Math.min(64, 8 + ((tc.v * tc.v / (2 * TRAF.B)) / DS) | 0); j <= n; j += 2) {
      const k = P[clamp(i0 + tc.dir * j, road.trimmed || 0, road.fin - 1)].k || 0;
      if (k < 2e-4) continue;
      const v2 = TRAF.aLat / k + 2 * TRAF.B * 0.6 * Math.max(0, j * DS - 12);
      if (v2 < v0 * v0) v0 = Math.sqrt(v2);
    }
    for (const pd of road.pads) {                 // through a lot it crawls (easing off on the way in, not braking hard at the edge)
      const u = (pd.s - tc.s) * tc.dir;
      if (u < -pd.hl || u > pd.hl + 600) continue;
      v0 = Math.min(v0, Math.sqrt((TRAF.lot + 40) ** 2 + 160 * Math.max(0, u - pd.hl - 10)));
    }
    let acc = 1e9;
    const brakeFor = (gap, dv) => { const a = idm(tc.v, v0, gap, dv); if (a < acc) acc = a; };
    // lots on the way: sometimes pull in and park for a while ("from lot to lot")
    if (tc.state === 'drive') {
      for (const pd of road.pads) {
        const d = (pd.s - tc.s) * tc.dir;
        if (d < pd.hl || d > 700 || tc.decided === pd) continue;
        tc.decided = pd;
        if (pd !== donut && rand() < TRAF.park) { const sp = freeSpot(pd, tc.dir, tc.dir); if (sp) { tc.pad = pd; tc.spot = sp; sp.car = tc; tc.state = 'toPark'; } }
      }
    }
    if (tc.state === 'toPark') {                     // indicate, swing out of the lane and stop in the space
      const sS = tc.pad.s + tc.spot.u, d = (sS - tc.s) * tc.dir, lat1 = spotLat(tc.pad, tc.spot);
      if (d < 210 && tc.goal !== lat1) steerTo(tc, lat1, Math.max(60, d - 15));
      tc.blink = d < 360 ? Math.sign(lat1 - tc.lat) * tc.dir : 0;
      v0 = Math.min(v0, Math.sqrt(TRAF.lot * TRAF.lot + 160 * Math.max(0, d - 230)));
      const stopV = Math.sqrt(120 * Math.max(0, d - 3));   // brakes evenly to a stop in the bay, rather than creeping the last bit
      v0 = Math.min(v0, stopV + 2); if (tc.v > stopV) acc = Math.min(acc, (stopV - tc.v) * 4);
      if (d < 3 || (d < 18 && tc.v < 3)) { tc.state = 'parked'; tc.v = 0; tc.blink = 0; tc.t = TRAF.stay[0] + rand() * (TRAF.stay[1] - TRAF.stay[0]); }
    }
    if (tc.state === 'parked') {
      tc.v = 0; acc = 0; tc.t -= dt;
      if (tc.t < 1.8 && tc.t > 0) tc.blink = Math.sign(lane - tc.lat) * tc.dir;   // indicator on before pulling out
      if (tc.t <= 0 && tc.pad !== donut) {          // pull out only when nobody is coming
        let clear = true;
        const dP = (sP - tc.s) * tc.dir, reach = Math.max(500, Math.abs(ps.vs) * 3.2);
        if (Math.abs(dP) < reach && (dP < 0 ? ps.vs * tc.dir > 20 : ps.vs * tc.dir < -20)) clear = false;
        for (const o of TRAF.cars) if (o !== tc && o.live && o.dir === tc.dir && o.state !== 'parked') { const d = (o.s - tc.s) * tc.dir; if (d < 40 && d > -280) clear = false; }
        if (tc.spot) for (const sp of padSpots(tc.pad)) if (sp.car && sp.car !== tc && sp.side === tc.spot.side && (sp.u - tc.spot.u) * tc.dir > 0) clear = false;   // one parked in front of it goes first
        for (const o of COP.cars) if (!o.dark && !o.quit && o.state !== 'parked' && Math.abs(o.s - tc.s) < 700) clear = false;   // not into a chase going by
        if (clear) { tc.state = 'leave'; tc.blink = Math.sign(lane - tc.lat) * tc.dir; steerTo(tc, lane, 150); }
        else tc.t = 0.3;
      }
    }
    if (tc.state === 'leave') {
      v0 = Math.min(v0, TRAF.lot);
      if (Math.abs(tc.lat - lane) < 5) { tc.state = 'drive'; tc.blink = 0; if (tc.spot) tc.spot.car = null; tc.spot = null; tc.pad = null; }
    }
    // you are spinning donuts in a lot it is coming to: wait at its edge (and flash the lights now and then)
    if (donut && tc.state !== 'parked') {
      const d = (donut.s - tc.s) * tc.dir, stop = d - (donut.hl + 40);
      if (stop > -10 && d < 900) {
        brakeFor(Math.max(0, stop), tc.v);
        if (stop < 120 && tc.v < 5) { tc.cheer -= dt; if (tc.cheer < 0) { tc.flash = 0.5; tc.cheer = 2 + rand() * 3; } }
      }
    }
    if (tc.state !== 'parked') {
      // whatever is in front in its path: the next car (a police car too), or you
      for (const o of COP.cars.length ? TRAF.cars.concat(COP.cars) : TRAF.cars) {
        if (o === tc || !o.live || o.state === 'parked') continue;
        let d = (o.s - tc.s) * tc.dir;
        if (d <= 0 || d > 400) continue;
        const w = (o.W + tc.W) / 2 + 3, now = Math.abs(o.lat - tc.lat) <= w;
        if (o.dir !== tc.dir && d > 70) {             // one coming the other way: by where both are heading (pulled over, it gets by)
          if (!(now && d < 150) && Math.abs((o.latT === undefined ? o.lat : o.latT) - tc.latT) > w) continue;
        } else if (!now) continue;
        d *= clamp(1 - tc.lat * roadAt((o.s + tc.s) / 2).ks, 0.45, 1.6);
        brakeFor(d - (o.L + tc.L) / 2, o.dir === tc.dir ? tc.v - o.v : tc.v + o.v);
      }
      const rel = (sP - tc.s) * tc.dir * clamp(1 - tc.lat * roadAt((sP + tc.s) / 2).ks, 0.45, 1.6);   // + = you are ahead of it
      const inPath = Math.abs(ps.lat - tc.lat) < tc.W / 2 + hp + 4;
      if (rel > -tc.L / 2 && rel < 120 && tc.v < 5 && inPath) tc.blockT += dt; else tc.blockT = Math.max(0, tc.blockT - dt);
      if (rel > -tc.L / 2 && rel < 500 && inPath && tc.blockT < 2.5) brakeFor(rel - tc.L / 2 - haP, tc.v - ps.vs * tc.dir);
      // you coming through: move over to the edge of the lane, and flash the lights if you are coming at it
      const vRel = ps.vs * tc.dir - tc.v;
      const tMeet = rel > 0 ? (vRel < -5 ? rel / -vRel : 9) : (vRel > 5 ? -rel / vRel : 9);
      let goal = tc.state === 'drive' ? lane : tc.goal;
      if ((tMeet < 1.8 || Math.abs(rel) < 90) && tc.state === 'drive') {
        goal = tc.dir * Math.max(Math.abs(lane), hw - tc.W / 2 - 4);
        v0 = Math.min(v0, tc.cruise * 0.8);
        if (rel > 0 && tMeet < 1.5 && inPath && tc.flashCool <= 0) { tc.flash = 0.45; tc.flashCool = 3; }
      }
      // a police car with its lights going, coming at it or up behind it: indicate, over to the edge of the lane, slow
      // down and let it by
      if (tc.state === 'drive' && COP.chase) {
        let yd = 1e9;
        for (const o of COP.cars) {
          if (o.dark || o.quit || (o.state !== 'chase' && o.state !== 'oncoming')) continue;
          const d = (o.s - tc.s) * tc.dir, head = o.dir !== tc.dir;   // + : ahead of it
          if (head ? d > -30 && d < 560 : d < 30 && d > -460 && !((sP - o.s) * (sP - tc.s) < 0)) yd = Math.min(yd, Math.abs(d) * (head ? 1 : 1.25));   // (from behind: not while you are between them)
        }
        if (yd < 1e9) { goal = tc.dir * Math.max(Math.abs(lane), hw - tc.W / 2 - 4); v0 = Math.min(v0, tc.cruise * (yd < 280 ? 0.6 : 0.85)); tc.yieldT = 0.8; }
      }
      if (tc.state === 'drive') { tc.yieldT = Math.max(0, (tc.yieldT || 0) - dt); tc.blink = tc.yieldT > 0 && tc.v > 8 ? 1 : 0; }
      if (tc.blockT > 2.5) goal = clamp(tc.lat + (tc.lat >= ps.lat ? 45 : -45), -(hw + 14), hw + 14);   // you are not moving off: go round
      if (tc.state === 'drive' && Math.abs(goal - tc.goal) > 3) steerTo(tc, goal, 50 + tc.v * 0.9);
      brakeFor(1e9, 0);
    }
    if (tc.hitT > 0) { tc.hitT -= dt; acc = Math.min(acc, -TRAF.hard); }      // knocked: stand on the brakes
    if (tc.hazard > 0) tc.hazard -= dt;
    if (tc.flash > 0) tc.flash -= dt;
    if (tc.flashCool > 0) tc.flashCool -= dt;
    // throttle / brake
    if (acc > 1e8) acc = 0;
    acc = clamp(acc, -TRAF.hard, TRAF.A);
    tc.v = Math.max(0, tc.v + acc * dt);
    tc.brake += ((acc < -20 || (tc.v < 3 && tc.state !== 'parked') ? 1 : 0) - tc.brake) * Math.min(1, dt * 10);
    // steering: aim at a point on its path a little way ahead (further at speed) and turn the wheels toward it
    const Ld = clamp(20 + 0.55 * tc.v, 26, 110), st = tc.s + tc.dir * Ld, lt = pathLat(tc, st), rt = roadAt(st);
    const dx = rt.x + rt.nx * lt - tc.x, dy = rt.y + rt.ny * lt - tc.y, dist = Math.hypot(dx, dy) || 1;
    const alpha = wrapAngle(Math.atan2(dx, -dy) - tc.a);
    const want = clamp(Math.atan(2 * tc.wb * Math.sin(alpha) / dist), -0.62, 0.62);
    tc.steer += clamp(want - tc.steer, -2.2 * dt, 2.2 * dt);
    // roll along on its wheels, plus any sideways slide from a knock (that dies away as the tyres bite)
    tc.a += (tc.v * Math.tan(tc.steer) / tc.wb + tc.yawV) * dt;
    tc.yawV *= Math.exp(-3 * dt);
    tc.x += (Math.sin(tc.a) * tc.v + tc.sx) * dt; tc.y += (-Math.cos(tc.a) * tc.v + tc.sy) * dt;
    const kk = Math.exp(-4 * dt); tc.sx *= kk; tc.sy *= kk;
    trafficRoadPos(tc);
    tc.latT = pathLat(tc, tc.s + tc.dir * 40);
    if (tc.trans && ((tc.s - tc.trans.s0) * tc.dir) > tc.trans.len + 20) { tc.lat0 = 0; tc.trans = null; }
  }
}
// bumping into traffic: both cars are two circles (front and back half); they push apart and trade speed,
// and the car you hit gets knocked sideways and turned, then gathers itself with its hazards on
function collideTraffic() {
  const fx = Math.sin(car.a), fy = -Math.cos(car.a), pr = CAR_W / 2, po = CAR_L / 2 - pr;
  for (const list of [TRAF.cars, COP.cars]) for (const tc of list) {
    if (!tc.live) continue;
    const ddx = tc.x - car.x, ddy = tc.y - car.y;
    if (ddx * ddx + ddy * ddy > 8100) { tc.touch = 0; continue; }
    const tr = tc.W / 2, to = tc.L / 2 - tr, gx = Math.sin(tc.a), gy = -Math.cos(tc.a);
    let pen = 0, nx = 0, ny = 0, cx = 0, cy = 0;
    for (let ia = -1; ia <= 1; ia += 2) for (let ib = -1; ib <= 1; ib += 2) {
      const px = car.x + fx * po * ia, py = car.y + fy * po * ia, qx = tc.x + gx * to * ib, qy = tc.y + gy * to * ib;
      const dx = px - qx, dy = py - qy, d = Math.hypot(dx, dy), p = pr + tr - d;
      if (p > pen) { pen = p; nx = d > 1e-6 ? dx / d : 1; ny = d > 1e-6 ? dy / d : 0; cx = qx + nx * tr; cy = qy + ny * tr; }
    }
    if (pen <= 0) { tc.touch = 0; continue; }
    car.x += nx * pen * 0.6; car.y += ny * pen * 0.6;
    tc.x -= nx * pen * 0.4; tc.y -= ny * pen * 0.4;
    const tvx = gx * tc.v + tc.sx, tvy = gy * tc.v + tc.sy;
    const vn = (car.vx - tvx) * nx + (car.vy - tvy) * ny;
    if (vn < 0) {
      const j = -1.25 * vn / 2;
      car.vx += j * nx; car.vy += j * ny;
      const ix = -j * nx, iy = -j * ny, along = ix * gx + iy * gy;
      tc.v = Math.max(0, tc.v + along); tc.sx += ix - along * gx; tc.sy += iy - along * gy;
      const arm = (cx - tc.x) * iy - (cy - tc.y) * ix;               // a knock off centre turns it
      tc.yawV += clamp(arm / 900, -1.6, 1.6);
      tc.hitT = Math.max(tc.hitT, 1.3); tc.hazard = 6;
      if (!tc.touch) { onCarHit(cx, cy, -vn, nx, ny); if (tc.cop) copHit(); }   // hitting the police: more wanted, and nearer busted
    }
    tc.touch = 1;
    trafficRoadPos(tc);
  }
}
// ---- the traffic and the police are solid to each other
// Two cars that overlap (however it came about: a knock from you, a car pulling out of a lot, a police car cutting
// in) are pushed apart along the shortest way out (boxes the size of their pictures: separating axes) and trade speed
// like a real bump. A parked car is heavy (handbrake on), a police car a bit heavier than the traffic.
const SOLID = [], SOLID_HIT = { n: 0, big: 0 };
const carIM = c => c.state === 'parked' ? 0.15 : c.cop ? 0.75 : 1;          // 1 / mass
function collideCars() {
  SOLID.length = 0;
  for (const c of TRAF.cars) if (c.live) SOLID.push(c);
  for (const c of COP.cars) SOLID.push(c);
  const n = SOLID.length;
  if (n < 2) return;
  for (let it = 0; it < 3; it++) {
    let any = false;
    for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) {
      const A = SOLID[i], B = SOLID[j], dx = B.x - A.x, dy = B.y - A.y, rr = (A.L + B.L) / 2 + 2;
      if (dx * dx + dy * dy < rr * rr && boxHit(A, B, dx, dy)) any = true;
    }
    if (!any) break;
  }
}
function boxHit(A, B, dx, dy) {
  const afx = Math.sin(A.a), afy = -Math.cos(A.a), bfx = Math.sin(B.a), bfy = -Math.cos(B.a);
  const ahl = A.L / 2, ahw = A.W / 2, bhl = B.L / 2, bhw = B.W / 2;
  let best = 1e9, nx = 0, ny = 0, own = 0;
  for (let k = 0; k < 4; k++) {                    // the axes: each box's length and width
    const ux = k === 0 ? afx : k === 1 ? -afy : k === 2 ? bfx : -bfy, uy = k === 0 ? afy : k === 1 ? afx : k === 2 ? bfy : bfx;
    const ra = ahl * Math.abs(afx * ux + afy * uy) + ahw * Math.abs(afx * uy - afy * ux);
    const rb = bhl * Math.abs(bfx * ux + bfy * uy) + bhw * Math.abs(bfx * uy - bfy * ux);
    const d = dx * ux + dy * uy, o = ra + rb - Math.abs(d);
    if (o <= 0) return false;                      // a gap this way: not touching
    if (o < best) { best = o; own = k; nx = d < 0 ? -ux : ux; ny = d < 0 ? -uy : uy; }   // (pointing from A to B)
  }
  // where they touch: the corner of the one that pokes deepest into the other
  const P = own < 2 ? B : A, pfx = own < 2 ? bfx : afx, pfy = own < 2 ? bfy : afy, phl = P.L / 2, phw = P.W / 2;
  let cx = P.x, cy = P.y, m = own < 2 ? 1e9 : -1e9;
  for (let s1 = -1; s1 <= 1; s1 += 2) for (let s2 = -1; s2 <= 1; s2 += 2) {
    const vx = P.x + pfx * phl * s1 - pfy * phw * s2, vy = P.y + pfy * phl * s1 + pfx * phw * s2, pr = vx * nx + vy * ny;
    if (own < 2 ? pr < m : pr > m) { m = pr; cx = vx; cy = vy; }
  }
  const ia = carIM(A), ib = carIM(B), sum = ia + ib, k = (best + 0.5) / sum;
  A.x -= nx * k * ia; A.y -= ny * k * ia; B.x += nx * k * ib; B.y += ny * k * ib;
  const vn = (bfx * B.v + B.sx - afx * A.v - A.sx) * nx + (bfy * B.v + B.sy - afy * A.v - A.sy) * ny;
  if (vn < 0) {                                    // closing: a bump
    const J = -1.25 * vn / sum;
    carKick(A, -J * ia * nx, -J * ia * ny, cx, cy, afx, afy);
    carKick(B, J * ib * nx, J * ib * ny, cx, cy, bfx, bfy);
    if (-vn > 40) {
      SOLID_HIT.n++;
      for (const c of [A, B]) if (!c.cop) { c.hitT = Math.max(c.hitT, -vn > 100 ? 1.1 : 0.6); c.hazard = 5; }
      if (-vn > 100) {
        SOLID_HIT.big++;
        if (!offScreen(cx, cy)) for (let q = 0, nq = clamp((-vn / 25) | 0, 3, 10); q < nq; q++) {
          const sg = rand() < 0.5 ? -1 : 1, sp = 90 + rand() * 200;
          emitSpark(cx, cy, (-ny * sg * (0.6 + rand()) + nx * (rand() - 0.5)) * sp, (nx * sg * (0.6 + rand()) + ny * (rand() - 0.5)) * sp, rand() < 0.4);
        }
      }
    }
  }
  trafficRoadPos(A); trafficRoadPos(B);
  return true;
}
// a bump changes its speed: along it (it slows, or gets shoved on), and across it (it slides), and off centre it turns
function carKick(c, ix, iy, cx, cy, fx, fy) {
  const vx = fx * c.v + c.sx + ix, vy = fy * c.v + c.sy + iy, va = Math.max(0, vx * fx + vy * fy);
  c.v = va; c.sx = vx - fx * va; c.sy = vy - fy * va;
  c.yawV += clamp(((cx - c.x) * iy - (cy - c.y) * ix) / 1500, -1.1, 1.1);
}
function onCarHit(x, y, imp, nx, ny) {
  if (imp < 25) return;
  STATS.carHits++; if (imp > 110) STATS.carBig++;
  scoreCrash();
  if (TEST.trace) TRACE.push(['car', +x.toFixed(1), +y.toFixed(1), Math.round(imp)]);
  cam.shake = Math.min(1, cam.shake + clamp(imp / 380, 0.1, 0.7));
  car.w += (rand() < 0.5 ? -1 : 1) * imp * 0.005;
  const n = clamp((imp / 12) | 0, 4, 24), tx = -ny, ty = nx;
  for (let k = 0; k < n; k++) {
    const sgn = rand() < 0.5 ? -1 : 1, sp = 120 + rand() * 260;
    emitSpark(x, y, (tx * sgn * (0.6 + rand()) + nx * (0.2 + rand() * 0.8)) * sp, (ty * sgn * (0.6 + rand()) + ny * (0.2 + rand() * 0.8)) * sp, rand() < 0.4);
  }
}
// The self-driving and traffic, by the rules of a two-lane road: a car coming the other way is passed with it
// on your left, a car going your way is overtaken on its left, a standing car on whichever side has room. For
// the first car it will meet it finds the room left between all the cars it will be beside at the same time,
// lines up in it early, holds a smaller drift angle while going past, and slows down when it cannot get across
// in time. An overtake that would put it between two cars (one coming) is not started: it follows instead.
const DODGE = { on: false, lo: -1e9, hi: 1e9, tIn: 9, vCap: 1e9, slipK: 1, follow: null };
const AVOID = { horizon: 2.4, range: 2300, margin: 11, aLat: 220, slipMin: 0.45, slipT: 1.4, near: 0.7, stick: 25, follow: 50, overlap: 1.2, minW: 4, aBrake: 150 };
// the fastest it can go now and still slow to the car in front's speed (or stop, if that one is braking or
// pulling in to park) with room to spare
function followCap(e) {
  const D = e.ds - e.half - AVOID.follow, lead = (e.tc.brake > 0.4 || e.tc.state === 'toPark' || e.tc.state === 'parked') ? 0 : Math.max(0, e.vt);
  return D < 0 ? Math.max(0, lead + D * 1.5) : Math.sqrt(lead * lead + 2 * AVOID.aBrake * D);
}
function trafficPlan(auto) {
  DODGE.on = false; DODGE.vCap = 1e9; DODGE.slipK = 1; DODGE.tIn = 9; DODGE.lo = -1e9; DODGE.hi = 1e9; DODGE.follow = null;
  if (!auto || (!TRAF.cars.length && !COP.cars.length)) { AI.calmT = 0; return; }
  const ps = playerRoad(), haP = halfAlong(ps.ang), enc = [];
  AI.calmT = 0;
  for (const tc of TRAF.cars) if (tc.live && tc.s - ps.s > -150 && tc.s - ps.s < 1200) { AI.calmT = 1; break; }
  for (const tc of COP.cars.length ? TRAF.cars.concat(COP.cars.filter(c => c.s > ps.s + 10)) : TRAF.cars) {
    if (!tc.live) continue;
    if (tc.s - ps.s > AVOID.range) continue;
    const ds = laneDist(ps.s, tc.s, (tc.lat + ps.lat) / 2);
    const vt = tc.dir * tc.v, vc = ps.vs - vt, half = haP + tc.L / 2 + 6;
    let tIn, tOut;
    if (ds > half) { if (vc < 4) { tIn = tOut = 99; } else { tIn = (ds - half) / vc; tOut = (ds + half) / vc; } }   // 99: not catching it up
    else if (ds > -half) { tIn = 0; tOut = vc > 4 ? (ds + half) / vc : 9; }
    else { tc.side = 0; continue; }
    enc.push({ tc, tIn, tOut, ds, half, vt, kind: vt > 15 ? 1 : vt < -15 ? -1 : 0 });
  }
  let e0 = null;
  for (const e of enc) if (e.tIn <= AVOID.horizon && (!e0 || e.tIn < e0.tIn)) e0 = e;
  // whatever else happens: never run into the back of (or head on into) a car in the strip of road it is on now
  { const hpNow = halfAcross(ps.ang);
    for (const e of enc) if (e.ds > 0 && e.kind >= 0 && Math.abs(ps.lat - e.tc.lat) < e.tc.W / 2 + hpNow + 2) { DODGE.on = true; DODGE.vCap = Math.min(DODGE.vCap, followCap(e)); } }
  if (!e0) return;
  const slipK = AVOID.slipMin + (1 - AVOID.slipMin) * clamp(e0.tIn / AVOID.slipT, 0, 1);
  const ang = Math.min(1.25, Math.max(e0.tIn < 0.5 ? ps.ang : ps.ang * 0.6, Math.abs(TGT.slip) * slipK));
  const hp = halfAcross(ang), m = AVOID.margin;
  const q = roadAt(e0.tc.s), lo0 = -(q.wl - CAR_R - PCTL.margin), hi0 = q.wr - CAR_R - PCTL.margin;
  const goal = AI.latT ? AI.latT : (AI.latOff || 0), lat = ps.lat;
  let set = enc.filter(e => e.tIn <= e0.tOut + AVOID.overlap), pick = null, tFirst = e0.tIn;
  for (let round = 0; round < 3 && set.length; round++) {
    // the room it can be in: right of every car coming, left of every car going its way, round standing ones
    let lo = lo0, hi = hi0; const stand = [];
    for (const e of set) {
      const a = Math.min(e.tc.lat, e.tc.latT) - e.tc.W / 2 - hp - m, b = Math.max(e.tc.lat, e.tc.latT) + e.tc.W / 2 + hp + m;
      if (e.kind < 0) lo = Math.max(lo, b); else if (e.kind > 0) hi = Math.min(hi, a); else stand.push([a, b, e]);
    }
    const gaps = [];
    if (hi - lo > AVOID.minW) {
      stand.sort((u, v) => u[0] - v[0]);
      let cur = lo;
      for (const [a, b] of stand) { if (a > cur) gaps.push([cur, Math.min(a, hi)]); cur = Math.max(cur, b); }
      if (cur < hi) gaps.push([cur, hi]);
    }
    tFirst = Math.min(...set.map(e => e.tIn));
    let bc = 1e18;
    for (const g of gaps) {
      if (g[1] - g[0] < AVOID.minW) continue;
      const cl = clamp(lat, g[0], g[1]), cg = clamp(goal, g[0], g[1]);
      let c = Math.abs(cl - lat) + 0.4 * Math.abs(cg - goal) - 0.5 * Math.min(g[1] - g[0], 40);
      for (const [a, b, e] of stand) if (e.tc.side && ((g[0] + g[1]) / 2 < e.tc.lat ? -1 : 1) === e.tc.side) c -= AVOID.stick;
      const tNeed = Math.sqrt(2 * Math.abs(cl - lat) / AVOID.aLat);
      if (tNeed > tFirst) c += 150 * (tNeed - tFirst);
      if (c < bc) { bc = c; pick = g; }
    }
    if (pick) break;
    // no room to get past all of them: stay behind the nearest car going its way, and plan the rest without it
    const same = set.filter(e => e.kind > 0).sort((u, v) => u.ds - v.ds)[0];
    if (!same || DODGE.follow) break;
    DODGE.follow = same;
    set = set.filter(e => e !== same && (e.kind < 0 || e.ds < same.ds));
    if (!set.length) { pick = [lo0, hi0]; tFirst = 9; }
  }
  DODGE.on = true; DODGE.slipK = slipK;
  if (DODGE.follow) DODGE.vCap = Math.min(DODGE.vCap, followCap(DODGE.follow));
  if (pick) {
    DODGE.lo = pick[0]; DODGE.hi = pick[1]; DODGE.tIn = tFirst;
    for (const e of set) if (e.kind === 0) e.tc.side = (pick[0] + pick[1]) / 2 < e.tc.lat ? -1 : 1;
    const need = lat < pick[0] ? pick[0] - lat : lat > pick[1] ? lat - pick[1] : 0;
    if (need > 1 && set.length) {                    // too far across to make it in time: give itself more time
      const e1 = set.reduce((u, v) => (v.tIn < u.tIn ? v : u));
      const tNeed = Math.sqrt(2 * need / AVOID.aLat) + 0.1, D = Math.max(0, e1.ds - e1.half);
      if (tNeed > e1.tIn) DODGE.vCap = Math.min(DODGE.vCap, Math.max(40, e1.vt + D / tNeed));
    }
  } else {
    // nothing fits: stop short of the first car in the way, keeping right of anything coming the other way
    const first = set.filter(e => e.kind >= 0).sort((u, v) => u.ds - v.ds)[0] || e0;
    DODGE.vCap = Math.min(DODGE.vCap, followCap(first));
    let lo = lo0; for (const e of set) if (e.kind < 0) lo = Math.max(lo, Math.max(e.tc.lat, e.tc.latT) + e.tc.W / 2 + hp + m);
    DODGE.lo = DODGE.hi = Math.min(lo, hi0); DODGE.tIn = tFirst;
  }
  if (DODGE.vCap < ps.vs - 30) DODGE.slipK = Math.min(DODGE.slipK, DODGE.vCap < ps.vs - 60 ? 0.2 : 0.45);   // braking: straighten up first
}
function drawTraffic(k0) {
  if (!TRAFFIC_ART) return;
  const blinkOn = (T * 1.5) % 1 < 0.55;
  for (const tc of TRAF.cars) if (tc.live) drawTrafficCar(tc, k0, blinkOn);
}
function drawTrafficCar(tc, k0, blinkOn) {
  {
    const sx = LCX + (tc.x - LCAMX) * k0, sy = LCY + (tc.y - LCAMY) * k0, R = (tc.L + 200) * k0;   // the beams reach ahead
    if (sx < -R || sy < -R || sx > SW + R || sy > SH + R) return;
    const A = TRAFFIC_ART[tc.kind], L = tc.L, Wd = A.w, on = tc.state !== 'parked', off = OFF_KINDS.includes(tc.kind), bike = isBike(tc.kind);
    const c = Math.cos(tc.a) * k0, s = Math.sin(tc.a) * k0;
    const at = (x, y) => ctx.setTransform(c, s, -s, c, LCX + (x - LCAMX) * k0, LCY + (y - LCAMY) * k0);
    at(tc.x + 2.5, tc.y + 3.5); ctx.globalAlpha = 0.5;
    ctx.drawImage(A.sh, -Wd * A.kx / 2, -L * A.ky / 2, Wd * A.kx, L * A.ky);
    at(tc.x, tc.y);
    if (on) {                                   // headlights on the road (a flash: high beams for a moment)
      const fl = tc.flash > 0 && (tc.flash * 7) % 1 < 0.55;
      ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = fl ? 0.85 : 0.4;
      if (bike) ctx.drawImage(BEAM, -26, -L / 2 - 118, 52, 130); else if (fl) ctx.drawImage(BEAM, -54, -L / 2 - 200, 108, 222); else ctx.drawImage(BEAM, -40, -L / 2 - 140, 80, 156);
      ctx.globalCompositeOperation = 'source-over';
    }
    ctx.globalAlpha = 1;
    // the front wheels, turned the way it is steering (they peek out at the sides)
    ctx.fillStyle = '#121114';
    const tw = 4.6, tl = 10, wx = Wd / 2 - 3.2, wy = -tc.wb / 2, cs = Math.cos(tc.steer), sn = Math.sin(tc.steer);
    if (!off) for (const sd of [-1, 1]) { at(tc.x, tc.y); ctx.transform(cs, sn, -sn, cs, sd * wx, wy); ctx.fillRect(-tw / 2, -tl / 2, tw, tl); }
    at(tc.x, tc.y);
    const px = L * k0; let mi = 0;
    for (let i = 0; i < A.mips.length; i++) if (A.mips[i].height >= px) mi = i;
    ctx.drawImage(A.dark[mi], -Wd / 2, -L / 2, Wd, L);
    const lit = lampLight(tc.x, tc.y);
    if (lit > 0.02) { ctx.globalAlpha = lit; ctx.drawImage(A.lit[mi], -Wd / 2, -L / 2, Wd, L); }
    ctx.globalCompositeOperation = 'lighter';
    if (on) { ctx.globalAlpha = 0.75; if (bike) ctx.drawImage(GLOW, -5, -L / 2 - 3, 10, 10); else { ctx.drawImage(GLOW, -Wd / 2 + 1, -L / 2 - 3, 10, 10); ctx.drawImage(GLOW, Wd / 2 - 11, -L / 2 - 3, 10, 10); } }
    ctx.globalAlpha = on ? 0.45 + 0.55 * tc.brake : 0.12;             // brake lights
    if (bike) ctx.drawImage(TAIL, -5, L / 2 - 7, 10, 10); else { ctx.drawImage(TAIL, -Wd / 2, L / 2 - 9, 12, 12); ctx.drawImage(TAIL, Wd / 2 - 12, L / 2 - 9, 12, 12); }
    if (blinkOn && !bike && (tc.blink || tc.hazard > 0)) {             // indicators / hazard lights
      ctx.globalAlpha = 0.95;
      for (const sd of tc.hazard > 0 ? [-1, 1] : [tc.blink]) {
        const ix = sd > 0 ? Wd / 2 - 8 : -Wd / 2 - 2;
        ctx.drawImage(AMBER, ix, -L / 2 - 1, 10, 10); ctx.drawImage(AMBER, ix, L / 2 - 9, 10, 10);
      }
    }
    ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  }
}

// ---------------------------------------------------------------- the feel: score, combo, popups, little effects
// The drift score builds while the car slides: angle × speed, times the combo. Every link (the slide swapping
// sides) and every near miss with traffic adds to the combo. When the slide ends the chain is banked;
// a hit on a wall or a car loses it.
const SCORE = { total: 0, chain: 0, combo: 1, idle: 0, lastDir: 0, pulse: 0, shown: 0, pops: [], odo: 0, odoPulse: 0, fly: null, lost: null, liveT: 0 };
const fmtN = v => Math.round(v).toLocaleString('en-US');
function pop(text, kind, big) {           // kind: good, warn or bad
  if (SCORE.pops.length > 6) SCORE.pops.shift();
  SCORE.pops.push({ text, kind, big: !!big, t: 0, x: (rand() - 0.5) * 0.12 });
}
// ================================================================ the HUD: the night pass in sumi ink and the vermilion
// of the torii. Figures in paper white on strokes of ink, with a stroke of vermilion under each (black ink alone would
// vanish on the dark road); the combo pressed in at the end of the drift as a seal; the stars stamped on; a verdict a
// seal slammed down. The cash at the top, the drift you're in under it, the five stars top right with the meter under
// them (vermilion running out to the left: nearer busted; gold to the right: nearer away) and what's going on; the
// verdict and the stage banners in the middle. The strokes are painted once into little canvases and kept.
// Fonts, SIL Open Font License 1.1 (licences in assets/hud_fonts_OFL.txt): Dela Gothic One (Copyright 2020 The Dela
// Gothic Project Authors) for the words and figures; Yuji Boku (Copyright 2021 The Yuji Project Authors), cut down to
// the few kanji used here, for the seals.
const HUDF = { dela: "HudDela, 'Arial Black', sans-serif", yuji: "HudYuji, 'Yu Mincho', 'Hiragino Mincho ProN', serif" };
if (typeof FontFace !== 'undefined' && typeof document !== 'undefined' && document.fonts)
  for (const [fam, file] of [['HudDela', 'dela'], ['HudYuji', 'yuji']])
    try { new FontFace(fam, 'url(assets/hud_' + file + '.woff2)').load().then(f => document.fonts.add(f), () => {}); } catch (e) { /* the fallbacks will do */ }
const HUDL = { tot: 56, hero: 104, pop: 148, star: 22, bar: 49, stat: 66, verd: 206 };     // where things sit (u from the top)
const INK = { ink: '#120e0c', paper: '#f6f0e3', shu: '#e5432f', gold: '#ecc35f', good: '#ecc35f', warn: '#ffb46a', bad: '#ff8a76' };
const STAGE_KANJI = ['峠', '泥', '桜'];          // the pass, mud, cherry blossom
const backOut = (t, k = 2.2) => { t = clamp(t, 0, 1) - 1; return 1 + (k + 1) * t * t * t + k * t * t; };
const slapS = (t, from, dur, k) => t >= dur ? 1 : t <= 0 ? from : from + (1 - from) * backOut(t / dur, k);   // comes down big, lands with a little squash
function rotT(x, y, r, s) { const c = Math.cos(r) * s, n = Math.sin(r) * s; ctx.setTransform(c, n, -n, c, x, y); }
function rrectOn(g, x, y, w, h, r) {
  r = Math.max(0, Math.min(r, w / 2, h / 2)); g.beginPath(); g.moveTo(x + r, y);
  g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath();
}
function starPts(R, k) { const p = []; for (let i = 0; i < 10; i++) { const an = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? R * k : R; p.push([Math.cos(an) * r, Math.sin(an) * r]); } return p; }
function polyPath(p) { const P = new Path2D(); p.forEach(([x, y], i) => i ? P.lineTo(x, y) : P.moveTo(x, y)); P.closePath(); return P; }
const hexRGB = h => { const n = parseInt(h.slice(1), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; };
function mixC(a, b, t) { const A = hexRGB(a), B = hexRGB(b), q = clamp(t, 0, 1); return 'rgb(' + Math.round(A[0] + (B[0] - A[0]) * q) + ',' + Math.round(A[1] + (B[1] - A[1]) * q) + ',' + Math.round(A[2] + (B[2] - A[2]) * q) + ')'; }
function seeded(seed) { let a = seed | 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const copMsg = () => COP.bust > 0.45 ? ['Pull over!', 'bust'] : !COP.seen ? ['Police on the way', 'warn'] : COP.sightNow ? ['They can see you', 'seen'] : ['Losing them…', 'esc'];
const verdictY = () => (DIRT.toastT > 0 || LAB.newsT > 0 ? HUDL.verd + 74 : HUDL.verd) * PX;
// ---- the ink: brush strokes, seals and stamped stars, each painted once (for its size, colour and the screen's scale)
const INKC = new Map();
function inkMemo(key, make) { let c = INKC.get(key); if (!c) { if (INKC.size > 80) INKC.clear(); c = make(); INKC.set(key, c); } return c; }
function inkCanvas(w, h) { const c = document.createElement('canvas'); c.width = Math.max(1, Math.ceil(w)); c.height = Math.max(1, Math.ceil(h)); return c; }
// one stroke of the brush, w by h (u): pressed down at the left (the ink pools there), dragged right and lifted off, dry
// at the tail (the bristles leave hairline gaps), a few spatters where it came down (clean: none)
function inkStroke(w, h, seed, col, clean) {
  return inkMemo('s' + w + ',' + h + ',' + seed + ',' + col + ',' + PX + (clean ? 'c' : ''), () => {
    const u = PX, R = seeded(seed * 7919 + 17), pad = 16 * u, L = w * u, H = h * u;
    const c = inkCanvas(L + 2 * pad, H * 1.4 + 2 * pad), g = c.getContext('2d'), x0 = pad, yc = c.height / 2;
    const N = Math.max(10, Math.round(L / (1.5 * u))), top = [], bot = [];
    let jt = 0, jb = 0;
    for (let i = 0; i <= N; i++) {
      const f = i / N, th = H * (f < 0.05 ? 0.6 + 0.4 * Math.sqrt(f / 0.05) : f > 0.64 ? Math.max(0.1, 1 - 0.9 * Math.pow((f - 0.64) / 0.36, 1.3)) : 1) * (0.95 + 0.05 * Math.sin(f * 11 + seed));
      jt = jt * 0.78 + (R() - 0.5) * 1.1 * u; jb = jb * 0.78 + (R() - 0.5) * 1.1 * u;
      const ym = yc - Math.sin(f * Math.PI) * 0.05 * H + (f - 0.5) * 0.05 * H;
      top.push([x0 + f * L, ym - th / 2 + jt]); bot.push([x0 + f * L, ym + th / 2 + jb]);
    }
    g.fillStyle = col; g.beginPath(); g.moveTo(top[0][0], top[0][1]);
    for (const [x, y] of top) g.lineTo(x, y);
    for (let i = bot.length - 1; i >= 0; i--) g.lineTo(bot[i][0], bot[i][1]);
    g.closePath(); g.fill();
    g.beginPath(); g.ellipse(x0 + H * 0.16, yc, H * 0.2, H * 0.53, 0, 0, Math.PI * 2); g.fill();
    g.globalCompositeOperation = 'destination-out'; g.lineCap = 'round';
    for (let k = 0, n = Math.round(12 + h * 0.7); k < n; k++) {
      const yy = yc + (R() - 0.5) * H * 0.92, xs = x0 + L * (0.2 + 0.6 * R() * R()), xe = x0 + L * 1.02;
      g.lineWidth = (0.35 + R() * 1.2) * u; g.globalAlpha = 0.4 + 0.6 * R(); g.beginPath();
      for (let x = xs; x < xe;) { const seg = (4 + R() * 24) * u; g.moveTo(x, yy); g.lineTo(Math.min(xe, x + seg), yy + (R() - 0.5) * 0.7 * u); x += seg + (1 + R() * 8) * u * (0.3 + 3 * (x - x0) / L); }
      g.stroke();
    }
    for (let k = 0, n = Math.round(w * h * 0.04); k < n; k++) { g.globalAlpha = 0.1 + R() * 0.25; const s = (0.5 + R()) * u; g.fillRect(x0 + R() * L, yc + (R() - 0.5) * H, s, s); }
    g.globalCompositeOperation = 'source-over';
    for (let k = 0; k < (clean ? 0 : 6); k++) { g.globalAlpha = 0.6 + R() * 0.4; g.beginPath(); g.arc(x0 - R() * 9 * u, yc + (R() - 0.5) * H * 1.3, (0.5 + R() * 1.6) * u, 0, Math.PI * 2); g.fill(); }
    g.globalAlpha = 1;
    return { c, x0, yc };
  });
}
function drawStrokeOut(s, x, y, dir, a, f) {     // pressed down at x, y and dragged out right (dir 1) or left (-1), f of it painted
  if (!(a > 0.003) || !(f > 0)) return;
  ctx.setTransform(dir, 0, 0, 1, x, y); ctx.globalAlpha = Math.min(1, a);
  const w = Math.min(s.c.width, Math.max(1, Math.round(s.x0 + (s.c.width - 2 * s.x0) * Math.min(1, f)))); ctx.drawImage(s.c, 0, 0, w, s.c.height, -s.x0, -s.yc, w, s.c.height);
}
function drawStroke(s, x, y, r, a, reveal) {     // its start (left end, middle) at x, y; reveal: how much is painted yet
  if (!(a > 0.003) || reveal <= 0) return;
  rotT(x, y, r || 0, 1); ctx.globalAlpha = Math.min(1, a);
  if (reveal === undefined || reveal >= 1) { ctx.drawImage(s.c, -s.x0, -s.yc); return; }
  const w = Math.max(1, Math.round(s.c.width * reveal)); ctx.drawImage(s.c, 0, 0, w, s.c.height, -s.x0, -s.yc, w, s.c.height);
}
// a seal, S (u) square, pressed by hand: the colour a little uneven, the dark showing through in pits and nicks
function inkSeal(S, seed, col) {
  return inkMemo('k' + S + ',' + seed + ',' + col + ',' + PX, () => {
    const u = PX, R = seeded(seed * 104729 + 3), s = S * u, pad = 3 * u, c = inkCanvas(s + 2 * pad, s + 2 * pad), g = c.getContext('2d'), m = c.width / 2;
    g.fillStyle = col; g.beginPath();
    for (let i = 0; i < 72; i++) {
      const an = i / 72 * Math.PI * 2, ca = Math.cos(an), sa = Math.sin(an), r = s * 0.5 / Math.pow(Math.pow(Math.abs(ca), 5) + Math.pow(Math.abs(sa), 5), 0.2) + (R() - 0.5) * 1.1 * u;
      i ? g.lineTo(m + ca * r, m + sa * r) : g.moveTo(m + ca * r, m + sa * r);
    }
    g.closePath(); g.fill();
    g.strokeStyle = INK.paper; g.globalAlpha = 0.85; g.lineWidth = Math.max(1, 1.3 * u); rrectOn(g, pad + s * 0.1, pad + s * 0.1, s * 0.8, s * 0.8, s * 0.08); g.stroke();
    g.globalCompositeOperation = 'destination-out';
    for (let k = 0; k < S * 2.2; k++) { g.globalAlpha = 0.35 + R() * 0.65; g.beginPath(); g.arc(pad + R() * s, pad + R() * s, (0.3 + R() * 0.9) * u, 0, Math.PI * 2); g.fill(); }
    for (let k = 0; k < 10; k++) { const an = R() * Math.PI * 2; g.globalAlpha = 1; g.beginPath(); g.arc(m + Math.cos(an) * s * 0.53, m + Math.sin(an) * s * 0.53, (0.8 + R() * 2) * u, 0, Math.PI * 2); g.fill(); }
    g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1;
    return { c, h: m };
  });
}
function inkStar(R, seed, col) {          // a star stamped on, its edge a touch uneven, a few pits where the ink missed
  return inkMemo('t' + R + ',' + seed + ',' + col + ',' + PX, () => {
    const u = PX, rnd = seeded(seed * 31337 + 5), r = R * u, pad = 3 * u, c = inkCanvas(2 * (r + pad), 2 * (r + pad)), g = c.getContext('2d'), m = c.width / 2;
    const p = starPts(r, 0.48).map(([x, y]) => [m + x + (rnd() - 0.5) * 0.9 * u, m + y + (rnd() - 0.5) * 0.9 * u]);
    g.fillStyle = g.strokeStyle = col; g.lineJoin = 'round'; g.lineWidth = 1.6 * u;
    g.beginPath(); p.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.closePath(); g.fill(); g.stroke();
    g.globalCompositeOperation = 'destination-out';
    for (let k = 0; k < R * 2.5; k++) { g.globalAlpha = 0.3 + rnd() * 0.6; g.beginPath(); g.arc(m + (rnd() - 0.5) * 2 * r, m + (rnd() - 0.5) * 2 * r, (0.3 + rnd() * 0.8) * u, 0, Math.PI * 2); g.fill(); }
    g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1;
    return { c, h: m };
  });
}
function drawSeal(k, x, y, r, s, a) { if (!(a > 0.003)) return; rotT(x, y, r, s); ctx.globalAlpha = Math.min(1, a); ctx.drawImage(k.c, -k.h, -k.h); }
// ink thrown out round a seal as it comes down (t: 0 when it lands, gone at 1); n drops, d0 + dd (u) out, up to rM (u) big
function inkSpatter(x, y, seed, col, t, a, d0, dd, n, rM) {
  if (!(t >= 0 && t < 1)) return;
  const u = PX, R = seeded(seed), out = 0.75 + 0.25 * Math.min(1, t * 6);
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = col; ctx.globalAlpha = a * (1 - t);
  for (let k = 0; k < n; k++) {
    const an = R() * Math.PI * 2, d = (d0 + R() * dd) * u * out, r = (0.6 + R() * (rM - 0.6)) * u;
    ctx.beginPath(); ctx.arc(x + Math.cos(an) * d, y + Math.sin(an) * d * 0.8, r, 0, Math.PI * 2); ctx.fill();
  }
}
function inkMeasure(t, size, font) { ctx.font = Math.round(size * PX) + 'px ' + (font || HUDF.dela); return ctx.measureText(t).width / PX; }
function inkText(t, x, y, size, col, a, al, font) {
  if (!(a > 0.003)) return;
  const u = PX;
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.font = Math.round(size * u) + 'px ' + (font || HUDF.dela); ctx.textAlign = al || 'center'; ctx.textBaseline = 'middle';
  ctx.globalAlpha = Math.min(1, a) * 0.75; ctx.fillStyle = INK.ink; ctx.fillText(t, x + 0.5 * u, y + 1.6 * u);
  ctx.globalAlpha = Math.min(1, a); ctx.fillStyle = col; ctx.fillText(t, x, y);
}
function sealText(t, size, col, font) {   // on a seal (its frame is still set)
  ctx.font = Math.round(size * PX) + 'px ' + (font || HUDF.dela); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = col; ctx.fillText(t, 0, 0.5 * PX);
}
function hudReset() { ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic'; }
// ---- the score: the cash on a dab of ink at the top, the drift you're in painted on under it (its stroke goes on as
// the slide starts), the combo stamped in at its end as a seal (again on every link, gold once it tops out). Banked:
// the figures fly up into the total (gold there for a moment) and the stroke fades. A crash: the figures go vermilion,
// shake and fade. What just happened, in a word, on a dab under it all.
const HERO = { len: 0 };
const POLICE_W = (5 - 1) * 22.5 + 2 * 10.5 + 30;            // the police corner's width (u)
const policeLeft = () => SW - 16 * PX - (POLICE_W - 8) * PX;      // its left edge (with the status under it, which is never wider)
function drawScore() {
  const u = PX, cx = SW / 2, live = SCORE.chain > 1, k = SCORE.combo, lost = !live && SCORE.lost;
  const tot = fmtMoney(SCORE.odo), lw = inkMeasure('Cash', 9), nw = inkMeasure(tot, 13), bw = Math.ceil((lw + nw + 46) / 12) * 12, ty = HUDL.tot * u;
  // (on a narrow screen, moved left out of the police corner's way while that's up)
  const tcx = COP.stars > 0 ? cx + (Math.max(bw * u / 2 + 8 * u, Math.min(cx, policeLeft() - 8 * u - bw * u / 2)) - cx) * COP.showT : cx, tx0 = tcx - bw * u / 2;
  drawStroke(inkStroke(bw - 8, 9, 4, INK.shu), tx0 + 7 * u, ty + 9 * u, 0.01, 0.95);
  drawStroke(inkStroke(bw, 22, 3, INK.ink), tx0, ty, -0.015, 0.94);
  const tx = tcx - (lw + 6 + nw) * u / 2 + 4 * u;
  inkText('Cash', tx, ty + 0.5 * u, 9, INK.shu, 1, 'left');
  inkText(tot, tx + (lw + 6) * u, ty, 13, SCORE.odoPulse > 0.05 ? mixC(INK.paper, INK.gold, SCORE.odoPulse) : INK.paper, 1, 'left');
  const y = HUDL.hero * u;
  if (live || lost) {
    const str = fmtPts(live ? SCORE.shown : SCORE.lost.v), seal = live && k > 1;
    let size = 32, sw = inkMeasure(str, size); const maxW = SW / u - 110;
    if (sw > maxW) { size *= maxW / sw; sw = inkMeasure(str, size); }
    const len = Math.ceil((sw + (seal ? 78 : 50)) / 16) * 16, hx = cx - len * u / 2;
    const a = lost ? 1 - SCORE.lost.t / 0.55 : 1, rev = live ? clamp(SCORE.liveT / 0.2, 0, 1) : 1, sh = lost ? Math.sin(SCORE.lost.t * 60) * 2.5 * u * a : 0;
    HERO.len = len;
    drawStroke(inkStroke(len + 8, 40, 12, INK.shu), hx + 10 * u + sh, y + 9 * u, 0.012, 0.95 * a, rev);
    drawStroke(inkStroke(len, 50, 11, INK.ink), hx + sh, y, -0.025, 0.94 * a, rev);
    inkText(str, hx + 24 * u + sh, y + u, size, lost ? INK.shu : INK.paper, a * clamp((rev - 0.6) * 2.5, 0, 1), 'left');
    if (seal) {
      const tp = (1 - SCORE.pulse) / 3, sx = hx + (len - 24) * u, sy = y - 3 * u, col = k >= comboCap() ? INK.gold : INK.shu;
      inkSpatter(sx, sy, 90 + k, col, (tp - 0.1) / 0.23, 1, 22, 12, 7, 2);
      drawSeal(inkSeal(36, 7, col), sx, sy, -0.12 + (k % 2) * 0.06, slapS(tp, 1.8, 0.2, 1.2), 1);
      sealText('x' + k, k >= 10 ? 13 : 15, k >= comboCap() ? INK.ink : INK.paper);
    }
  } else if (SCORE.fly && SCORE.fly.t < 0.3 && HERO.len) {
    const a = 1 - SCORE.fly.t / 0.3, hx = cx - HERO.len * u / 2;
    drawStroke(inkStroke(HERO.len + 8, 40, 12, INK.shu), hx + 10 * u, y + 9 * u, 0.012, 0.95 * a);
    drawStroke(inkStroke(HERO.len, 50, 11, INK.ink), hx, y, -0.025, 0.94 * a);
  }
  if (SCORE.fly) {
    const f = clamp(SCORE.fly.t / 0.42, 0, 1), e = f * f * (3 - 2 * f), a = SCORE.fly.t < 0.42 ? 1 : Math.max(0, 1 - (SCORE.fly.t - 0.42) / 0.12);
    inkText('+' + fmtPts(SCORE.fly.v), cx + (tcx - cx) * e, (HUDL.hero + (HUDL.tot - HUDL.hero) * e) * u, 26 - 12 * e, INK.gold, a);
  }
  for (const p of SCORE.pops) {
    const q = p.t / 1.3, a = q < 0.1 ? q / 0.1 : 1 - Math.max(0, (q - 0.7) / 0.3), size = p.big ? 13 : 11.5;
    const w = Math.ceil((inkMeasure(p.text, size) + 30) / 12) * 12, x = cx + p.x * SW, py = (HUDL.pop + (p.big ? 4 : 0) - q * 10) * u;
    drawStroke(inkStroke(w, 21, 5 + (w % 7), INK.ink), x - w * u / 2, py, 0.01, 0.85 * a, clamp(p.t / 0.15, 0, 1));
    inkText(p.text, x + 2 * u, py, size, INK[p.kind] || INK.paper, a);
  }
  hudReset();
}
// ---- the police, top right: five stars on a stroke of ink (stamped on in vermilion as they come; flashing paper and
// vermilion like the lights while they can see you), the meter under them, what's going on under that
function drawPoliceCorner(a) {
  const u = PX, n = 5, R = 10.5, sp = 22.5, xR = SW - 16 * u, y = HUDL.star * u, W = POLICE_W;
  const fl = (T * 2.4) % 1, seeing = COP.chase ? !!COP.sightNow : !COP.resWin, ROT = [-0.12, 0.08, -0.04, 0.11, -0.07], ts = (1 - COP.starPop) / 2.5;
  drawStroke(inkStroke(Math.ceil(W / 8) * 8 - 24, 7, 22, INK.shu), xR - (W - 26) * u, y + 13 * u, -0.012, 0.95 * a);
  drawStroke(inkStroke(Math.ceil(W / 8) * 8, 32, 21, INK.ink), xR - (W - 8) * u, y, 0.015, 0.92 * a);
  for (let i = 0; i < n; i++) {
    const x = xR - (R + (n - 1 - i) * sp) * u, lit = i < COP.stars;
    if (!lit) { rotT(x, y, ROT[i], 1); ctx.globalAlpha = a * 0.4; ctx.strokeStyle = INK.paper; ctx.lineWidth = 1.1 * u; ctx.lineJoin = 'round'; ctx.stroke(polyPath(starPts(R * u * 0.92, 0.48))); continue; }
    const isNew = i === COP.stars - 1 && COP.starPop > 0, col = seeing && (fl + (i % 2) * 0.5) % 1 < 0.5 ? INK.paper : INK.shu;
    if (isNew) inkSpatter(x, y, 120 + i, INK.shu, (ts - 0.1) / 0.3, a, 13, 9, 6, 1.7);
    drawSeal(inkStar(R, 40 + i, col), x, y, ROT[i], isNew ? slapS(ts, 2.2, 0.2, 1.2) : 1, a);
  }
  if (!COP.chase) return;
  // the meter: a fine line with the middle marked; vermilion painted out to the left from the middle (nearer busted),
  // gold out to the right (nearer away)
  const hl = Math.round((W - 26) / 2), hw = hl * u, mid = xR - hw - 2 * u, by = HUDL.bar * u;
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 0.34 * a; ctx.fillStyle = INK.paper; ctx.fillRect(mid - hw, by - 0.6 * u, 2 * hw, 1.2 * u);
  drawStrokeOut(inkStroke(hl, 12, 34, INK.shu, true), mid, by, -1, a, COP.bust);
  drawStrokeOut(inkStroke(hl, 12, 35, INK.gold, true), mid, by, 1, a, COP.esc);
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = a; ctx.fillStyle = INK.paper; ctx.fillRect(mid - 0.7 * u, by - 7.5 * u, 1.4 * u, 15 * u);
  const [msg, kind] = copMsg(), col = { bust: '#ff6b57', warn: INK.warn, seen: INK.bad, esc: INK.gold }[kind];
  inkText(msg, xR, HUDL.stat * u, 10.5, col, a * (kind === 'bust' && (T * 4) % 1 > 0.5 ? 0.5 : 1), 'right');
}
// ---- the verdict: a seal slammed down (逮捕, arrested, in vermilion; 逃走, got away, in gold), ink thrown out round it,
// the word and what it cost (or paid) beside it on a stroke of ink
function drawVerdict() {
  if (!(COP.resT > 0)) return;
  const u = PX, cx = SW / 2, t = 2.8 - COP.resT, a = Math.min(1, COP.resT * 2.5), win = COP.resWin, y = verdictY();
  const kan = win ? ['逃', '走'] : ['逮', '捕'], col = win ? INK.gold : INK.shu;
  const tw = Math.max(inkMeasure(COP.res, 30), inkMeasure(COP.resSub, 11)), x0 = cx - (90 + tw) * u / 2, sx = x0 + 37 * u;
  drawStroke(inkStroke(Math.ceil((tw + 52) / 16) * 16, 62, 63, INK.ink), x0 + 68 * u, y + 3 * u, -0.02, 0.9 * a, clamp((t - 0.1) / 0.25, 0, 1));
  inkSpatter(sx, y, win ? 71 : 72, col, (t - 0.14) / 0.6, a, 40, 22, 11, 3.4);
  drawSeal(inkSeal(74, win ? 61 : 62, col), sx, y, win ? 0.08 : -0.1, slapS(t, 2.2, 0.16, 1.1), a * clamp(t * 12, 0, 1));
  ctx.font = Math.round(28 * u) + 'px ' + HUDF.yuji; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = win ? INK.ink : INK.paper;
  ctx.fillText(kan[0], 0, -14 * u); ctx.fillText(kan[1], 0, 15 * u);
  const ta = a * clamp((t - 0.12) * 6, 0, 1);
  inkText(COP.res, x0 + 90 * u, y - 9 * u, 30, INK.paper, ta, 'left');
  inkText(COP.resSub, x0 + 91 * u, y + 19 * u, 11, win ? INK.gold : '#ffb3a6', ta, 'left');
}
// ---- a banner (the next stage, the AI's upgrade): its seal stamped in, the words painted on beside it
function drawBanner(title, sub, col, t, a, kan) {
  const u = PX, cx = SW / 2, y = HUDL.verd * u;
  const W = (kan ? 70 : 0) + Math.max(inkMeasure(title, 22), inkMeasure(sub, 10.5)), x0 = cx - W * u / 2, tx = x0 + (kan ? 70 : 0) * u;
  const len = Math.ceil((W - (kan ? 50 : 0) + 40) / 16) * 16, rev = clamp(t / 0.25, 0, 1);
  drawStroke(inkStroke(len, 44, 52, INK.shu), tx - 12 * u, y + 11 * u, 0.012, 0.95 * a, rev);
  drawStroke(inkStroke(len, 56, 51, INK.ink), tx - 22 * u, y + 2 * u, -0.02, 0.92 * a, rev);
  if (kan) {
    inkSpatter(x0 + 28 * u, y, 140, INK.shu, (t - 0.12) / 0.5, a, 30, 14, 8, 2.6);
    drawSeal(inkSeal(56, 81, INK.shu), x0 + 28 * u, y, -0.08, slapS(t, 2, 0.16, 1.1), a * clamp(t * 12, 0, 1));
    sealText(kan, 32, INK.paper, HUDF.yuji);
  }
  const ta = a * clamp((t - 0.14) * 6, 0, 1);
  inkText(title, tx, y - 8 * u, 22, col, ta, 'left');
  inkText(sub, tx + u, y + 15 * u, 10.5, INK.paper, ta * 0.92, 'left');
  hudReset();
}
// ---- the checkpoint banner: the lot's seal (関, a checkpoint on the old roads) stamped in as the car slides into its bay
function drawCpBanner() {
  const t = 2.8 - CP.bannerT, a = Math.min(1, CP.bannerT * 1.5, t * 3);
  drawBanner('Checkpoint', 'Progress saved', INK.paper, t, Math.max(0, a), '関');
}
// ---- the shop, while the car waits in its bay: a wash of ink brushed up over the bottom of the screen (a stroke of
// vermilion along its top edge), the three tabs painted on as words (the open one on a vermilion stroke), what's in the
// tab, and Go at the foot on a stroke of vermilion. All painted here; the see-through buttons over it (shopSync) take
// the taps and the keys. Prices: gold on a gold stroke when you can pay, faint when you can't.
const SHOPL = { top: 0.4, tabs: 26, rows0: 34, rowMin: 42, rowMax: 60, goB: 42, goH: 50, gap: 10, side: 14, seal: 34, priceW: 96 };   // (u)
const SHOP_TABS = ['Tune', 'Garage', 'Rebirth'];
function shopTopFrac() { const H = SH / PX; return Math.min(SHOPL.top, 1 - (SHOPL.tabs + SHOPL.rows0 + UPG.length * SHOPL.rowMin + SHOPL.gap + SHOPL.goH + SHOPL.goB) / H); }
function shopLayout() {
  const W = SW / PX, H = SH / PX, top = Math.round(H * shopTopFrac()), e = 1 - Math.pow(1 - CP.open, 3);
  const tabY = top + SHOPL.tabs, goY = H - SHOPL.goB, y0 = tabY + SHOPL.rows0, y1 = goY - SHOPL.goH / 2 - SHOPL.gap;
  return { W, H, top, slide: (1 - e) * (H - top + 40), tabY, goY, y0, y1, rowH: clamp((y1 - y0) / UPG.length, SHOPL.rowMin, SHOPL.rowMax),
    cw: (W - 2 * SHOPL.side) / 3, gw: Math.min(W - 2 * SHOPL.side, 280) };
}
function rebLayout(L) { const y = L.y0 + 34, my = y + 112; return { y, my, by: my + 56, bw: Math.min(L.W - 2 * SHOPL.side, 240) }; }
function drawShop() {
  const u = PX, L = shopLayout(), a = clamp(CP.open * 1.6, 0, 1), dy = L.slide, sw = Math.ceil(L.W * 1.6 / 16) * 16;
  // the wash: long strokes (their dry tails run off the sides), every other one brushed the other way
  drawStroke(inkStroke(sw, 12, 249, INK.shu), -20 * u, (L.top - 28 + dy) * u, 0.006, a);
  for (let k = 0, n = Math.ceil((L.H - L.top + 30) / 38) + 1; k < n; k++) {
    const s = inkStroke(sw, 64, 250 + (k % 4), INK.ink), y = (L.top + 8 + k * 38 + dy) * u;
    if (k % 2) drawStrokeOut(s, (L.W + 20) * u, y, -1, 0.96 * a, 1); else drawStroke(s, -20 * u, y, 0.004 * ((k % 3) - 1), 0.96 * a);
  }
  // the tabs
  for (let i = 0; i < 3; i++) {
    const x = SHOPL.side + L.cw * (i + 0.5), on = CP.tab === i, y = L.tabY + dy;
    if (on) { const tw = Math.ceil((inkMeasure(SHOP_TABS[i], 15) + 28) / 8) * 8; drawStroke(inkStroke(tw, 10, 240 + i, INK.shu), (x - tw / 2 - 2) * u, (y + 10) * u, -0.012, a); }
    inkText(SHOP_TABS[i], x * u, y * u, 15, INK.paper, a * (on ? 1 : 0.5));
  }
  if (CP.tab === 0) shopTune(L, a); else if (CP.tab === 1) shopGarage(L, a); else shopRebirth(L, a);
  // Go
  const gx = (L.W - L.gw) / 2, gy = L.goY + dy;
  drawStroke(inkStroke(Math.ceil(L.gw / 16) * 16, 46, 231, INK.shu), gx * u, gy * u, -0.01, a);
  drawSeal(inkSeal(38, 232, INK.gold), (gx + 30) * u, gy * u, -0.1, 1, a); sealText('出', 22, INK.ink, HUDF.yuji);
  inkText('Go', (gx + 60) * u, gy * u, 22, INK.paper, a, 'left');
  hudReset();
}
function shopPrice(t, x, y, can, maxed, a, seed) {     // a price (or what a tap does) on a stroke: gold you can, faint you can't
  const u = PX, w = SHOPL.priceW, cx = (x + w * 0.45) * u;
  if (maxed) { inkText(t, cx, y * u, 13, INK.gold, a); return; }
  drawStroke(inkStroke(w, 30, seed, can ? INK.gold : INK.paper, true), x * u, y * u, -0.01, a * (can ? 0.95 : 0.13));
  if (can) { rotT(cx, y * u, -0.01, 1); ctx.globalAlpha = a; sealText(t, 13, INK.ink); } else inkText(t, cx, y * u, 13, INK.paper, a * 0.5);
}
// the tune: a row each, its seal (gold once it's at the top level), its name and level, what the next level gives, the price
function shopTune(L, a) {
  const u = PX, tx = SHOPL.side + SHOPL.seal + 12, px = L.W - SHOPL.side - SHOPL.priceW, lw = inkMeasure('Lv', 9);
  for (let i = 0; i < UPG.length; i++) {
    const q = UPG[i], y = L.y0 + L.rowH * (i + 0.5) + L.slide, lv = upgLv(q.id), maxed = upgMaxed(q), bt = T - (ECON.buyT[q.id] || -9);
    const sx = (SHOPL.side + SHOPL.seal / 2) * u, col = maxed ? INK.gold : INK.shu;
    inkSpatter(sx, y * u, 300 + i * 7 + lv, col, (bt - 0.05) / 0.45, a, 17, 10, 6, 1.8);
    drawSeal(inkSeal(SHOPL.seal, 30 + i, col), sx, y * u, -0.08 + (i % 3) * 0.06, slapS(bt, 1.8, 0.18, 1.2), a);
    sealText(q.kan, 19, maxed ? INK.ink : INK.paper, HUDF.yuji);
    const nw = inkMeasure(q.name, 13);
    inkText(q.name, tx * u, (y - 8) * u, 13, INK.paper, a, 'left');
    inkText('Lv', (tx + nw + 8) * u, (y - 7.5) * u, 9, INK.shu, a, 'left');
    inkText(String(lv), (tx + nw + 11 + lw) * u, (y - 8) * u, 13, bt < 0.7 ? mixC(INK.gold, INK.paper, bt / 0.7) : INK.paper, a, 'left');
    const line = upgLine(q), es = Math.min(10.5, 10.5 * (px - 8 - tx) / inkMeasure(line, 10.5));
    inkText(line, tx * u, (y + 9.5) * u, es, INK.paper, a * 0.92, 'left');
    shopPrice(maxed ? 'Max' : fmtMoney(upgPrice(q)), px, y, canBuy(q), maxed, a, 40 + i);
  }
}
// the garage: the three cars side by side, nose up (in their own colours; the ones still to buy dimmed), what each pays
function shopGarage(L, a) {
  const u = PX, y0 = L.y0 + L.slide, ch = clamp(L.y1 - L.y0 - 112, 56, 100);
  for (let i = 0; i < GARAGE.length; i++) {
    const c = GARAGE[i], x = SHOPL.side + L.cw * (i + 0.5), own = ECON.own[i], on = carIdx === i, bt = T - (ECON.buyT['car' + i] || -9), art = CARS && CARS[i];
    if (art) {
      const h = ch * u; let m = art.mips[0];
      for (const q of art.mips) if (q.height >= h) m = q;
      const w = h * m.width / m.height, my = (y0 + 4) * u + h / 2;
      inkSpatter(x * u, my, 360 + i, INK.gold, (bt - 0.05) / 0.5, a, ch * 0.5, 16, 9, 2.4);
      ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = a * (own ? 1 : 0.42); ctx.drawImage(m, x * u - w / 2, (y0 + 4) * u, w, h);
    }
    const ty = y0 + ch + 26;
    inkText(c.name, x * u, ty * u, 13, INK.paper, a);
    inkText('Points ×' + c.mult, x * u, (ty + 18) * u, 10.5, INK.paper, a * 0.92);
    const by = ty + 48;
    if (on) inkText('Driving', x * u, by * u, 13, INK.gold, a);
    else shopPrice(own ? 'Drive' : fmtMoney(c.price), x - SHOPL.priceW * 0.45, by, own || carCanBuy(i), false, a, 60 + i);
  }
}
// rebirth: its seal (gold once you can), what you earn now, what it costs you and what it gives, how near you are, the
// button (tap twice: the first arms it, in vermilion, for three seconds)
function shopRebirth(L, a) {
  const u = PX, R = rebLayout(L), dy = L.slide, need = rebNeed(), f = clamp(SCORE.total / need, 0, 1), can = f >= 1, bt = T - ECON.rebT;
  const y = R.y + dy, sx = (SHOPL.side + 38) * u, tx = SHOPL.side + 86;
  inkSpatter(sx, y * u, 333 + ECON.reb, INK.gold, (bt - 0.05) / 0.5, a, 38, 20, 10, 3);
  drawSeal(inkSeal(66, 331, can ? INK.gold : INK.shu), sx, y * u, -0.08, slapS(bt, 2, 0.18, 1.1), a);
  sealText('転', 38, can ? INK.ink : INK.paper, HUDF.yuji);
  inkText('Rebirth', tx * u, (y - 12) * u, 22, INK.paper, a, 'left');
  inkText('You earn ×' + rebMult() + ' now', tx * u, (y + 13) * u, 10.5, INK.gold, a, 'left');
  const room = L.W - 2 * SHOPL.side;
  for (const [k, t] of [[0, 'Your cash and Tune levels go back to zero.'], [1, 'Cars stay, and you earn ×' + (rebMult() + 1) + ' after.']])
    inkText(t, SHOPL.side * u, (y + 56 + k * 18) * u, Math.min(10.5, 10.5 * room / inkMeasure(t, 10.5)), INK.paper, a * 0.92, 'left');
  const my = R.my + dy;
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 0.34 * a; ctx.fillStyle = INK.paper; ctx.fillRect(SHOPL.side * u, (my - 0.6) * u, room * u, 1.2 * u);
  drawStrokeOut(inkStroke(Math.ceil(room / 8) * 8, 12, 335, INK.gold, true), SHOPL.side * u, my * u, 1, a, f);
  inkText(fmtMoney(Math.min(SCORE.total, need)) + ' of ' + fmtMoney(need), (L.W / 2) * u, (my + 18) * u, 10.5, INK.paper, a * 0.92);
  const bx = (L.W - R.bw) / 2, by = R.by + dy, cx = (bx + R.bw * 0.45) * u, sw = Math.ceil(R.bw / 16) * 16;
  if (ECON.armT > 0) { drawStroke(inkStroke(sw, 40, 337, INK.shu), bx * u, by * u, -0.01, a); inkText('Tap again to rebirth', cx, by * u, 15, INK.paper, a); }
  else {
    drawStroke(inkStroke(sw, 40, 336, can ? INK.gold : INK.paper, true), bx * u, by * u, -0.01, a * (can ? 0.95 : 0.13));
    if (can) { rotT(cx, by * u, -0.01, 1); ctx.globalAlpha = a; sealText('Rebirth', 15, INK.ink); } else inkText('Rebirth', cx, by * u, 15, INK.paper, a * 0.5);
  }
}
// ---- back after a while: the night shift's pay, a seal stamped in over the dimmed game, the pay on a stroke of ink
// under it, Collect under that
function awayLayout() { const H = SH / PX, y = Math.round(H * 0.36); return { y, ay: y + 82, by: y + 146, bw: 200 }; }
function drawAway() {
  const w = ECON.away, u = PX, cx = SW / 2, Lw = awayLayout(), t = w.t, a = w.out ? Math.max(0, 1 - w.out / 0.35) : clamp(t * 3, 0, 1), y = Lw.y * u;
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 0.55 * a; ctx.fillStyle = INK.ink; ctx.fillRect(0, 0, SW, SH);
  const title = 'Night shift', sub = 'Your driver drifted on for ' + fmtDur(w.sec), sub2 = w.capped ? 'The night shift pays for up to ' + awayCapH() + ' h' : '';
  const tw = Math.max(inkMeasure(title, 22), inkMeasure(sub, 10.5), sub2 ? inkMeasure(sub2, 10.5) : 0), x0 = cx - (86 + tw) * u / 2, sx = x0 + 34 * u;
  drawStroke(inkStroke(Math.ceil((tw + 52) / 16) * 16, sub2 ? 74 : 62, 271, INK.ink), x0 + 64 * u, y + 4 * u, -0.02, 0.92 * a, clamp((t - 0.1) / 0.25, 0, 1));
  inkSpatter(sx, y, 272, INK.gold, (t - 0.14) / 0.6, a, 38, 20, 10, 3.2);
  drawSeal(inkSeal(66, 273, INK.gold), sx, y, 0.06, slapS(t, 2.2, 0.16, 1.1), a * clamp(t * 12, 0, 1));
  sealText('夜', 38, INK.ink, HUDF.yuji);
  const ta = a * clamp((t - 0.12) * 6, 0, 1);
  inkText(title, x0 + 84 * u, y - (sub2 ? 16 : 9) * u, 22, INK.gold, ta, 'left');
  inkText(sub, x0 + 85 * u, y + (sub2 ? 7 : 15) * u, 10.5, INK.paper, ta * 0.92, 'left');
  if (sub2) inkText(sub2, x0 + 85 * u, y + 23 * u, 10.5, INK.paper, ta * 0.92, 'left');
  const s = '+' + fmtMoney(w.amt), len = Math.ceil((inkMeasure(s, 32) + 50) / 16) * 16, hx = cx - len * u / 2, ay = Lw.ay * u, rev = clamp((t - 0.3) / 0.25, 0, 1);
  drawStroke(inkStroke(len + 8, 40, 12, INK.shu), hx + 10 * u, ay + 9 * u, 0.012, 0.95 * a, rev);
  drawStroke(inkStroke(len, 50, 11, INK.ink), hx, ay, -0.025, 0.94 * a, rev);
  inkText(s, hx + 24 * u, ay + u, 32, INK.gold, a * clamp((rev - 0.6) * 2.5, 0, 1), 'left');
  const bx = cx - Lw.bw * u / 2, by = Lw.by * u, ca = a * clamp((t - 0.5) * 4, 0, 1);
  drawStroke(inkStroke(Lw.bw, 40, 274, INK.gold, true), bx, by, -0.01, 0.95 * ca);
  rotT(bx + Lw.bw * 0.45 * u, by, -0.01, 1); ctx.globalAlpha = ca; sealText('Collect', 15, INK.ink);
  hudReset();
}
// the buttons that take the taps and the keys over the painted shop and card: real buttons, see-through (the painting
// shows), in the overlay the lab's buttons live in. Keys on them never reach the game (no hold, no lab).
const HB = { shop: null, away: null, tabs: [], rows: [], cars: [], reb: null, go: null, collect: null };
function hbBox(label) {
  const el = document.createElement('div');
  el.setAttribute('role', 'dialog'); el.setAttribute('aria-label', label);
  el.style.cssText = 'position:absolute;left:0;top:0;width:100%;height:100%;pointer-events:none;display:none';
  for (const ev of ['pointerdown', 'keydown', 'keyup']) el.addEventListener(ev, e => e.stopPropagation());
  labBox.appendChild(el);
  return el;
}
function hbButton(parent, onTap, role) {
  const b = document.createElement('button');
  b.type = 'button'; if (role) b.setAttribute('role', role);
  b.style.cssText = 'position:absolute;display:none;pointer-events:auto;background:transparent;border:0;padding:0;margin:0;color:transparent;cursor:pointer;' +
    'touch-action:manipulation;-webkit-tap-highlight-color:transparent;border-radius:10px';
  b.addEventListener('click', e => { e.stopPropagation(); onTap(); });
  parent.appendChild(b);
  return b;
}
function hbAttr(b, k, v) { if (b.getAttribute(k) !== v) b.setAttribute(k, v); }
function hbSet(b, show, x, y, w, h, label, off) {      // (u, from the canvas's top left)
  const d = show ? 'block' : 'none';
  if (b.style.display !== d) b.style.display = d;
  if (!show) return;
  const k = Math.round(x) + ',' + Math.round(y) + ',' + Math.round(w) + ',' + Math.round(h);
  if (b._k !== k) { b._k = k; Object.assign(b.style, { left: Math.round(x) + 'px', top: Math.round(y) + 'px', width: Math.round(w) + 'px', height: Math.round(h) + 'px' }); }
  hbAttr(b, 'aria-label', label); hbAttr(b, 'aria-disabled', off ? 'true' : 'false');
}
function shopSync() {
  const open = CP.state === 'wait' && CP.open > 0.85 && !LAB.on, away = !!(ECON.away && !ECON.away.out && ECON.away.t > 0.5);
  if (!HB.shop) {
    if (!open && !away) return;
    HB.shop = hbBox('Checkpoint shop'); HB.away = hbBox('Night shift');
    const tl = document.createElement('div'); tl.setAttribute('role', 'tablist'); tl.setAttribute('aria-label', 'Shop'); HB.shop.appendChild(tl);
    HB.tabs = SHOP_TABS.map((n, i) => hbButton(tl, () => { CP.tab = i; ECON.armT = 0; }, 'tab'));
    HB.rows = UPG.map(q => hbButton(HB.shop, () => buyUpg(q)));
    HB.cars = GARAGE.map((c, i) => hbButton(HB.shop, () => carTap(i)));
    HB.reb = hbButton(HB.shop, rebirthTap); HB.go = hbButton(HB.shop, cpGo); HB.collect = hbButton(HB.away, awayCollect);
  }
  const vis = (el, v) => { const d = v ? 'block' : 'none'; if (el.style.display !== d) el.style.display = d; };
  vis(HB.shop, open && !away); vis(HB.away, away);
  const lab = open || away || CP.open > 0 || !!ECON.away ? 'none' : '';
  if (labBtn.style.display !== lab) labBtn.style.display = lab;          // (it sits where Go does)
  if (away) { const Lw = awayLayout(); hbSet(HB.collect, true, SW / PX / 2 - Lw.bw / 2, Lw.by - 22, Lw.bw, 44, 'Collect ' + fmtMoney(ECON.away.amt)); }
  if (!open || away) return;
  const L = shopLayout(), R = rebLayout(L), side = SHOPL.side;
  HB.tabs.forEach((b, i) => { hbSet(b, true, side + L.cw * i, L.tabY - 17, L.cw, 34, SHOP_TABS[i]); hbAttr(b, 'aria-selected', CP.tab === i ? 'true' : 'false'); });
  UPG.forEach((q, i) => hbSet(HB.rows[i], CP.tab === 0, side, L.y0 + L.rowH * i + 2, L.W - 2 * side, L.rowH - 4,
    q.name + ', level ' + upgLv(q.id) + '. ' + upgLine(q) + '. ' + (upgMaxed(q) ? 'Top level' : 'Buy for ' + fmtMoney(upgPrice(q))), !canBuy(q)));
  GARAGE.forEach((c, i) => hbSet(HB.cars[i], CP.tab === 1, side + L.cw * i + 2, L.y0, L.cw - 4, L.y1 - L.y0,
    c.name + ', points ×' + c.mult + '. ' + (carIdx === i ? 'Driving' : ECON.own[i] ? 'Drive it' : 'Buy for ' + fmtMoney(c.price)), carIdx === i || (!ECON.own[i] && !carCanBuy(i))));
  hbSet(HB.reb, CP.tab === 2, (L.W - R.bw) / 2, R.by - 22, R.bw, 44, ECON.armT > 0 ? 'Tap again to rebirth' : 'Rebirth, needs ' + fmtMoney(rebNeed()), SCORE.total < rebNeed());
  hbSet(HB.go, true, (L.W - L.gw) / 2, L.goY - SHOPL.goH / 2, L.gw, SHOPL.goH, 'Go');
}
function scoreUpdate(dt) {
  const drifting = car.speed > 110 && Math.abs(car.slip) > 0.2 && !(COP.pullT > 0);   // (not while pulled over by the police)
  if (drifting) {
    SCORE.chain += dt * (car.speed / 2) * (Math.abs(car.slip) * 57.3 / 10) * SCORE.combo * cashMult();
    SCORE.idle = 0;
    const d = Math.sign(car.slip);
    if (SCORE.lastDir && d !== SCORE.lastDir) { SCORE.combo = Math.min(comboCap(), SCORE.combo + 1); SCORE.pulse = 1; }
    SCORE.lastDir = d;
  } else if ((SCORE.idle += dt) > 1.3 && SCORE.chain > 0) {
    const v = Math.round(SCORE.chain); SCORE.total += v; econEarn(v);
    SCORE.fly = { v, t: 0 }; SCORE.chain = 0; SCORE.combo = 1; SCORE.lastDir = 0;     // the points fly up into the total
  }
  if (SCORE.fly && (SCORE.fly.t += dt) > 0.62) SCORE.fly = null;
  if (SCORE.lost && (SCORE.lost.t += dt) > 0.55) SCORE.lost = null;
  // the total shown counts up once the points have flown in (down, after a fine), gold for a moment
  if (!SCORE.fly || SCORE.fly.t > 0.42) {
    const d = SCORE.total - SCORE.odo;
    if (Math.abs(d) > 0.5) { if (d > 0 && SCORE.odoPulse < 0.5 && SCORE.fly) SCORE.odoPulse = 1; SCORE.odo += d * Math.min(1, dt * 7); if (Math.abs(SCORE.total - SCORE.odo) < 1) SCORE.odo = SCORE.total; }
  }
  SCORE.odoPulse = Math.max(0, SCORE.odoPulse - dt * 2.2);
  SCORE.pulse = Math.max(0, SCORE.pulse - dt * 3);
  SCORE.shown += (SCORE.chain - SCORE.shown) * Math.min(1, dt * 12);
  SCORE.liveT = SCORE.chain > 1 ? SCORE.liveT + dt : 0;
  for (const p of SCORE.pops) p.t += dt;
  while (SCORE.pops.length && SCORE.pops[0].t > 1.3) SCORE.pops.shift();
}
function scoreCrash() {
  if (SCORE.chain > 50) SCORE.lost = { v: Math.round(SCORE.chain), t: 0 };     // the points it had flicker out in red
  SCORE.chain = 0; SCORE.shown = 0; SCORE.combo = 1; SCORE.lastDir = 0;
}
function scoreNearMiss() {
  if (Math.abs(car.slip) < 0.2 || car.speed < 110) return;
  SCORE.combo = Math.min(comboCap(), SCORE.combo + 1); const b = 1500 * SCORE.combo * cashMult(); SCORE.chain += b; SCORE.pulse = 1;
  pop('Near miss +' + fmtPts(b), 'good');
}
// ================================================================ the checkpoints (the parking lots): when you can afford
// something, the car slides sideways into a free bay there and waits while you spend; Go and it pulls out and drifts
// on. The drift points are the cash (¥): the multipliers go on as the points are earned, so the figure in the middle is
// what lands in the total. Six tune upgrades, three cars, rebirth. Saved on this device at every checkpoint and every
// purchase, every few seconds, and when the page is put away; the night shift pays a share of your usual rate for the
// time you were away.
const UPG = [                    // seal, name, top level (0: none), price of the first level, × per level after it
  { id: 'eng', kan: '力', name: 'Engine', max: 10, p0: 6000, g: 1.75 },
  { id: 'grip', kan: '足', name: 'Tyres', max: 8, p0: 9000, g: 1.8 },
  { id: 'style', kan: '華', name: 'Style', max: 0, p0: 4000, g: 1.38 },
  { id: 'combo', kan: '連', name: 'Combo', max: 10, p0: 20000, g: 1.9 },
  { id: 'shadow', kan: '影', name: 'Shadow', max: 8, p0: 12000, g: 1.8 },
  { id: 'night', kan: '夜', name: 'Night shift', max: 10, p0: 15000, g: 1.75 },
];
const UPG_WHAT = { eng: 'Power', grip: 'Grip', style: 'Points', combo: 'Max combo', shadow: 'Escape', night: 'Pays' };
const GARAGE = [{ name: 'Red Fox', mult: 1, price: 0 }, { name: 'White Ghost', mult: 1.5, price: 750000 }, { name: 'Silver Wolf', mult: 2.5, price: 10000000 }];
const ECON = { lv: {}, own: [true, false, false], reb: 0, rate: 0, earned: 0, saveT: 0, rAcc: 0, rT: 0, away: null, hideAt: 0, armT: 0, buyT: {}, rebT: -9 };
for (const q of UPG) ECON.lv[q.id] = 0;
const TUNE = { grip: 1, top: 1 }, PH_POWER = PH.power;
const upgLv = id => ECON.lv[id] || 0;
const upgMaxed = q => q.max > 0 && upgLv(q.id) >= q.max;
const upgPrice = q => Math.round(q.p0 * Math.pow(q.g, upgLv(q.id)) / 100) * 100;
const rebMult = () => 1 + ECON.reb;
const cashMult = () => (1 + 0.25 * upgLv('style')) * GARAGE[carIdx].mult * rebMult();
const comboCap = () => 9 + upgLv('combo');
const rebNeed = () => 5e6 * Math.pow(5, ECON.reb);
const awayShare = () => 0.1 + 0.04 * upgLv('night'), awayCapH = () => 2 + upgLv('night');
// money: in full up to a million, then three figures and a letter (never more than you have: rounded down)
function fmtMoney(v) {
  v = Math.floor(Math.max(0, v));
  if (v < 1e6) return '¥' + fmtN(v);
  const U = ['M', 'B', 'T', 'Qa', 'Qi', 'Sx', 'Sp', 'Oc'];
  let k = 0, x = v / 1e6;
  while (x >= 1000 && k < U.length - 1) { x /= 1000; k++; }
  return '¥' + (x >= 100 ? Math.floor(x) : x >= 10 ? Math.floor(x * 10) / 10 : Math.floor(x * 100) / 100) + U[k];
}
const fmtPts = v => v < 1e7 ? fmtN(v) : fmtMoney(v).slice(1);
function upgSays(q, L) {             // what level L of it gives, in a word or two
  const n = x => String(Math.round(x * 100) / 100);
  switch (q.id) {
    case 'eng': return '+' + 10 * L + '%';
    case 'grip': return '+' + n(2.5 * L) + '%';
    case 'style': return '×' + n(1 + 0.25 * L);
    case 'combo': return 'x' + (9 + L);
    case 'shadow': return '+' + 15 * L + '%';
    default: return Math.round(100 * (0.1 + 0.04 * L)) + '% for ' + (2 + L) + ' h';
  }
}
function upgLine(q) {                // its line in the shop: what it gives now, and after the next level
  const L = upgLv(q.id), w = UPG_WHAT[q.id] + ' ';
  return upgMaxed(q) ? w + upgSays(q, L) : w + upgSays(q, L) + ' → ' + upgSays(q, L + 1);
}
// ---- buying
function canBuy(q) { return !upgMaxed(q) && SCORE.total >= upgPrice(q); }
function buyUpg(q) {
  if (!canBuy(q)) return false;
  SCORE.total -= upgPrice(q); ECON.lv[q.id]++; ECON.buyT[q.id] = T;
  applyTune(); econSave(); return true;
}
const carCanBuy = i => !ECON.own[i] && SCORE.total >= GARAGE[i].price;
function carTap(i) {                 // buy it (if it isn't yours yet) and drive it
  if (!ECON.own[i]) { if (!carCanBuy(i)) return false; SCORE.total -= GARAGE[i].price; ECON.own[i] = true; }
  if (carIdx !== i) setCar(i);
  ECON.buyT['car' + i] = T; econSave(); return true;
}
function setCar(i) {
  carIdx = i;
  try { localStorage.setItem('canyonDriftCar', String(carIdx)); } catch (e) {}
  for (let k = 0; k < 6; k++) emitSmoke(car.x + (rand() - 0.5) * 40, car.y + (rand() - 0.5) * 40, 0.4);
}
function rebirthTap() {              // the first tap arms it (it resets the tune), the second within 3 s does it
  if (SCORE.total < rebNeed()) return false;
  if (!(ECON.armT > 0)) { ECON.armT = 3; return true; }
  ECON.armT = 0; ECON.reb++; SCORE.total = 0;
  for (const q of UPG) ECON.lv[q.id] = 0;
  ECON.rebT = T; applyTune(); econSave(); return true;
}
const anyAffordable = () => UPG.some(canBuy) || GARAGE.some((c, i) => carCanBuy(i)) || SCORE.total >= rebNeed();
function applyTune() {               // the tune on the car (the lab trains on the stock one)
  const on = !LAB.on;
  PH.power = PH_POWER * (on ? 1 + 0.1 * upgLv('eng') : 1);
  TUNE.top = on ? 1 + 0.03 * upgLv('eng') : 1;
  TUNE.grip = on ? 1 + 0.025 * upgLv('grip') : 1;
}
// ---- the usual rate (cash a second while driving, smoothed), saving, and the night shift's pay
function econEarn(v) { ECON.rAcc += v; ECON.earned += v; }
function econTick(dt, driving) {
  if (driving) {
    ECON.rT += dt;
    if (ECON.rT >= 20) { const r = ECON.rAcc / ECON.rT; ECON.rate = ECON.rate > 0 ? ECON.rate * 0.75 + r * 0.25 : r; ECON.rAcc = 0; ECON.rT = 0; }
  }
  if (ECON.armT > 0) ECON.armT -= dt;
  const w = ECON.away;
  if (w) { w.t += dt; if (w.out && (w.out += dt) > 0.35) ECON.away = null; }
  if ((ECON.saveT += dt) > 5) econSave();
}
const SAVE_KEY = 'canyonDriftSave';
function econSave() {
  ECON.saveT = 0;
  try { localStorage.setItem(SAVE_KEY, JSON.stringify({ v: 1, cash: Math.floor(SCORE.total), lv: ECON.lv, own: ECON.own, car: carIdx, reb: ECON.reb, rate: ECON.rate, earned: Math.floor(ECON.earned), t: Date.now() })); } catch (e) {}
}
function econLoad() {
  let s = null;
  try { s = JSON.parse(localStorage.getItem(SAVE_KEY) || 'null'); } catch (e) {}
  if (s && s.v === 1) {
    SCORE.total = SCORE.odo = Math.max(0, Math.floor(+s.cash || 0));
    for (const q of UPG) ECON.lv[q.id] = clamp(Math.floor(+(s.lv && s.lv[q.id]) || 0), 0, q.max || 1e4);
    ECON.own = GARAGE.map((c, i) => i === 0 || !!(s.own && s.own[i]));
    ECON.reb = Math.max(0, Math.floor(+s.reb || 0)); ECON.rate = Math.max(0, +s.rate || 0); ECON.earned = Math.max(0, +s.earned || 0);
    if (s.car >= 0 && s.car < GARAGE.length) carIdx = s.car | 0;
    awayFrom(+s.t || 0);
  }
  if (!ECON.own[carIdx]) carIdx = 0;
  applyTune();
}
// back after a while (the page closed, or put away for over a minute): the night shift's pay, waiting to be collected
function awayFrom(t0) {
  const sec = t0 > 0 ? (Date.now() - t0) / 1000 : 0;
  if (sec < 60 || !(ECON.rate > 0)) return;
  const paid = Math.min(sec, awayCapH() * 3600), amt = Math.floor(ECON.rate * awayShare() * paid);
  if (amt >= 1) ECON.away = { amt, sec, capped: sec > paid, t: 0, out: 0 };
}
function awayCollect() {
  const w = ECON.away;
  if (!w || w.out) return;
  SCORE.total += w.amt; ECON.earned += w.amt; SCORE.fly = { v: w.amt, t: 0 }; w.out = 1e-6; econSave();
}
const fmtDur = s => s < 3600 ? Math.max(1, Math.round(s / 60)) + ' min' : s < 86400 ? Math.floor(s / 3600) + ' h ' + Math.floor(s % 3600 / 60) + ' min' : Math.floor(s / 86400) + (s < 172800 ? ' day' : ' days');

// ---- the stop: picked when the lot comes up (a free bay, nothing after you, something to buy), the car eased down to
// the speed it slides in at, then a slide scripted along a curve from where it is to the bay: it turns in nose first,
// the tail swings round and it comes to rest sideways into the bay, straight, facing up the road. Go: a moment of
// wheelspin, then it pulls out along another curve and the driver has it again.
const CP = { state: '', pd: null, sp: null, t: 0, D: 0, v0: 0, path: null, len: null, a0: 0, aEnd: 0, side: 1, psi: 0, smk: 0, open: 0, cam: 0, bannerT: 0, tab: 0 };
const CPK = { look: 1300, late: 420, trig: 260, vIn: 210, dec: 300, swing: 0.6, out: 200, vOut: 190, spinT: 0.5, acc: 300 };
function bez(P, t) {                 // the point at t on a cubic (8 numbers), and the way it heads there
  const m = 1 - t, a = m * m * m, b = 3 * m * m * t, c = 3 * m * t * t, d = t * t * t;
  const dx = 3 * (m * m * (P[2] - P[0]) + 2 * m * t * (P[4] - P[2]) + t * t * (P[6] - P[4])), dy = 3 * (m * m * (P[3] - P[1]) + 2 * m * t * (P[5] - P[3]) + t * t * (P[7] - P[5]));
  return [a * P[0] + b * P[2] + c * P[4] + d * P[6], a * P[1] + b * P[3] + c * P[5] + d * P[7], Math.atan2(dx, -dy)];
}
function bezLen(P) {                 // its length at 64 steps along it
  const L = [0]; let s = 0, q = bez(P, 0);
  for (let i = 1; i <= 64; i++) { const r = bez(P, i / 64); s += Math.hypot(r[0] - q[0], r[1] - q[1]); L.push(s); q = r; }
  return { L, total: s };
}
function bezAtLen(P, tab, f) {       // the point f of the way along it (by length)
  const want = clamp(f, 0, 1) * tab.total, L = tab.L;
  let i = 1; while (i < 64 && L[i] < want) i++;
  return bez(P, clamp((i - 1 + (want - L[i - 1]) / Math.max(1e-6, L[i] - L[i - 1])) / 64, 0, 1));
}
// a lot coming up: stop at it?
function cpWatch() {
  if (LAB.on || CP.state) return;
  const s = road.pts[car.hint].s;
  if (CP.pd) { if (COP.chase || s > CP.pd.s + CP.sp.u) cpDrop(); return; }
  for (const pd of road.pads) {
    if (pd.cpDone) continue;
    const d = pd.s - s;
    if (d > CPK.look) break;
    if (d < CPK.late) { pd.cpDone = true; continue; }   // too near to stop well now: drive through
    if (COP.chase || !anyAffordable() || COP.cars.some(c => c.pad === pd)) continue;   // (asked again next frame)
    const sp = cpBay(pd);
    if (!sp) continue;
    pd.cpDone = true; pd.aiDone = true; CP.pd = pd; CP.sp = sp; sp.car = CP;
    if (AI.pad === pd) endDonut();
    break;
  }
}
function cpBay(pd) {                 // a free bay: the far one on the side the car is on, the far one across, a near one
  const S = padSpots(pd), side = roadInfo(car.x, car.y, car.hint).lat >= 0 ? 1 : -1;
  for (const [u, sd] of [[SPOT_U[1], side], [SPOT_U[1], -side], [SPOT_U[0], side], [SPOT_U[0], -side]]) {
    const sp = S.find(q => q.u === u && q.side === sd);
    if (sp && !sp.car) return sp;
  }
  return null;
}
// on the way in (after the driver has picked its speed): ease down to the slide-in speed by where the slide starts,
// and start it there (true: started)
function cpApproach() {
  if (!CP.pd || CP.state) return false;
  const pd = CP.pd, d = CP.sp.u - CPK.trig - ((car.x - pd.x) * pd.tx + (car.y - pd.y) * pd.ty);
  TGT.v = Math.min(TGT.v, Math.sqrt(CPK.vIn * CPK.vIn + 2 * CPK.dec * Math.max(0, d)));
  if (d > 0) return false;
  if (cpStart()) return true;
  cpDrop(); return false;
}
function cpStart() {
  const pd = CP.pd, sp = CP.sp, v0 = car.speed, aEnd = Math.atan2(pd.tx, -pd.ty);
  if (COP.chase || v0 < 60 || Math.abs(wrapAngle(Math.atan2(car.vx, -car.vy) - aEnd)) > 1.1) return false;   // (spun, or crawling)
  for (const tc of TRAF.cars) if (tc.live && tc.v > 5 && Math.abs(tc.s - (pd.s + sp.u)) < 330) return false;   // a car driving through: not now
  const bv = spotLat(pd, sp), bx = pd.x + pd.tx * sp.u + pd.nx * bv, by = pd.y + pd.ty * sp.u + pd.ny * bv;
  const L = Math.hypot(bx - car.x, by - car.y), vx = car.vx / v0, vy = car.vy / v0;
  CP.path = [car.x, car.y, car.x + vx * L * 0.45, car.y + vy * L * 0.45, bx - pd.nx * sp.side * L * 0.32, by - pd.ny * sp.side * L * 0.32, bx, by];
  CP.len = bezLen(CP.path); CP.v0 = Math.min(v0, 260); CP.D = 1.6 * CP.len.total / CP.v0;
  Object.assign(CP, { state: 'park', t: 0, a0: car.a, aEnd, side: sp.side, psi: car.a, bannerT: 2.8, tab: 0 });
  car.hold = false; car.orbit = null; AI.pad = null;
  return true;
}
function cpStep(dt) {
  CP.t += dt;
  if (CP.state === 'park') {
    // speed falls off as it slides (v0 (1 - τ)^0.6: most of the way in the first half, then it settles in)
    const tau = Math.min(1, CP.t / CP.D), sig = 1 - Math.pow(1 - tau, 1.6), v = CP.v0 * Math.pow(1 - tau, 0.6);
    const [x, y, th] = bezAtLen(CP.path, CP.len, sig);
    const turnIn = smooth(clamp(sig / 0.3, 0, 1)), swing = Math.pow(Math.sin(Math.PI * Math.pow(sig, 1.4)), 2);
    cpPose(x, y, th, v, CP.aEnd + wrapAngle(CP.a0 - CP.aEnd) * (1 - turnIn) + CP.side * CPK.swing * swing, dt);
    if (tau >= 1) { cpPose(x, y, th, 0, CP.aEnd, 0); CP.state = 'wait'; CP.t = 0; econSave(); }
  } else if (CP.state === 'wait') {
    car.vx = car.vy = 0; car.speed = 0; car.w = 0; car.slip = 0; car.rearSlide = car.frontSlide = 0;
  } else if (CP.state === 'leave') {
    if (CP.t < CPK.spinT) { cpBurn(dt); return; }      // wheelspin first
    const tt = CP.t - CPK.spinT, tA = CPK.vOut / CPK.acc, v = Math.min(CPK.vOut, CPK.acc * tt);
    const d = tt < tA ? 0.5 * CPK.acc * tt * tt : 0.5 * CPK.vOut * tA + CPK.vOut * (tt - tA), f = Math.min(1, d / CP.len.total);
    const [x, y, th] = bezAtLen(CP.path, CP.len, f);
    cpPose(x, y, th, v, th, dt);
    car.rearSlide = Math.max(car.rearSlide, 300 * Math.max(0, 1 - tt / 0.6));   // still spinning up as it goes
    if (f >= 1) cpHandBack(v, th);
  }
}
function cpPose(x, y, th, v, psi, dt) {
  const w = dt > 0 ? wrapAngle(psi - CP.psi) / dt : 0; CP.psi = psi;
  car.x = x; car.y = y; car.a = psi; car.w = w; car.vx = Math.sin(th) * v; car.vy = -Math.cos(th) * v;
  car.speed = v; car.slip = v > 3 ? wrapAngle(psi - th) : 0;
  const vl = car.vx * Math.cos(psi) + car.vy * Math.sin(psi);      // sideways, at the rear axle and the front
  car.rearSlide = Math.abs(vl - w * PH.lr); car.frontSlide = Math.abs(vl + w * PH.lf) * 0.6;
  car.hint = roadInfo(car.x, car.y, car.hint).i;
}
function cpBurn(dt) {                // standing still, the rears spinning: smoke blown out behind
  car.vx = car.vy = 0; car.speed = 0; car.w = 0; car.slip = 0;
  const W = wheels(), bx = -Math.sin(car.a) * 70, by = Math.cos(car.a) * 70;
  CP.smk += dt * 34;
  while (CP.smk >= 1) { CP.smk -= 1; const k = rand() < 0.5 ? 0 : 2; emitSmoke(W[k] + (rand() - 0.5) * 6, W[k + 1] + (rand() - 0.5) * 6, 0.75, bx, by); }
}
function cpGo() {
  if (CP.state !== 'wait') return;
  const pd = CP.pd, sp = CP.sp, eu = sp.u + CPK.out;
  const ex = pd.x + pd.tx * eu + pd.nx * sp.side * 22, ey = pd.y + pd.ty * eu + pd.ny * sp.side * 22;
  CP.path = [car.x, car.y, car.x + pd.tx * 80, car.y + pd.ty * 80, ex - pd.tx * 100, ey - pd.ty * 100, ex, ey];
  CP.len = bezLen(CP.path); CP.state = 'leave'; CP.t = 0; CP.smk = 0; ECON.armT = 0;
  econSave();
}
function cpHandBack(v, th) {         // back to the driver (or to you, if you're holding)
  Object.assign(car, { vx: Math.sin(th) * v, vy: -Math.cos(th) * v, a: th, w: 0, speed: v, slip: 0, prevW: null, prevF: null, orbit: null, cruiseMul: 1, driftT: 0 });
  Object.assign(AI, { latOff: roadInfo(car.x, car.y, car.hint).lat, latT: 0, pad: null, exitT: 0, postT: 0 });
  cpDrop();
  if (userHolding()) setHold(true);
}
function cpDrop() { if (CP.sp && CP.sp.car === CP) CP.sp.car = null; CP.pd = null; CP.sp = null; CP.state = ''; CP.path = null; }
function cpReset() { cpDrop(); CP.open = 0; CP.cam = 0; CP.bannerT = 0; }
function cpUpdateUI(dt) {            // the shop sliding up and away, the camera making room for it, the banner
  const want = CP.state === 'wait';
  CP.open = clamp(CP.open + dt * (want ? 2.6 : -3.5), 0, 1);
  CP.cam = clamp(CP.cam + dt * (want || (CP.state === 'park' && CP.t > CP.D * 0.6) ? 1.3 : -1.6), 0, 1);
  if (CP.bannerT > 0) CP.bannerT -= dt;
}

// exhaust pops: the throttle snaps shut at speed and the exhaust spits a flame
const POPS = [];
let lastSpin = 0;
function exhaustPops(dt) {
  const drop = lastSpin - CTL.spin; lastSpin = CTL.spin;
  if (car.speed > 150 && drop > 90 * dt * 60 && POPS.length < 5 && rand() < 0.55) {
    POPS.push({ t: 0, life: 0.07 + rand() * 0.08, s: 7 + rand() * 7, o: (rand() - 0.5) * 6 });
    if (rand() < 0.4) POPS.push({ t: -0.06 - rand() * 0.05, life: 0.06 + rand() * 0.05, s: 5 + rand() * 5, o: (rand() - 0.5) * 6 });
  }
  for (let i = POPS.length - 1; i >= 0; i--) { POPS[i].t += dt; if (POPS[i].t > POPS[i].life) POPS.splice(i, 1); }
}
// red streaks behind the tail lights at speed
const TRAIL = [];
function trailUpdate() {
  const fx = Math.sin(car.a), fy = -Math.cos(car.a), rx = -fy, ry = fx, b = CAR_L / 2 - 4, w = 10;
  TRAIL.push([car.x - fx * b - rx * w, car.y - fy * b - ry * w, car.x - fx * b + rx * w, car.y - fy * b + ry * w, car.speed]);
  if (TRAIL.length > 14) TRAIL.shift();
}
function drawTrails(k0) {
  if (TRAIL.length < 3 || car.speed < 140) return;
  ctx.setTransform(k0, 0, 0, k0, LCX - LCAMX * k0, LCY - LCAMY * k0);
  ctx.globalCompositeOperation = 'lighter'; ctx.lineCap = 'round';
  const n = TRAIL.length, f = clamp((car.speed - 140) / 160, 0, 1);
  for (let side = 0; side < 4; side += 2) for (let i = 1; i < n; i++) {
    const a = TRAIL[i - 1], b = TRAIL[i], k = i / n;
    ctx.globalAlpha = 0.32 * k * f; ctx.lineWidth = 1.2 + 2.2 * k; ctx.strokeStyle = '#ff3b2f';
    ctx.beginPath(); ctx.moveTo(a[side], a[side + 1]); ctx.lineTo(b[side], b[side + 1]); ctx.stroke();
  }
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; ctx.lineCap = 'butt';
}
// leaves kicked up when the car slides along the edge of the road
const KICK = [];
function kickLeaves(dt) {
  for (let i = KICK.length - 1; i >= 0; i--) {
    const q = KICK[i]; q.t += dt;
    if (q.t > q.life) { KICK.splice(i, 1); continue; }
    q.x += q.vx * dt; q.y += q.vy * dt; q.vx *= Math.exp(-2 * dt); q.vy *= Math.exp(-2 * dt); q.r += q.vr * dt;
  }
  if (!LEAVES || !LEAVES.length || car.speed < 120 || Math.abs(car.slip) < 0.25 || KICK.length > 18) return;
  const ri = roadInfo(car.x, car.y, car.hint);
  if (Math.abs(ri.lat) < ri.p.hw - 16 && !(!car.onAsphalt)) return;      // only out by the edges, where the leaves lie
  if (rand() > dt * 9) return;
  const W = wheels(), k = rand() < 0.5 ? 0 : 2, a = rand() * TAU, sp = 40 + rand() * 90;
  KICK.push({ x: W[k], y: W[k + 1], vx: -car.vx * 0.25 + Math.cos(a) * sp, vy: -car.vy * 0.25 + Math.sin(a) * sp, r: rand() * TAU, vr: (rand() - 0.5) * 14,
    t: 0, life: 0.7 + rand() * 0.6, img: LEAVES[(rand() * LEAVES.length) | 0], s: 6 + rand() * 4 });
}
function drawKick(k0) {
  for (const q of KICK) {
    const a = 1 - q.t / q.life, sc = 1 + 0.6 * Math.sin(Math.PI * q.t / q.life);   // up and back down
    const c = Math.cos(q.r) * k0 * sc, s2 = Math.sin(q.r) * k0 * sc;
    ctx.setTransform(c, s2, -s2, c, LCX + (q.x - LCAMX) * k0, LCY + (q.y - LCAMY) * k0);
    ctx.globalAlpha = Math.min(1, a * 1.6) * 0.8; ctx.drawImage(q.img, -q.s / 2, -q.s / 2, q.s, q.s);
  }
  ctx.globalAlpha = 1;
}

// ---------------------------------------------------------------- sakura petals in the air
// air: drifting down out of the trees on the wind; kick: thrown up and swirled about by your tyres
const PET = { air: [], kick: [], f: 0, wx: 26, wy: 12, n: 80, cap: 120 };
function spawnAirPetal(q, init) {
  const [x0, y0, x1, y1] = visibleRange(init ? 0 : 160), [a0, b0, a1, b1] = visibleRange(-10);
  for (let k = 0; k < 8; k++) {           // somewhere out of sight (at the start: anywhere), so it drifts in
    q.x = x0 + rand() * (x1 - x0); q.y = y0 + rand() * (y1 - y0);
    if (init || q.x < a0 || q.x > a1 || q.y < b0 || q.y > b1) break;
  }
  q.z = 40 + rand() * 260; q.vx = PET.wx; q.vy = PET.wy; q.vz = -(14 + rand() * 14); q.w = 0;
  q.r = rand() * TAU; q.vr = (rand() - 0.5) * 5; q.f = rand() * TAU; q.vf = 3 + rand() * 4; q.s = 6.5 + rand() * 3;
  q.c = (rand() * PETALS.length) | 0; q.t = 0; q.land = 0;
  return q;
}
function stepPetal(q, dt, term) {
  if (q.land) { q.land += dt; return; }
  q.t += dt;
  q.vz = Math.max(-term, q.vz - 130 * dt);
  const kd = 1 - Math.exp(-1.7 * dt); q.vx += (PET.wx - q.vx) * kd; q.vy += (PET.wy - q.vy) * kd;
  if (q.w) { const c = Math.cos(q.w * dt), sn = Math.sin(q.w * dt), vx = q.vx; q.vx = vx * c - q.vy * sn; q.vy = vx * sn + q.vy * c; q.w *= Math.exp(-0.9 * dt); }
  q.x += q.vx * dt; q.y += q.vy * dt; q.z += q.vz * dt; q.r += q.vr * dt; q.f += q.vf * dt;
  if (q.z <= 0) { q.z = 0; q.land = 1e-6; }
}
function updatePetals(dt) {
  if (!PETALS) return;
  const p = road.pts[car.hint], want = p && p.sk > 0 ? p.sk : 0;
  PET.f += (want - PET.f) * (1 - Math.exp(-dt / 1.2));
  PET.wx = 26 + Math.sin(T * 0.23) * 10; PET.wy = 12 + Math.cos(T * 0.31) * 8;
  const n = TIER ? 0 : Math.round(PET.n * PET.f);
  while (PET.air.length < n) PET.air.push(spawnAirPetal({}, PET.air.length < n * 0.8 && PET.f > 0.95));
  if (PET.air.length > n) PET.air.length = n;
  const [x0, y0, x1, y1] = visibleRange(200);
  for (const q of PET.air) {
    stepPetal(q, dt, 26);
    if (q.land > 1.4 || q.x < x0 || q.x > x1 || q.y < y0 || q.y > y1) spawnAirPetal(q, false);
  }
  for (let i = PET.kick.length - 1; i >= 0; i--) { const q = PET.kick[i]; stepPetal(q, dt, 34); if (q.land > 1.6) PET.kick.splice(i, 1); }
  // your tyres throw them up: lots in a drift, a few in the wake at speed
  if (!(p && p.sk > 0.3) || !car.onAsphalt || car.orbit) return;
  const drift = car.speed > 90 && Math.abs(car.slip) > 0.18, rate = drift ? 12 + 22 * Math.min(1, car.charge + 0.3) : car.speed > 170 ? 3 : 0;
  PET.acc = (PET.acc || 0) + rate * dt * p.sk;
  const W = wheels();
  while (PET.acc >= 1) {
    PET.acc -= 1;
    if (PET.kick.length >= PET.cap) PET.kick.shift();
    const k = rand() < 0.5 ? 0 : 2, a = rand() * TAU, sp = 30 + rand() * 90;
    PET.kick.push({ x: W[k] + (rand() - 0.5) * 8, y: W[k + 1] + (rand() - 0.5) * 8, z: 1, vx: -car.vx * 0.12 + Math.cos(a) * sp, vy: -car.vy * 0.12 + Math.sin(a) * sp,
      vz: 50 + rand() * (drift ? 120 : 50), w: (rand() < 0.5 ? -1 : 1) * (1.5 + rand() * 3.5), r: rand() * TAU, vr: (rand() - 0.5) * 9, f: rand() * TAU, vf: 4 + rand() * 6,
      s: 6.5 + rand() * 3.5, c: (rand() * PETALS.length) | 0, t: 0, land: 0 });
  }
}
// perspective for things up in the air (stronger than the map's own, so the height shows)
const kAir = h => LZ * TORII.cam / (TORII.cam - Math.min(h, 520));
function drawPetalList(list) {
  for (const q of list) {
    const k = kAir(q.z), sx = LCX + (q.x - LCAMX) * k, sy = LCY + (q.y - LCAMY) * k, sz = q.s * k;
    if (sx < -sz || sy < -sz || sx > SW + sz || sy > SH + sz) continue;
    const L = lampLight(q.x, q.y), set = L > 0.45 ? PETALS.lit : L > 0.15 ? PETALS.mid : PETALS.dark;
    const fade = q.land ? Math.max(0, 1 - q.land / 1.3) : Math.min(1, q.t * 3), flip = 0.25 + 0.75 * Math.abs(Math.cos(q.f));
    const c = Math.cos(q.r), sn = Math.sin(q.r);
    ctx.globalAlpha = 0.92 * fade;
    ctx.setTransform(c * flip, sn * flip, -sn, c, sx, sy);
    ctx.drawImage(set[q.c], -sz / 2, -sz / 2, sz, sz);
  }
  ctx.globalAlpha = 1;
}
// the gates over the road (above the cars), coloured by the lanterns' light where they stand
function drawTorii() {
  if (!PETALS) return;
  const [x0, y0, x1, y1] = visibleRange(160), gates = [];
  for (const [i0, i1] of roadRuns(x0, y0, x1, y1)) for (let i = i0; i <= i1; i++) {
    const j = i % TORII.block;
    if (j < TORII.from || j > TORII.to) continue;
    const p = toriiAt(i);
    if (p) gates.push(p);
  }
  if (!gates.length) return;
  const k0 = LZ;
  ctx.setTransform(k0, 0, 0, k0, LCX - LCAMX * k0, LCY - LCAMY * k0);
  for (const p of gates) {
    const L = clamp(Math.max(lampLight(p.x + p.nx * p.wr, p.y + p.ny * p.wr), lampLight(p.x - p.nx * p.wl, p.y - p.ny * p.wl)) * 1.25, 0, 1);
    const mix = (a, b) => 'rgb(' + Math.round(lerp(a[0], b[0], L)) + ',' + Math.round(lerp(a[1], b[1], L)) + ',' + Math.round(lerp(a[2], b[2], L)) + ')';
    const cols = [mix([128, 36, 32], [226, 74, 42]), mix([100, 26, 26], [184, 50, 32]), mix([26, 20, 24], [50, 34, 34]), mix([34, 24, 26], [74, 44, 36]), mix([18, 14, 16], [34, 24, 24])];
    for (const [key, poly] of toriiPolys(p)) { toriiPath(ctx, p, poly, 0, 0); ctx.fillStyle = cols[key]; ctx.fill(); }
    // a sheen along the top beam and down the posts
    const f = TORII.f, vk = TORII.H * f, vs = (TORII.H - 8) * f, Lw = p.wl - 3, Rw = p.wr - 3;
    ctx.lineWidth = 1.4; ctx.strokeStyle = mix([70, 52, 62], [150, 104, 88]);
    ctx.beginPath(); ctx.moveTo(p.x - p.nx * (Lw + 8) + p.tx * (vk + 1.6), p.y - p.ny * (Lw + 8) + p.ty * (vk + 1.6)); ctx.lineTo(p.x + p.nx * (Rw + 8) + p.tx * (vk + 1.6), p.y + p.ny * (Rw + 8) + p.ty * (vk + 1.6)); ctx.stroke();
    ctx.strokeStyle = mix([160, 60, 50], [255, 132, 92]); ctx.lineWidth = 1.2;
    for (const u of [-Lw, Rw]) { ctx.beginPath(); ctx.moveTo(p.x + p.nx * (u - 1.6) + p.tx * 3.4, p.y + p.ny * (u - 1.6) + p.ty * 3.4); ctx.lineTo(p.x + p.nx * (u - 1.6) + p.tx * (vs - 2.6), p.y + p.ny * (u - 1.6) + p.ty * (vs - 2.6)); ctx.stroke(); }
  }
}

// ---------------------------------------------------------------- particles
const flying = [];     // leaves in the air
const smoke = [], dust = [], sparks = [], birdsAir = [];
function recycle(arr, cap) {             // full: reuse the oldest puff so the newest always shows
  if (arr.length < cap) return null;
  let best = 0, bt = -1;
  for (let i = 0; i < arr.length; i++) { const t = arr[i].life / arr[i].max; if (t > bt) { bt = t; best = i; } }
  return best;
}
function emitSmoke(x, y, c, svx, svy) {        // (svx, svy: how what it comes off is moving; your car, if not given)
  const ri = recycle(smoke, TIER ? 14 : 24);
  if (ri !== null) { smoke[ri] = smoke[smoke.length - 1]; smoke.pop(); }
  const bx = svx === undefined ? car.vx : svx, by = svy === undefined ? car.vy : svy;
  smoke.push({ x: x + (rand() - 0.5) * 4, y: y + (rand() - 0.5) * 4,
    vx: -bx * 0.12 + (rand() - 0.5) * 26, vy: -by * 0.12 + (rand() - 0.5) * 26,
    r: 7 + rand() * 5 + c * 8, gr: 22 + rand() * 14 + c * 36, life: 0, max: 0.7 + rand() * 0.4 + c * 0.95,
    a: 0.25 + c * 0.22, warm: c > 0.65 && rand() < (c - 0.6) * 1.6, lit: lampLight(x, y) });
}
function emitDust(x, y, c) {
  if (dust.length > 64) return;
  dust.push({ x, y, vx: (rand() - 0.5) * 40 + car.vx * 0.05, vy: (rand() - 0.5) * 40 + car.vy * 0.05,
    r: 6 + rand() * 6, gr: 18 + rand() * 18 * c, life: 0, max: 0.7 + rand() * 0.6, a: 0.22 + c * 0.18 });
}
function emitSpark(x, y, vx, vy, hot) {
  if (sparks.length > 80) return;
  sparks.push({ x, y, vx, vy, life: 0, max: 0.2 + rand() * 0.3, hot });
}
function launchLeaf(L, drift, spF) {
  if (flying.length > (TIER ? 60 : 120)) return;
  let dx = L.x - car.x, dy = L.y - car.y, d = Math.hypot(dx, dy) || 1;
  dx /= d; dy /= d;
  const s = car.speed || 1, ux = car.vx / s, uy = car.vy / s, fwd = dx * ux + dy * uy;
  dx -= ux * fwd * 0.55; dy -= uy * fwd * 0.55;
  d = Math.hypot(dx, dy) || 1; dx /= d; dy /= d;
  const sp = (60 + rand() * 150) * (0.45 + 0.55 * spF) * (1 + 0.8 * drift);
  flying.push({ x: L.x, y: L.y, z: 0.5, gh: 0, vx: dx * sp + car.vx * 0.3, vy: dy * sp + car.vy * 0.3,
    vz: (40 + rand() * 110) * (0.6 + 0.6 * drift + 0.2 * spF), r: L.r, vr: (rand() - 0.5) * 16,
    f: rand() * TAU, vf: 5 + rand() * 9, s: L.s, t: L.t, check: 0 });
}
function dropLeaves(t, n, baseH) {
  const set = t.bush ? BUSH_LEAVES : (t.set >= 0 ? TREE_LEAVES[t.set] : null);
  if (!set) return;
  for (let k = 0; k < n && flying.length < (TIER ? 66 : 130); k++) {
    const a = rand() * TAU, rr = rand() * t.size * 0.35;
    flying.push({ x: t.x + Math.cos(a) * rr, y: t.y + Math.sin(a) * rr, z: baseH + t.h * (0.6 + rand() * 0.4), gh: baseH,
      vx: t.px * (20 + rand() * 40) + (rand() - 0.5) * 30, vy: t.py * (20 + rand() * 40) + (rand() - 0.5) * 30,
      vz: rand() * 30, r: rand() * TAU, vr: (rand() - 0.5) * 8, f: rand() * TAU, vf: 4 + rand() * 6,
      s: 17 + rand() * 7, t: set[(rand() * set.length) | 0], check: 0 });
  }
}
function landLeaf(q) {
  if (q.gh > 0) return;                       // landed on the plateau: let it go
  const ri = roadInfo(q.x, q.y), p = ri.p;
  if (ri.lat < -p.wl + 2 || ri.lat > p.wr - 2) return;
  const ch = getChunk(Math.floor(q.x / CS), Math.floor(q.y / CS), false);
  if (!ch || !ch.grid) return;
  stampLeaf(addLeaf(ch, q.x, q.y, q.r, q.s, q.t));
}
function updateParticles(dt) {
  for (let i = flying.length - 1; i >= 0; i--) {
    const q = flying[i];
    q.vz -= 260 * dt;
    if (q.vz < -42) q.vz = lerp(q.vz, -42, 1 - Math.exp(-3 * dt));
    const drag = Math.exp(-2.2 * dt); q.vx *= drag; q.vy *= drag;
    q.x += (q.vx + Math.cos(q.f) * 16) * dt; q.y += (q.vy + Math.sin(q.f * 0.7) * 10) * dt; q.z += q.vz * dt;
    q.r += q.vr * dt; q.vr *= Math.exp(-0.5 * dt); q.f += q.vf * dt;
    if (q.gh > 0 && (q.check -= dt) < 0) {     // falling from the rim into the canyon?
      q.check = 0.15;
      const ri = roadInfo(q.x, q.y), p = ri.p;
      if (ri.lat > -(p.wl + p.rl) && ri.lat < p.wr + p.rr) q.gh = 0;
    }
    if (q.z <= q.gh && q.vz < 0) { landLeaf(q); flying[i] = flying[flying.length - 1]; flying.pop(); }
  }
  const upd = (arr, drag, wind) => {
    for (let i = arr.length - 1; i >= 0; i--) {
      const q = arr[i];
      q.life += dt;
      if (q.life >= q.max) { arr[i] = arr[arr.length - 1]; arr.pop(); continue; }
      const d = Math.exp(-drag * dt); q.vx *= d; q.vy *= d;
      q.x += (q.vx + wind) * dt; q.y += q.vy * dt;
      if (q.r !== undefined) { q.r += q.gr * dt; q.gr *= Math.exp(-1.1 * dt); }
    }
  };
  upd(smoke, 1.6, 7); upd(dust, 1.8, 5); upd(sparks, 3.2, 0);
}
function blowLeaves() {
  if (car.speed < 30) return;
  const drift = car.speed > 120 ? clamp(Math.abs(car.slip) / 0.6, 0, 1) : 0;
  const spF = clamp(car.speed / CRUISE, 0, 1);
  const rb = 22 + 16 * spF + 20 * drift;
  const hit = [];
  leavesInCircle(car.x, car.y, rb, L => hit.push(L));
  if (drift > 0.2) leavesInCircle(car.x, car.y, rb * 1.75, L => { if (rand() < 0.1 * drift) hit.push(L); });
  if (!hit.length) return;
  const killed = [];
  for (const L of hit) if (killLeaf(L)) { killed.push(L); launchLeaf(L, drift, spF); }
  const again = new Set();
  for (const L of killed) leavesInCircle(L.x, L.y, L.s * 0.6 + 7, N => { if (N.alive) again.add(N); });
  for (const N of again) stampLeaf(N);
}

// ---------------------------------------------------------------- nature
function shakeTreesNear(x, y, R, power) {
  forChunksInRect(x - R, y - R, x + R, y + R, ch => {
    if (!ch.trees) return;
    for (const list of [ch.trees, ch.ftrees, ch.bushes]) for (const t of list) {
      const dx = t.x - x, dy = t.y - y, d = Math.hypot(dx, dy);
      if (d > R) continue;
      const k = 1 - d / R;
      t.px = dx / (d || 1); t.py = dy / (d || 1); t.sv += k * power; t.cool = 0.4; ACTIVE.add(t);
      if (rand() < k * power * 0.8) dropLeaves(t, 1 + ((k * power * 4) | 0), list === ch.trees ? WALL_H : 0);
    }
  });
}
const ACTIVE = new Set();          // trees/bushes that are currently swaying
function springTrees(dt) {
  for (const t of ACTIVE) {
    t.sv += (-38 * t.sa - 3.2 * t.sv) * dt; t.sa += t.sv * dt; t.cool -= dt;
    if (Math.abs(t.sa) < 0.0004 && Math.abs(t.sv) < 0.002 && t.cool <= 0) { t.sa = 0; t.sv = 0; ACTIVE.delete(t); }
  }
}
function reactTree(t, R, spF, drift, dt, baseH) {
  if (!ACTIVE.has(t)) t.cool -= dt;
  if (spF < 0.25 || t.cool > 0) return;
  const dx = t.x - car.x, dy = t.y - car.y, d2 = dx * dx + dy * dy;
  if (d2 > R * R) return;
  const d = Math.sqrt(d2) || 1, k = 1 - d / R, imp = k * k * spF * (0.9 + 1.4 * drift) * 1.4;
  t.px = dx / d; t.py = dy / d; t.sv += imp; t.cool = 0.5; ACTIVE.add(t);
  if (rand() < imp * 1.5) dropLeaves(t, 1 + ((imp * 5) | 0), baseH);
}
function takeOff(flock) {
  for (const b of flock.birds) {
    if (b.flying) continue;
    b.flying = true; b.delay = rand() * 0.22;
    const i = b.ch.birds.indexOf(b); if (i >= 0) b.ch.birds.splice(i, 1);
    birdsAir.push(b);
  }
}
function updateNature(dt) {
  const spF = clamp(car.speed / CRUISE, 0, 1.2), drift = clamp(Math.abs(car.slip) / 0.5, 0, 1);
  springTrees(dt);
  forChunksInRect(car.x - 170, car.y - 170, car.x + 170, car.y + 170, ch => {
    if (!ch.trees) return;
    for (const t of ch.trees) reactTree(t, 150, spF, drift, dt, WALL_H);
    for (const t of ch.ftrees) reactTree(t, 95, spF, drift, dt, 0);
    for (const b of ch.bushes) reactTree(b, 52, spF, drift, dt, 0);
  });
  for (const ch of VIS) {
    if (!ch.birds) continue;
    let scared = null;
    for (const b of ch.birds) {
      b.hop -= dt; if (b.peck > 0) b.peck -= dt;
      if (b.hop < 0) { b.hop = 0.6 + rand() * 2.5; b.a += (rand() - 0.5) * 1.4; b.peck = 0.25; }
      if (!scared && car.speed > 40 && Math.hypot(b.x - car.x, b.y - car.y) < 175) scared = b.flock;
    }
    if (scared) takeOff(scared);
  }
  for (let i = birdsAir.length - 1; i >= 0; i--) {
    const b = birdsAir[i];
    if (b.delay > 0) {
      b.delay -= dt;
      if (b.delay <= 0) {
        let dx = b.x - car.x, dy = b.y - car.y; const d = Math.hypot(dx, dy) || 1; dx /= d; dy /= d;
        const sp = 130 + rand() * 80, ang = Math.atan2(dy, dx) + (rand() - 0.5) * 1.4;
        b.vx = Math.cos(ang) * sp + car.vx * 0.25; b.vy = Math.sin(ang) * sp + car.vy * 0.25; b.vz = 70 + rand() * 60;
        b.a = Math.atan2(b.vy, b.vx) + Math.PI / 2; b.life = 0;
      }
      continue;
    }
    b.life += dt; b.t += dt * (10 + (b.z < 120 ? 3 : 0));
    b.z += b.vz * dt; b.vz = Math.max(25, b.vz - 12 * dt);
    b.x += b.vx * dt; b.y += b.vy * dt;
    if (b.life > 9) { birdsAir[i] = birdsAir[birdsAir.length - 1]; birdsAir.pop(); }
  }
}

// ---------------------------------------------------------------- effects from the car
let SKID_N = 0;
function wheels() {
  const fx = Math.sin(car.a), fy = -Math.cos(car.a), rx = -fy, ry = fx;
  return [car.x - rx * 12 - fx * 18, car.y - ry * 12 - fy * 18, car.x + rx * 12 - fx * 18, car.y + ry * 12 - fy * 18];
}
function frontWheels() {
  const fx = Math.sin(car.a), fy = -Math.cos(car.a), rx = -fy, ry = fx;
  return [car.x - rx * 12 + fx * 18, car.y - ry * 12 + fy * 18, car.x + rx * 12 + fx * 18, car.y + ry * 12 + fy * 18];
}
function skid(x1, y1, x2, y2, amt, asphalt) {
  SKID_N++;
  const col = asphalt ? 'rgba(18,16,22,' + (0.16 + 0.3 * amt).toFixed(3) + ')' : 'rgba(46,38,24,' + (0.14 + 0.24 * amt).toFixed(3) + ')';
  forChunksInRect(Math.min(x1, x2) - 4, Math.min(y1, y2) - 4, Math.max(x1, x2) + 4, Math.max(y1, y2) + 4, ch => {
    if (!ch.fg) return;
    const g = ch.fg;
    g.setTransform(ch.res, 0, 0, ch.res, -ch.ox * ch.res, -ch.oy * ch.res);
    g.lineCap = 'butt'; g.lineWidth = 5; g.strokeStyle = col;
    g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.stroke();
    markDirty(ch, Math.min(x1, x2) - 3, Math.min(y1, y2) - 3, Math.max(x1, x2) + 3, Math.max(y1, y2) + 3);
  });
}
function emitEffects(dt) {
  const drifting = car.speed > 110 && Math.abs(car.slip) > 0.16;
  if (drifting) { car.driftT += dt; car.noDrift = 0; }
  else { car.noDrift += dt; if (car.noDrift > 0.3) car.driftT = 0; }
  car.charge = lerp(car.charge, clamp(car.driftT / 2.2, 0, 1), 1 - Math.exp(-4 * dt));
  const W = wheels(), onDirt = car.onAsphalt && car.dirt > 0.5, hard = car.onAsphalt && !onDirt;   // on asphalt or out on the dirt
  // the rear tyres burn in proportion to how fast the rubber slides over the road (wheelspin + sideways)
  const burn = car.speed > 30 ? clamp((car.rearSlide - 45) / 240, 0, 1.4) : 0;
  if (burn > 0) {
    const amt = Math.min(1, burn);
    if (car.prevW) { skid(car.prevW[0], car.prevW[1], W[0], W[1], amt, hard); skid(car.prevW[2], car.prevW[3], W[2], W[3], amt, hard); }
    car.prevW = W;
    car.smokeAcc += dt * (10 + 28 * car.charge) * burn * (hard ? 1 : 0.35);
    if (onDirt) { car.dustAcc += dt * 46 * amt; while (car.dustAcc >= 1) { car.dustAcc -= 1; const k = rand() < 0.5 ? 0 : 2; emitDust(W[k], W[k + 1], 0.6 + 0.4 * amt); } }   // a dirt drift throws up a cloud
    while (car.smokeAcc >= 1) { car.smokeAcc -= 1; const k = rand() < 0.5 ? 0 : 2; emitSmoke(W[k], W[k + 1], car.charge); }
    if (car.charge > 0.42 && hard) {
      car.sparkAcc += dt * 75 * smooth(clamp((car.charge - 0.42) / 0.58, 0, 1)) * amt;
      while (car.sparkAcc >= 1) {
        car.sparkAcc -= 1;
        const k = rand() < 0.5 ? 0 : 2, sp = 60 + rand() * 170, a = rand() * TAU;
        emitSpark(W[k], W[k + 1], -car.vx * 0.25 + Math.cos(a) * sp, -car.vy * 0.25 + Math.sin(a) * sp, car.charge > 0.9 && rand() < 0.5);
      }
    }
  } else car.prevW = null;
  // the fronts only mark when they scrub hard (big countersteer, pushing wide)
  if (car.frontSlide > 80 && car.speed > 60) {
    const F = frontWheels(), amt = clamp((car.frontSlide - 80) / 220, 0, 0.6);
    if (car.prevF) { skid(car.prevF[0], car.prevF[1], F[0], F[1], amt, hard); skid(car.prevF[2], car.prevF[3], F[2], F[3], amt, hard); }
    car.prevF = F;
  } else car.prevF = null;
  if ((!car.onAsphalt || onDirt) && car.speed > 90) {
    car.dustAcc += dt * (onDirt ? 10 : 24);
    while (car.dustAcc >= 1) { car.dustAcc -= 1; const k = rand() < 0.5 ? 0 : 2; emitDust(W[k], W[k + 1], 0.5); }
  }
  // dust kicked up when sliding close to the cliffs
  const ri = roadInfo(car.x, car.y, car.hint), p = ri.p;
  const dR = p.wr - ri.lat, dL = p.wl + ri.lat;
  if (car.speed > 150 && Math.min(dR, dL) < CAR_R + 16) {
    car.grazeAcc += dt * 30;
    const side = dR < dL ? 1 : -1, w = side > 0 ? p.wr : -p.wl;
    while (car.grazeAcc >= 1) { car.grazeAcc -= 1; emitDust(p.x + p.nx * w + (rand() - 0.5) * 14, p.y + p.ny * w + (rand() - 0.5) * 14, 0.7); }
  }
}

// ---------------------------------------------------------------- camera & world management
const cam = { x: 0, y: 0, z: 1, shake: 0, sx: 0, sy: 0 };
let frameN = 0;
function visibleRange(margin) {
  const z = ZOOM * cam.z, hw = SW / 2 / z + margin, hh = SH / 2 / z + margin;
  return [cam.x - hw, cam.y - hh, cam.x + hw, cam.y + hh];
}
function updateCamera(dt, snap) {
  const vh = SH / (ZOOM * cam.z);
  const tx = car.x + car.vx * 0.2, ty = car.y + car.vy * 0.2 - vh * 0.16 + (CP.cam > 0 ? vh * (0.66 - shopTopFrac() / 2) * smooth(CP.cam) : 0);
  const k = snap ? 1 : 1 - Math.exp(-3.2 * dt);
  cam.x += (tx - cam.x) * k; cam.y += (ty - cam.y) * k;
  cam.shake = Math.max(0, cam.shake - dt * 2.2);
  const s = cam.shake * cam.shake * 18;
  cam.sx = (rand() - 0.5) * s; cam.sy = (rand() - 0.5) * s;
}
function manageChunks() {
  frameN++;
  const [x0, y0, x1, y1] = visibleRange(60);
  ensureRoad(y0 - 2400);
  if (LAB.on && LAB.plain) { if (frameN % 600 === 0) trimRoad(); return; }   // the plain lab draws the road itself
  const cx0 = Math.floor(x0 / CS), cx1 = Math.floor(x1 / CS), cy0 = Math.floor(y0 / CS), cy1 = Math.floor(y1 / CS);
  VIS.length = 0;
  for (let cy = cy0; cy <= cy1; cy++) for (let cx = cx0; cx <= cx1; cx++) VIS.push(getChunk(cx, cy, true));
  // build what is missing on screen first (nearest first), then the row ahead; a few ms per frame
  BAKEQ.length = 0;
  for (const ch of VIS) if (needsBake(ch)) BAKEQ.push(ch);
  const d = ch => Math.abs(ch.x0 + CS / 2 - cam.x) + Math.abs(ch.y0 + CS / 2 - cam.y);
  BAKEQ.sort((a, b) => d(a) - d(b));
  for (let cx = cx0; cx <= cx1; cx++) { const ch = getChunk(cx, cy0 - 1, true); if (needsBake(ch)) BAKEQ.push(ch); }
  pumpBakes(READY ? clamp(FRAME_MS * 0.22, 1.2, 4) : 10, READY ? clamp(Math.round(FRAME_MS / 2.8), 2, 6) : 1e9);
  if (frameN % 90 === 0) {
    for (const [k, ch] of chunks) {
      if ((Math.abs(ch.x0 + CS / 2 - cam.x) > 1150 || Math.abs(ch.y0 + CS / 2 - cam.y) > 1700) && !labKeeps(ch)) {
        chunks.delete(k); DIRTY.delete(ch);
        if (JOBCH === ch) { JOB = null; JOBCH = null; }
        releaseChunk(ch);
      } else if (ch.comp && !ch.frozen && ch.maxI >= 0 && ch.maxI < car.hint - 160) {
        // the road here is behind us for good: keep the finished picture, drop the layers it was made from
        DIRTY.delete(ch); ch.dirty = null;
        releaseCanvas(ch.top); releaseCanvas(ch.floor); releaseCanvas(ch.leafC);
        ch.top = ch.floor = ch.leafC = null; ch.fg = ch.lg = null; ch.frozen = true;
      }
    }
  }
  if (frameN % 600 === 0) trimRoad();
}

// ---------------------------------------------------------------- ambience
const fogs = [], skyLeaves = [], motes = [];
function spawnFog(f, init) {
  const [x0, y0, x1, y1] = visibleRange(0), w = x1 - x0, h = y1 - y0;
  f.r = 600 + rand() * 400; f.a = 0.06 + rand() * 0.07; f.vx = 6 + rand() * 10; f.vy = -2 - rand() * 4;
  f.x = x0 - w * 0.3 + rand() * w * 1.6;
  f.y = init ? y0 - h * 0.2 + rand() * h * 1.4 : y0 - f.r - rand() * h * 0.5;
  return f;
}
function spawnSkyLeaf(q, init) {
  const [x0, y0, x1, y1] = visibleRange(0), w = x1 - x0, h = y1 - y0;
  q.z = 300 + rand() * 300; q.x = x0 - 60 + rand() * (w + 120);
  q.y = init ? y0 + rand() * h : y0 - 80 - rand() * 200;
  q.vx = 16 + rand() * 22; q.vy = 14 + rand() * 18; q.r = rand() * TAU; q.vr = (rand() - 0.5) * 2.4;
  q.f = rand() * TAU; q.vf = 2 + rand() * 3; q.s = 30 + rand() * 14; q.t = ROAD_LEAVES[(rand() * ROAD_LEAVES.length) | 0];
  return q;
}
function spawnMote(m, init) {
  const [x0, y0, x1, y1] = visibleRange(0);
  m.z = 120 + rand() * 400; m.x = x0 + rand() * (x1 - x0); m.y = init ? y0 + rand() * (y1 - y0) : y0 - rand() * 120;
  m.vx = 4 + rand() * 8; m.vy = -6 - rand() * 8; m.s = 7 + rand() * 10; m.ph = rand() * TAU;
  return m;
}
function initAmbience() {
  for (let i = 0; i < 14; i++) skyLeaves.push(spawnSkyLeaf({}, true));
  for (let i = 0; i < 18; i++) motes.push(spawnMote({}, true));
}
function updateAmbience(dt) {
  const [x0, y0, x1, y1] = visibleRange(0), h = y1 - y0, w = x1 - x0;
  for (const f of fogs) {
    f.x += f.vx * dt; f.y += f.vy * dt;
    if (f.y - f.r > y1 + 260 || f.x - f.r > x1 + 400 || f.x + f.r < x0 - 900 || f.y + f.r < y0 - h * 1.3) spawnFog(f, false);
  }
  for (const q of skyLeaves) {
    q.x += (q.vx + Math.sin(q.f) * 14) * dt; q.y += q.vy * dt; q.r += q.vr * dt; q.f += q.vf * dt;
    if (q.y > y1 + 220 || q.x > x1 + 260 || q.y < y0 - 600 || q.x < x0 - 600) spawnSkyLeaf(q, false);
  }
  for (const m of motes) {
    m.x += m.vx * dt; m.y += m.vy * dt; m.ph += dt * 1.7;
    if (m.y > y1 + 150 || m.y < y0 - 300 || m.x > x1 + 150 || m.x < x0 - 150) spawnMote(m, false);
  }
  void w;
}

// ---------------------------------------------------------------- rendering
let OV = null;
function buildOverlay() {
  const w = SW, h = SH;
  if (OV && OV.width === w && OV.height === h) return;
  OV = mk(w, h);
  const g = OV.getContext('2d');
  let gr = g.createRadialGradient(w * 0.05, h * 0.02, 0, w * 0.05, h * 0.02, Math.max(w, h) * 0.95);
  gr.addColorStop(0, 'rgba(255,214,150,0.32)'); gr.addColorStop(0.5, 'rgba(255,200,140,0.10)'); gr.addColorStop(1, 'rgba(255,190,130,0)');
  g.fillStyle = gr; g.fillRect(0, 0, w, h);
  gr = g.createLinearGradient(0, 0, w, h);
  gr.addColorStop(0.5, 'rgba(60,48,120,0)'); gr.addColorStop(1, 'rgba(60,48,120,0.24)');
  g.fillStyle = gr; g.fillRect(0, 0, w, h);
  gr = g.createRadialGradient(w / 2, h * 0.56, Math.min(w, h) * 0.32, w / 2, h * 0.56, Math.hypot(w, h) * 0.62);
  gr.addColorStop(0, 'rgba(8,6,18,0)'); gr.addColorStop(1, 'rgba(8,6,18,0.36)');
  g.fillStyle = gr; g.fillRect(0, 0, w, h);
}
const WALLC = [], CONCC = [];
for (let i = 0; i <= 24; i++) {
  const b = i / 24;
  WALLC.push('rgb(' + Math.round(lerp(70, 212, b)) + ',' + Math.round(lerp(54, 158, b)) + ',' + Math.round(lerp(80, 106, b)) + ')');
  CONCC.push('rgb(' + Math.round(lerp(88, 206, b)) + ',' + Math.round(lerp(92, 206, b)) + ',' + Math.round(lerp(100, 198, b)) + ')');
}
let LZ = 1, LCX = 0, LCY = 0, LCAMX = 0, LCAMY = 0;
function layerK(h) { return LZ * persp(h); }
function setLayer(h) { const k = layerK(h); ctx.setTransform(k, 0, 0, k, LCX - LCAMX * k, LCY - LCAMY * k); return k; }
function drawRotated(img, x, y, w, h, rot, k) {
  const c = Math.cos(rot) * k, s = Math.sin(rot) * k;
  ctx.setTransform(c, s, -s, c, LCX + (x - LCAMX) * k, LCY + (y - LCAMY) * k);
  ctx.drawImage(img, -w / 2, -h / 2, w, h);
}
function onScreen(x, y, r, k) {
  const sx = LCX + (x - LCAMX) * k, sy = LCY + (y - LCAMY) * k, rr = r * k;
  return sx > -rr && sx < SW + rr && sy > -rr && sy < SH + rr;
}

function drawWorld() {
  const k0 = layerK(0);
  let full = true;
  for (const ch of VIS) if (!(ch.comp || (ch.topDone && !ch.canyon))) { full = false; break; }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (!full) { ctx.fillStyle = '#0b1210'; ctx.fillRect(0, 0, SW, SH); }
  const exact = Math.abs(k0 - RES) < 1e-7;     // chunk pixels == screen pixels: plain copies, no resampling
  if (!exact) setLayer(0);
  for (const ch of VIS) {
    const c = ch.comp || (ch.topDone && !ch.canyon ? ch.top : null);
    if (!c) continue;
    if (exact) ctx.drawImage(c, LCX + Math.round((ch.ox - LCAMX) * k0), LCY + Math.round((ch.oy - LCAMY) * k0));
    else ctx.drawImage(c, ch.ox, ch.oy, ch.ext, ch.ext);
  }
  return k0;
}
function drawFloorShadows() {
  ctx.fillStyle = '#1b0f2f';
  setLayer(0);
  for (const b of birdsAir) {
    if (b.delay > 0 || b.z > 260) continue;
    ctx.globalAlpha = 0.25 * (1 - b.z / 260);
    const sl = b.z * SHADOW_K;
    ctx.beginPath(); ctx.ellipse(b.x + SUN_X * sl, b.y + SUN_Y * sl, 6, 3.5, b.a, 0, TAU); ctx.fill();
  }
  ctx.globalAlpha = 1;
}
function drawBird(b, k, sx, sy, flyingNow) {
  const sz = b.size * k;
  ctx.setTransform(Math.cos(b.a) * sz, Math.sin(b.a) * sz, -Math.sin(b.a) * sz, Math.cos(b.a) * sz, sx, sy);
  ctx.fillStyle = '#2a2632';
  if (flyingNow) {
    const span = 11 * (0.3 + 0.7 * Math.abs(Math.sin(b.t))), sweep = Math.cos(b.t) * 2;
    ctx.beginPath();
    ctx.moveTo(0, -1); ctx.quadraticCurveTo(-span * 0.5, -3 + sweep, -span, 1 + sweep); ctx.quadraticCurveTo(-span * 0.45, 1.5, 0, 2.5);
    ctx.quadraticCurveTo(span * 0.45, 1.5, span, 1 + sweep); ctx.quadraticCurveTo(span * 0.5, -3 + sweep, 0, -1);
    ctx.fill();
  }
  ctx.beginPath(); ctx.ellipse(0, 0.5, 2.3, 4.6, 0, 0, TAU); ctx.fill();
  const peck = !flyingNow && b.peck > 0 ? 1.6 : 0;
  ctx.beginPath(); ctx.arc(0, -4.6 - peck, 1.9, 0, TAU); ctx.fill();
  ctx.beginPath(); ctx.moveTo(-1.6, 4); ctx.lineTo(0, 8); ctx.lineTo(1.6, 4); ctx.fill();
}
function drawSittingBirds(k0) {
  for (const ch of VIS) {
    if (!ch.birds) continue;
    for (const b of ch.birds) {
      if (!onScreen(b.x, b.y, 20, k0)) continue;
      setLayer(0);
      ctx.globalAlpha = 0.25; ctx.fillStyle = '#1b0f2f';
      ctx.beginPath(); ctx.ellipse(b.x + 1.5, b.y + 1.2, 3, 5, b.a, 0, TAU); ctx.fill();
      ctx.globalAlpha = 1;
      drawBird(b, k0, LCX + (b.x - LCAMX) * k0, LCY + (b.y - LCAMY) * k0, false);
    }
  }
}

function drawFlyingLeaves(upper) {
  for (const q of flying) {
    const above = q.z > WALL_H - 4;
    if (above !== upper) continue;
    const k = layerK(q.z), img = LEAVES[q.t];
    if (!onScreen(q.x, q.y, q.s, k)) continue;
    const flip = 0.25 + 0.75 * Math.abs(Math.cos(q.f));
    const c = Math.cos(q.r) * k, s = Math.sin(q.r) * k;
    ctx.setTransform(c * flip, s * flip, -s, c, LCX + (q.x - LCAMX) * k, LCY + (q.y - LCAMY) * k);
    ctx.drawImage(img, -q.s / 2, -q.s / 2, q.s, q.s);
  }
}
function roundRect(x, y, w, h, r) {
  ctx.beginPath();
  if (ctx.roundRect) { ctx.roundRect(x, y, w, h, r); return; }
  ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath();
}
// how much street-lamp light falls on a point (the same falloff the map was lit with)
function lampLight(x, y) {
  const ch = getChunk(Math.floor(x / CS), Math.floor(y / CS), false);
  if (!ch || !ch.lamps) return 0;
  let I = 0;
  for (const L of ch.lamps) {
    const dx = x - L.lx, dy = y - L.ly, d2 = dx * dx + dy * dy;
    if (d2 >= L.r * L.r) continue;
    const t = Math.sqrt(d2) / L.r;
    I += L.k * (t < 0.35 ? 0.95 - t / 0.35 * 0.4 : t < 0.7 ? 0.55 - (t - 0.35) / 0.35 * 0.39 : 0.16 * (1 - t) / 0.3);
  }
  return Math.min(1, I);
}
function drawCar(k0) {
  const C = CARS[carIdx], L = CAR_L, Wd = C.w;
  const c = Math.cos(car.a) * k0, s = Math.sin(car.a) * k0;
  const at = (x, y) => ctx.setTransform(c, s, -s, c, LCX + (x - LCAMX) * k0, LCY + (y - LCAMY) * k0);
  const sl = CAR_H * SHADOW_K * 0.35;          // night: the shadow sits under the car
  at(car.x + SUN_X * sl, car.y + SUN_Y * sl);
  ctx.globalAlpha = 0.5;
  ctx.drawImage(C.sh, -Wd * C.kx / 2, -L * C.ky / 2, Wd * C.kx, L * C.ky);
  ctx.globalAlpha = 1;
  // headlights throwing light down the road, tail lights (brighter on the brakes)
  ctx.globalCompositeOperation = 'lighter';
  at(car.x, car.y); ctx.globalAlpha = 0.6;
  ctx.drawImage(BEAM, -58, -L / 2 - 200, 116, 222);
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  // tyres under the body: the fronts turn with the real steering, so countersteer shows at the edges
  car.steerVis += (CTL.d - car.steerVis) * 0.35;
  ctx.fillStyle = '#17161a';
  const tw = 5.2, tl = 11.5, tx = Wd / 2 - 3.4;
  for (const sd of [-1, 1]) {
    ctx.fillRect(sd * tx - tw / 2, PH.lr - tl / 2 - 1, tw, tl);                      // rear
    at(car.x, car.y);
    const ox = sd * tx, oy = -PH.lf + 1, cs = Math.cos(car.steerVis), sn = Math.sin(car.steerVis);
    ctx.transform(cs, sn, -sn, cs, ox, oy);
    ctx.fillRect(-tw / 2, -tl / 2, tw, tl);
    at(car.x, car.y);
  }
  const px = L * k0;
  let mi = 0;
  for (let i = 0; i < C.mips.length; i++) if (C.mips[i].height >= px) mi = i;
  ctx.drawImage(C.dark[mi], -Wd / 2, -L / 2, Wd, L);
  const lit = lampLight(car.x, car.y);
  if (lit > 0.02) { ctx.globalAlpha = lit; ctx.drawImage(C.lit[mi], -Wd / 2, -L / 2, Wd, L); ctx.globalAlpha = 1; }
  ctx.globalCompositeOperation = 'lighter';                   // the lamps themselves, on top of the body
  for (const p of POPS) {                                      // exhaust flame
    if (p.t < 0) continue;
    const k = 1 - p.t / p.life;
    ctx.globalAlpha = k; ctx.drawImage(FLAME, -p.s / 2 + p.o + 4, L / 2 - 2, p.s, p.s * 1.6);
  }
  ctx.globalAlpha = 0.8;
  ctx.drawImage(GLOW, -Wd / 2 + 1, -L / 2 - 3, 11, 11); ctx.drawImage(GLOW, Wd / 2 - 12, -L / 2 - 3, 11, 11);
  ctx.globalAlpha = CTL.brake > 0.05 || CTL.spin < -20 ? 1 : 0.6;
  ctx.drawImage(TAIL, -Wd / 2, L / 2 - 9, 13, 13); ctx.drawImage(TAIL, Wd / 2 - 13, L / 2 - 9, 13, 13);
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
}
function nextCar() {                 // (only the cars you own come round)
  let i = carIdx;
  do i = (i + 1) % CARS.length; while (!ECON.own[i] && i !== carIdx);
  if (i !== carIdx) setCar(i);
}
function drawPuffs(arr, k0, sprite) {
  ctx.setTransform(k0, 0, 0, k0, LCX - LCAMX * k0, LCY - LCAMY * k0);
  for (const q of arr) {
    const t = q.life / q.max;
    const a = q.a * Math.pow(1 - t, 1.6) * Math.min(1, q.life * 8);
    if (a <= 0.003) continue;
    ctx.globalAlpha = a;
    ctx.drawImage(q.warm ? SMOKE_WARM : sprite, q.x - q.r, q.y - q.r, q.r * 2, q.r * 2);
  }
  ctx.globalAlpha = 1;
}
// Smoke is soft, so it is painted into a canvas a quarter of the screen's size each way (1/16 of the pixels)
// and stretched onto the screen in one go: looks the same, costs a fraction.
const SMK_K = 4;
let SMK = null, SMKG = null;
function sizeSmokeLayer() {
  const w = Math.ceil(SW / SMK_K), h = Math.ceil(SH / SMK_K);
  if (!SMK || SMK.width !== w || SMK.height !== h) { SMK = mk(w, h); SMKG = SMK.getContext('2d'); }
}
function drawSmoke(k0) {
  if (!smoke.length || !SMK) return;
  const ox = LCX - LCAMX * k0, oy = LCY - LCAMY * k0;
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  for (const q of smoke) {
    const t = q.life / q.max;
    q.da = q.a * Math.pow(1 - t, 1.6) * Math.min(1, q.life * 8) * (0.6 + 0.4 * q.lit);   // stronger where a lamp lights it
    if (q.da <= 0.003) continue;
    const cx = ox + q.x * k0, cy = oy + q.y * k0, r = q.r * k0;
    if (cx + r < 0 || cy + r < 0 || cx - r > SW || cy - r > SH) { q.da = 0; continue; }
    if (cx - r < x0) x0 = cx - r; if (cy - r < y0) y0 = cy - r; if (cx + r > x1) x1 = cx + r; if (cy + r > y1) y1 = cy + r;
  }
  if (x1 < x0) return;
  const K = SMK_K, g = SMKG;
  const sx0 = Math.max(0, Math.floor(x0 / K) - 1), sy0 = Math.max(0, Math.floor(y0 / K) - 1);
  const sx1 = Math.min(SMK.width, Math.ceil(x1 / K) + 1), sy1 = Math.min(SMK.height, Math.ceil(y1 / K) + 1);
  g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, SMK.width, SMK.height);
  g.setTransform(k0 / K, 0, 0, k0 / K, ox / K, oy / K);
  for (const q of smoke) {
    if (q.da <= 0.003) continue;
    g.globalAlpha = q.da;          // warm where a lamp lights it, moonlit grey in the dark
    g.drawImage(q.warm ? SMOKE_WARM : q.lit > 0.42 ? SMOKE_LAMP : SMOKE_NIGHT, q.x - q.r, q.y - q.r, q.r * 2, q.r * 2);
  }
  g.globalAlpha = 1;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.drawImage(SMK, sx0, sy0, sx1 - sx0, sy1 - sy0, sx0 * K, sy0 * K, (sx1 - sx0) * K, (sy1 - sy0) * K);
}
function drawSparks(k0) {
  if (!sparks.length) return;
  ctx.setTransform(k0, 0, 0, k0, LCX - LCAMX * k0, LCY - LCAMY * k0);
  ctx.globalCompositeOperation = 'lighter'; ctx.lineCap = 'round';
  for (const q of sparks) {
    const t = q.life / q.max;
    ctx.globalAlpha = 1 - t;
    ctx.strokeStyle = q.hot ? '#fff6d8' : (t < 0.5 ? '#ffd36e' : '#ff8a3a');
    ctx.lineWidth = q.hot ? 1.8 : 1.4;
    ctx.beginPath(); ctx.moveTo(q.x, q.y); ctx.lineTo(q.x - q.vx * 0.035, q.y - q.vy * 0.035); ctx.stroke();
  }
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
}



function drawActive(k0) {
  for (const t of ACTIVE) {
    if (Math.abs(t.sa) * t.size * k0 < 0.6) continue;   // sway under a pixel looks the same as the baked tree
    if (!onScreen(t.x, t.y, t.size, k0)) continue;
    const off = t.sa * t.size * 0.5;
    drawRotated(t.img, t.x + t.px * off, t.y + t.py * off, t.size, t.size, t.rot + t.sa * 0.5, k0);
  }
}
function drawBirdsAir() {
  for (const b of birdsAir) {
    if (b.delay > 0) continue;
    const k = layerK(Math.min(b.z, 600));
    if (!onScreen(b.x, b.y, 30, k)) continue;
    drawBird(b, k, LCX + (b.x - LCAMX) * k, LCY + (b.y - LCAMY) * k, true);
  }
}
function drawAmbience() {
  if (TIER) return;
  for (const f of fogs) {
    const k = layerK(FOG_H);
    if (!onScreen(f.x, f.y, f.r, k)) continue;
    ctx.globalAlpha = f.a;
    ctx.setTransform(k, 0, 0, k, LCX - LCAMX * k, LCY - LCAMY * k);
    ctx.drawImage(FOG, f.x - f.r, f.y - f.r, f.r * 2, f.r * 2);
  }
  ctx.globalAlpha = 0.9;
  for (const q of skyLeaves) {
    const k = layerK(q.z);
    if (!onScreen(q.x, q.y, q.s, k)) continue;
    const flip = 0.25 + 0.75 * Math.abs(Math.cos(q.f)), c = Math.cos(q.r) * k, s = Math.sin(q.r) * k;
    ctx.setTransform(c * flip, s * flip, -s, c, LCX + (q.x - LCAMX) * k, LCY + (q.y - LCAMY) * k);
    ctx.drawImage(LEAVES[q.t], -q.s / 2, -q.s / 2, q.s, q.s);
  }
  ctx.globalCompositeOperation = 'lighter';
  for (const m of motes) {
    const k = layerK(m.z);
    ctx.globalAlpha = 0.35 + 0.3 * Math.sin(m.ph);
    ctx.setTransform(k, 0, 0, k, LCX - LCAMX * k, LCY - LCAMY * k);
    ctx.drawImage(GLOW, m.x - m.s, m.y - m.s, m.s * 2, m.s * 2);
  }
  ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
}
function drawGrading() {
  ctx.setTransform(1, 0, 0, 1, 0, 0);

  const fade = READY ? 0.5 * (1 - smooth(clamp((performance.now() - readyAt) / 600, 0, 1))) : 0.5;
  if (fade > 0.004) { ctx.fillStyle = 'rgba(8,8,10,' + fade.toFixed(3) + ')'; ctx.fillRect(0, 0, SW, SH); }
}
let fpsT = 0, fpsN = 0, fps = 0, JS_U = 0, JS_R = 0, JS_N = 0, JS_EMA = 0;
let GPU_NAME = null;
function gpuName() {
  try {
    const c = document.createElement('canvas'), gl = c.getContext('webgl');
    if (!gl) return 'no webgl';
    const d = gl.getExtension('WEBGL_debug_renderer_info');
    const full = String(d ? gl.getParameter(d.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER));
    const lose = gl.getExtension('WEBGL_lose_context'); if (lose) lose.loseContext();
    const soft = /SwiftShader|Basic Render|llvmpipe|Software/i.test(full);   // the browser is drawing without the graphics chip
    const m = full.match(/ANGLE \(([^,]*),\s*([^,]*)/);               // "ANGLE (Intel, Intel(R) UHD Graphics 620 (0x..) Direct3D11 ..."
    const r = (m ? m[2] : full).replace(/\s*\(0x[0-9a-f]+\).*$/i, '').replace(/\s*Direct3D.*$/i, '').replace(/\s+/g, ' ').trim();
    return (soft ? 'NO GPU: ' : '') + r.slice(0, 40);
  } catch (e) { return '?'; }
}
let FRAME_MS = 16.7;
const FTS = [];
function render(prof) {
  const P_ = prof || (() => {});
  flushDirty();
  LZ = ZOOM * cam.z; LCX = SW >> 1; LCY = SH >> 1;
  LCAMX = Math.round((cam.x + cam.sx) * LZ) / LZ; LCAMY = Math.round((cam.y + cam.sy) * LZ) / LZ;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  let k0;
  k0 = LAB.on && LAB.plain ? drawLabPlain() : drawWorld();
  P_('world');
  if (!(LAB.on && LAB.plain)) { drawPuddles(); drawPuffs(dust, k0, DUST); }
  if (LAB.on) { drawLab(k0); if (!LAB.plain) { drawSmoke(k0); drawKick(k0); drawSparks(k0); } }
  else {
    drawTraffic(k0);
    drawCops(k0);
    drawTrails(k0);
    drawCar(k0);
    drawSmoke(k0);
    drawKick(k0);
    drawSparks(k0);
    drawSplash();
  }
  if (PETALS && !(LAB.on && LAB.plain)) { drawPetalList(PET.kick); drawTorii(); drawPetalList(PET.air); }
  P_('live');
  drawGrading();
  if (LAB.on) drawLabHud(); else { drawScore(); drawPoliceHud(); if (LAB.newsT > 0) drawNews(); else if (CP.bannerT > 0) drawCpBanner(); else if (DIRT.toastT > 0) drawDirtToast(); if (CP.open > 0) drawShop(); if (ECON.away) drawAway(); }
  shopSync(); P_('overlay');
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 0.75; ctx.fillStyle = '#fff';
  ctx.font = Math.round(11 * PX) + 'px monospace';
  ctx.fillText(fps + ' fps' + (TIER ? ' L' + TIER : '') + (HZ_CAP ? ' c' : '') + (FPS30 ? ' 30' : ''), 6 * PX, 15 * PX);
  if (GPU_NAME === null) GPU_NAME = gpuName();
  let worst = 0; for (const v of RAFS) if (v > worst) worst = v;
  ctx.font = Math.round(9 * PX) + 'px monospace';
  ctx.fillText(FRAME_MS.toFixed(1) + 'ms  worst ' + Math.round(worst) + '  js ' + JS_EMA.toFixed(1) + '  ' + SW + 'x' + SH, 6 * PX, 27 * PX);
  ctx.fillText(GPU_NAME, 6 * PX, 38 * PX);
  ctx.globalAlpha = 1;
  if (DEBUG) {
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = '#fff'; ctx.font = Math.round(12 * PX) + 'px monospace';
    ctx.fillText(fps + ' fps  q ' + QUALITY.toFixed(2) + '  ' + SW + 'x' + SH + '  chunks ' + chunks.size, 8 * PX, 18 * PX);
  }
}

// ---------------------------------------------------------------- loop & input
let T = 0, last = 0, running = true, started = false, READY = false, readyAt = 0, warm0 = 0, FAILED = false;
// ---------------------------------------------------------------- self-driving
// The car drives and drifts by itself. Holding takes over; letting go hands it back.
let AI = { t: 1, on: true };
const userHolding = () => !LAB.on && (pointers.size > 0 || keys.size > 0);
function avgK(i0, i1) {
  const P = road.pts, last = road.fin - 1;
  let k = 0, n = 0;
  for (let i = Math.max(0, i0); i <= Math.min(last, i1); i++) { k += P[i].ks || 0; n++; }
  return n ? k / n : 0;
}
// parking lots: slow down, line up beside the first painted circle, spin a few donuts, carry on
function endDonut() {
  if (AI.pad) AI.pad.aiDone = true;
  if (car.orbit) AI.postT = 2.5;                                     // coming out: settle the slide before the power
  AI.pad = null; AI.latT = 0; car.orbit = null; car.cruiseMul = Math.min(car.cruiseMul, ORBIT.speed);   // ease the power back on
}
function aiPad(dt, ri) {
  const s = road.pts[ri.i].s;
  if (!AI.pad) {
    for (const pd of road.pads) {
      if (pd.aiDone || pd.s + pd.hl < s) continue;
      if (pd.s - s > 1000) break;
      if (pd.aiWant === undefined) pd.aiWant = rand() < 0.75;
      if (!pd.aiWant || trafficInLot(pd) || COP.chase || COP.cars.some(c => c.pad === pd)) { pd.aiDone = true; continue; }   // (no donuts with the police about)
      AI.pad = pd; AI.padDir = rand() < 0.5 ? 1 : -1; AI.padTurns = 1.5 + rand(); AI.padT = 0; AI.swept = 0; AI.lastAng = null;
      break;
    }
    if (!AI.pad) {
      AI.latT = Math.abs(AI.latT) > 3 ? AI.latT * Math.exp(-1.8 * dt) : 0;   // back over to the racing line gradually
      car.cruiseMul = Math.min(1, car.cruiseMul + dt * 0.45); return false;
    }
  }
  const pd = AI.pad, c = pd.circles[0], R = c.r;
  const toC = (c.x - car.x) * pd.tx + (c.y - car.y) * pd.ty;          // distance to the circle centre along the road
  const lat = (car.x - c.x) * pd.nx + (car.y - c.y) * pd.ny;
  if (!car.orbit) {
    if (toC < -R * 0.6 || COP.chase) { endDonut(); return false; }      // missed the spot (or the police are coming): just drive on
    if (toC < 560) { AI.latT = -AI.padDir * R; car.cruiseMul = ORBIT.speed; }
    if ((toC < ORBIT.lead && lat * AI.padDir < -ORBIT.side) || (toC < 0 && Math.abs(lat) > 30)) {
      if (trafficInLot(pd)) { endDonut(); return false; }            // a car is driving through: not now
      const dir = lat < 0 ? 1 : -1;
      car.orbit = { x: c.x, y: c.y, r: R, dir };
      car.hold = true; car.dir = dir; AI.t = 0; AI.padT = 0; AI.swept = 0; AI.lastAng = null; STATS.presses++; STATS.donuts++;
      return true;
    }
    return false;
  }
  AI.padT += dt;
  const ang = Math.atan2(car.y - c.y, car.x - c.x);
  if (AI.lastAng !== null) AI.swept += Math.abs(wrapAngle(ang - AI.lastAng));
  AI.lastAng = ang;
  car.hold = true; car.dir = car.orbit.dir;
  const d = Math.hypot(car.x - c.x, car.y - c.y);
  const facing = Math.abs(wrapAngle(Math.atan2(car.vx, -car.vy) - road.pts[ri.i].a)) < 0.45;
  if ((AI.swept > AI.padTurns * TAU && facing) || AI.padT > 9 || d > R * 3 || (trafficInLot(pd) && AI.padT > 0.4) || (COP.chase && facing)) {
    endDonut(); car.hold = false; AI.t = 0; AI.latT = ri.lat || 1e-3;
    AI.exitT = PCTL.exitT; AI.exitSlip = car.slip; AI.postT = 2.5;   // unwind the slide, settle the direction, then rejoin the line
  }
  return true;
}
function newStyle() {
  AI.styleAng = 0.9 + arand() * 0.2;
  AI.styleLine = AI_K.lineMin + arand() * AI_K.lineVar;
  AI.ph = arand() * 100;
}
function aiDrive(dt) {
  AI.t += dt; if (AI.exitT > 0) AI.exitT -= dt;
  AI.calm = (AI.calm || 0) + ((AI.calmT || 0) - (AI.calm || 0)) * (1 - Math.exp(-3 * dt));
  const calm = AI.calm, kStartE = lerp(AI_K.kStart, 0.0014, calm), kLinkE = lerp(AI_K.kLink, 0.0012, calm);
  if (!AI.on || TEST.noAI || userHolding()) { AI.t = 0; AI.latOff = 0; if (AI.pad) endDonut(); return; }
  const P = road.pts, last = road.fin - 1;
  const ri = roadInfo(car.x, car.y, car.hint), i = ri.i;
  if (!LAB.on && aiPad(dt, ri)) return;
  const sp = Math.max(60, car.speed), step = sp / DS;                 // road points per second
  const kNow = avgK(i + 2, i + Math.round(step * 0.3)), kNext = avgK(i + Math.round(step * 0.3), i + Math.round(step * 0.85));
  AI.kStyle = Math.max(Math.abs(kNow), Math.abs(kNext) * 0.6);
  // the line: set up on the outside of the next bend early, stay out there (tail near the wall) while
  // sliding through, swing across between bends
  const kFar = avgK(i + Math.round(step * 0.85), i + Math.round(step * 1.6));
  const kL = Math.abs(kNow) > AI_K.kStay ? kNow : Math.abs(kNext) > AI_K.kStay ? kNext : kFar;
  const wob = Math.sin(T * 0.7 + (AI.ph || 0)) * 6;
  const goal = Math.abs(kL) > AI_K.kStay ? -Math.sign(kL) * ((AI.styleLine || AI_K.outside) + Math.abs(car.slip) * 18) + wob : wob;
  AI.latOff = (AI.latOff || 0) + (goal - (AI.latOff || 0)) * (1 - Math.exp(-2.5 * dt));
  // always drifting: on a straight with nothing in the way the slide carries on as a manji, and hands over to the bend
  // when one comes (linked if it turns the other way)
  const kSoon = Math.max(Math.abs(kNow), Math.abs(kNext)), kLong = kPeak(i + 2, i + Math.round(step * ALWAYS.look));
  const open = ALWAYS.on && car.speed > ALWAYS.minV && calm < ALWAYS.calm && !DODGE.on && !AI.pad && !(AI.exitT > 0) && !(AI.postT > 0) && !padAt(car.x, car.y, 80);
  const manjiGo = open && kSoon < AI_K.kStay && kLong < ALWAYS.kPeak && Math.abs(TGT.latV) < ALWAYS.latV;   // a straight long enough for a swing or two
  if (car.hold && AI.straight) {
    if (!open || kSoon >= AI_K.kStay || kPeak(i + 2, i + Math.round(step * ALWAYS.lookEnd)) >= ALWAYS.kPeak) { AI.straight = false; return; }   // a bend, traffic, a lot: back to the usual
    // swing the tail over once the car, curving the way it slides, would run past the edge of the swing before it stopped
    const A = manjiAmp(ri, i, step), a = ALWAYS.aM * PH.g * PH.mu, x = ri.lat * car.dir, xd = TGT.latV * car.dir;
    if (xd > 0 && AI.t > ALWAYS.minT && x + xd * ALWAYS.lead + xd * xd / (2 * a) > A) { car.dir = -car.dir; AI.t = 0; STATS.presses++; newStyle(); }
    return;
  }
  if (!car.hold) {
    AI.straight = false;
    if (AI.t < AI_K.gap) return;
    if (manjiGo) {                                         // a real straight: kick the tail out, start the manji
      car.hold = true; AI.straight = true; car.dir = (ri.lat + TGT.latV * 0.4) > 0 ? -1 : 1; AI.t = 0; STATS.presses++; newStyle();
      return;
    }
    const kS = Math.abs(kNow) > kStartE ? kNow : (Math.abs(kNext) > kStartE ? kNext : 0);
    if (kS && car.speed < TGT.v + PCTL.brakeFirst) {          // brake in a straight line first, then throw it in
      car.hold = true; car.dir = kS > 0 ? 1 : -1; AI.t = 0; STATS.presses++;
      newStyle();
      // straight into a proper corner: sometimes flick the tail the other way first (feint), then swing in
      if (Math.abs(car.slip) < 0.2 && Math.abs(kS) > AI_K.kFeint && car.speed > 170 && !DODGE.on && arand() < 0.6) car.feint = AI_K.feintT * (0.7 + arand() * 0.6);
    }
    return;
  }
  if (DODGE.on && DODGE.vCap < 60 && car.speed < 160) { car.hold = false; AI.t = 0; return; }   // has to stop for a car: straighten and brake
  if (AI.t < AI_K.minHold) return;
  if (Math.sign(kNow) === car.dir && Math.abs(kNow) > AI_K.kStay) return;               // still in the bend
  if (Math.sign(kNext) === -car.dir && Math.abs(kNext) > kLinkE && !(DODGE.on && DODGE.tIn < 1.1)) {   // linked: swing across
    car.dir = -car.dir; AI.t = 0; STATS.presses++; STATS.links++; newStyle();
    return;
  }
  if (Math.sign(kNext) === car.dir && Math.abs(kNext) > AI_K.kStay) return;             // the bend carries on
  // another bend not far beyond this little straight: keep the slide alive across it (the swing comes when
  // that bend is close) instead of straightening up — corner to corner, one long drift
  if (manjiGo) { AI.straight = true; return; }                                         // a real straight: on into a manji
  if (calm < 0.5 && Math.abs(kFar) > AI_K.kCarry && !(DODGE.on && DODGE.tIn < 2.2)) return;
  if (open && kSoon < AI_K.kStay) return;                                                 // a bend not far off: keep the slide till it's here
  car.hold = false; AI.t = 0;                                                            // a real straight: settle
}
// always drifting: a straight is no reason to straighten up. The slide carries on down it as a manji: the path
// curves gently the way the tail hangs out, and the tail swings over each time the car would otherwise run out past
// the line's edge. aM: the pull of that curve (share of the grip); A: how far across it swings (px each side);
// lead: the swing's delay (s); look / lookEnd: how far ahead (s) the road must be straight to start one / to keep
// it going (the bend's own set-up takes over from there); latV: settled enough across the road to start; minV: no slower;
// calm: no manji once traffic is this close (it straightens up to pass)
const ALWAYS = { on: true, minV: 140, aM: 0.45, A: 30, inset: 22, lead: 0.15, minT: 0.15, look: 2.0, lookEnd: 1.0, kPeak: 0.0009, latV: 60, calm: 0.2, ang: 1 };
const ASSIST = { kAhead: 8, hAhead: 4, ff: 1.0, kh: 3.0, kl: 0.008, kMin: 0.0007, wMin: 0.3, wMax: 3.4 };
const DRIFT = { scrub: 0.2, couple: 0.12, feintK: 0.0022, release: 0.38, a0: 0.42, aK: 130, aMin: 0.3, aMax: 1.05, swing: 7, settle: 4.5, damp: 0.72, carry: 1.5, kFree: 1 / 250, feint: 0.35, cornerK: 2.9, cornerMin: 230 };
const AI_K = { kStart: 0.0014, kFeint: 0.0026, feintT: 0.26, outside: 22, kLink: 0.0012, look: 0.8, gap: 0.2, kEarly: 0.0028, eEarly: 0.045, eOn: 0.14, carry: 0.67, kBend: 0.0011, kStay: 0.0006, minHold: 0.3, over: 0.18, eOff: 0.035, againstK: 2.0 };
AI_K.carry = 0.48;
AI_K.lineMin = 22; AI_K.lineVar = 12;    // how far out the drift line runs (tail out toward the wall, like the pros)
AI_K.kCarry = 0.0009;                    // how much of a bend up ahead is worth carrying the drift to
AI_K.kLink = 0.0009; AI_K.kStart = 0.0011;   // link into gentler bends, and throw it into more of them
PCTL.a0 = 0.7; PCTL.aMin = 0.66; PCTL.aMax = 1.0;   // more angle

// ---------------------------------------------------------------- AI LAB: the driver teaches itself
// A population of ghost drivers races down the mountain, stage after stage: every generation speedruns the
// next 3,000 of road, checkpoint to checkpoint, against YOUR AI (the version in your car, racing along in gold).
// Each ghost is a "brain": 14 driving instincts (how fast it goes, how much grip it trusts, how late it brakes,
// how far ahead it looks, how much angle, how wide a line, which bends it throws it into, links, and carries
// the slide across). Generation 1's are random: it knows nothing. Each run is scored (time, +15 s a wall touch,
// a cost for spinning, for heading at a wall and for no room to it, a bonus for the angle held); the brains with
// the best record over every road they have raced breed the next generation, with random mutations and one
// newcomer. Every road is new, so it can't memorise one: it has to learn to drive. A brain that beats the driver
// in your car on 5 roads in a row sits a driving test on 12 more roads it has never seen; pass it (clearly
// better, about as clean as v1 usually is, as sideways) and becomes the next version of your AI. v1 is the
// hand-tuned driver it started from; it keeps racing, unseen, as the yardstick. Everything is kept in this
// browser, so it carries on learning next time. Its speed instincts stay inside a safe envelope, and in your
// game it hands back to v1's manners near traffic and in the parking lots.
const LABP = { vTop: 1 };
const GENES = [
  ['SPEED', LABP, 'vTop', 0.8, 1.3],             // what it has to learn: how fast it can go (inside a safe envelope)...
  ['GRIP', PCTL, 'lat', 0.6, 0.88],             // (v1 plans corners at 0.8 of the grip; never closer to the limit than 0.88)
  ['BRAKING', PCTL, 'dec', 100, 230],
  ['VISION', PCTL, 'lead', 0.55, 1.2],
  ['ANGLE', PCTL, 'a0', 0.6, 1.2],               // ...and how it drifts (always a drifter: real angle, the outside line,
  ['MIN ANGLE', PCTL, 'aMin', 0.5, 1.0],         // and it throws it into most bends)
  ['MAX ANGLE', PCTL, 'aMax', 0.85, 1.35],
  ['BEND ANGLE', PCTL, 'aK', 20, 120],
  ['LINE', AI_K, 'lineMin', 14, 38],
  ['LINE MIX', AI_K, 'lineVar', 0, 18],
  ['THROW', AI_K, 'kStart', 0.0006, 0.0015],
  ['LINK', AI_K, 'kLink', 0.0004, 0.0013],
  ['CARRY', AI_K, 'kCarry', 0.0004, 0.0018],
  ['SET UP', PCTL, 'brakeFirst', 0, 90],
];
const geneNow = () => GENES.map(([, o, k, lo, hi]) => clamp((o[k] - lo) / (hi - lo), 0, 1));
function geneSet(x) { for (let i = 0; i < GENES.length; i++) { const G = GENES[i]; G[1][G[2]] = G[3] + (G[4] - G[3]) * x[i]; } }
const PRO = geneNow();                                  // the hand-tuned driver
const SAFE = { vTop: LABP.vTop, lat: PCTL.lat, dec: PCTL.dec, lead: PCTL.lead, a0: PCTL.a0, aK: PCTL.aK, aMin: PCTL.aMin, aMax: PCTL.aMax };
const LABW = { wall: 15, side: 0.45, near: 12, nearK: 25, riskK: 120, spin: 1.2, spinK: 3, out: 120, budget: 6, gap: 300, len: 3000, streak: 5, form: 6, exam: 30, riskMax: 0.06, nearMax: 0.25, better: 0.03 };   // per minute: v1 averages 0.024 and 0.1
const LAB = { on: false, speed: 16, n: 18, gen: 0, stage: 0, ver: 1, drvG: null, exam: null, tested: new Set(), seeds: null, champ: null, brains: null, pop: [], pro: null, trk: null, adoptAt: 0,
  t: 0, deadline: 30, hist: [], sigma: 0.25, streak: 0, stageBest: null, ghost: null, lead: null, leadCp: 0, splitN: 0, fx: null, flash: 0,
  msg: '', msgCol: '#fff', msgT: 0, msgP: 0, sub: '', split: '', splitCol: '#fff', splitT: 0, T0: 0, box: null, snap: false,
  resetT: 0, armed: false, holo: [], base: null, gates: null, blendC: -1, plain: true };   // plain: the lab is drawn without textures/effects
const labOk = x => Array.isArray(x) && x.length === GENES.length && x.every(v => typeof v === 'number' && v >= 0 && v <= 1);
const sameX = (a, b) => !!a && !!b && a.every((v, i) => Math.abs(v - b[i]) < 1e-6);
try {                                                   // what it learned last time
  const sv = JSON.parse(localStorage.getItem('canyonDriftLab') || 'null');
  if (sv && sv.v === 3) {
    LAB.gen = Math.max(0, sv.gen | 0);
    if (Array.isArray(sv.pop)) LAB.seeds = sv.pop.filter(labOk).slice(0, 40);
    if (labOk(sv.champ)) { LAB.champ = sv.champ; geneSet(sv.champ); }
    LAB.ver = Math.max(sv.ver | 0, LAB.champ ? 2 : 1); LAB.shipped = sv.shipped || null;
  }
} catch (e) {}
// the brain trained in the cloud: about 300 generations of 24 brains, each driving 12 roads every generation
// (some 280 hours of driving), then checked in the real game against v1: as clean, fewer spins, faster, more
// drift and links. The first time this version of the game runs it becomes your AI (unless you reset after).
const SHIPPED = { id: 'cloud-1', gens: 300, hours: 280,
  x: [0.70333, 0.98964, 0.02956, 0.45367, 0.73894, 0.51927, 0.01115, 0.51839, 0.09843, 0.07725, 0.77908, 0.51825, 0.01372, 0.9066],
  seeds: [[0.70333, 0.98964, 0.02956, 0.45367, 0.73894, 0.51927, 0.01115, 0.51839, 0.09843, 0.07725, 0.77908, 0.51825, 0.01372, 0.9066], [0.88581, 0.94658, 0.15835, 0.42382, 0.85419, 0.43721, 0.0873, 0.68079, 0.20638, 0.08043, 0.70457, 0.30055, 0.11255, 0.95614], [0.79335, 0.97552, 0.03195, 0.52526, 0.96571, 0.62749, 0.06293, 0.42006, 0.09686, 0.05604, 0.65179, 0.56746, 0.18859, 0.86846], [0.88581, 0.99446, 0.34544, 0.40304, 0.92996, 0.56243, 0.05248, 0.70906, 0.20638, 0.00114, 0.66984, 0.10292, 0.13663, 0.96433], [0.87661, 0.97929, 0.00481, 0.2694, 0.82723, 0.89969, 0.05791, 0.68944, 0.11462, 0.28451, 0.60332, 0.15615, 0.01432, 0.95329], [0.91878, 0.92733, 0.26636, 0.62972, 0.94675, 0.14057, 0.02744, 0.8091, 0.05715, 0.73002, 0.75147, 0.17947, 0.49862, 0.93113], [0.73746, 0.97929, 0.01913, 0.2694, 0.82723, 0.72711, 0.05791, 0.68944, 0.18487, 0.28451, 0.60332, 0.07795, 0.01432, 0.92477], [0.8227, 0.97518, 0.03241, 0.37128, 0.70968, 0.34922, 0.0816, 0.76753, 0.17149, 0.13779, 0.62578, 0.22711, 0.06726, 0.98325]] };
if (LAB.shipped !== SHIPPED.id && labOk(SHIPPED.x)) {
  LAB.champ = SHIPPED.x.slice(); geneSet(LAB.champ); LAB.ver = Math.max(LAB.ver + 1, 2); LAB.gen += SHIPPED.gens;
  LAB.seeds = SHIPPED.seeds.filter(labOk).map(x => x.slice()); LAB.shipped = SHIPPED.id; LAB.cloudNews = true;
}
LAB.base = (LAB.champ || PRO).slice();                  // the brain driving your car
function labSave() {
  const r5 = x => x.map(v => Math.round(v * 1e5) / 1e5);
  try { localStorage.setItem('canyonDriftLab', JSON.stringify({ v: 3, gen: LAB.gen, ver: LAB.ver, shipped: LAB.shipped, pop: (LAB.seeds || []).map(r5), champ: LAB.champ && r5(LAB.champ) })); } catch (e) {}
}
function labForget() { try { localStorage.removeItem('canyonDriftLab'); } catch (e) {} }
// breeding
const gauss = () => Math.sqrt(-2 * Math.log(1 - RAND0())) * Math.cos(TAU * RAND0());
const reflect = v => clamp(v < 0 ? -v : v > 1 ? 2 - v : v, 0, 1);
function mutate(x, sg) {
  const y = x.slice();
  let any = false;
  for (let i = 0; i < y.length; i++) if (RAND0() < 0.4) { y[i] = reflect(y[i] + sg * gauss()); any = true; }
  if (!any) { const i = (RAND0() * y.length) | 0; y[i] = reflect(y[i] + sg * gauss()); }
  return y;
}
const crossover = (a, b) => a.map((v, i) => (RAND0() < 0.5 ? v : b[i]));
const randomBrain = () => GENES.map(() => RAND0());
const brain = x => ({ x, res: [] });
// the next stretch of road: checkpoints every 300, 3,000 long
function ensureRoadTo(sNeed) { for (let k = 0; k < 400 && road.pts[road.fin - 1].s < sNeed; k++) ensureRoad(road.pts[road.fin - 1].y - 1500); }
function idxAtS(sv) {
  const P = road.pts; let lo = Math.max(0, (road.trimmed || 0) + 1), hi = road.fin - 1;
  while (hi - lo > 1) { const m = (lo + hi) >> 1; if (P[m].s < sv) lo = m; else hi = m; }
  return hi;
}
function makeTrack(sStart) {
  ensureRoadTo(sStart + LABW.len + 900);
  const i0 = idxAtS(sStart), s0 = road.pts[i0].s, end = Math.min(s0 + LABW.len, road.pts[road.fin - 1].s - 400), cps = [];
  for (let s1 = s0 + LABW.gap; s1 <= end + 1; s1 += LABW.gap) cps.push(s1);
  return { i0, s0, cps, sEnd: cps[cps.length - 1], seed: (RAND0() * 2147483647) | 0, ph: RAND0() * 100 };
}
// a ghost: its own car, controls, plan, memory, clock and dice (the same dice for every ghost on a road, so the
// only difference between two runs is the brain, and the same brain on the same road always drives the same run)
const CAR0 = Object.assign({}, car), CTL0 = Object.assign({}, CTL), TGT0 = Object.assign({}, TGT), AI0 = Object.assign({}, AI);
function blankLike(main, clean, over) {
  const o = {};
  for (const k in main) { const v = main[k]; o[k] = typeof v === 'number' ? 0 : typeof v === 'boolean' ? false : null; }
  return Object.assign(o, clean, over);
}
function newGhost(x, kind, trk, b) {
  const p = road.pts[trk.i0], v0 = 230;                // a flying start, like arriving in normal driving
  return { x, kind, trk, brain: b || null, rng: mulberry32(trk.seed),
    car: blankLike(car, CAR0, { x: p.x, y: p.y, a: p.a, vx: Math.sin(p.a) * v0, vy: -Math.cos(p.a) * v0, speed: v0, hint: trk.i0, dir: 1, noDrift: 1, onAsphalt: true, cruiseMul: 1, hold: false, orbit: null, prevW: null, prevF: null }),
    ctl: blankLike(CTL, CTL0), tgt: blankLike(TGT, TGT0), ai: blankLike(AI, AI0, { on: true, t: 1, ph: trk.ph, pad: null, lastAng: null }),
    cp: 0, t: 0, sPrev: p.s, splits: [], trail: [], trailT: 0, hits: 0, big: 0, side: 0, ang: 0, near: 0, risk: 0, spin: 0, stuck: 0, done: false, out: false, why: '', maxS: p.s, cost: 1e9, endT: 0 };
}
let MAIN = null, MAIN_T = 0;
function ghostIn(g) { MAIN = [car, CTL, TGT, AI]; MAIN_T = T; car = g.car; CTL = g.ctl; TGT = g.tgt; AI = g.ai; T = LAB.T0 + g.t; geneSet(g.x); arand = g.rng; LAB.ghost = g; }
function ghostOut() { car = MAIN[0]; CTL = MAIN[1]; TGT = MAIN[2]; AI = MAIN[3]; T = MAIN_T; arand = RAND0; LAB.ghost = null; }
const labKeeps = ch => false;
function labStart() {
  if (LAB.on || !READY || road.fin < 50) return;
  LAB.on = true; cpReset(); applyTune(); LAB.T0 = T; LAB.hist = []; LAB.stage = 0; LAB.adoptAt = 0; LAB.streak = 0; LAB.exam = null; LAB.tested.clear();
  LAB.base = LAB.champ ? LAB.champ.slice() : PRO.slice();
  for (const tc of TRAF.cars) if (tc.live) dropTraffic(tc);
  TEST.noTraffic = true;
  if (AI.pad) endDonut();
  car.hold = false; car.orbit = null; POPS.length = 0; copClear();
  if (LAB.plain) { smoke.length = 0; dust.length = 0; sparks.length = 0; KICK.length = 0; PET.kick.length = 0; PET.air.length = 0; }
  // carry on from where it got to, or start from nothing
  const xs = [];
  if (LAB.seeds && LAB.seeds.length) { for (const x of LAB.seeds) if (xs.length < LAB.n) xs.push(x.slice()); LAB.sigma = 0.12; }
  else LAB.sigma = 0.25;
  if (LAB.champ && !xs.some(x => sameX(x, LAB.champ))) { xs.unshift(LAB.champ.slice()); xs.length = Math.min(xs.length, LAB.n); }
  while (xs.length < LAB.n) xs.push(xs.length > 2 && LAB.seeds && LAB.seeds.length ? mutate(xs[(RAND0() * xs.length) | 0], LAB.sigma) : randomBrain());
  LAB.brains = xs.map(brain);
  LAB.trk = makeTrack(road.pts[Math.max((road.trimmed || 0) + 1, car.hint)].s);
  labRun();
  LAB.msgT = 0;
  labMsg('GENERATION ' + (LAB.gen + 1), '#7fe3ff', LAB.gen ? 'it carries on from what it learned' : 'it knows nothing yet', 2.4, 1);
}
function labStop() {
  if (!LAB.on) return;
  // your car carries on from where the race got to, with the best brain that earned it
  const tk = LAB.trk, p = road.pts[tk.i0], v0 = 200;
  LAB.on = false; applyTune(); LAB.pop = []; LAB.pro = null; LAB.lead = null; LAB.exam = null;
  geneSet(LAB.base); LAB.blendC = -1;
  Object.assign(car, { x: p.x, y: p.y, a: p.a, vx: Math.sin(p.a) * v0, vy: -Math.cos(p.a) * v0, w: 0, speed: v0, hint: tk.i0, hold: false, orbit: null,
    slip: 0, prevW: null, prevF: null, feint: 0, driftT: 0, noDrift: 1, charge: 0, holdT: 0, cruiseMul: 1 });
  Object.assign(AI, { t: 1, latOff: 0, latT: 0, pad: null, exitT: 0, exitSlip: 0, calm: 0, calmT: 0 });
  TRAIL.length = 0; SCORE.chain = 0; SCORE.shown = 0; SCORE.combo = 1;
  TEST.noTraffic = false;
  updateCamera(0, true); manageChunks(); pumpBakes(60, 1e9);
}
function labReset() {                                   // forget everything and start from nothing
  LAB.gen = 0; LAB.ver = 1; LAB.seeds = null; LAB.champ = null; LAB.base = PRO.slice(); geneSet(PRO); LAB.blendC = -1;
  labSave();                                            // (remembered, so the cloud brain doesn't come back on reload)
  if (LAB.on) {
    LAB.brains = Array.from({ length: LAB.n }, () => brain(randomBrain())); LAB.sigma = 0.25; LAB.hist = []; LAB.adoptAt = LAB.stage; LAB.streak = 0; LAB.exam = null; LAB.tested.clear();
    LAB.trk = makeTrack(LAB.trk.s0); labRun();
    labMsg('GENERATION 1', '#7fe3ff', 'everything forgotten · your AI is v1 again', 2.4, 3);
  }
}
// one stage: the brains, the PRO in gold, and the brain driving your car (if it learned one) marked
function labRun() {
  LAB.stage++;
  // your car waits (unseen) at the start of the stage, so the road behind can be forgotten as the race moves on
  const p0 = road.pts[LAB.trk.i0];
  Object.assign(car, { x: p0.x, y: p0.y, a: p0.a, hint: LAB.trk.i0, vx: 0, vy: 0, speed: 0, w: 0 });
  LAB.pop = LAB.brains.map(b => newGhost(b.x, LAB.champ && sameX(b.x, LAB.champ) ? 'rival' : '', LAB.trk, b));
  LAB.pro = newGhost(PRO.slice(), 'pro', LAB.trk); LAB.pop.push(LAB.pro);
  LAB.pro.hidden = !!LAB.champ;                         // v1: the yardstick, only seen while it is still your AI
  LAB.drvG = LAB.pop.find(g => g.kind === 'rival') || (LAB.champ ? null : LAB.pro);
  LAB.t = 0; LAB.deadline = 30; LAB.lead = null; LAB.leadCp = 0; LAB.splitN = 0; LAB.fx = null; LAB.stageBest = null; LAB.splitT = 0;
  LAB.gates = new Float32Array(LAB.trk.cps.length);
}
function labMsg(m, col, sub, t, pri) {
  pri = pri || 0;
  if (LAB.msgT > 0.4 && pri < LAB.msgP) return;
  LAB.msg = m; LAB.msgCol = col; LAB.sub = sub || ''; LAB.msgT = t || 1.8; LAB.msgP = pri;
}
// one step for one ghost: decide, plan, drive (physics), then the checkpoints
function labStepGhost(g, h) {
  ghostIn(g);
  aiDrive(h); planDrive(h);
  const n = Math.max(2, Math.ceil(h * PH.hz - 0.01));
  for (let i = 0; i < n; i++) updateCar(h / n);
  const cps = g.trk.cps, ri = roadInfo(car.x, car.y, car.hint), p = ri.p, s1 = p.s + (car.x - p.x) * p.tx + (car.y - p.y) * p.ty;
  if (car.speed > 110 && Math.abs(car.slip) > 0.2) { g.side += h; g.ang += Math.abs(car.slip) * h; }
  if (car.speed > 60 && Math.abs(car.slip) > LABW.spin) g.spin += h;
  const rR = p.wr - ri.lat - CAR_R, rL = p.wl + ri.lat - CAR_R, room = Math.min(rR, rL);
  if (room < LABW.near) g.near += (LABW.near - Math.max(0, room)) / LABW.near * h;
  // heading for the wall: how soon it would touch it at this sideways speed
  const vl = car.vx * p.nx + car.vy * p.ny, toward = rR < rL ? vl : -vl;
  if (toward > 0) { const ttc = Math.max(0, room) / toward; if (ttc < 0.35) g.risk += (0.35 - ttc) / 0.35 * h; }
  while (g.cp < cps.length && s1 >= cps[g.cp]) {
    const c = cps[g.cp];
    g.splits.push(g.t + h * clamp((c - g.sPrev) / Math.max(1e-6, s1 - g.sPrev), 0, 1)); g.cp++;
  }
  g.t += h; g.sPrev = s1;
  if (g.kind !== 'test' && (g.trailT += h) > 0.06) { g.trailT = 0; g.trail.push(car.x, car.y); if (g.trail.length > 28) g.trail.splice(0, 2); }
  if (g.cp >= cps.length) { g.done = true; g.t = g.splits[g.splits.length - 1]; }
  else {
    if (s1 > g.maxS) g.maxS = s1;
    g.stuck = car.speed < 30 ? g.stuck + h : 0;
    g.why = g.big ? 'CRASHED' : g.stuck > 2 ? 'GOT STUCK' : (s1 < g.maxS - 150 || Math.abs(wrapAngle(car.a - p.a)) > 2.3) ? 'SPUN OUT' : '';
    if (g.why) g.out = true;
  }
  ghostOut();
}
// how good a run was (lower is better): finished = the time, +3 s a wall touch, + a cost for spinning, for
// heading at a wall and for running with no room to it, minus a bonus for the angle it held; didn't finish =
// how far it got
function labCost(g) {
  if (!g.done) return 100 + 100 * (1 - clamp((g.maxS - g.trk.s0) / (g.trk.sEnd - g.trk.s0), 0, 1));   // (heavy, like the cloud trainer)
  return g.t + LABW.wall * g.hits + LABW.spinK * g.spin + LABW.nearK * g.near + LABW.riskK * g.risk - LABW.side * g.ang;
}
// a brain's form: how many roads in a row it has beaten the driver in your car on
// its form: how it did against your AI on its last few roads (only roads since your AI last changed)
function formOf(R) {
  const rs = R.filter(r => r.st > LAB.adoptAt).slice(-LABW.form);
  return { wins: rs.reduce((a, r) => a + (r.done && r.mDrv > 0 ? 1 : 0), 0), rs };
}
function streakOf(R) {
  let k = 0;
  for (let i = R.length - 1; i >= 0 && R[i].st > LAB.adoptAt && R[i].done && R[i].mDrv > 0; i--) k++;
  return k;
}
// ...and on those roads, was it as clean as the PRO (always the PRO, so it can't creep riskier brain by brain)
// and as sideways?
function cleanOver(R) {
  let h = 0, ph = 0, ne = 0, pn = 0, rk = 0, pr = 0, an = 0, pa = 0, t = 0, pt = 0, sp = 0, ps = 0;
  for (const r of R) { h += r.hits; ph += r.pHits; ne += r.near; pn += r.pNear; rk += r.risk; pr += r.pRisk; an += r.ang; pa += r.pAng; t += r.t; pt += r.pT; sp += r.spin; ps += r.pSpin; }
  return h <= ph && sp <= ps + 0.2 && rk <= pr * 1.5 + 0.012 && ne <= pn * 1.5 + 0.03 && an / Math.max(1, t) >= 0.92 * pa / Math.max(1, pt);
}
// the driving test: 12 roads it has never seen, raced at the same time by the PRO (and your AI, if it has one)
const geneKey = x => x.map(v => v.toFixed(5)).join(',');
function labExamStart(x) {
  const trks = [];
  let s0 = LAB.trk.sEnd + 700;
  for (let k = 0; k < LABW.exam; k++) { const tk = makeTrack(s0); trks.push(tk); s0 = tk.sEnd + 700; }
  const run = y => trks.map(tk => newGhost(y.slice(), 'test', tk));
  LAB.exam = { x: x.slice(), c: run(x), p: run(PRO), d: LAB.champ ? run(LAB.champ) : null };
  LAB.tested.add(geneKey(x));
}
function labExamStep(h) {
  const E = LAB.exam;
  let busy = false;
  for (const G of [E.c, E.p, E.d]) if (G) for (const g of G) if (!g.done && !g.out) { labStepGhost(g, h); busy = true; }
  if (!busy) labExamEnd();
}
function labExamEnd() {
  const E = LAB.exam; LAB.exam = null;
  const S = (G, f) => G.reduce((a, g) => a + f(g), 0), who = 'your AI', bad = E.c.find(g => !g.done);
  const ce = S(E.c, labCost), cp = S(E.p, labCost), cd = E.d ? S(E.d, labCost) : cp;
  const hc = S(E.c, g => g.hits), hp = S(E.p, g => g.hits), rc = S(E.c, g => g.risk), rp = S(E.p, g => g.risk), nc = S(E.c, g => g.near), np = S(E.p, g => g.near);
  const sc = S(E.c, g => g.spin), sp = S(E.p, g => g.spin), ac = S(E.c, g => g.ang) / Math.max(1, S(E.c, g => g.t)), ap = S(E.p, g => g.ang) / Math.max(1, S(E.p, g => g.t));
  const mc = S(E.c, g => g.t) / 60, mp = S(E.p, g => g.t) / 60;        // minutes driven
  const why = bad ? bad.why.toLowerCase() + ' on a test road' : hc > hp + 1 ? 'hit the walls too much'
    : rc / mc > LABW.riskMax || nc / mc > LABW.nearMax ? 'too risky: it heads for the walls'
    : ac < 0.92 * ap ? 'not sideways enough' : ce > cd * (1 - LABW.better) ? 'not clearly better than ' + who + ' over the ' + LABW.exam + ' roads' : '';
  LAB.lastExam = { ce, cp, cd, hc, hp, rc, rp, nc, np, sc, sp, ac, ap, why };
  if (why) return labMsg('FAILED THE DRIVING TEST', '#ff7a6b', why + ' · it keeps learning', 2.8, 2);
  // passed: this brain drives your car now
  const wasPro = !LAB.champ, gain = (cd - ce) / cd;
  LAB.champ = E.x.slice(); LAB.base = LAB.champ.slice(); LAB.adoptAt = LAB.stage; LAB.streak = 0; LAB.flash = 1;
  if (LAB.hist.length) LAB.hist[LAB.hist.length - 1].adopt = true;
  for (const g of LAB.pop) if (g.kind === 'rival') g.kind = '';
  for (const g of LAB.pop) if (!g.kind && sameX(g.x, LAB.champ)) g.kind = 'rival';
  LAB.ver++; LAB.drvG = LAB.pop.find(g => g.kind === 'rival') || null; LAB.pro.hidden = true;
  labSave();
  labMsg('AI UPGRADED TO v' + LAB.ver + '!', '#ffd36a', 'passed the driving test, ' + (gain * 100).toFixed(1) + '% better · it drives your car now', 3.4, 3);
}
function labEvolve() {
  const pro = LAB.pro, pc = labCost(pro), learners = LAB.pop.filter(g => g.kind !== 'pro');
  for (const g of learners) g.cost = labCost(g);
  learners.sort((a, b) => a.cost - b.cost);
  const top = learners[0], drv = learners.find(g => g.kind === 'rival') || pro, dc = labCost(drv);
  const marg = (ref, rc, g) => (!g.done ? -1 : !ref.done ? 0.5 : clamp((rc - g.cost) / rc, -1, 0.5));
  for (const g of learners) {
    g.brain.res.push({ st: LAB.stage, done: g.done, hits: g.hits, near: g.near, risk: g.risk, ang: g.ang, t: g.t, spin: g.spin, mPro: marg(pro, pc, g), mDrv: marg(drv, dc, g),
      pHits: pro.hits, pNear: pro.near, pRisk: pro.risk, pAng: pro.ang, pT: pro.t, pSpin: pro.spin });
    if (g.brain.res.length > 12) g.brain.res.shift();
  }
  LAB.gen++;
  const fin = learners.filter(g => g.done).length, crashed = learners.filter(g => g.out).length, mBest = top.done ? marg(pro, pc, top) : null;
  const ms = learners.map(g => Math.max(-0.3, marg(pro, pc, g))).sort((a, b) => a - b), mMed = ms[ms.length >> 1];
  LAB.genStats = { fin, crashed, n: learners.length, m: mBest, med: mMed };
  LAB.hist.push({ m: mBest === null ? -0.3 : mBest, med: mMed, adopt: false }); if (LAB.hist.length > 60) LAB.hist.shift();
  let m, col, sub, t = 2, pri = 0;
  if (!fin) { m = 'NOBODY FINISHED'; col = '#ff9a7a'; sub = crashed + ' crashed · it is learning'; }
  else {
    const nb = learners.find(g => g.kind !== 'rival'), mN = nb ? marg(drv, dc, nb) : -1, tail = '  ·  ' + fin + ' finished  ·  ' + crashed + ' crashed';
    if (nb && nb.done && mN > 0) { m = 'NEW BRAIN BEAT YOUR AI HERE'; col = '#5dff9a'; sub = '+' + (mN * 100).toFixed(1) + '%' + tail; }
    else { m = 'YOUR AI WON THIS ROAD'; col = '#ffb36a'; sub = 'best new brain ' + (mN * 100).toFixed(1) + '%' + tail; }
  }
  // a brain that has beaten the driver in your car on 5 roads in a row, as cleanly and as sideways, takes over
  let cand = null, bestK = 0, form = null;
  for (const g of learners) {
    if (g.kind === 'rival') continue;
    const F = formOf(g.brain.res), k = F.wins;
    if (k > bestK || (k === bestK && k && form && g.cost < form.cost)) { bestK = k; form = g; }
    if (k >= LABW.streak && cleanOver(F.rs) && !LAB.tested.has(geneKey(g.x))) {
      const avg = F.rs.reduce((a, r) => a + r.mDrv, 0);
      if (!cand || avg > cand.avg) cand = { g, avg };
    }
  }
  LAB.streak = bestK; LAB.formB = form ? form.brain : null;
  if (cand && !LAB.exam) {                             // on form: now prove it
    labExamStart(cand.g.x);
    m = 'DRIVING TEST'; col = '#ffd36a'; t = 2.8; pri = 2;
    sub = 'beat your AI on ' + LABW.streak + ' of its last ' + LABW.form + ' roads · now ' + LABW.exam + ' roads it has never seen';
  }
  LAB.sigma = Math.max(0.06, LAB.sigma * 0.97);           // big jumps early on, finer and finer later
  // the next generation: the two best go through as they are, so does the one on the best run of form and the
  // brain driving your car; the rest are their children (mixed and mutated, the better a parent the more
  // children) and one newcomer with random instincts
  // its record over every road it has raced against the PRO, pulled toward zero while that record is short
  const career = g => { const R = g.brain.res; let sm = 0; for (const r of R) sm += r.mPro; return sm / (R.length + 1); };
  for (const g of learners) g.score = career(g);
  const ranked = learners.slice().sort((a, b) => b.score - a.score);
  const N = LAB.n, par = ranked.slice(0, Math.max(3, Math.round(N * 0.35)));
  const pick = () => par[Math.floor(Math.pow(RAND0(), 1.6) * par.length)].x;
  const next = [ranked[0].brain];
  const keep = g => { if (g && !next.includes(g.brain)) next.push(g.brain); };
  keep(ranked[1]); keep(top); keep(form);
  if (LAB.champ) keep(learners.find(g => sameX(g.x, LAB.champ)));
  while (next.length < N - 1) next.push(brain(mutate(RAND0() < 0.5 ? crossover(pick(), pick()) : pick(), LAB.sigma)));
  next.push(brain(LAB.champ && LAB.gen % 4 ? mutate(LAB.champ, 0.25) : randomBrain()));
  if (LAB.champ && !next.some(b => sameX(b.x, LAB.champ))) next[next.length - 1] = brain(LAB.champ.slice());
  LAB.brains = next; LAB.seeds = next.map(b => b.x); labSave();
  if (pri || LAB.speed < 16) labMsg(m, col, sub, t, pri);
  LAB.trk = makeTrack(LAB.trk.sEnd);                    // the next stage starts at this one's finish line
  labRun();
}
function labUpdate(dt) {
  // always the same small step (as in a 60 fps game), as many of them as the speed asks for and the frame has time for
  const h = 1 / 60, t0 = performance.now(), budget = LAB.plain ? clamp(FRAME_MS * 0.66, 4, 12) : LABW.budget;
  LAB.acc = Math.min((LAB.acc || 0) + dt * LAB.speed, dt * LAB.speed + h);
  let simT = 0;
  while (LAB.acc >= h) {
    if (simT > 0 && performance.now() - t0 > budget) { LAB.acc = Math.min(LAB.acc, h); break; }   // out of time: let the rest go
    LAB.acc -= h; simT += h;
    T += h; LAB.t += h;
    let alive = 0;
    for (const g of LAB.pop) {
      if (g.done || g.out) continue;
      labStepGhost(g, h); alive++;
      if (g.done && g.kind !== 'pro' && (!LAB.stageBest || labCost(g) < labCost(LAB.stageBest))) LAB.stageBest = g;
      if (g === (LAB.drvG || LAB.pro) && g.done) LAB.deadline = Math.min(LAB.deadline, Math.max(g.t * 1.3, g.t + 2.5));   // your AI is home: the rest get a little longer
    }
    if (LAB.exam) labExamStep(h);
    if (!alive || LAB.t > LAB.deadline) { labEvolve(); LAB.acc = Math.min(LAB.acc, h); break; }
  }
  // the camera goes with whoever is in front
  let best = null;
  for (const g of LAB.pop) if (!g.out && !g.done && !g.hidden && (!best || g.maxS > best.maxS)) best = g;
  const L0 = LAB.lead;
  if (best && (!L0 || L0.out || L0.done || best.maxS > L0.maxS + 40)) LAB.lead = best;
  const L = LAB.lead || LAB.pop[0], dg = LAB.drvG;
  if (L !== L0) LAB.leadCp = L.cp;
  if (L.cp > LAB.leadCp) { LAB.leadCp = L.cp; LAB.gates[L.cp - 1] = 1; }
  // at each checkpoint, the one in front against your AI
  const both = dg ? Math.min(L.cp, dg.cp) : 0;
  if (dg && L !== dg && both > LAB.splitN) {
    LAB.splitN = both;
    const d = L.splits[both - 1] - dg.splits[both - 1];
    if (LAB.speed < 16) { LAB.split = (d < 0 ? '−' : '+') + Math.abs(d).toFixed(2) + '  vs YOUR AI'; LAB.splitCol = d < 0 ? '#5dff9a' : '#ff6b6b'; LAB.splitT = 1.3; }
  }
  ghostIn(L);
  if (LAB.fx !== L) { car.prevW = car.prevF = null; LAB.fx = L; }
  if (!LAB.plain) { if (!L.out && !L.done) emitEffects(dt); kickLeaves(dt); updatePetals(dt); }
  updateCamera(Math.max(dt, simT), LAB.snap); LAB.snap = false;   // fast: the camera keeps up with the race
  ghostOut();
  for (const g of LAB.pop) if (g.out || g.done) g.endT += dt;
  for (let j = 0; j < LAB.gates.length; j++) if (LAB.gates[j] > 0) LAB.gates[j] = Math.max(0.0001, LAB.gates[j] - dt * 1.5);
  LAB.msgT -= dt; LAB.splitT -= dt; LAB.flash = Math.max(0, LAB.flash - dt * 0.8); LAB.resetT -= dt;
  if (LAB.resetT < 0 && LAB.armed) labUI();
  // keep the road built well ahead, a piece a frame, so a driving test never has to wait for it
  if (road.pts[road.fin - 1].s < LAB.trk.sEnd + (LABW.exam + 2) * (LABW.len + 700)) { rFeature(); finalizeWidths(); }
  manageChunks(); if (!LAB.plain) updateParticles(dt);
}
// your car with a learned brain: it learned to race the road, so near traffic and in and around the parking
// lots (going in, donuts, coming out) it hands back to the PRO's manners, all 14 instincts, and takes over
// again gently once it is back on the open road
function labBlend(dt) {
  let near = !!AI.pad || AI.exitT > 0 || !!car.orbit || !!padAt(car.x, car.y, 60);
  const ps = playerRoad();
  // a parking lot coming up (from 500 before it until 200 after it): it hands back early, not at the gate
  if (!near) for (const pd of road.pads) { const d = pd.s - ps.s; if (d > -(pd.hl + 200) && d < pd.hl + 500) { near = true; break; } }
  if (!near && !TEST.noTraffic && TRAF.cars.length) {
    for (const tc of TRAF.cars) if (tc.live && tc.s - ps.s > -250 && tc.s - ps.s < 1800) { near = true; break; }
  }
  LAB.calm = (LAB.calm || 0) + ((near ? 1 : 0) - (LAB.calm || 0)) * (1 - Math.exp(-(near ? 6 : 1.2) * dt));
  const c = Math.round(Math.max(LAB.calm, AI.calm || 0) * 50) / 50;
  if (c === LAB.blendC) return;
  LAB.blendC = c;
  for (let i = 0; i < GENES.length; i++) { const G = GENES[i], v = LAB.base[i] + (PRO[i] - LAB.base[i]) * c; G[1][G[2]] = G[3] + (G[4] - G[3]) * v; }
}
// ghosts look like holograms of your car: cyan the learners, gold the PRO, green the brain in your car, red a crash
function labHolo() {
  let H = LAB.holo[carIdx];
  if (H) return H;
  const C = CARS[carIdx];
  const make = (q, col) => {
    const c = document.createElement('canvas'); c.width = q.width; c.height = q.height;
    const g = c.getContext('2d'); g.drawImage(q, 0, 0); g.globalCompositeOperation = 'source-atop'; g.fillStyle = col; g.fillRect(0, 0, c.width, c.height);
    return c;
  };
  H = LAB.holo[carIdx] = { cyan: C.dark.map(q => make(q, 'rgba(70,205,255,0.72)')), gold: C.dark.map(q => make(q, 'rgba(255,196,70,0.75)')),
    green: C.dark.map(q => make(q, 'rgba(90,255,150,0.72)')), red: C.dark.map(q => make(q, 'rgba(255,64,52,0.8)')) };
  return H;
}
// the AI lab, plain: a dark floor with a faint grid (so you can see it move), the strip between the walls, the asphalt,
// the walls, a dashed centre line, the parking lots. Drawn fresh each frame: no textures, no trees, no lights
function drawLabPlain() {
  const k0 = layerK(0), P = road.pts, [x0, y0, x1, y1] = visibleRange(140), runs = roadRuns(x0, y0, x1, y1);
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  ctx.fillStyle = '#0c1117'; ctx.fillRect(0, 0, SW, SH);
  ctx.setTransform(k0, 0, 0, k0, LCX - LCAMX * k0, LCY - LCAMY * k0);
  ctx.lineWidth = 1.2; ctx.strokeStyle = 'rgba(120,150,190,0.09)'; ctx.beginPath();
  for (let x = Math.floor(x0 / 160) * 160; x < x1; x += 160) { ctx.moveTo(x, y0); ctx.lineTo(x, y1); }
  for (let y = Math.floor(y0 / 160) * 160; y < y1; y += 160) { ctx.moveTo(x0, y); ctx.lineTo(x1, y); }
  ctx.stroke();
  const band = (lo, hi) => {
    ctx.beginPath();
    for (const [i0, i1] of runs) {
      for (let i = i0; i <= i1; i++) { const p = P[i], o = -lo(p); if (i === i0) ctx.moveTo(p.x + p.nx * o, p.y + p.ny * o); else ctx.lineTo(p.x + p.nx * o, p.y + p.ny * o); }
      for (let i = i1; i >= i0; i--) { const p = P[i], o = hi(p); ctx.lineTo(p.x + p.nx * o, p.y + p.ny * o); }
      ctx.closePath();
    }
  };
  const pads = padsNear(cam.x, cam.y, 1500);
  ctx.lineJoin = 'round';
  band(p => p.wl, p => p.wr); ctx.fillStyle = '#161d26'; ctx.fill();
  for (const pd of pads) { stadium(ctx, pd, CURB_W + 6); ctx.fill(); }
  band(p => p.hw, p => p.hw); ctx.fillStyle = '#262d37'; ctx.fill();
  for (const pd of pads) { stadium(ctx, pd, 0); ctx.fillStyle = '#232a33'; ctx.fill(); }
  ctx.lineWidth = 2.4; ctx.strokeStyle = '#5f6b7c';
  for (const side of [-1, 1]) { pathRunsM(ctx, runs, p => side * ((side < 0 ? p.wl : p.wr) - 2), p => !padHalfWidth(p.s)); ctx.stroke(); }
  ctx.setLineDash([14, 16]); ctx.lineWidth = 2; ctx.strokeStyle = 'rgba(150,165,185,0.35)';
  pathRunsM(ctx, runs, () => 0, p => !padHalfWidth(p.s)); ctx.stroke(); ctx.setLineDash([]);
  return k0;
}
function drawLab(k0) {
  const L = LAB.lead, world = () => ctx.setTransform(k0, 0, 0, k0, LCX - LCAMX * k0, LCY - LCAMY * k0);
  // the checkpoints: a glowing line across the road, green once the leader is through, the finish chequered
  const cps = LAB.trk.cps;
  for (let j = 0; j < cps.length; j++) {
    const r = roadAt(cps[j]), last = j === cps.length - 1, passed = L && L.cp > j, fl = LAB.gates[j] || 0;
    const ax = r.x - r.nx * (r.wl - 4), ay = r.y - r.ny * (r.wl - 4), bx = r.x + r.nx * (r.wr - 4), by = r.y + r.ny * (r.wr - 4);
    world();
    if (last) {
      const n = 14, tx = r.tx * 5, ty = r.ty * 5;
      for (let q = 0; q < n; q++) for (let row = 0; row < 2; row++) {
        const u0 = q / n, u1 = (q + 1) / n, o = row ? 1 : -1;
        ctx.fillStyle = (q + row) % 2 ? '#15161a' : '#eceef2';
        ctx.beginPath();
        ctx.moveTo(ax + (bx - ax) * u0, ay + (by - ay) * u0); ctx.lineTo(ax + (bx - ax) * u1, ay + (by - ay) * u1);
        ctx.lineTo(ax + (bx - ax) * u1 + tx * o, ay + (by - ay) * u1 + ty * o); ctx.lineTo(ax + (bx - ax) * u0 + tx * o, ay + (by - ay) * u0 + ty * o);
        ctx.fill();
      }
    }
    ctx.globalCompositeOperation = 'lighter';
    ctx.strokeStyle = passed ? 'rgba(80,255,150,0.8)' : 'rgba(80,200,255,0.6)';
    ctx.lineWidth = 3 + fl * 4; ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(bx, by); ctx.stroke();
    ctx.globalAlpha = 0.22 + fl * 0.5; ctx.lineWidth = 12 + fl * 20; ctx.stroke(); ctx.globalAlpha = 1;
    ctx.fillStyle = passed ? '#8dffb8' : '#a9e6ff';
    for (const [px, py] of [[ax, ay], [bx, by]]) { ctx.beginPath(); ctx.arc(px, py, 4, 0, TAU); ctx.fill(); }
    ctx.globalCompositeOperation = 'source-over';
  }
  // light trails: where each brain has just driven
  world(); ctx.globalCompositeOperation = 'lighter'; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  for (const g of LAB.pop) {
    const tr = g.trail;
    if (g.out || tr.length < 4) continue;
    const a = g.done ? Math.max(0, 1 - g.endT * 2.5) : 1;
    if (a <= 0.01) continue;
    if (g.hidden) continue;
    ctx.strokeStyle = g === LAB.drvG ? 'rgba(255,200,90,1)' : 'rgba(80,200,255,1)';
    ctx.globalAlpha = 0.22 * a; ctx.lineWidth = 2.2;
    ctx.beginPath(); ctx.moveTo(tr[0], tr[1]);
    for (let i = 2; i < tr.length; i += 2) ctx.lineTo(tr[i], tr[i + 1]);
    ctx.lineTo(g.car.x, g.car.y); ctx.stroke();
  }
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  // the one in front: the real car, lights and all; the rest of the swarm over it
  if (L && !L.out && !L.done) { ghostIn(L); drawCar(k0); ghostOut(); }
  const H = labHolo(), C = CARS[carIdx], Lc = CAR_L, Wd = C.w, px = Lc * k0;
  let mi = 0;
  for (let i = 0; i < C.mips.length; i++) if (C.mips[i].height >= px) mi = i;
  ctx.globalCompositeOperation = 'lighter';
  for (const g of LAB.pop) {
    if ((g === L && !g.out && !g.done) || g.hidden) continue;
    let a = g === LAB.drvG ? 0.62 : 0.45, spr = g === LAB.drvG ? H.gold : H.cyan;
    if (g.out) { a = Math.max(0, 0.85 - g.endT * 1.1); spr = H.red; }
    else if (g.done) a *= Math.max(0, 1 - g.endT * 2.5);
    if (a <= 0.01) continue;
    const c = Math.cos(g.car.a) * k0, sn = Math.sin(g.car.a) * k0;
    ctx.setTransform(c, sn, -sn, c, LCX + (g.car.x - LCAMX) * k0, LCY + (g.car.y - LCAMY) * k0);
    ctx.globalAlpha = a; ctx.drawImage(spr[mi], -Wd / 2, -Lc / 2, Wd, Lc);
    if (!g.out) { ctx.globalAlpha = a * 0.8; ctx.drawImage(TAIL, -Wd / 2, Lc / 2 - 9, 12, 12); ctx.drawImage(TAIL, Wd / 2 - 12, Lc / 2 - 9, 12, 12); }
  }
  // where one crashed: a red ring
  world();
  for (const g of LAB.pop) if (g.out && g.endT < 0.8 && !g.hidden) {
    const k = g.endT / 0.8;
    ctx.globalAlpha = 1 - k; ctx.strokeStyle = '#ff4a3d'; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.arc(g.car.x, g.car.y, 12 + k * 46, 0, TAU); ctx.stroke();
  }
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  // a name tag on your AI
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.font = 'italic 800 ' + Math.round(8.5 * PX) + 'px system-ui, -apple-system, Segoe UI, sans-serif';
  const dg = LAB.drvG;
  if (dg && !dg.out && !dg.done) {
    ctx.fillStyle = '#ffd36a'; ctx.globalAlpha = 0.9;
    ctx.fillText('YOUR AI v' + LAB.ver, LCX + (dg.car.x - LCAMX) * k0, LCY + (dg.car.y - LCAMY) * k0 - 38 * k0);
  }
  ctx.globalAlpha = 1; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
}
// once, after the update: your AI was trained in the cloud
function drawNews() {
  const t = LAB.newsT, a = Math.min(1, t * 1.5, (4 - t) * 3);
  drawBanner('AI upgraded to v' + LAB.ver, 'Trained in the cloud for ' + SHIPPED.hours + ' hours of driving', INK.gold, 4 - t, Math.max(0, a), '新');
}
function drawDirtToast() {
  const t = DIRT.toastT, a = Math.min(1, t * 1.5, (2.8 - t) * 3), kd = stageKind(DIRT.seen);
  drawBanner('Stage ' + DIRT.seen + ': ' + STAGE_NAMES[kd], STAGE_SUBS[kd], STAGE_COLS[kd], 2.8 - t, Math.max(0, a), STAGE_KANJI[kd]);
}
function drawLabHud() {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  const u = PX, cx = SW / 2;
  const text = (t, x, y, size, col, a, al) => {
    ctx.globalAlpha = Math.max(0, Math.min(1, a)); ctx.textAlign = al || 'center';
    ctx.font = 'italic 800 ' + Math.round(size * u) + 'px system-ui, -apple-system, Segoe UI, sans-serif';
    ctx.lineWidth = Math.max(2, size * u * 0.16); ctx.strokeStyle = 'rgba(8,10,16,0.85)'; ctx.strokeText(t, x, y); ctx.fillStyle = col; ctx.fillText(t, x, y);
  };
  if (LAB.flash > 0) { ctx.globalAlpha = LAB.flash * 0.25; ctx.fillStyle = '#ffd36a'; ctx.fillRect(0, 0, SW, SH); }
  const L = LAB.lead, alive = LAB.pop.filter(g => !g.out && !g.done && !g.hidden).length;
  text('AI LAB  ·  GENERATION ' + (LAB.gen + 1), cx, 54 * u, 15, '#7fe3ff', 1);
  text('road ' + LAB.stage + '   ' + (L ? 'checkpoint ' + L.cp + '/' + LAB.trk.cps.length + '   ' : '') + LAB.t.toFixed(1) + ' s   ' + alive + ' on track   ' + spdName(LAB.speed), cx, 74 * u, 10, '#e9edf5', 0.8);
  if (LAB.exam) {
    let dots = ''; for (const g of LAB.exam.c) dots += g.done ? '●' : g.out ? '✕' : '○';
    text('DRIVING TEST  ' + dots, cx, 92 * u, 9.5, '#ffd36a', 0.95);
  } else if (LAB.streak > 0) {
    let dots = ''; if (LAB.formB) for (const r of formOf(LAB.formB.res).rs) dots += r.done && r.mDrv > 0 ? '●' : '○';
    text('FORM  ' + dots + '  beat your AI on ' + LAB.streak + ' of its last ' + LABW.form + ' roads (needs ' + LABW.streak + ')', cx, 92 * u, 9, '#ffd36a', 0.9);
  }
  if (LAB.msgT > 0) {
    const a = Math.min(1, LAB.msgT * 1.5);
    text(LAB.msg, cx, 118 * u, LAB.msg.length > 18 ? 17 : 22, LAB.msgCol, a);
    if (LAB.sub) text(LAB.sub, cx, 140 * u, 10, '#e9edf5', a * 0.85);
  }
  if (LAB.splitT > 0) text(LAB.split, cx, 164 * u, 15, LAB.splitCol, LAB.splitT * 2);
  // the learning curve: each generation against v1, where the AI started (above the line: better than v1)
  const gw = 140 * u, gh = 54 * u, gx = 10 * u, gy = SH - gh - 16 * u;
  ctx.globalAlpha = 0.62; ctx.fillStyle = '#060a12';
  ctx.beginPath(); if (ctx.roundRect) ctx.roundRect(gx, gy, gw, gh, 8 * u); else ctx.rect(gx, gy, gw, gh); ctx.fill();
  ctx.globalAlpha = 1;
  text('LEARNING  ·  vs v1', gx + 8 * u, gy + 9 * u, 7.5, '#7fe3ff', 0.85, 'left');
  const H = LAB.hist, vals = [];
  const cl = v => clamp(v * 100, -25, 25);              // one freak road shouldn't squash the rest of the curve
  for (const v of H) vals.push(cl(v.m), cl(v.med));
  if (vals.length) {
    let lo = Math.min(0, ...vals), hi = Math.max(0, ...vals);
    if (hi - lo < 8) { hi = Math.max(hi, lo + 8); }
    const top = gy + 18 * u, bot = gy + gh - 7 * u, Y = v => bot - (bot - top) * (v - lo) / (hi - lo);
    const n = Math.max(10, H.length), X = i => gx + 8 * u + (gw - 34 * u) * i / (n - 1);
    ctx.globalAlpha = 0.9; ctx.strokeStyle = '#ffd36a'; ctx.lineWidth = 1.2 * u; ctx.setLineDash([4 * u, 3 * u]);
    ctx.beginPath(); ctx.moveTo(gx + 8 * u, Y(0)); ctx.lineTo(gx + gw - 26 * u, Y(0)); ctx.stroke(); ctx.setLineDash([]);
    text('v1', gx + gw - 6 * u, Y(0), 7, '#ffd36a', 0.9, 'right');
    // the line: the generation as a whole (its middle brain), smoothed a little; the dots: its best
    ctx.globalAlpha = 1; ctx.strokeStyle = '#7fe3ff'; ctx.lineWidth = 1.8 * u; ctx.beginPath();
    let sm = null;
    H.forEach((v, i) => { sm = sm === null ? v.med : sm + (v.med - sm) * 0.4; const yy = Y(cl(sm)); if (i) ctx.lineTo(X(i), yy); else ctx.moveTo(X(i), yy); });
    ctx.stroke();
    H.forEach((v, i) => {
      ctx.fillStyle = v.adopt ? '#ffd36a' : v.m > 0 ? '#8dffb8' : '#ff9a7a'; ctx.globalAlpha = v.adopt ? 1 : 0.75;
      ctx.beginPath(); ctx.arc(X(i), Y(cl(v.m)), (v.adopt ? 3.2 : 1.5) * u, 0, TAU); ctx.fill();
    });
    ctx.globalAlpha = 1;
  } else text('first road…', gx + gw / 2, gy + gh / 2 + 4 * u, 8, '#c9d1db', 0.6);
  ctx.globalAlpha = 1; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
}
// buttons, over the bottom right of the game
const labBox = document.createElement('div');
labBox.style.cssText = 'position:absolute;pointer-events:none;z-index:8;left:0;top:0;width:100%;height:100%';
document.body.appendChild(labBox);
function labButton(bottom) {
  const b = document.createElement('button');
  b.style.cssText = 'position:absolute;right:10px;bottom:' + bottom + 'px;pointer-events:auto;padding:8px 12px;border-radius:10px;' +
    'border:1px solid rgba(127,227,255,0.55);background:rgba(8,12,20,0.74);color:#7fe3ff;font:italic 800 12px system-ui,-apple-system,Segoe UI,sans-serif;' +
    'letter-spacing:0.5px;cursor:pointer;touch-action:manipulation;-webkit-tap-highlight-color:transparent';
  b.addEventListener('pointerdown', e => e.stopPropagation());
  labBox.appendChild(b);
  return b;
}
const labBtn = labButton(14), labSpd = labButton(54), labRst = labButton(94), labShr = labButton(134);
function labUI() {
  labBtn.textContent = LAB.on ? 'BACK TO DRIVING' : 'AI LAB  ·  v' + LAB.ver + (LAB.gen ? '  ·  GEN ' + LAB.gen : '');
  labSpd.textContent = 'SPEED ' + spdName(LAB.speed);
  labSpd.style.display = labRst.style.display = labShr.style.display = LAB.on ? 'block' : 'none';
  labShr.textContent = 'SHARE BRAIN';
  const armed = LAB.resetT > 0;
  labRst.textContent = armed ? 'TAP AGAIN TO FORGET ALL' : 'RESET BRAIN';
  labRst.style.color = armed ? '#ff8a7a' : '#7fe3ff'; LAB.armed = armed;
}
function labToggle() { if (LAB.on) labStop(); else labStart(); labUI(); }
const LAB_SPEEDS = [1, 2, 4, 8, 16, 32, 999], spdName = v => v >= 999 ? 'MAX' : 'x' + v;
function labSpeed() { LAB.speed = LAB_SPEEDS[(LAB_SPEEDS.indexOf(LAB.speed) + 1) % LAB_SPEEDS.length]; labUI(); }
labBtn.addEventListener('click', e => { e.stopPropagation(); labToggle(); });
labSpd.addEventListener('click', e => { e.stopPropagation(); labSpeed(); });
labShr.addEventListener('click', e => { e.stopPropagation(); shareBrain(); });
// your AI as a short code: its version, its generation and its 14 numbers
const brainCode = () => 'CANYON-BRAIN v' + LAB.ver + ' g' + LAB.gen + ' ' + (LAB.champ || PRO).map(v => Math.round(v * 1e5)).join('.');
function shareBrain() {
  if (!LAB.champ || sameX(LAB.champ, SHIPPED.x)) return labMsg('NOTHING NEW TO SHARE YET', '#ffb36a', 'your AI is still the one everyone gets (v' + LAB.ver + ') · train until it upgrades', 3.2, 3);
  const code = brainCode();
  const show = copied => {             // the code in a box, to copy by hand if the copy didn't work
    let box = document.getElementById('brainBox');
    if (!box) {
      box = document.createElement('div'); box.id = 'brainBox';
      box.style.cssText = 'position:absolute;left:7%;right:7%;top:28%;pointer-events:auto;padding:12px;border-radius:12px;background:rgba(8,12,20,0.95);' +
        'border:1px solid rgba(127,227,255,0.6);color:#e9edf5;font:600 12px system-ui,-apple-system,Segoe UI,sans-serif;text-align:center';
      const title = document.createElement('div'), ta = document.createElement('textarea'), ok = document.createElement('button');
      title.style.cssText = 'margin-bottom:8px;color:#7fe3ff;font-style:italic;font-weight:800';
      ta.readOnly = true; ta.style.cssText = 'width:100%;height:70px;font:12px monospace;background:#0c1117;color:#e9edf5;border:1px solid #3a4452;border-radius:8px;padding:6px;box-sizing:border-box;resize:none';
      ok.textContent = 'DONE'; ok.style.cssText = 'margin-top:8px;padding:7px 16px;border-radius:8px;border:1px solid rgba(127,227,255,0.55);background:#0c1117;color:#7fe3ff;font:italic 800 12px system-ui,sans-serif;cursor:pointer';
      ok.addEventListener('click', e => { e.stopPropagation(); box.remove(); });
      for (const ev of ['pointerdown', 'keydown', 'keyup']) box.addEventListener(ev, e => e.stopPropagation());
      box.append(title, ta, ok); labBox.appendChild(box);
    }
    box.firstChild.textContent = copied ? 'COPIED ✓  ·  PASTE IT TO CLAUDE' : 'YOUR BRAIN  ·  COPY THIS AND PASTE IT TO CLAUDE';
    const ta = box.querySelector('textarea'); ta.value = code; ta.focus(); ta.select();
  };
  try { navigator.clipboard.writeText(code).then(() => show(true), () => show(false)); } catch (e) { show(false); }
}
labRst.addEventListener('click', e => {
  e.stopPropagation();
  if (LAB.resetT > 0) { LAB.resetT = 0; labReset(); } else LAB.resetT = 3;
  labUI();
});
function placeLabUI() { labBox.style.left = cv.style.left; labBox.style.top = cv.style.top; labBox.style.width = cv.style.width; labBox.style.height = cv.style.height; }
labUI();

const TEST = { auto: false, donut: false, noAI: false, dbg: false, hold: false };
const DBG = [];
function update(dt) {
  T += dt;
  STATS.t += dt; STATS.dist += car.speed * dt;
  if (car.hold) STATS.holdT += dt;
  if (car.speed > 110 && Math.abs(car.slip) > 0.16) { STATS.driftT += dt; STATS.angSum += Math.abs(car.slip) * dt; }
  if (TEST.trace && (STATS.t * 60 | 0) % 2 === 0) TRACE.push([+car.x.toFixed(1), +car.y.toFixed(1), car.hold ? car.dir : 0, Math.round(car.speed), +car.a.toFixed(3)]);
  if (LAB.champ) labBlend(dt);
  if (LAB.cloudNews && T > 2.5) { LAB.cloudNews = false; labSave(); LAB.newsT = 4; }
  if (LAB.newsT > 0) LAB.newsT -= dt;
  { const st = (road.pts[car.hint] && road.pts[car.hint].stage) || 1;
    if (st > DIRT.seen && !car.orbit && !padAt(car.x, car.y, 30)) { if (DIRT.seen) DIRT.toastT = 2.8; DIRT.seen = st; }
    if (DIRT.toastT > 0) DIRT.toastT -= dt; }
  const parked = !!CP.state;
  if (!parked) { cpWatch(); aiDrive(dt); }
  if (TEST.dbg) { const ri = roadInfo(car.x, car.y, car.hint); DBG.push([+T.toFixed(3), Math.round(car.speed), Math.round(TGT.v), +car.slip.toFixed(3), +TGT.slip.toFixed(3), +CTL.d.toFixed(3), Math.round(CTL.spin), +CTL.brake.toFixed(2), +ri.lat.toFixed(1), +(AI.latOff || 0).toFixed(1), +TGT.thd.toFixed(3), +car.w.toFixed(3), car.hold ? car.dir : 0, Math.round(car.rearSlide), +(road.pts[ri.i].ks * 1000).toFixed(2), +CTL.cost.toFixed(2), Math.round(car.frontSlide)]); }
  updateTraffic(dt);
  updateCops(dt);
  collideCars();
  if (parked) cpStep(dt);
  else {
    planDrive(dt);
    if (!cpApproach()) { const n = Math.max(2, Math.ceil(dt * PH.hz - 0.01)); for (let i = 0; i < n; i++) updateCar(dt / n); }
  }
  if (TRAF.cars.length + COP.cars.length > 1) collideCars();   // (again: you may have knocked one into another)
  cpUpdateUI(dt); econTick(dt, !parked);
  updateCamera(dt, false);
  manageChunks();

  emitEffects(dt);
  updatePuddles(dt);
  updateParticles(dt);
  scoreUpdate(dt); exhaustPops(dt); trailUpdate(); kickLeaves(dt); updatePetals(dt);
}
function frame(now) {
  requestAnimationFrame(frame);
  // 120 Hz screens: run a steady 60 instead of an uneven 70-120
  if ((FPS30 && now - last < 30) || (HZ_CAP && now - last < HZ_MIN)) return;
  const real = (now - last) / 1000, dt = Math.min(real, 1 / 12); last = now;
  RAFS.push(real * 1000); if (RAFS.length > 60) RAFS.shift();
  if (!started) {                       // assets still loading: dark green, not black
    if (!FAILED) { ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = '#0b1210'; ctx.fillRect(0, 0, SW, SH); }
    return;
  }
  if (!running || TEST.hold) return;   // (hold: a test steps the game itself)
  if (!READY) {                         // the map on screen gets built first (the car waits, frames keep coming)
    if (!warm0) warm0 = now;
    updateCamera(0, true); manageChunks();
    if (!VIS.some(needsBake) || now - warm0 > 2500) { READY = true; readyAt = performance.now(); }
    render();
    return;
  }
  const a0 = performance.now();
  if (LAB.on) labUpdate(dt); else update(dt);
  const a1 = performance.now();
  render();
  const a2 = performance.now();
  JS_U += a1 - a0; JS_R += a2 - a1; JS_N++; workT += a2 - a0; workN++;
  JS_EMA += (a2 - a0 - JS_EMA) * 0.05;
  watchSpeed(real);
  if (real > 0 && real < 0.1) { FTS.push(real * 1000); if (FTS.length > 40) FTS.shift(); if (FTS.length >= 10 && (frameN & 15) === 0) FRAME_MS = FTS.slice().sort((u, v) => u - v)[FTS.length >> 1]; }
  fpsN++; fpsT += real; if (fpsT > 0.5) { fps = Math.round(fpsN / fpsT); fpsN = 0; fpsT = 0; }
}
function resize() {
  const ww = innerWidth, wh = innerHeight;
  if (ww / wh > 9 / 16) { GH = wh; GW = Math.round(wh * 9 / 16); } else { GW = ww; GH = wh; }
  cv.style.width = GW + 'px'; cv.style.height = GH + 'px';
  cv.style.left = Math.round((ww - GW) / 2) + 'px'; cv.style.top = Math.round((wh - GH) / 2) + 'px';
  placeLabUI();
  applyScale();
}
function applyScale() {
  let sc = Math.min(2, window.devicePixelRatio || 1);
  const pix = GW * GH * sc * sc;
  if (pix > MAX_PIX) sc *= Math.sqrt(MAX_PIX / pix);
  if (!RES_LOCKED && GW >= 60) RES = Math.max(48, Math.round(CS * GW * sc / VIEW_W)) / CS;
  if (!RES) RES = 0.3;
  sc *= QUALITY;
  SW = Math.max(120, Math.round(GW * sc)); SH = Math.max(200, Math.round(GH * sc));
  cv.width = SW; cv.height = SH;
  PX = SW / GW; DPR = PX;
  ZOOM = RES * QUALITY;
  sizeSmokeLayer();
}
// If a device can't keep up, drop the render resolution (only while that actually helps).
let qT = 0, qPending = false, qFrozen = false, qLastF = 0, qLastQ = 1;
const qTimes = [];
// Pick the frame cap and the render tier from how this device actually runs
let HZ_CAP = false, HZ_MIN = 14, tierT = 0, tierN = 0;
const RAFS = [];
let lowN = 0, FPS30 = false, fps30At = 0, fps30Tries = 0, workT = 0, workN = 0, tierProbe = null, tierBlock = 0;
function watchSpeed(real) {
  if (!HZ_CAP && RAFS.length >= 40) {
    const q = RAFS.slice().sort((u, v) => u - v)[Math.floor(RAFS.length * 0.25)];
    if (q < 9.5) { HZ_CAP = true; HZ_MIN = q * 1.5; }   // display faster than ~105 Hz: every other refresh
  }
  if (!READY || TEST.noTier || performance.now() - readyAt < 1500) return;
  tierT += real; tierN++;
  if (tierT < 3) return;
  const f = tierN / tierT, work = workN ? workT / workN : 99;
  tierT = 0; tierN = 0; workT = 0; workN = 0;
  if (FPS30) {
    // held at 30: once frames take little work again (the phone cooled down, a heavy stretch passed), go back to 60
    if (work < 6 && performance.now() - fps30At > 15000 * fps30Tries) { FPS30 = false; lowN = 0; }
    return;
  }
  if (tierProbe) {                          // just went lighter: did it actually help?
    if (f < tierProbe.f0 * 1.08) { setTierFast(tierProbe.from); tierBlock = performance.now() + 60000; }   // no: the limit is elsewhere (browser cap, another app)
    tierProbe = null; lowN = 0;
    return;
  }
  lowN = f < 44 ? lowN + 1 : 0;
  if (lowN >= 2 && performance.now() > tierBlock) {   // slow for ~6 s, at any point in the session
    lowN = 0;
    if (TIER < TIERS.length - 1) { tierProbe = { from: TIER, f0: f }; setTierFast(TIER + 1); }
    else if (f < 38) { FPS30 = true; fps30At = performance.now(); fps30Tries++; }   // last resort: a steady 30 beats a shaky 30-38
  }
}
// lighter drawing without rebuilding the map (no pause): fewer canvas pixels, the map images drawn scaled
function setTierFast(t) {
  TIER = t; QUALITY = Math.sqrt(TIERS[t] / TIERS[0]);
  applyScale();
}
function setTier(t) {
  TIER = t; MAX_PIX = TIERS[t];
  for (const ch of chunks.values()) releaseChunk(ch);
  for (const c of POOL.o) freeCanvas(c);
  for (const c of POOL.a) freeCanvas(c);
  for (const t of TILES) if (t) { t.width = 0; t.height = 0; }
  if (OV) { OV.width = 0; OV.height = 0; }
  POOL.o.length = 0; POOL.a.length = 0; TILES.length = 0;
  JOB = null; JOBCH = null; DIRTY.clear();
  RES_LOCKED = false; RES = 0; OV = null;
  applyScale();
  READY = false; warm0 = 0;
}
function adaptQuality(real) {
  if (qFrozen || T < 3) return;
  qT += real; qTimes.push(real);
  if (qT < 2) return;
  // typical frame time (median), so one hiccup (a bake, a tab switch) doesn't count
  qTimes.sort((a, b) => a - b);
  const f = 1 / Math.max(1e-3, qTimes[qTimes.length >> 1]);
  qT = 0; qTimes.length = 0;
  if (qPending) {
    qPending = false;
    if (f < qLastF * 1.12) { QUALITY = qLastQ; applyScale(); qFrozen = true; }
    return;
  }
  if (f < 46 && QUALITY > 0.5) { qLastF = f; qLastQ = QUALITY; QUALITY = Math.max(0.5, QUALITY * 0.8); applyScale(); qPending = true; }
}
const pointers = new Set(), keys = new Set();
cv.addEventListener('pointerdown', e => { e.preventDefault(); pointers.add(e.pointerId); try { cv.setPointerCapture(e.pointerId); } catch (_) {} if (pointers.size === 2 && CARS && !CP.state) nextCar(); setHold(true); });
const release = e => { pointers.delete(e.pointerId); if (!pointers.size && !keys.size) setHold(false); };
cv.addEventListener('pointerup', release); cv.addEventListener('pointercancel', release); cv.addEventListener('lostpointercapture', release);
window.addEventListener('keydown', e => { if (e.repeat) return;
  if (e.code === 'Enter' || e.code === 'NumpadEnter') { if (ECON.away && !ECON.away.out) { awayCollect(); return; } if (CP.state === 'wait') { cpGo(); return; } }
  if (e.code === 'KeyC') { if (CARS) nextCar(); return; }
  if (e.code === 'KeyL') { labToggle(); return; }
  if (e.code === 'KeyF' && LAB.on) { labSpeed(); return; } keys.add(e.code); setHold(true); if (e.code === 'Space') e.preventDefault(); });
window.addEventListener('keyup', e => { keys.delete(e.code); if (!keys.size && !pointers.size) setHold(false); });
window.addEventListener('blur', () => { pointers.clear(); keys.clear(); setHold(false); });
window.addEventListener('contextmenu', e => e.preventDefault());
document.addEventListener('visibilitychange', () => {
  running = !document.hidden; last = performance.now();
  if (document.hidden) { ECON.hideAt = Date.now(); econSave(); } else if (ECON.hideAt) { awayFrom(ECON.hideAt); ECON.hideAt = 0; }
});
window.addEventListener('pagehide', () => econSave());
window.addEventListener('resize', resize);

async function start() {
  resize();
  await prepAssets();
  ensureRoad(-4000);
  rStartRoad();
  const i0 = Math.round(START_BACK / DS), p0 = road.pts[i0];
  car.x = p0.x; car.y = p0.y; car.a = 0; car.hint = i0;
  cam.x = car.x; cam.y = car.y;
  updateCamera(0, true);
  manageChunks();
  started = true;
  last = performance.now();
  // test / tuning hook (no UI)
  window.__drift = {
    car, cam, road, chunks, setHold, TEST, flying, smoke, birdsAir, nextCar, toriiAt, PET, COP, camAt, offence, addStar, copSpawn, trafCars: () => TRAF.cars.filter(c => c.live),
    get fps() { return fps; }, get T() { return T; }, get bakes() { return [BAKES, Math.round(BAKE_MS), +BAKE_MAX[0].toFixed(1), BAKE_MAX[1]]; }, jsTimes() { const r = [+(JS_U / JS_N).toFixed(2), +(JS_R / JS_N).toFixed(2), JS_N]; JS_U = JS_R = JS_N = 0; return r; }, get q() { return QUALITY; }, takeTrace() { const t = TRACE.slice(); TRACE.length = 0; return t; }, roadDump(i0, i1) { const P = road.pts, o = []; for (let i = Math.max(0, i0); i < Math.min(road.fin, i1); i += 2) { const p = P[i]; o.push([+p.x.toFixed(1), +p.y.toFixed(1), +p.nx.toFixed(4), +p.ny.toFixed(4), +p.wl.toFixed(1), +p.wr.toFixed(1), +(p.ks || 0).toFixed(5), +p.hw.toFixed(1)]); } return o; }, roadIdx() { return roadInfo(car.x, car.y, car.hint).i; }, get feat() { return FEAT; }, ensure(y) { const t = performance.now(); ensureRoad(y); return [road.fin, road.pts.length, +(performance.now() - t).toFixed(1)]; }, AI_K, AI, ASSIST, ALWAYS, ORBIT, DRIFT, PH, PCTL, CTL, TGT, TRAF, DODGE, AVOID, SCORE, LAB, labStart, labStop, labUpdate, labReset, GENES, PRO, SAFE, get skidN() { return SKID_N; }, takeDbg() { const d = DBG.slice(); DBG.length = 0; return d; }, get view() { return [ZOOM, PX, SW, SH, LCAMX, LCAMY]; }, get stats() { return Object.assign({}, STATS); }, resetStats() { for (const k in STATS) STATS[k] = 0; }, setQ(v) { QUALITY = v; applyScale(); }, get pool() { return [POOL.o.length, POOL.a.length, chunks.size]; }, get canvasMB() { let px = 0; const add = c => { if (c) px += c.width * c.height; }; for (const ch of chunks.values()) { if (ch.top && !ch.top.shared) add(ch.top); add(ch.floor); add(ch.leafC); add(ch.comp); } for (const c of POOL.o) add(c); for (const c of POOL.a) add(c); for (const t of TILES) add(t); add(OV); return Math.round(px * 4 / 1e5) / 10; }, get leak() { let lv = 0; for (const ch of chunks.values()) lv += (ch.leaves ? ch.leaves.length : 0); return { mk: MK_N, chunks: chunks.size, pts: road.pts.length, pads: road.pads.length, active: ACTIVE.size, birds: birdsAir.length, flying: flying.length, smoke: smoke.length, leaves: lv, rg: RG.size, gg: GG.size, heap: performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1e6) : -1 }; },
    profile(n) {
      const acc = {}; let t = performance.now(); const fl = () => ctx.getImageData(0, 0, 1, 1);
      const prof = name => { fl(); const now = performance.now(); acc[name] = (acc[name] || 0) + (now - t); t = now; };
      let upd = 0;
      for (let i = 0; i < n; i++) { const a = performance.now(); update(1 / 60); upd += performance.now() - a; fl(); t = performance.now(); render(prof); }
      const out = { update: +(upd / n).toFixed(2) }; let tot = 0;
      for (const k in acc) { out[k] = +(acc[k] / n).toFixed(2); tot += acc[k] / n; }
      out.renderTotal = +tot.toFixed(2); out.canvas = SW + 'x' + SH; return out;
    },
    advance(sec) { const n = Math.round(sec * 60); for (let i = 0; i < n; i++) update(1 / 60); render(); },
    toScreen(x, y) { return [LCX + (x - LCAMX) * LZ, LCY + (y - LCAMY) * LZ, LZ]; }, get ready() { return READY; }, PUD, puddleAt, DIRT, get onDirt() { const p = road.pts[car.hint]; return p ? p.dirt || 0 : 0; },
    onPad() { return !!padAt(car.x, car.y, 0); },
    debugCar() {
      const ri = roadInfo(car.x, car.y, car.hint), p = ri.p, out = { x: +car.x.toFixed(1), y: +car.y.toFixed(1), vx: +car.vx.toFixed(1), vy: +car.vy.toFixed(1), a: +car.a.toFixed(2), w: +car.w.toFixed(2), lat: +ri.lat.toFixed(1), wl: +p.wl.toFixed(1), wr: +p.wr.toFixed(1), i: ri.i, trees: [] };
      forChunksInRect(car.x - 80, car.y - 80, car.x + 80, car.y + 80, ch => { if (ch.ftrees) for (const t of ch.ftrees) { const d = Math.hypot(car.x - t.x, car.y - t.y); if (d < 80) out.trees.push(+d.toFixed(1)); } });
      return out;
    },
    padAhead() { const pd = road.pads.find(p => p.y < car.y); return pd ? Math.round(car.y - pd.y) : -1; },
    CP, ECON, UPG, GARAGE, TUNE, cpGo, buyUpg, carTap, rebirthTap, econSave, econLoad, awayFrom, applyTune, shopLayout, get carIdx() { return carIdx; }
  };
}
let errBox = null;
function showError(msg) {
  if (errBox) return;
  errBox = document.createElement('div');
  errBox.style.cssText = 'position:fixed;left:8px;right:8px;bottom:8px;padding:8px 10px;background:rgba(0,0,0,0.72);color:#f3eee4;font:12px/1.35 monospace;white-space:pre-wrap;pointer-events:none;z-index:9;border-radius:6px';
  errBox.textContent = 'Error: ' + msg;
  document.body.appendChild(errBox);
}
window.addEventListener('error', e => showError((e.message || 'unknown') + (e.lineno ? ' @' + e.lineno : '')));
window.addEventListener('unhandledrejection', e => showError(String((e.reason && (e.reason.message || e.reason)) || 'promise rejected')));
econLoad();
requestAnimationFrame(frame);
start().catch(err => {
  started = false; FAILED = true; showError(String(err && (err.message || err)));
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = '#111'; ctx.fillRect(0, 0, SW, SH);
  ctx.fillStyle = '#e9e2d4'; ctx.font = (14 * DPR) + 'px sans-serif'; ctx.fillText(String(err.message || err), 16 * DPR, 40 * DPR);
  console.error(err);
});
})();
