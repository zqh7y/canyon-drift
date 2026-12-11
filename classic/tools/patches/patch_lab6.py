#!/usr/bin/env python3
# AI LAB, take 6: it races down the mountain, stage after stage.
# Every generation speedruns the NEXT 3,000 of road (so it can't memorise a road, it has to learn to drive),
# against the PRO (the hand-tuned driver, racing along in gold). The best brains breed the next generation.
# A brain takes over your car when it has beaten the driver in your car on 5 roads in a row, as cleanly and as
# sideways. The whole block is rewritten here (logic, drawing, buttons).
import sys
P = sys.argv[1]
s = open(P).read()

def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt:
        sys.exit(f"expected {cnt}, found {n}: {old[:90]!r}")
    s = s.replace(old, new)

a = s.index("// ---------------------------------------------------------------- AI LAB: the driver teaches itself")
b = s.index("labUI();\n", s.index("function placeLabUI()")) + len("labUI();\n")
LAB = r"""// ---------------------------------------------------------------- AI LAB: the driver teaches itself
// A population of ghost drivers races down the mountain, stage after stage: every generation speedruns the
// next 3,000 of road, checkpoint to checkpoint, against the PRO (the hand-tuned driver, racing along in gold).
// Each ghost is a "brain": 14 driving instincts (how fast it goes, how much grip it trusts, how late it brakes,
// how far ahead it looks, how much angle, how wide a line, which bends it throws it into, links, and carries
// the slide across). The best runs (time, +1.5 s a wall touch, a cost for no room to the wall, a bonus for the
// angle held) breed the next generation, with random mutations and one newcomer. Generation 1 knows nothing.
// Because every road is new it can't memorise one: it has to learn to drive. A brain takes over your car when
// it has beaten the driver in your car on 5 roads in a row, as cleanly and as sideways. It is kept in this
// browser, so it carries on learning next time.
const LABP = { vTop: 1 };
const GENES = [
  ['SPEED', LABP, 'vTop', 0.6, 1.45],            // what it has to learn: how fast it can go...
  ['GRIP', PCTL, 'lat', 0.35, 1.5],
  ['BRAKING', PCTL, 'dec', 50, 420],
  ['VISION', PCTL, 'lead', 0, 1.4],
  ['ANGLE', PCTL, 'a0', 0.45, 1.2],              // ...and how it drifts (always a drifter: real angle, the outside line)
  ['MIN ANGLE', PCTL, 'aMin', 0.4, 1.0],
  ['MAX ANGLE', PCTL, 'aMax', 0.75, 1.35],
  ['BEND ANGLE', PCTL, 'aK', 20, 120],
  ['LINE', AI_K, 'lineMin', 10, 40],
  ['LINE MIX', AI_K, 'lineVar', 0, 20],
  ['THROW', AI_K, 'kStart', 0.0006, 0.002],
  ['LINK', AI_K, 'kLink', 0.0004, 0.0018],
  ['CARRY', AI_K, 'kCarry', 0.0004, 0.0026],
  ['SET UP', PCTL, 'brakeFirst', 0, 110],
];
const geneNow = () => GENES.map(([, o, k, lo, hi]) => clamp((o[k] - lo) / (hi - lo), 0, 1));
function geneSet(x) { for (let i = 0; i < GENES.length; i++) { const G = GENES[i]; G[1][G[2]] = G[3] + (G[4] - G[3]) * x[i]; } }
const PRO = geneNow();                                  // the hand-tuned driver
const SAFE = { vTop: LABP.vTop, lat: PCTL.lat, dec: PCTL.dec, lead: PCTL.lead, a0: PCTL.a0, aK: PCTL.aK, aMin: PCTL.aMin, aMax: PCTL.aMax };
const LABW = { wall: 1.5, side: 0.3, near: 12, nearK: 1.2, out: 120, budget: 6, gap: 300, len: 3000, streak: 5 };
const LAB = { on: false, speed: 4, n: 14, gen: 0, stage: 0, seeds: null, champ: null, brains: null, pop: [], pro: null, trk: null, adoptAt: 0,
  t: 0, deadline: 30, hist: [], sigma: 0.25, streak: 0, stageBest: null, ghost: null, lead: null, leadCp: 0, splitN: 0, fx: null, flash: 0,
  msg: '', msgCol: '#fff', msgT: 0, msgP: 0, sub: '', split: '', splitCol: '#fff', splitT: 0, T0: 0, box: null, snap: false,
  resetT: 0, armed: false, holo: [], base: null, gates: null, blendC: -1 };
const labOk = x => Array.isArray(x) && x.length === GENES.length && x.every(v => typeof v === 'number' && v >= 0 && v <= 1);
const sameX = (a, b) => !!a && !!b && a.every((v, i) => Math.abs(v - b[i]) < 1e-6);
try {                                                   // what it learned last time
  const sv = JSON.parse(localStorage.getItem('canyonDriftLab') || 'null');
  if (sv && sv.v === 3) {
    LAB.gen = Math.max(0, sv.gen | 0);
    if (Array.isArray(sv.pop)) LAB.seeds = sv.pop.filter(labOk).slice(0, 40);
    if (labOk(sv.champ)) { LAB.champ = sv.champ; geneSet(sv.champ); }
  }
} catch (e) {}
function labSave() {
  const r5 = x => x.map(v => Math.round(v * 1e5) / 1e5);
  try { localStorage.setItem('canyonDriftLab', JSON.stringify({ v: 3, gen: LAB.gen, pop: (LAB.seeds || []).map(r5), champ: LAB.champ && r5(LAB.champ) })); } catch (e) {}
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
  const p = road.pts[trk.i0], v0 = 170;
  return { x, kind, trk, brain: b || null, rng: mulberry32(trk.seed),
    car: blankLike(car, CAR0, { x: p.x, y: p.y, a: p.a, vx: Math.sin(p.a) * v0, vy: -Math.cos(p.a) * v0, speed: v0, hint: trk.i0, dir: 1, noDrift: 1, onAsphalt: true, cruiseMul: 1, hold: false, orbit: null, prevW: null, prevF: null }),
    ctl: blankLike(CTL, CTL0), tgt: blankLike(TGT, TGT0), ai: blankLike(AI, AI0, { on: true, t: 1, ph: trk.ph, pad: null, lastAng: null }),
    cp: 0, t: 0, sPrev: p.s, splits: [], hits: 0, big: 0, side: 0, ang: 0, near: 0, stuck: 0, done: false, out: false, why: '', maxS: p.s, cost: 1e9, endT: 0 };
}
let MAIN = null, MAIN_T = 0;
function ghostIn(g) { MAIN = [car, CTL, TGT, AI]; MAIN_T = T; car = g.car; CTL = g.ctl; TGT = g.tgt; AI = g.ai; T = LAB.T0 + g.t; geneSet(g.x); arand = g.rng; LAB.ghost = g; }
function ghostOut() { car = MAIN[0]; CTL = MAIN[1]; TGT = MAIN[2]; AI = MAIN[3]; T = MAIN_T; arand = RAND0; LAB.ghost = null; }
const labKeeps = ch => false;
function labStart() {
  if (LAB.on || !READY || road.fin < 50) return;
  LAB.on = true; LAB.T0 = T; LAB.hist = []; LAB.stage = 0; LAB.adoptAt = 0; LAB.streak = 0;
  LAB.base = LAB.champ ? LAB.champ.slice() : PRO.slice();
  for (const tc of TRAF.cars) if (tc.live) dropTraffic(tc);
  TEST.noTraffic = true;
  if (AI.pad) endDonut();
  car.hold = false; car.orbit = null; POPS.length = 0;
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
  LAB.on = false; LAB.pop = []; LAB.pro = null; LAB.lead = null;
  geneSet(LAB.base); LAB.blendC = -1;
  Object.assign(car, { x: p.x, y: p.y, a: p.a, vx: Math.sin(p.a) * v0, vy: -Math.cos(p.a) * v0, w: 0, speed: v0, hint: tk.i0, hold: false, orbit: null,
    slip: 0, prevW: null, prevF: null, feint: 0, driftT: 0, noDrift: 1, charge: 0, holdT: 0, cruiseMul: 1 });
  Object.assign(AI, { t: 1, latOff: 0, latT: 0, pad: null, exitT: 0, exitSlip: 0, calm: 0, calmT: 0 });
  TRAIL.length = 0; SCORE.chain = 0; SCORE.shown = 0; SCORE.combo = 1;
  TEST.noTraffic = false;
  updateCamera(0, true); manageChunks(); pumpBakes(60, 1e9);
}
function labReset() {                                   // forget everything and start from nothing
  labForget();
  LAB.gen = 0; LAB.seeds = null; LAB.champ = null; LAB.base = PRO.slice(); geneSet(PRO); LAB.blendC = -1;
  if (LAB.on) {
    LAB.brains = Array.from({ length: LAB.n }, () => brain(randomBrain())); LAB.sigma = 0.25; LAB.hist = []; LAB.adoptAt = LAB.stage; LAB.streak = 0;
    LAB.trk = makeTrack(LAB.trk.s0); labRun();
    labMsg('GENERATION 1', '#7fe3ff', 'everything forgotten · it knows nothing yet', 2.4, 3);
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
  LAB.t = 0; LAB.deadline = 30; LAB.lead = null; LAB.leadCp = 0; LAB.splitN = 0; LAB.fx = null; LAB.stageBest = null;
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
  const room = Math.min(p.wr - ri.lat, p.wl + ri.lat) - CAR_R;
  if (room < LABW.near) g.near += (LABW.near - Math.max(0, room)) / LABW.near * h;
  while (g.cp < cps.length && s1 >= cps[g.cp]) {
    const c = cps[g.cp];
    g.splits.push(g.t + h * clamp((c - g.sPrev) / Math.max(1e-6, s1 - g.sPrev), 0, 1)); g.cp++;
  }
  g.t += h; g.sPrev = s1;
  if (g.cp >= cps.length) { g.done = true; g.t = g.splits[g.splits.length - 1]; }
  else {
    if (s1 > g.maxS) g.maxS = s1;
    g.stuck = car.speed < 30 ? g.stuck + h : 0;
    g.why = g.big ? 'CRASHED' : g.stuck > 2 ? 'GOT STUCK' : (s1 < g.maxS - 150 || Math.abs(wrapAngle(car.a - p.a)) > 2.3) ? 'SPUN OUT' : '';
    if (g.why) g.out = true;
  }
  ghostOut();
}
// how good a run was (lower is better): finished = the time, +1.5 s a wall touch, + a cost for running with no
// room to the wall, minus a bonus for the angle it held; didn't finish = how far it got
function labCost(g) {
  if (!g.done) return 100 + 100 * (1 - clamp((g.maxS - g.trk.s0) / (g.trk.sEnd - g.trk.s0), 0, 1));
  return g.t + LABW.wall * g.hits + LABW.nearK * g.near - LABW.side * g.ang;
}
// a brain's form: how many roads in a row it has beaten the driver in your car on
function streakOf(R) {
  let k = 0;
  for (let i = R.length - 1; i >= 0 && R[i].st > LAB.adoptAt && R[i].done && R[i].mDrv > 0; i--) k++;
  return k;
}
// ...and on those roads, was it as clean and as sideways as the driver?
function cleanOver(R) {
  let h = 0, dh = 0, ne = 0, dn = 0, an = 0, dan = 0, t = 0, dt2 = 0;
  for (const r of R) { h += r.hits; dh += r.dHits; ne += r.near; dn += r.dNear; an += r.ang; dan += r.dAng; t += r.t; dt2 += r.dT; }
  return h <= dh + 1 && ne <= dn * 1.3 + 0.1 && an / Math.max(1, t) >= 0.92 * dan / Math.max(1, dt2);
}
function labEvolve() {
  const pro = LAB.pro, pc = labCost(pro), learners = LAB.pop.filter(g => g.kind !== 'pro');
  for (const g of learners) g.cost = labCost(g);
  learners.sort((a, b) => a.cost - b.cost);
  const top = learners[0], drv = learners.find(g => g.kind === 'rival') || pro, dc = labCost(drv);
  const marg = (ref, rc, g) => (!g.done ? -1 : !ref.done ? 0.5 : clamp((rc - g.cost) / rc, -1, 0.5));
  for (const g of learners) {
    g.brain.res.push({ st: LAB.stage, done: g.done, hits: g.hits, near: g.near, ang: g.ang, t: g.t, mPro: marg(pro, pc, g), mDrv: marg(drv, dc, g),
      dHits: drv.hits, dNear: drv.near, dAng: drv.ang, dT: drv.t });
    if (g.brain.res.length > 12) g.brain.res.shift();
  }
  LAB.gen++;
  const fin = learners.filter(g => g.done).length, crashed = learners.filter(g => g.out).length, mBest = top.done ? marg(pro, pc, top) : null;
  LAB.genStats = { fin, crashed, n: learners.length, m: mBest };
  LAB.hist.push(mBest === null ? null : { m: mBest, adopt: false }); if (LAB.hist.length > 60) LAB.hist.shift();
  let m, col, sub, t = 2, pri = 0;
  if (!fin) { m = 'NOBODY FINISHED'; col = '#ff9a7a'; sub = crashed + ' crashed · it is learning'; }
  else if (mBest > 0) { m = 'AI BEAT THE PRO ON THIS ROAD'; col = '#5dff9a'; sub = '+' + (mBest * 100).toFixed(1) + '%  ·  ' + fin + ' finished  ·  ' + crashed + ' crashed'; }
  else { m = 'PRO WINS THIS ROAD'; col = '#ffb36a'; sub = 'AI ' + (mBest * 100).toFixed(1) + '%  ·  ' + fin + ' finished  ·  ' + crashed + ' crashed'; }
  // a brain that has beaten the driver in your car on 5 roads in a row, as cleanly and as sideways, takes over
  let cand = null, bestK = 0, form = null;
  for (const g of learners) {
    if (g.kind === 'rival') continue;
    const R = g.brain.res, k = streakOf(R);
    if (k > bestK || (k === bestK && k && form && g.cost < form.cost)) { bestK = k; form = g; }
    if (k >= LABW.streak && cleanOver(R.slice(-LABW.streak))) {
      const avg = R.slice(-LABW.streak).reduce((a, r) => a + r.mDrv, 0);
      if (!cand || avg > cand.avg) cand = { g, avg };
    }
  }
  LAB.streak = bestK;
  if (cand) {
    const wasPro = !LAB.champ;
    LAB.champ = cand.g.x.slice(); LAB.base = LAB.champ.slice(); LAB.adoptAt = LAB.stage; LAB.streak = 0; LAB.flash = 1;
    LAB.hist[LAB.hist.length - 1] = { m: mBest === null ? 0 : mBest, adopt: true };
    m = wasPro ? 'AI BEAT THE PRO!' : 'SMARTER BRAIN!'; col = '#ffd36a'; t = 3.4; pri = 3;
    sub = (wasPro ? 'faster than the PRO on 5 roads in a row' : 'beat your AI on 5 roads in a row') + ' · it drives your car now';
  }
  LAB.sigma = Math.max(0.06, LAB.sigma * 0.97);           // big jumps early on, finer and finer later
  // the next generation: the two best go through as they are, so does the one on the best run of form and the
  // brain driving your car; the rest are their children (mixed and mutated, the better a parent the more
  // children) and one newcomer with random instincts
  const N = LAB.n, ranked = learners.filter(g => g.cost < 1e8), par = ranked.slice(0, Math.max(3, Math.round(N * 0.35)));
  const pick = () => par[Math.floor(Math.pow(RAND0(), 1.6) * par.length)].x;
  const next = [top.brain];
  const keep = g => { if (g && !next.includes(g.brain)) next.push(g.brain); };
  keep(learners[1]); keep(form);
  if (LAB.champ) keep(learners.find(g => sameX(g.x, LAB.champ)));
  while (next.length < N - 1) next.push(brain(mutate(RAND0() < 0.5 ? crossover(pick(), pick()) : pick(), LAB.sigma)));
  next.push(brain(randomBrain()));
  if (LAB.champ && !next.some(b => sameX(b.x, LAB.champ))) next[next.length - 1] = brain(LAB.champ.slice());
  LAB.brains = next; LAB.seeds = next.map(b => b.x); labSave();
  labMsg(m, col, sub, t, pri);
  LAB.trk = makeTrack(LAB.trk.sEnd);                    // the next stage starts at this one's finish line
  labRun();
}
function labUpdate(dt) {
  const h = Math.min(dt, 1 / 30), t0 = performance.now();
  for (let k = 0; k < LAB.speed; k++) {
    if (k > 0 && performance.now() - t0 > LABW.budget) break;
    T += h; LAB.t += h;
    let alive = 0;
    for (const g of LAB.pop) {
      if (g.done || g.out) continue;
      labStepGhost(g, h); alive++;
      if (g.done && g.kind !== 'pro' && (!LAB.stageBest || labCost(g) < labCost(LAB.stageBest))) LAB.stageBest = g;
      if (g === LAB.pro && g.done) LAB.deadline = Math.min(LAB.deadline, Math.max(g.t * 1.5, g.t + 3));   // the PRO is home: the rest get a little longer
    }
    if (!alive || LAB.t > LAB.deadline) { labEvolve(); break; }
  }
  // the camera goes with whoever is in front
  let best = null;
  for (const g of LAB.pop) if (!g.out && !g.done && (!best || g.maxS > best.maxS)) best = g;
  const L0 = LAB.lead;
  if (best && (!L0 || L0.out || L0.done || best.maxS > L0.maxS + 40)) LAB.lead = best;
  const L = LAB.lead || LAB.pop[0], pro = LAB.pro;
  if (L !== L0) LAB.leadCp = L.cp;
  if (L.cp > LAB.leadCp) { LAB.leadCp = L.cp; LAB.gates[L.cp - 1] = 1; }
  // at each checkpoint, the one in front against the PRO
  const both = Math.min(L.cp, pro.cp);
  if (L !== pro && both > LAB.splitN) {
    LAB.splitN = both;
    const d = L.splits[both - 1] - pro.splits[both - 1];
    LAB.split = (d < 0 ? '−' : '+') + Math.abs(d).toFixed(2) + '  vs PRO'; LAB.splitCol = d < 0 ? '#5dff9a' : '#ff6b6b'; LAB.splitT = 1.3;
  }
  ghostIn(L);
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
// your car with a learned brain: near traffic it hands back to the PRO's manners, all 14 instincts
function labBlend() {
  const c = Math.round((AI.calm || 0) * 50) / 50;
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
  // the ghosts
  const H = labHolo(), C = CARS[carIdx], Lc = CAR_L, Wd = C.w, px = Lc * k0;
  let mi = 0;
  for (let i = 0; i < C.mips.length; i++) if (C.mips[i].height >= px) mi = i;
  ctx.globalCompositeOperation = 'lighter';
  for (const g of LAB.pop) {
    if (g === L && !g.out && !g.done) continue;
    let a = g.kind ? 0.62 : 0.42, spr = g.kind === 'pro' ? H.gold : g.kind ? H.green : H.cyan;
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
  // the one in front: the real car, lights and all, and a name tag on the PRO and on your AI
  if (L && !L.out && !L.done) { ghostIn(L); drawCar(k0); ghostOut(); }
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.font = 'italic 800 ' + Math.round(8.5 * PX) + 'px system-ui, -apple-system, Segoe UI, sans-serif';
  for (const g of LAB.pop) {
    if (!g.kind || g.out || g.done) continue;
    ctx.fillStyle = g.kind === 'pro' ? '#ffd36a' : '#8dffb8'; ctx.globalAlpha = 0.9;
    ctx.fillText(g.kind === 'pro' ? 'PRO' : 'YOUR AI', LCX + (g.car.x - LCAMX) * k0, LCY + (g.car.y - LCAMY) * k0 - 38 * k0);
  }
  ctx.globalAlpha = 1; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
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
  const L = LAB.lead, alive = LAB.pop.filter(g => !g.out && !g.done).length, pro = LAB.pro, sb = LAB.stageBest;
  text('AI LAB  ·  GENERATION ' + (LAB.gen + 1), cx, 54 * u, 15, '#7fe3ff', 1);
  text('BEST ' + (sb ? labCost(sb).toFixed(2) : '—') + '      PRO ' + (pro && pro.done ? labCost(pro).toFixed(2) : '…'), cx, 74 * u, 12, '#ffd36a', 0.95);
  text('road ' + LAB.stage + '   ' + (L ? 'checkpoint ' + L.cp + '/' + LAB.trk.cps.length + '   ' : '') + LAB.t.toFixed(1) + ' s   ' + alive + ' on track   x' + LAB.speed, cx, 92 * u, 9.5, '#e9edf5', 0.75);
  if (LAB.streak > 0) {
    let dots = ''; for (let i = 0; i < LABW.streak; i++) dots += i < LAB.streak ? '●' : '○';
    text('FORM  ' + dots + '  beat ' + (LAB.champ ? 'your AI' : 'the PRO') + ' on ' + LAB.streak + ' of ' + LABW.streak + ' roads in a row', cx, 108 * u, 9, '#ffd36a', 0.9);
  }
  if (LAB.msgT > 0) {
    const a = Math.min(1, LAB.msgT * 1.5);
    text(LAB.msg, cx, 128 * u, LAB.msg.length > 18 ? 17 : 22, LAB.msgCol, a);
    if (LAB.sub) text(LAB.sub, cx, 150 * u, 10, '#e9edf5', a * 0.85);
  }
  if (LAB.splitT > 0) text(LAB.split, cx, 174 * u, 15, LAB.splitCol, LAB.splitT * 2);
  // the learning curve: each generation's best against the PRO (above the line: faster than the PRO)
  const gw = 140 * u, gh = 54 * u, gx = 10 * u, gy = SH - gh - 16 * u;
  ctx.globalAlpha = 0.62; ctx.fillStyle = '#060a12';
  ctx.beginPath(); if (ctx.roundRect) ctx.roundRect(gx, gy, gw, gh, 8 * u); else ctx.rect(gx, gy, gw, gh); ctx.fill();
  ctx.globalAlpha = 1;
  text('LEARNING  ·  vs PRO', gx + 8 * u, gy + 9 * u, 7.5, '#7fe3ff', 0.85, 'left');
  const H = LAB.hist, vals = H.filter(v => v).map(v => v.m * 100);
  if (vals.length) {
    let lo = Math.min(0, ...vals), hi = Math.max(0, ...vals);
    if (hi - lo < 4) { hi = Math.max(hi, lo + 4); }
    const top = gy + 18 * u, bot = gy + gh - 7 * u, Y = v => bot - (bot - top) * (v - lo) / (hi - lo);
    const n = Math.max(10, H.length), X = i => gx + 8 * u + (gw - 34 * u) * i / (n - 1);
    ctx.globalAlpha = 0.9; ctx.strokeStyle = '#ffd36a'; ctx.lineWidth = 1.2 * u; ctx.setLineDash([4 * u, 3 * u]);
    ctx.beginPath(); ctx.moveTo(gx + 8 * u, Y(0)); ctx.lineTo(gx + gw - 26 * u, Y(0)); ctx.stroke(); ctx.setLineDash([]);
    text('PRO', gx + gw - 6 * u, Y(0), 7, '#ffd36a', 0.9, 'right');
    ctx.globalAlpha = 1; ctx.strokeStyle = '#7fe3ff'; ctx.lineWidth = 1.6 * u; ctx.beginPath();
    let pen = false;
    H.forEach((v, i) => { if (!v) { pen = false; return; } const yy = Y(v.m * 100); if (pen) ctx.lineTo(X(i), yy); else ctx.moveTo(X(i), yy); pen = true; });
    ctx.stroke();
    H.forEach((v, i) => {
      if (!v) return;
      ctx.fillStyle = v.adopt ? '#ffd36a' : v.m > 0 ? '#8dffb8' : '#ff9a7a';
      ctx.beginPath(); ctx.arc(X(i), Y(v.m * 100), (v.adopt ? 3.2 : 1.8) * u, 0, TAU); ctx.fill();
    });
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
const labBtn = labButton(14), labSpd = labButton(54), labRst = labButton(94);
function labUI() {
  labBtn.textContent = LAB.on ? 'BACK TO DRIVING' : 'AI LAB' + (LAB.gen ? '  ·  GEN ' + LAB.gen : '');
  labSpd.textContent = 'SPEED x' + LAB.speed;
  labSpd.style.display = labRst.style.display = LAB.on ? 'block' : 'none';
  const armed = LAB.resetT > 0;
  labRst.textContent = armed ? 'TAP AGAIN TO FORGET ALL' : 'RESET BRAIN';
  labRst.style.color = armed ? '#ff8a7a' : '#7fe3ff'; LAB.armed = armed;
}
function labToggle() { if (LAB.on) labStop(); else labStart(); labUI(); }
function labSpeed() { LAB.speed = LAB.speed === 1 ? 2 : LAB.speed === 2 ? 4 : LAB.speed === 4 ? 8 : 1; labUI(); }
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
rep("""  if (e.code === 'KeyF' && LAB.on) { labSpeed(); return; }
  if (e.code === 'KeyN' && LAB.on) { labNewTrack(); return; }""", """  if (e.code === 'KeyF' && LAB.on) { labSpeed(); return; }""")
rep("""SCORE, LAB, labStart, labStop, labUpdate, labReset, labNewTrack, GENES, PRO, SAFE,""", """SCORE, LAB, labStart, labStop, labUpdate, labReset, GENES, PRO, SAFE,""")
open(P, 'w').write(s)
print('ok', len(s))
