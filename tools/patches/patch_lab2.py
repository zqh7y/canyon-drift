#!/usr/bin/env python3
# AI LAB, take 2: learning from scratch, the way the "AI learns to drive" videos do it.
# - every ghost is a brain of 14 driving instincts; generation 1 is random (it knows nothing)
# - it races the PRO (the hand-tuned driver) on the same road; beat it and the brain drives your car
# - runs are deterministic (each ghost has its own dice), so a record is a record, not luck
# - checkpoint splits against the record, a learning curve, crash markers, hologram ghosts
# - what it learned is kept in the browser and it carries on next time
import sys
P = sys.argv[1]
s = open(P).read()

def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt:
        sys.exit(f"expected {cnt}, found {n}: {old[:90]!r}")
    s = s.replace(old, new)

# the dice and the car's state can be swapped for a ghost's while it drives
rep("const rand = Math.random;\n", "let rand = Math.random;\nconst RAND0 = rand;\n")
rep("const car = {\n", "let car = {\n")
rep("const CTL = { d: 0,", "let CTL = { d: 0,")
rep("const TGT = { thd: 0,", "let TGT = { thd: 0,")
rep("const AI = { t: 1, on: true };", "let AI = { t: 1, on: true };")

a = s.index("// ---------------------------------------------------------------- AI LAB: the driver teaches itself")
b = s.index("labButtons();\n", a) + len("labButtons();\n")
LAB = r"""// ---------------------------------------------------------------- AI LAB: the driver teaches itself
// Ghost cars speedrun the road ahead, checkpoint to checkpoint. Each ghost is a "brain": 14 driving instincts
// (how fast it goes, how much grip it trusts, how late it brakes, how far ahead it looks, how much angle, how
// wide a line, which bends it throws it into, links, and carries the slide across). After every run the best
// brains (time, +0.3 s for each wall touch, a bonus for the angle it holds) breed the next generation, with
// random mutations and one newcomer. It starts knowing nothing. To drive your car it has to beat the PRO (the
// hand-tuned driver) on the same road. What it learns stays in this browser, so it keeps getting better.
const LABP = { vTop: 1 };
const GENES = [
  ['SPEED', LABP, 'vTop', 0.8, 1.3],
  ['GRIP', PCTL, 'lat', 0.55, 1.15],
  ['BRAKING', PCTL, 'dec', 90, 280],
  ['VISION', PCTL, 'lead', 0.25, 1.2],
  ['ANGLE', PCTL, 'a0', 0.35, 1.05],
  ['MIN ANGLE', PCTL, 'aMin', 0.3, 0.95],
  ['MAX ANGLE', PCTL, 'aMax', 0.65, 1.25],
  ['BEND ANGLE', PCTL, 'aK', 20, 110],
  ['LINE', AI_K, 'lineMin', 4, 38],
  ['LINE MIX', AI_K, 'lineVar', 0, 20],
  ['THROW', AI_K, 'kStart', 0.0006, 0.002],
  ['LINK', AI_K, 'kLink', 0.0005, 0.0018],
  ['CARRY', AI_K, 'kCarry', 0.0004, 0.0024],
  ['SET UP', PCTL, 'brakeFirst', 0, 90],
];
const geneNow = () => GENES.map(([, o, k, lo, hi]) => clamp((o[k] - lo) / (hi - lo), 0, 1));
function geneSet(x) { for (let i = 0; i < GENES.length; i++) { const G = GENES[i]; G[1][G[2]] = G[3] + (G[4] - G[3]) * x[i]; } }
const PRO = geneNow();                                  // the hand-tuned driver
const LABW = { wall: 0.3, side: 0.12, out: 120, budget: 6, gap: 300, len: 3000 };
const LAB = { on: false, speed: 4, n: 14, gen: 0, seeds: null, champ: null, pop: [], t: 0, limit: 30, cps: [], i0: 0, s0: 0, sEnd: 0,
  best: 1e9, bestRun: null, bar: 1e9, barRun: null, sigma: 0.25, hist: [], ghost: null, lead: null, leadCp: 0, fx: null, flash: 0,
  msg: '', msgCol: '#fff', msgT: 0, sub: '', split: '', splitCol: '#fff', splitT: 0, seed: 1, ph: 0, T0: 0, box: null, snap: false,
  resetT: 0, holo: [], base: null, gates: null, tracks: 0 };
const labOk = x => Array.isArray(x) && x.length === GENES.length && x.every(v => typeof v === 'number' && v >= 0 && v <= 1);
const sameX = (a, b) => !!a && !!b && a.every((v, i) => Math.abs(v - b[i]) < 1e-6);
try {                                                   // what it learned last time
  const sv = JSON.parse(localStorage.getItem('canyonDriftLab') || 'null');
  if (sv && sv.v === 1) {
    LAB.gen = Math.max(0, sv.gen | 0); LAB.tracks = Math.max(0, sv.tracks | 0);
    if (Array.isArray(sv.pop)) LAB.seeds = sv.pop.filter(labOk).slice(0, 40);
    if (labOk(sv.champ)) { LAB.champ = sv.champ; geneSet(sv.champ); }
  }
} catch (e) {}
function labSave() {
  const r4 = x => x.map(v => Math.round(v * 1e4) / 1e4);
  try {
    localStorage.setItem('canyonDriftLab', JSON.stringify({ v: 1, gen: LAB.gen, tracks: LAB.tracks, pop: (LAB.seeds || []).map(r4), champ: LAB.champ && r4(LAB.champ) }));
  } catch (e) {}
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
// a ghost: its own car, controls, plan and memory, and its own dice (the same dice for every ghost, so the
// only difference between two runs is the brain)
const CAR0 = Object.assign({}, car), CTL0 = Object.assign({}, CTL), TGT0 = Object.assign({}, TGT), AI0 = Object.assign({}, AI);
function blankLike(main, clean, over) {
  const o = {};
  for (const k in main) { const v = main[k]; o[k] = typeof v === 'number' ? 0 : typeof v === 'boolean' ? false : null; }
  return Object.assign(o, clean, over);
}
function newGhost(x, kind) {
  const p = road.pts[LAB.i0], v0 = 170;
  return { x, kind, rng: mulberry32(LAB.seed),
    car: blankLike(car, CAR0, { x: p.x, y: p.y, a: p.a, vx: Math.sin(p.a) * v0, vy: -Math.cos(p.a) * v0, speed: v0, hint: LAB.i0, dir: 1, noDrift: 1, onAsphalt: true, cruiseMul: 1, hold: false, orbit: null, prevW: null, prevF: null }),
    ctl: blankLike(CTL, CTL0), tgt: blankLike(TGT, TGT0), ai: blankLike(AI, AI0, { on: true, t: 1, ph: LAB.ph, pad: null, lastAng: null }),
    cp: 0, t: 0, sPrev: p.s, splits: [], hits: 0, big: 0, side: 0, ang: 0, stuck: 0, done: false, out: false, why: '', maxS: p.s, cost: 1e9, endT: 0 };
}
let MAIN = null;
function ghostIn(g) { MAIN = [car, CTL, TGT, AI]; car = g.car; CTL = g.ctl; TGT = g.tgt; AI = g.ai; geneSet(g.x); rand = g.rng; LAB.ghost = g; }
function ghostOut() { car = MAIN[0]; CTL = MAIN[1]; TGT = MAIN[2]; AI = MAIN[3]; rand = RAND0; LAB.ghost = null; }
// the course: the next 3,000 of road from where you are, a checkpoint every 300
function labTrack() {
  LAB.i0 = Math.max((road.trimmed || 0) + 1, car.hint);
  const p0 = road.pts[LAB.i0];
  ensureRoad(p0.y - 5200);
  LAB.s0 = p0.s;
  const end = Math.min(LAB.s0 + LABW.len, road.pts[road.fin - 1].s - 400);
  LAB.cps = []; for (let s1 = LAB.s0 + LABW.gap; s1 <= end + 1; s1 += LABW.gap) LAB.cps.push(s1);
  LAB.sEnd = LAB.cps[LAB.cps.length - 1];
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  for (let j = Math.max((road.trimmed || 0) + 1, LAB.i0 - 40); j < road.fin && road.pts[j].s <= LAB.sEnd + 500; j++) {
    const q = road.pts[j]; x0 = Math.min(x0, q.x); y0 = Math.min(y0, q.y); x1 = Math.max(x1, q.x); y1 = Math.max(y1, q.y);
  }
  LAB.box = [x0 - 800, y0 - 1000, x1 + 800, y1 + 900];  // the map along it stays built while the ghosts run
  LAB.seed = (RAND0() * 2147483647) | 0; LAB.ph = RAND0() * 100;
  LAB.best = 1e9; LAB.bestRun = null; LAB.bar = 1e9; LAB.barRun = null; LAB.hist = []; LAB.limit = 30;
  LAB.tracks++;
}
const labKeeps = ch => LAB.on && LAB.box && ch.x0 + CS > LAB.box[0] && ch.x0 < LAB.box[2] && ch.y0 + CS > LAB.box[1] && ch.y0 < LAB.box[3];
function labStart() {
  if (LAB.on || !READY || road.fin < 50) return;
  LAB.on = true; LAB.T0 = T;
  LAB.base = LAB.champ ? LAB.champ.slice() : PRO.slice();
  for (const tc of TRAF.cars) if (tc.live) dropTraffic(tc);
  TEST.noTraffic = true;
  if (AI.pad) endDonut();
  car.hold = false; car.orbit = null; POPS.length = 0;
  labTrack();
  // carry on from where it got to, or start from nothing
  const xs = [];
  if (LAB.seeds && LAB.seeds.length) { for (const x of LAB.seeds) if (xs.length < LAB.n) xs.push(x.slice()); LAB.sigma = 0.12; }
  else LAB.sigma = 0.25;
  if (LAB.champ && !xs.some(x => sameX(x, LAB.champ))) { xs.unshift(LAB.champ.slice()); xs.length = Math.min(xs.length, LAB.n); }
  while (xs.length < LAB.n) xs.push(xs.length > 2 && LAB.seeds && LAB.seeds.length ? mutate(xs[(RAND0() * xs.length) | 0], LAB.sigma) : randomBrain());
  labRun(xs);
  labMsg(LAB.gen ? 'NEW TRACK' : 'GENERATION 1', '#7fe3ff', LAB.gen ? 'it has to learn this road' : 'it knows nothing yet', 2.2);
}
function labStop() {
  if (!LAB.on) return;
  LAB.on = false; LAB.pop = []; LAB.lead = null; LAB.box = null;
  T = LAB.T0;
  geneSet(LAB.base);                                    // the best brain found drives your car
  TEST.noTraffic = false; car.hold = false;
  updateCamera(0, true); manageChunks(); pumpBakes(50, 1e9);
}
function labReset() {                                   // forget everything and start from nothing
  labForget();
  LAB.gen = 0; LAB.tracks = 0; LAB.seeds = null; LAB.champ = null; LAB.base = PRO.slice(); geneSet(PRO);
  if (LAB.on) { LAB.on = false; LAB.pop = []; T = LAB.T0; TEST.noTraffic = false; labStart(); }
}
function labRun(xs) {
  const rivalX = LAB.champ || PRO;
  LAB.pop = xs.map(x => newGhost(x, sameX(x, rivalX) ? 'rival' : ''));
  if (!LAB.pop.some(g => g.kind)) LAB.pop.push(newGhost(rivalX.slice(), 'pro'));   // the one to beat races along
  LAB.t = 0; T = LAB.T0; LAB.lead = null; LAB.leadCp = 0; LAB.fx = null; LAB.snap = true;
  LAB.gates = new Float32Array(LAB.cps.length);
}
function labMsg(m, col, sub, t) { LAB.msg = m; LAB.msgCol = col; LAB.sub = sub || ''; LAB.msgT = t || 1.8; }
// one step for one ghost: decide, plan, drive (physics), then the checkpoints
function labStepGhost(g, h) {
  ghostIn(g);
  aiDrive(h); planDrive(h);
  const n = Math.max(2, Math.ceil(h * PH.hz - 0.01));
  for (let i = 0; i < n; i++) updateCar(h / n);
  const ri = roadInfo(car.x, car.y, car.hint), p = ri.p, s1 = p.s + (car.x - p.x) * p.tx + (car.y - p.y) * p.ty;
  if (car.speed > 110 && Math.abs(car.slip) > 0.2) { g.side += h; g.ang += Math.abs(car.slip) * h; }
  while (g.cp < LAB.cps.length && s1 >= LAB.cps[g.cp]) {
    const c = LAB.cps[g.cp];
    g.splits.push(g.t + h * clamp((c - g.sPrev) / Math.max(1e-6, s1 - g.sPrev), 0, 1)); g.cp++;
  }
  g.t += h; g.sPrev = s1;
  if (g.cp >= LAB.cps.length) { g.done = true; g.t = g.splits[g.splits.length - 1]; }
  else {
    if (s1 > g.maxS) g.maxS = s1;
    g.stuck = car.speed < 30 ? g.stuck + h : 0;
    g.why = g.big ? 'CRASH' : g.stuck > 2 ? 'STUCK' : (s1 < g.maxS - 150 || Math.abs(wrapAngle(car.a - p.a)) > 2.3) ? 'SPUN' : '';
    if (g.why) g.out = true;
  }
  ghostOut();
}
// how good a run was (lower is better): finished = the time, +0.3 s a wall touch, minus a bonus for the angle held;
// didn't finish = how far it got
function labCost(g) {
  if (!g.done) return 100 + 100 * (1 - clamp((g.maxS - LAB.s0) / (LAB.sEnd - LAB.s0), 0, 1));
  return g.t + LABW.wall * g.hits - LABW.side * g.ang;
}
function labEvolve() {
  for (const g of LAB.pop) g.cost = labCost(g);
  const rv = LAB.pop.find(g => g.kind), learners = LAB.pop.filter(g => g.kind !== 'pro').sort((a, b) => a.cost - b.cost), top = learners[0];
  LAB.gen++;
  if (rv && LAB.bar > 1e8) { LAB.bar = rv.cost; LAB.barRun = rv.done ? rv : null; }
  if (rv && rv.done) LAB.limit = Math.max(12, rv.t * 1.8);
  LAB.hist.push(top.done ? top.cost : null); if (LAB.hist.length > 60) LAB.hist.shift();
  let m = 'GENERATION ' + (LAB.gen + 1), col = '#7fe3ff', sub = '';
  const fin = learners.filter(g => g.done).length, crashed = learners.filter(g => g.out).length;
  sub = fin + ' finished  ·  ' + crashed + ' crashed';
  if (top.cost < LAB.best - 1e-4) {
    const first = !LAB.bestRun;
    LAB.best = top.cost; LAB.bestRun = top.done ? top : null;
    if (top.done) {
      m = (first ? 'FIRST FINISH  ' : 'NEW RECORD  ') + top.cost.toFixed(2); col = '#ffd36a';
      sub = top.t.toFixed(2) + ' s  ·  drift −' + (LABW.side * top.ang).toFixed(2) + (top.hits ? '  ·  walls +' + (LABW.wall * top.hits).toFixed(2) : '');
    }
    LAB.sigma = Math.max(0.04, LAB.sigma * 0.85);
  } else LAB.sigma = Math.min(0.3, LAB.sigma * 1.06);
  // faster than the driver in your car? then this brain takes the wheel
  if (top.done && top.cost < LAB.bar - 1e-4 && top.kind !== 'rival') {
    const wasPro = !LAB.champ;
    LAB.champ = top.x.slice(); LAB.base = LAB.champ.slice(); LAB.bar = top.cost; LAB.barRun = top; LAB.flash = 1;
    m = wasPro ? 'AI BEAT THE PRO!' : 'SMARTER BRAIN  ' + top.cost.toFixed(2); col = '#ffd36a';
    sub = wasPro ? 'from now on it drives your car' : 'your car drives with it now';
  }
  // the next generation: the two best go through as they are, the rest are their children (mixed and
  // mutated, the better a parent the more children) and one newcomer with random instincts
  const N = LAB.n, par = learners.filter(g => g.cost < 1e8).slice(0, Math.max(3, Math.round(N * 0.35)));
  const pick = () => par[Math.floor(Math.pow(RAND0(), 1.6) * par.length)].x;
  const xs = [top.x.slice()];
  if (learners[1]) xs.push(learners[1].x.slice());
  if (LAB.champ && !xs.some(x => sameX(x, LAB.champ))) xs.push(LAB.champ.slice());
  while (xs.length < N - 1) xs.push(mutate(RAND0() < 0.5 ? crossover(pick(), pick()) : pick(), LAB.sigma));
  xs.push(randomBrain());
  LAB.seeds = xs; labSave();
  labMsg(m, col, sub, col === '#ffd36a' ? 2.6 : 1.6);
  labRun(xs);
}
function labUpdate(dt) {
  const h = Math.min(dt, 1 / 30), t0 = performance.now();
  for (let k = 0; k < LAB.speed; k++) {
    if (k > 0 && performance.now() - t0 > LABW.budget) break;
    T += h; LAB.t += h;
    let alive = 0;
    for (const g of LAB.pop) { if (g.done || g.out) continue; labStepGhost(g, h); alive++; }
    if (!alive || LAB.t > LAB.limit) { labEvolve(); break; }
  }
  // the camera goes with whoever is in front
  let best = null;
  for (const g of LAB.pop) if (!g.out && !g.done && (!best || g.maxS > best.maxS)) best = g;
  const L0 = LAB.lead;
  if (best && (!L0 || L0.out || L0.done || best.maxS > L0.maxS + 40)) LAB.lead = best;
  const L = LAB.lead || LAB.pop[0];
  if (L !== L0) LAB.leadCp = L.cp;
  if (L.cp > LAB.leadCp) {                              // through a checkpoint: ahead of the record, or behind?
    LAB.leadCp = L.cp; LAB.gates[L.cp - 1] = 1;
    const ref = LAB.bestRun || LAB.barRun;
    if (ref && ref.splits[L.cp - 1] !== undefined) {
      const d = L.splits[L.cp - 1] - ref.splits[L.cp - 1];
      LAB.split = (d < 0 ? '−' : '+') + Math.abs(d).toFixed(2); LAB.splitCol = d < 0 ? '#5dff9a' : '#ff6b6b'; LAB.splitT = 1.3;
    }
  }
  ghostIn(L); rand = RAND0;
  if (LAB.fx !== L) { car.prevW = car.prevF = null; LAB.fx = L; }
  if (!L.out && !L.done) emitEffects(dt);
  kickLeaves(dt);
  updateCamera(dt, LAB.snap); LAB.snap = false;
  ghostOut();
  for (const g of LAB.pop) if (g.out || g.done) g.endT += dt;
  for (let j = 0; j < LAB.gates.length; j++) if (LAB.gates[j] > 0) LAB.gates[j] = Math.max(0.0001, LAB.gates[j] - dt * 1.5);
  LAB.msgT -= dt; LAB.splitT -= dt; LAB.flash = Math.max(0, LAB.flash - dt * 0.8); LAB.resetT -= dt;
  if (LAB.resetT < 0 && LAB.armed) labUI();
  manageChunks(); updateParticles(dt);
}
// ghosts look like holograms of your car: cyan the learners, gold the one to beat, red when one crashes
function labHolo() {
  let H = LAB.holo[carIdx];
  if (H) return H;
  const C = CARS[carIdx];
  const make = (q, col) => {
    const c = document.createElement('canvas'); c.width = q.width; c.height = q.height;
    const g = c.getContext('2d'); g.drawImage(q, 0, 0); g.globalCompositeOperation = 'source-atop'; g.fillStyle = col; g.fillRect(0, 0, c.width, c.height);
    return c;
  };
  H = LAB.holo[carIdx] = { cyan: C.dark.map(q => make(q, 'rgba(70,205,255,0.72)')), gold: C.dark.map(q => make(q, 'rgba(255,196,70,0.72)')), red: C.dark.map(q => make(q, 'rgba(255,64,52,0.8)')) };
  return H;
}
function drawLab(k0) {
  const L = LAB.lead, world = () => ctx.setTransform(k0, 0, 0, k0, LCX - LCAMX * k0, LCY - LCAMY * k0);
  // the checkpoints: a glowing line across the road, green once the leader is through, the finish chequered
  for (let j = 0; j < LAB.cps.length; j++) {
    const r = roadAt(LAB.cps[j]), last = j === LAB.cps.length - 1, passed = L && L.cp > j, fl = LAB.gates[j] || 0;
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
  // the ghosts
  const H = labHolo(), C = CARS[carIdx], Lc = CAR_L, Wd = C.w, px = Lc * k0;
  let mi = 0;
  for (let i = 0; i < C.mips.length; i++) if (C.mips[i].height >= px) mi = i;
  ctx.globalCompositeOperation = 'lighter';
  for (const g of LAB.pop) {
    if (g === L && !g.out && !g.done) continue;
    let a = g.kind ? 0.6 : 0.42, spr = g.kind ? H.gold : H.cyan;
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
  for (const g of LAB.pop) if (g.out && g.endT < 0.8) {
    const k = g.endT / 0.8;
    ctx.globalAlpha = 1 - k; ctx.strokeStyle = '#ff4a3d'; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.arc(g.car.x, g.car.y, 12 + k * 46, 0, TAU); ctx.stroke();
  }
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  // the one in front: the real car, lights and all
  if (L && !L.out && !L.done) {
    ghostIn(L); rand = RAND0; drawCar(k0); ghostOut();
    if (L.kind) {
      ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.font = 'italic 800 ' + Math.round(9 * PX) + 'px system-ui, -apple-system, Segoe UI, sans-serif';
      ctx.fillStyle = '#ffd36a'; ctx.globalAlpha = 0.9;
      ctx.fillText(L.kind === 'pro' ? 'PRO' : 'YOUR AI', LCX + (L.car.x - LCAMX) * k0, LCY + (L.car.y - LCAMY) * k0 - 40 * k0);
      ctx.globalAlpha = 1; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
    }
  }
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
  const L = LAB.lead, alive = LAB.pop.filter(g => !g.out && !g.done).length, who = LAB.champ ? 'YOUR AI' : 'PRO';
  text('AI LAB  ·  GENERATION ' + (LAB.gen + 1), cx, 54 * u, 15, '#7fe3ff', 1);
  text('BEST ' + (LAB.best < 100 ? LAB.best.toFixed(2) : '—') + '      ' + who + ' ' + (LAB.bar < 100 ? LAB.bar.toFixed(2) : '…'), cx, 74 * u, 12, '#ffd36a', 0.95);
  text((L ? 'checkpoint ' + L.cp + '/' + LAB.cps.length + '   ' : '') + LAB.t.toFixed(1) + ' s   ' + alive + ' on track   ' + (LAB.speed > 4 ? 'MAX' : 'x' + LAB.speed), cx, 92 * u, 9.5, '#e9edf5', 0.75);
  if (LAB.msgT > 0) {
    const a = Math.min(1, LAB.msgT * 1.5);
    text(LAB.msg, cx, 126 * u, LAB.msg.length > 16 ? 19 : 22, LAB.msgCol, a);
    if (LAB.sub) text(LAB.sub, cx, 148 * u, 10, '#e9edf5', a * 0.85);
  }
  if (LAB.splitT > 0) text(LAB.split, cx, 172 * u, 17, LAB.splitCol, LAB.splitT * 2);
  // the learning curve: the best run of each generation, against the one to beat
  const gw = 136 * u, gh = 50 * u, gx = 10 * u, gy = SH - gh - 16 * u;
  ctx.globalAlpha = 0.62; ctx.fillStyle = '#060a12';
  ctx.beginPath(); ctx.roundRect ? ctx.roundRect(gx, gy, gw, gh, 8 * u) : ctx.rect(gx, gy, gw, gh); ctx.fill();
  ctx.globalAlpha = 1;
  text('LEARNING', gx + 8 * u, gy + 9 * u, 7.5, '#7fe3ff', 0.85, 'left');
  const H = LAB.hist, vals = H.filter(v => v !== null);
  if (LAB.bar < 100) vals.push(LAB.bar);
  if (vals.length) {
    let lo = Math.min(...vals), hi = Math.max(...vals);
    if (hi - lo < 0.3) { const m = (hi + lo) / 2; lo = m - 0.15; hi = m + 0.15; }
    const top = gy + 18 * u, bot = gy + gh - 7 * u, Y = v => top + (bot - top) * (v - lo) / (hi - lo);
    const n = Math.max(8, H.length), X = i => gx + 8 * u + (gw - 34 * u) * i / (n - 1);
    if (LAB.bar < 100) {
      ctx.globalAlpha = 0.9; ctx.strokeStyle = '#ffd36a'; ctx.lineWidth = 1.2 * u; ctx.setLineDash([4 * u, 3 * u]);
      ctx.beginPath(); ctx.moveTo(gx + 8 * u, Y(LAB.bar)); ctx.lineTo(gx + gw - 26 * u, Y(LAB.bar)); ctx.stroke(); ctx.setLineDash([]);
      text(LAB.champ ? 'AI' : 'PRO', gx + gw - 6 * u, Y(LAB.bar), 7, '#ffd36a', 0.9, 'right');
    }
    ctx.globalAlpha = 1; ctx.strokeStyle = '#7fe3ff'; ctx.lineWidth = 1.6 * u; ctx.beginPath();
    let pen = false;
    H.forEach((v, i) => { if (v === null) { pen = false; return; } if (pen) ctx.lineTo(X(i), Y(v)); else ctx.moveTo(X(i), Y(v)); pen = true; });
    ctx.stroke();
    ctx.fillStyle = '#c8f3ff';
    H.forEach((v, i) => { if (v !== null) { ctx.beginPath(); ctx.arc(X(i), Y(v), 1.8 * u, 0, TAU); ctx.fill(); } });
  } else text('no finish yet', gx + gw / 2, gy + gh / 2 + 4 * u, 8, '#c9d1db', 0.6);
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
const labBtn = labButton(14), labSpd = labButton(54), labRst = labButton(94);
function labUI() {
  labBtn.textContent = LAB.on ? 'BACK TO DRIVING' : 'AI LAB' + (LAB.gen ? '  ·  GEN ' + LAB.gen : '');
  labSpd.textContent = 'SPEED ' + (LAB.speed > 4 ? 'MAX' : 'x' + LAB.speed);
  labSpd.style.display = labRst.style.display = LAB.on ? 'block' : 'none';
  const armed = LAB.resetT > 0;
  labRst.textContent = armed ? 'TAP AGAIN TO FORGET ALL' : 'RESET BRAIN';
  labRst.style.color = armed ? '#ff8a7a' : '#7fe3ff'; LAB.armed = armed;
}
function labToggle() { if (LAB.on) labStop(); else labStart(); labUI(); }
function labSpeed() { LAB.speed = LAB.speed === 1 ? 4 : LAB.speed === 4 ? 16 : 1; labUI(); }
labBtn.addEventListener('click', e => { e.stopPropagation(); labToggle(); });
labSpd.addEventListener('click', e => { e.stopPropagation(); labSpeed(); });
labRst.addEventListener('click', e => {
  e.stopPropagation();
  if (LAB.resetT > 0) { LAB.resetT = 0; labReset(); } else LAB.resetT = 3;
  labUI();
});
function placeLabUI() { labBox.style.left = cv.style.left; labBox.style.top = cv.style.top; labBox.style.width = cv.style.width; labBox.style.height = cv.style.height; }
labUI();
"""
s = s[:a] + LAB + s[b:]

