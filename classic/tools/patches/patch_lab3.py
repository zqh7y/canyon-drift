#!/usr/bin/env python3
# AI LAB, take 3 (on top of take 2):
# - the brains start genuinely clueless (wide instincts: most of generation 1 crashes or crawls)
# - the score rewards clean, sideways driving more (wall touch +0.6 s, angle bonus 0.2 s per radian-second)
# - every ghost has its own dice for its decisions and its own clock, so a run is exactly repeatable
# - a brain that beats the driver in your car on the course must also pass a DRIVING TEST on two roads it has
#   never seen (no crash, faster overall, no more wall hits) before it takes over your car
# - when it stops improving it moves on to a NEW TRACK (it keeps learning, it doesn't just memorise one road)
# - the learned speed only applies when the AI drives on open road; near traffic, or when you hold, it is
#   never more aggressive than the hand-tuned driver
import sys
P = sys.argv[1]
s = open(P).read()

def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt:
        sys.exit(f"expected {cnt}, found {n}: {old[:90]!r}")
    s = s.replace(old, new)

# the AI's own dice (decisions + the knock from a wall), separate from the dice for looks
rep("let rand = Math.random;\nconst RAND0 = rand;\n", "let rand = Math.random;\nconst RAND0 = rand;\nlet arand = Math.random;               // the driver's dice (each ghost in the AI lab has its own)\n")
rep("""  AI.styleAng = 0.9 + rand() * 0.2;
  AI.styleLine = AI_K.lineMin + rand() * AI_K.lineVar;
  AI.ph = rand() * 100;""", """  AI.styleAng = 0.9 + arand() * 0.2;
  AI.styleLine = AI_K.lineMin + arand() * AI_K.lineVar;
  AI.ph = arand() * 100;""")
rep("""!DODGE.on && rand() < 0.6) car.feint = AI_K.feintT * (0.7 + rand() * 0.6);""",
    """!DODGE.on && arand() < 0.6) car.feint = AI_K.feintT * (0.7 + arand() * 0.6);""")
rep("""  if (LAB.ghost) {
    const g = LAB.ghost; g.hits++; if (imp > LABW.out) g.big++;
    car.w += (rand() < 0.5 ? -1 : 1) * imp * 0.006;
    rand = RAND0; for (let k = 0; k < 5; k++) emitSpark(x, y, (RAND0() - 0.5) * 320, (RAND0() - 0.5) * 320, RAND0() < 0.4); rand = g.rng;
    return;
  }""", """  if (LAB.ghost) {
    const g = LAB.ghost; g.hits++; if (imp > LABW.out) g.big++;
    car.w += (arand() < 0.5 ? -1 : 1) * imp * 0.006;
    if (g.kind !== 'test') for (let k = 0; k < 5; k++) emitSpark(x, y, (rand() - 0.5) * 320, (rand() - 0.5) * 320, rand() < 0.4);
    return;
  }""")
rep("""  car.w += (rand() < 0.5 ? -1 : 1) * imp * 0.006;
  const n = clamp((imp / 12) | 0, 4, 28), tx = -ny, ty = nx;""", """  car.w += (arand() < 0.5 ? -1 : 1) * imp * 0.006;
  const n = clamp((imp / 12) | 0, 4, 28), tx = -ny, ty = nx;""")
# learned speed: only when the AI drives, and never more aggressive than the hand-tuned driver near traffic
rep("""  const P = road.pts, last = road.fin - 1, top = CRUISE * car.cruiseMul * LABP.vTop, s0 = P[i].s + car.speed * PCTL.lead, gl = PCTL.lat * PH.g * PH.mu;""",
    """  const c = aiDriving() ? (AI.calm || 0) : 1;          // the learned speed on open road; near traffic, or when you hold, no wilder than the PRO
  const P = road.pts, last = road.fin - 1, top = CRUISE * car.cruiseMul * lerp(LABP.vTop, Math.min(LABP.vTop, SAFE.vTop), c);
  const s0 = P[i].s + car.speed * lerp(PCTL.lead, Math.max(PCTL.lead, SAFE.lead), c), gl = lerp(PCTL.lat, Math.min(PCTL.lat, SAFE.lat), c) * PH.g * PH.mu;
  const dec = lerp(PCTL.dec, Math.min(PCTL.dec, SAFE.dec), c);""")
rep("""    const vl = gl / k, d = Math.max(0, P[j].s - s0 - 16), vv = vl + 2 * PCTL.dec * d;""",
    """    const vl = gl / k, d = Math.max(0, P[j].s - s0 - 16), vv = vl + 2 * dec * d;""")
# your own drifts keep the hand-tuned angles
rep("""  } else mag = clamp(PCTL.a0 + PCTL.aK * Math.abs(road.pts[Math.min(road.fin - 1, ri.i + ASSIST.kAhead)].ks || 0), PCTL.aMin, PCTL.aMax);""",
    """  } else mag = clamp(SAFE.a0 + SAFE.aK * Math.abs(road.pts[Math.min(road.fin - 1, ri.i + ASSIST.kAhead)].ks || 0), SAFE.aMin, SAFE.aMax);""")

a = s.index("// ---------------------------------------------------------------- AI LAB: the driver teaches itself")
b = s.index("// ghosts look like holograms of your car", a)
LAB = r"""// ---------------------------------------------------------------- AI LAB: the driver teaches itself
// Ghost cars speedrun a stretch of road, checkpoint to checkpoint. Each ghost is a "brain": 14 driving instincts
// (how fast it goes, how much grip it trusts, how late it brakes, how far ahead it looks, how much angle, how
// wide a line, which bends it throws it into, links, and carries the slide across). After every run the best
// brains (time, +0.6 s for each wall touch, a bonus for the angle it holds) breed the next generation, with
// random mutations and one newcomer. Generation 1 knows nothing. A brain that beats the driver in your car must
// also pass a driving test on two roads it has never seen before it takes over. When it stops improving it moves
// on to a new track. What it learns stays in this browser, so it keeps getting better.
const LABP = { vTop: 1 };
const GENES = [
  ['SPEED', LABP, 'vTop', 0.7, 1.4],
  ['GRIP', PCTL, 'lat', 0.45, 1.4],
  ['BRAKING', PCTL, 'dec', 70, 380],
  ['VISION', PCTL, 'lead', 0.1, 1.4],
  ['ANGLE', PCTL, 'a0', 0.25, 1.25],
  ['MIN ANGLE', PCTL, 'aMin', 0.2, 1.1],
  ['MAX ANGLE', PCTL, 'aMax', 0.5, 1.4],
  ['BEND ANGLE', PCTL, 'aK', 0, 140],
  ['LINE', AI_K, 'lineMin', 0, 44],
  ['LINE MIX', AI_K, 'lineVar', 0, 24],
  ['THROW', AI_K, 'kStart', 0.0004, 0.0026],
  ['LINK', AI_K, 'kLink', 0.0003, 0.0024],
  ['CARRY', AI_K, 'kCarry', 0.0002, 0.003],
  ['SET UP', PCTL, 'brakeFirst', 0, 120],
];
const geneNow = () => GENES.map(([, o, k, lo, hi]) => clamp((o[k] - lo) / (hi - lo), 0, 1));
function geneSet(x) { for (let i = 0; i < GENES.length; i++) { const G = GENES[i]; G[1][G[2]] = G[3] + (G[4] - G[3]) * x[i]; } }
const PRO = geneNow();                                  // the hand-tuned driver
const SAFE = { vTop: LABP.vTop, lat: PCTL.lat, dec: PCTL.dec, lead: PCTL.lead, a0: PCTL.a0, aK: PCTL.aK, aMin: PCTL.aMin, aMax: PCTL.aMax };
const LABW = { wall: 0.6, side: 0.2, out: 120, budget: 6, gap: 300, len: 3000, stall: 12 };
const LAB = { on: false, speed: 4, n: 14, gen: 0, tracks: 0, seeds: null, champ: null, pop: [], trk: null, tests: null, drv: null, exam: null,
  t: 0, deadline: 30, best: 1e9, bestRun: null, bar: 1e9, barRun: null, sigma: 0.25, stall: 0, hist: [], tested: new Set(),
  ghost: null, lead: null, leadCp: 0, fx: null, flash: 0, msg: '', msgCol: '#fff', msgT: 0, msgP: 0, sub: '', split: '', splitCol: '#fff', splitT: 0,
  T0: 0, box: null, snap: false, resetT: 0, armed: false, holo: [], base: null, gates: null };
const labOk = x => Array.isArray(x) && x.length === GENES.length && x.every(v => typeof v === 'number' && v >= 0 && v <= 1);
const sameX = (a, b) => !!a && !!b && a.every((v, i) => Math.abs(v - b[i]) < 1e-6);
const geneKey = x => x.map(v => v.toFixed(5)).join(',');
try {                                                   // what it learned last time
  const sv = JSON.parse(localStorage.getItem('canyonDriftLab') || 'null');
  if (sv && sv.v === 2) {
    LAB.gen = Math.max(0, sv.gen | 0); LAB.tracks = Math.max(0, sv.tracks | 0);
    if (Array.isArray(sv.pop)) LAB.seeds = sv.pop.filter(labOk).slice(0, 40);
    if (labOk(sv.champ)) { LAB.champ = sv.champ; geneSet(sv.champ); }
  }
} catch (e) {}
function labSave() {
  const r5 = x => x.map(v => Math.round(v * 1e5) / 1e5);
  try {
    localStorage.setItem('canyonDriftLab', JSON.stringify({ v: 2, gen: LAB.gen, tracks: LAB.tracks, pop: (LAB.seeds || []).map(r5), champ: LAB.champ && r5(LAB.champ) }));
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
// stretches of road to race on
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
// a ghost: its own car, controls, plan, memory, clock and dice (the same dice for every ghost on a track, so
// the only difference between two runs is the brain, and the same brain always drives the same run)
const CAR0 = Object.assign({}, car), CTL0 = Object.assign({}, CTL), TGT0 = Object.assign({}, TGT), AI0 = Object.assign({}, AI);
function blankLike(main, clean, over) {
  const o = {};
  for (const k in main) { const v = main[k]; o[k] = typeof v === 'number' ? 0 : typeof v === 'boolean' ? false : null; }
  return Object.assign(o, clean, over);
}
function newGhost(x, kind, trk) {
  const p = road.pts[trk.i0], v0 = 170;
  return { x, kind, trk, rng: mulberry32(trk.seed),
    car: blankLike(car, CAR0, { x: p.x, y: p.y, a: p.a, vx: Math.sin(p.a) * v0, vy: -Math.cos(p.a) * v0, speed: v0, hint: trk.i0, dir: 1, noDrift: 1, onAsphalt: true, cruiseMul: 1, hold: false, orbit: null, prevW: null, prevF: null }),
    ctl: blankLike(CTL, CTL0), tgt: blankLike(TGT, TGT0), ai: blankLike(AI, AI0, { on: true, t: 1, ph: trk.ph, pad: null, lastAng: null }),
    cp: 0, t: 0, sPrev: p.s, splits: [], hits: 0, big: 0, side: 0, ang: 0, stuck: 0, done: false, out: false, why: '', maxS: p.s, cost: 1e9, endT: 0 };
}
let MAIN = null, MAIN_T = 0;
function ghostIn(g) { MAIN = [car, CTL, TGT, AI]; MAIN_T = T; car = g.car; CTL = g.ctl; TGT = g.tgt; AI = g.ai; T = LAB.T0 + g.t; geneSet(g.x); arand = g.rng; LAB.ghost = g; }
function ghostOut() { car = MAIN[0]; CTL = MAIN[1]; TGT = MAIN[2]; AI = MAIN[3]; T = MAIN_T; arand = RAND0; LAB.ghost = null; }
const labKeeps = ch => LAB.on && LAB.box && ch.x0 + CS > LAB.box[0] && ch.x0 < LAB.box[2] && ch.y0 + CS > LAB.box[1] && ch.y0 < LAB.box[3];
// a course to learn on: its records, the map along it kept built, and the driver in your car takes the test
function labSetTrack() {
  const tk = LAB.trk;
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  for (let j = Math.max((road.trimmed || 0) + 1, tk.i0 - 40); j < road.fin && road.pts[j].s <= tk.sEnd + 500; j++) {
    const q = road.pts[j]; x0 = Math.min(x0, q.x); y0 = Math.min(y0, q.y); x1 = Math.max(x1, q.x); y1 = Math.max(y1, q.y);
  }
  LAB.box = [x0 - 800, y0 - 1000, x1 + 800, y1 + 900];
  LAB.best = 1e9; LAB.bestRun = null; LAB.bar = 1e9; LAB.barRun = null; LAB.hist = []; LAB.stall = 0;
  LAB.exam = null; LAB.tested.clear();
  LAB.drv = { x: LAB.base.slice(), ghosts: LAB.tests.map(t => newGhost(LAB.base.slice(), 'test', t)) };
}
function labStart() {
  if (LAB.on || !READY || road.fin < 50) return;
  LAB.on = true; LAB.T0 = T;
  LAB.base = LAB.champ ? LAB.champ.slice() : PRO.slice();
  for (const tc of TRAF.cars) if (tc.live) dropTraffic(tc);
  TEST.noTraffic = true;
  if (AI.pad) endDonut();
  car.hold = false; car.orbit = null; POPS.length = 0;
  LAB.trk = makeTrack(road.pts[Math.max((road.trimmed || 0) + 1, car.hint)].s);
  LAB.tests = [makeTrack(LAB.trk.sEnd + 700)]; LAB.tests.push(makeTrack(LAB.tests[0].sEnd + 700));
  labSetTrack(); LAB.tracks++;
  // carry on from where it got to, or start from nothing
  const xs = [];
  if (LAB.seeds && LAB.seeds.length) { for (const x of LAB.seeds) if (xs.length < LAB.n) xs.push(x.slice()); LAB.sigma = 0.12; }
  else LAB.sigma = 0.25;
  if (LAB.champ && !xs.some(x => sameX(x, LAB.champ))) { xs.unshift(LAB.champ.slice()); xs.length = Math.min(xs.length, LAB.n); }
  while (xs.length < LAB.n) xs.push(xs.length > 2 && LAB.seeds && LAB.seeds.length ? mutate(xs[(RAND0() * xs.length) | 0], LAB.sigma) : randomBrain());
  labRun(xs);
  LAB.msgT = 0;
  if (LAB.gen) labMsg('NEW TRACK', '#7fe3ff', 'generation ' + (LAB.gen + 1) + ' on a road it has never seen', 2.4, 1);
  else labMsg('GENERATION 1', '#7fe3ff', 'it knows nothing yet', 2.4, 1);
}
function labStop() {
  if (!LAB.on) return;
  LAB.on = false; LAB.pop = []; LAB.lead = null; LAB.box = null; LAB.drv = LAB.exam = null;
  geneSet(LAB.base);                                    // the best brain that passed its test drives your car
  TEST.noTraffic = false; car.hold = false;
  updateCamera(0, true); manageChunks(); pumpBakes(50, 1e9);
}
function labNewTrack() {
  // the first test road becomes the course, a new test road further on
  LAB.trk = LAB.tests[0]; LAB.tests = [LAB.tests[1], makeTrack(LAB.tests[1].sEnd + 700)];
  labSetTrack(); LAB.tracks++;
  const xs = (LAB.seeds || []).slice(0, LAB.n).map(x => x.slice());
  if (LAB.champ && !xs.some(x => sameX(x, LAB.champ))) { xs.unshift(LAB.champ.slice()); xs.length = Math.min(xs.length, LAB.n); }
  while (xs.length < LAB.n) xs.push(xs.length ? mutate(xs[(RAND0() * xs.length) | 0], 0.15) : randomBrain());
  LAB.sigma = Math.max(LAB.sigma, 0.12);
  labSave(); labRun(xs);
  labMsg('NEW TRACK', '#7fe3ff', 'same brains, a road they have never seen', 2.4, 1);
}
function labReset() {                                   // forget everything and start from nothing
  labForget();
  LAB.gen = 0; LAB.tracks = 0; LAB.seeds = null; LAB.champ = null; LAB.base = PRO.slice(); geneSet(PRO);
  if (LAB.on) { LAB.on = false; LAB.pop = []; TEST.noTraffic = false; labStart(); }
}
function labRun(xs) {
  const rivalX = LAB.champ || PRO;
  LAB.pop = xs.map(x => newGhost(x, sameX(x, rivalX) ? 'rival' : '', LAB.trk));
  if (!LAB.pop.some(g => g.kind)) LAB.pop.push(newGhost(rivalX.slice(), 'pro', LAB.trk));   // the one to beat races along
  LAB.t = 0; LAB.deadline = 30; LAB.lead = null; LAB.leadCp = 0; LAB.fx = null; LAB.snap = true;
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
// how good a run was (lower is better): finished = the time, +0.6 s a wall touch, minus a bonus for the angle
// it held; didn't finish = how far it got
function labCost(g) {
  if (!g.done) return 100 + 100 * (1 - clamp((g.maxS - g.trk.s0) / (g.trk.sEnd - g.trk.s0), 0, 1));
  return g.t + LABW.wall * g.hits - LABW.side * g.ang;
}
// the driving test: two roads it has never seen, against the driver in your car on the same two roads
function labExamCheck() {
  const E = LAB.exam, D = LAB.drv;
  if (!E || !D || E.ghosts.concat(D.ghosts).some(g => !g.done && !g.out)) return;
  LAB.exam = null;
  const ce = E.ghosts.reduce((a, g) => a + labCost(g), 0), cd = D.ghosts.reduce((a, g) => a + labCost(g), 0);
  const he = E.ghosts.reduce((a, g) => a + g.hits, 0), hd = D.ghosts.reduce((a, g) => a + g.hits, 0), bad = E.ghosts.find(g => !g.done);
  const who = LAB.champ ? 'your AI' : 'the PRO';
  if (bad) return labMsg('FAILED THE DRIVING TEST', '#ff7a6b', bad.why.toLowerCase() + ' on test road ' + (E.ghosts.indexOf(bad) + 1) + ' · keeps learning', 2.6, 2);
  if (he > hd + 1) return labMsg('FAILED THE DRIVING TEST', '#ff7a6b', 'too many wall hits on the test roads · keeps learning', 2.6, 2);
  if (ce >= cd) return labMsg('FAILED THE DRIVING TEST', '#ff7a6b', 'slower than ' + who + ' on the test roads · keeps learning', 2.6, 2);
  // passed: this brain drives your car now
  const wasPro = !LAB.champ;
  LAB.champ = E.x.slice(); LAB.base = LAB.champ.slice(); LAB.bar = E.cost; LAB.barRun = E.run; LAB.drv = { x: E.x.slice(), ghosts: E.ghosts }; LAB.flash = 1;
  labSave();
  labMsg(wasPro ? 'AI BEAT THE PRO!' : 'SMARTER BRAIN!', '#ffd36a', 'passed the driving test · it drives your car now', 3.2, 3);
}
function labEvolve() {
  for (const g of LAB.pop) g.cost = labCost(g);
  const rv = LAB.pop.find(g => g.kind), learners = LAB.pop.filter(g => g.kind !== 'pro').sort((a, b) => a.cost - b.cost), top = learners[0];
  LAB.gen++;
  if (rv && LAB.bar > 1e8) { LAB.bar = rv.cost; LAB.barRun = rv.done ? rv : null; }
  LAB.hist.push(top.done ? top.cost : null); if (LAB.hist.length > 60) LAB.hist.shift();
  const fin = learners.filter(g => g.done).length, crashed = learners.filter(g => g.out).length;
  let m = 'GENERATION ' + (LAB.gen + 1), col = '#7fe3ff', sub = fin + ' finished  ·  ' + crashed + ' crashed', t = 1.6, pri = 0;
  if (top.cost < LAB.best - 1e-4) {
    const first = !LAB.bestRun;
    LAB.best = top.cost; if (top.done) LAB.bestRun = top; LAB.stall = 0;
    if (top.done) {
      m = (first ? 'FIRST FINISH  ' : 'NEW RECORD  ') + top.cost.toFixed(2); col = '#ffd36a'; t = 2.4; pri = 1;
      sub = top.t.toFixed(2) + ' s  ·  drift −' + (LABW.side * top.ang).toFixed(2) + (top.hits ? '  ·  walls +' + (LABW.wall * top.hits).toFixed(2) : '');
    }
    LAB.sigma = Math.max(0.04, LAB.sigma * 0.85);
  } else { LAB.stall++; LAB.sigma = Math.min(0.3, LAB.sigma * 1.06); }
  // faster than the driver in your car, here? then the driving test
  if (top.done && top.cost < LAB.bar - 1e-4 && top.kind !== 'rival' && !LAB.tested.has(geneKey(top.x))) {
    LAB.tested.add(geneKey(top.x));
    LAB.exam = { x: top.x.slice(), cost: top.cost, run: top, ghosts: LAB.tests.map(tk => newGhost(top.x.slice(), 'test', tk)) };
    m = LAB.champ ? 'FASTER THAN YOUR AI!' : 'FASTER THAN THE PRO!'; col = '#ffd36a'; t = 2.6; pri = 2;
    sub = 'now the driving test: 2 roads it has never seen';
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
  labMsg(m, col, sub, t, pri);
  if (LAB.stall >= LABW.stall && !LAB.exam) return labNewTrack();
  labRun(xs);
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
      if (g.done && LAB.deadline > 29) LAB.deadline = Math.max(g.t * 1.45, g.t + 3);   // first home: the rest get a little longer
    }
    if (LAB.drv) for (const g of LAB.drv.ghosts) if (!g.done && !g.out) labStepGhost(g, h);
    if (LAB.exam) { for (const g of LAB.exam.ghosts) if (!g.done && !g.out) labStepGhost(g, h); labExamCheck(); }
    if (!alive || LAB.t > LAB.deadline) { labEvolve(); break; }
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
"""
s = s[:a] + LAB + s[b:]