# a ghost touching the wall: counted (and the same knock the car gets), no score, no camera shake
rep("""  if (LAB.ghost) { LAB.ghost.hits++; if (imp > 130) LAB.ghost.big++; for (let k = 0; k < 6; k++) emitSpark(x, y, (rand() - 0.5) * 300, (rand() - 0.5) * 300, true); return; }""",
    """  if (LAB.ghost) {
    const g = LAB.ghost; g.hits++; if (imp > LABW.out) g.big++;
    car.w += (rand() < 0.5 ? -1 : 1) * imp * 0.006;
    rand = RAND0; for (let k = 0; k < 5; k++) emitSpark(x, y, (RAND0() - 0.5) * 320, (RAND0() - 0.5) * 320, RAND0() < 0.4); rand = g.rng;
    return;
  }""")
# keep the map along the course built while the ghosts run
rep("""      if (Math.abs(ch.x0 + CS / 2 - cam.x) > 1150 || Math.abs(ch.y0 + CS / 2 - cam.y) > 1700) {""",
    """      if ((Math.abs(ch.x0 + CS / 2 - cam.x) > 1150 || Math.abs(ch.y0 + CS / 2 - cam.y) > 1700) && !labKeeps(ch)) {""")
# the picture
rep("""  if (LAB.on) { drawLab(k0); drawSparks(k0); }
  else {""", """  if (LAB.on) { drawLab(k0); drawSmoke(k0); drawKick(k0); drawSparks(k0); }
  else {""")
rep("""  if (!LAB.on) drawScore(); P_('overlay');""", """  if (LAB.on) drawLabHud(); else drawScore(); P_('overlay');""")
# keys
rep("""  if (e.code === 'KeyL') { if (LAB.on) labStop(); else labStart(); labButtons(); return; }
  if (e.code === 'KeyF' && LAB.on) { LAB.speed = LAB.speed === 1 ? 4 : LAB.speed === 4 ? 8 : 1; labButtons(); return; }""",
    """  if (e.code === 'KeyL') { labToggle(); return; }
  if (e.code === 'KeyF' && LAB.on) { labSpeed(); return; }""")
# the buttons sit over the game, wherever it is in the window
rep("""  cv.style.left = Math.round((ww - GW) / 2) + 'px'; cv.style.top = Math.round((wh - GH) / 2) + 'px';""",
    """  cv.style.left = Math.round((ww - GW) / 2) + 'px'; cv.style.top = Math.round((wh - GH) / 2) + 'px';
  placeLabUI();""")
rep("""SCORE, LAB, labStart, labStop, labUpdate,""", """SCORE, LAB, labStart, labStop, labUpdate, labReset, GENES, PRO,""")
open(P, 'w').write(s)
print('ok', len(s))