# drawing: the course's own checkpoints
rep("""  for (let j = 0; j < LAB.cps.length; j++) {
    const r = roadAt(LAB.cps[j]), last = j === LAB.cps.length - 1, passed = L && L.cp > j, fl = LAB.gates[j] || 0;""",
    """  const cps = LAB.trk.cps;
  for (let j = 0; j < cps.length; j++) {
    const r = roadAt(cps[j]), last = j === cps.length - 1, passed = L && L.cp > j, fl = LAB.gates[j] || 0;""")
rep("""  if (L && !L.out && !L.done) {
    ghostIn(L); rand = RAND0; drawCar(k0); ghostOut();""", """  if (L && !L.out && !L.done) {
    ghostIn(L); drawCar(k0); ghostOut();""")
# the board: track number and the driving test
rep("""  text((L ? 'checkpoint ' + L.cp + '/' + LAB.cps.length + '   ' : '') + LAB.t.toFixed(1) + ' s   ' + alive + ' on track   ' + (LAB.speed > 4 ? 'MAX' : 'x' + LAB.speed), cx, 92 * u, 9.5, '#e9edf5', 0.75);""",
    """  text('track ' + LAB.tracks + '   ' + (L ? 'checkpoint ' + L.cp + '/' + LAB.trk.cps.length + '   ' : '') + LAB.t.toFixed(1) + ' s   ' + alive + ' on track   ' + (LAB.speed > 4 ? 'MAX' : 'x' + LAB.speed), cx, 92 * u, 9.5, '#e9edf5', 0.75);
  if (LAB.exam) {
    const st = LAB.exam.ghosts.map((g, i) => 'road ' + (i + 1) + ' ' + (g.done ? '✓' : g.out ? '✗' : Math.round(100 * clamp((g.maxS - g.trk.s0) / (g.trk.sEnd - g.trk.s0), 0, 1)) + '%'));
    text('DRIVING TEST   ' + st.join('   '), cx, 108 * u, 9.5, '#ffd36a', 0.9);
  }""")
# buttons: a new track on demand
rep("""const labBtn = labButton(14), labSpd = labButton(54), labRst = labButton(94);""",
    """const labBtn = labButton(14), labSpd = labButton(54), labTrk = labButton(94), labRst = labButton(134);""")
rep("""  labSpd.style.display = labRst.style.display = LAB.on ? 'block' : 'none';""",
    """  labSpd.style.display = labRst.style.display = labTrk.style.display = LAB.on ? 'block' : 'none';
  labTrk.textContent = 'NEW TRACK';""")
rep("""labSpd.addEventListener('click', e => { e.stopPropagation(); labSpeed(); });""",
    """labSpd.addEventListener('click', e => { e.stopPropagation(); labSpeed(); });
labTrk.addEventListener('click', e => { e.stopPropagation(); if (LAB.on) labNewTrack(); });""")
rep("""  if (e.code === 'KeyF' && LAB.on) { labSpeed(); return; }""", """  if (e.code === 'KeyF' && LAB.on) { labSpeed(); return; }
  if (e.code === 'KeyN' && LAB.on) { labNewTrack(); return; }""")
rep("""SCORE, LAB, labStart, labStop, labUpdate, labReset, GENES, PRO,""", """SCORE, LAB, labStart, labStop, labUpdate, labReset, labNewTrack, GENES, PRO, SAFE,""")
open(P, 'w').write(s)
print('ok', len(s))
