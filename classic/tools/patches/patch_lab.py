#!/usr/bin/env python3
# AI LAB: the self-driving teaches itself. A population of ghost drivers (each a variation of the driver's
# settings: speed, grip it trusts, braking, drift angle, line, when to link) speedruns the road ahead between
# checkpoints; the fastest clean runs breed the next generation (selection, crossover, mutation). The best
# driver ever found is saved in the browser and drives the car in the normal game, so it keeps getting better
# the more it trains.
import sys
P = sys.argv[1]
s = open(P).read()

def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt:
        sys.exit(f"expected {cnt}, found {n}: {old[:90]!r}")
    s = s.replace(old, new)

LAB = r"""
// ---------------------------------------------------------------- AI LAB: the driver teaches itself
// A population of ghost drivers, each with its own settings, speedruns the road ahead between checkpoints.
// The fastest clean runs breed the next generation. The best driver ever found is kept (in this browser) and
// drives the car in the normal game.
const LABP = { vTop: 1 };
const GENES = [
  [LABP, 'vTop', 0.85, 1.25],          // top speed on the straights
  [PCTL, 'lat', 0.6, 1.1],             // how much grip it trusts in the bends (corner speed)
  [PCTL, 'dec', 110, 240],             // how hard it plans to brake
  [PCTL, 'lead', 0.4, 1.0],            // how far ahead it reads the bends
  [PCTL, 'a0', 0.45, 0.95],            // drift angle
  [PCTL, 'aMin', 0.4, 0.85],
  [PCTL, 'aMax', 0.75, 1.15],
  [PCTL, 'aK', 30, 100],               // more angle in tighter bends
  [AI_K, 'lineMin', 8, 34],            // how far out the line runs
  [AI_K, 'lineVar', 0, 16],
  [AI_K, 'kStart', 0.0008, 0.0018],    // which bends it throws it into
  [AI_K, 'kLink', 0.0006, 0.0016],     // which bends it links into
  [AI_K, 'kCarry', 0.0005, 0.002],     // how long a gap it carries the slide across
  [PCTL, 'brakeFirst', 10, 80],        // how much it slows before throwing it in
];
const geneNow = () => GENES.map(([o, k, lo, hi]) => clamp((o[k] - lo) / (hi - lo), 0, 1));
function geneSet(x) { GENES.forEach(([o, k, lo, hi], i) => { o[k] = lo + (hi - lo) * x[i]; }); }
const LAB = { on: false, speed: 4, n: 12, gen: 0, pop: [], t: 0, limit: 30, cps: [], s0: 0, i0: 0, sEnd: 0, best: 1e9, champ: null, sigma: 0.14,
  hist: [], ghost: null, lead: null, msg: '', msgT: 0, base: null, saved: null, stall: 0 };
const GHOST_KEYS = [car, CTL, TGT, AI];
// the saved driver: use it from the start
try {
  const sv = JSON.parse(localStorage.getItem('canyonDriftBrain') || 'null');
  if (sv && sv.x && sv.x.length === GENES.length) { LAB.champ = sv.x; LAB.gen = sv.gen || 0; LAB.saved = sv; geneSet(sv.x); }
} catch (e) {}
function labSave() {
  try { localStorage.setItem('canyonDriftBrain', JSON.stringify({ x: LAB.champ, gen: LAB.gen, best: LAB.best })); } catch (e) {}
}
function mutate(x, sg) {
  return x.map(v => (rand() < 0.6 ? clamp(v + sg * (rand() + rand() + rand() - 1.5) * 1.4, 0, 1) : v));
}
function crossover(a, b) { return a.map((v, i) => (rand() < 0.5 ? v : b[i])); }
// a ghost: its own car, controls, targets and memory, swapped in while it drives
function newGhost(x, tag) {
  const p = road.pts[LAB.i0];
  const c = Object.assign({}, car, { x: p.x, y: p.y, a: p.a, vx: Math.sin(p.a) * 170, vy: -Math.cos(p.a) * 170, w: 0, hold: false, dir: 1, holdT: 0,
    slip: 0, speed: 170, driftT: 0, noDrift: 1, charge: 0, hint: LAB.i0, prevW: null, onAsphalt: true, smokeAcc: 0, sparkAcc: 0, dustAcc: 0, grazeAcc: 0,
    cruiseMul: 1, orbit: null, sv: 0, feint: 0, axF: 0, rearSlide: 0, frontSlide: 0, prevF: null, apA: 0, thdA: 0, steerVis: 0 });
  return { x, tag: tag || '', st: [c, { d: 0, spin: 0, brake: 0, gd: 0, gs: 0, n: 0, cost: 0, acc: 1 }, Object.assign({}, LAB.tgt0), Object.assign({}, LAB.ai0, { ph: rand() * 100 })],
    cp: 0, t: 0, splits: [], hits: 0, big: 0, driftT: 0, done: false, out: false, outT: 0, stuck: 0, maxS: p.s, cost: 1e9, x0: p.x, y0: p.y, fade: 1 };
}
const SAVE = [{}, {}, {}, {}];
function ghostIn(g) { for (let k = 0; k < 4; k++) { const o = GHOST_KEYS[k]; Object.assign(SAVE[k], o); Object.assign(o, g.st[k]); } geneSet(g.x); LAB.ghost = g; }
function ghostOut(g) { for (let k = 0; k < 4; k++) { const o = GHOST_KEYS[k]; Object.assign(g.st[k], o); Object.assign(o, SAVE[k]); } geneSet(LAB.base); LAB.ghost = null; }
function labStart() {
  if (LAB.on || road.fin < 50) return;
  LAB.on = true; LAB.base = geneNow();
  if (!LAB.champ) LAB.champ = LAB.base.slice();
  LAB.tgt0 = Object.assign({}, TGT);
  Object.assign(AI, { t: 1, latOff: 0, latT: 0, pad: null, exitT: 0, exitSlip: 0, calm: 0, calmT: 0, feint: 0 });
  LAB.ai0 = Object.assign({}, AI);
  for (const tc of TRAF.cars) if (tc.live) dropTraffic(tc);
  TEST.noTraffic = true; car.hold = false; car.orbit = null; AI.pad = null;
  // the course: from here, about 3,000 of road ahead, a checkpoint every 300
  LAB.i0 = car.hint; LAB.s0 = road.pts[LAB.i0].s;
  ensureRoad(car.y - 4200);
  LAB.sEnd = Math.min(LAB.s0 + 3000, road.pts[road.fin - 1].s - 200);
  LAB.cps = []; for (let s1 = LAB.s0 + 300; s1 <= LAB.sEnd + 1; s1 += 300) LAB.cps.push(s1);
  LAB.sEnd = LAB.cps[LAB.cps.length - 1];
  LAB.best = 1e9; LAB.hist = []; LAB.stall = 0;
  labPopulation([LAB.champ, LAB.base]);
  LAB.msg = 'GEN ' + (LAB.gen + 1); LAB.msgT = 2;
}
function labPopulation(seeds) {
  const xs = [];
  for (const x of seeds) if (x && !xs.some(y => y.every((v, i) => Math.abs(v - x[i]) < 1e-9))) xs.push(x.slice());
  const parents = xs.slice();
  while (xs.length < LAB.n) {
    let c = parents[(rand() * parents.length) | 0];
    if (parents.length > 1 && rand() < 0.35) c = crossover(c, parents[(rand() * parents.length) | 0]);
    xs.push(mutate(c, LAB.sigma));
  }
  LAB.pop = xs.map((x, i) => newGhost(x, i === 0 ? 'champ' : ''));
  LAB.t = 0; LAB.lead = LAB.pop[0];
}
function labStop() {
  if (!LAB.on) return;
  LAB.on = false; LAB.pop = [];
  if (LAB.champ) { geneSet(LAB.champ); labSave(); }       // the best driver found takes the wheel
  TEST.noTraffic = false; car.hold = false;
}
// one step for one ghost: decide, plan, drive (physics), then check the checkpoints
function labStepGhost(g, h) {
  ghostIn(g);
  aiDrive(h); planDrive(h);
  const n = Math.max(2, Math.ceil(h * PH.hz - 0.01));
  for (let i = 0; i < n; i++) updateCar(h / n);
  const ri = roadInfo(car.x, car.y, car.hint), s1 = ri.p.s + (car.x - ri.p.x) * ri.p.tx + (car.y - ri.p.y) * ri.p.ty;
  if (car.speed > 110 && Math.abs(car.slip) > 0.2) g.driftT += h;
  g.t += h;
  while (g.cp < LAB.cps.length && s1 >= LAB.cps[g.cp]) { g.splits.push(g.t); g.cp++; }
  if (g.cp >= LAB.cps.length) g.done = true;
  if (s1 > g.maxS) g.maxS = s1;
  g.stuck = car.speed < 30 ? g.stuck + h : 0;
  if (g.big > 0 || g.stuck > 2.2 || s1 < g.maxS - 160 || Math.abs(wrapAngle(car.a - ri.p.a)) > 2.4) g.out = true;   // crashed, stuck, lost
  ghostOut(g);
}
function labCost(g) {
  if (g.done) return g.t + 0.35 * g.hits - 0.8 * g.driftT / Math.max(1, g.t);   // fast, clean, and sideways
  return 100 + 100 * (1 - (g.maxS - LAB.s0) / (LAB.sEnd - LAB.s0));
}
function labEvolve() {
  for (const g of LAB.pop) g.cost = labCost(g);
  const sorted = LAB.pop.slice().sort((a, b) => a.cost - b.cost), top = sorted[0];
  LAB.gen++;
  LAB.hist.push(top.cost < 100 ? top.t : null); if (LAB.hist.length > 40) LAB.hist.shift();
  if (top.cost < LAB.best - 1e-6) {
    const first = LAB.best > 1e8;
    LAB.best = top.cost; LAB.bestT = top.t; LAB.champ = top.x.slice(); LAB.stall = 0; LAB.sigma = Math.max(0.05, LAB.sigma * 0.9);
    LAB.msg = top.done ? (first ? top.t.toFixed(2) + ' s' : 'NEW RECORD  ' + top.t.toFixed(2) + ' s') : 'GEN ' + LAB.gen; LAB.msgT = 2.4;
    labSave();
  } else { LAB.stall++; LAB.sigma = Math.min(0.3, LAB.sigma * 1.06); LAB.msg = 'GEN ' + LAB.gen + (top.done ? '   ' + top.t.toFixed(2) + ' s' : ''); LAB.msgT = 1.6; }
  const parents = [LAB.champ].concat(sorted.slice(0, 4).filter(g => g.cost < 1e8).map(g => g.x));
  labPopulation(parents);
}
function labUpdate(dt) {
  const h = Math.min(dt, 1 / 30);
  for (let k = 0; k < LAB.speed; k++) {
    T += h; LAB.t += h;
    let alive = 0;
    for (const g of LAB.pop) {
      if (g.done || g.out) { g.fade = Math.max(0, g.fade - h * 1.5); continue; }
      labStepGhost(g, h); alive++;
    }
    if (!alive || LAB.t > LAB.limit) { labEvolve(); break; }
  }
  // smoke and tyre marks from the one in front
  if (LAB.lead && !LAB.lead.out && !LAB.lead.done) { ghostIn(LAB.lead); emitEffects(h); ghostOut(LAB.lead); }
  // the camera follows whoever is furthest along
  let lead = null;
  for (const g of LAB.pop) if (!g.out && (!lead || g.maxS > lead.maxS)) lead = g;
  LAB.lead = lead || LAB.pop[0];
  const c = LAB.lead.st[0], vh = SH / (ZOOM * cam.z), k = 1 - Math.exp(-3.2 * dt);
  cam.x += (c.x + c.vx * 0.2 - cam.x) * k; cam.y += (c.y + c.vy * 0.2 - vh * 0.16 - cam.y) * k; cam.sx = cam.sy = 0;
  if (LAB.msgT > 0) LAB.msgT -= dt;
  manageChunks(); updateParticles(dt);
}
function drawLab(k0) {
  // checkpoints: gates across the road, green once the leader is through, the last one chequered
  const lead = LAB.lead;
  for (let j = 0; j < LAB.cps.length; j++) {
    const r = roadAt(LAB.cps[j]), last = j === LAB.cps.length - 1, passed = lead && lead.cp > j;
    ctx.setTransform(k0, 0, 0, k0, LCX - LCAMX * k0, LCY - LCAMY * k0);
    const ax = r.x - r.nx * (r.wl - 6), ay = r.y - r.ny * (r.wl - 6), bx = r.x + r.nx * (r.wr - 6), by = r.y + r.ny * (r.wr - 6);
    if (last) {
      for (let q = 0; q < 12; q++) {
        const u0 = q / 12, u1 = (q + 1) / 12;
        ctx.strokeStyle = q % 2 ? '#111' : '#f4f4f4'; ctx.lineWidth = 6; ctx.beginPath();
        ctx.moveTo(ax + (bx - ax) * u0, ay + (by - ay) * u0); ctx.lineTo(ax + (bx - ax) * u1, ay + (by - ay) * u1); ctx.stroke();
      }
    }
    ctx.globalCompositeOperation = 'lighter';
    ctx.strokeStyle = passed ? 'rgba(90,255,150,0.75)' : 'rgba(80,200,255,0.55)'; ctx.lineWidth = last ? 3 : 4;
    ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(bx, by); ctx.stroke();
    ctx.globalAlpha = 0.25; ctx.lineWidth = 12; ctx.stroke(); ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';
  }
  // the ghosts: faint, the leader solid with its lights
  const C = CARS[carIdx], L = CAR_L, Wd = C.w, px = L * k0;
  let mi = 0; for (let i = 0; i < C.mips.length; i++) if (C.mips[i].height >= px) mi = i;
  for (const g of LAB.pop) {
    const c = g.st[0], isLead = g === lead;
    if (g.fade <= 0.01) continue;
    const ca = Math.cos(c.a) * k0, sa = Math.sin(c.a) * k0;
    ctx.setTransform(ca, sa, -sa, ca, LCX + (c.x - LCAMX) * k0, LCY + (c.y - LCAMY) * k0);
    ctx.globalAlpha = (isLead ? 1 : g.out ? 0.25 : 0.42) * g.fade;
    if (isLead) { ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = 0.5; ctx.drawImage(BEAM, -58, -L / 2 - 200, 116, 222); ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1; }
    ctx.drawImage(g.tag === 'champ' ? C.lit[mi] : C.dark[mi], -Wd / 2, -L / 2, Wd, L);
    ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = (isLead ? 0.9 : 0.5) * g.fade;
    ctx.drawImage(TAIL, -Wd / 2, L / 2 - 9, 12, 12); ctx.drawImage(TAIL, Wd / 2 - 12, L / 2 - 9, 12, 12);
    ctx.globalCompositeOperation = 'source-over';
  }
  ctx.globalAlpha = 1;
  // the board: generation, best time, this run, a graph of the best time per generation
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  const u = PX, cx = SW / 2;
  const text = (t, x, y, size, col, a, al) => {
    ctx.globalAlpha = a; ctx.textAlign = al || 'center'; ctx.font = 'italic 800 ' + Math.round(size * u) + 'px system-ui, -apple-system, Segoe UI, sans-serif';
    ctx.lineWidth = Math.max(2, size * u * 0.16); ctx.strokeStyle = 'rgba(8,10,16,0.85)'; ctx.strokeText(t, x, y); ctx.fillStyle = col; ctx.fillText(t, x, y);
  };
  const alive = LAB.pop.filter(g => !g.out && !g.done).length;
  text('AI LAB  ·  GENERATION ' + (LAB.gen + 1), cx, 56 * u, 15, '#7fe3ff', 1);
  text(LAB.best < 100 ? 'BEST  ' + LAB.bestT.toFixed(2) + ' s' : 'BEST  —', cx, 76 * u, 13, '#ffd36a', 0.95);
  if (lead) text('checkpoint ' + lead.cp + '/' + LAB.cps.length + '   ' + LAB.t.toFixed(1) + ' s   ' + alive + ' on track   x' + LAB.speed, cx, 94 * u, 10, '#e9edf5', 0.8);
  if (LAB.msgT > 0) text(LAB.msg, cx, 128 * u, 22, LAB.msg.startsWith('NEW') ? '#ffd36a' : '#ffffff', Math.min(1, LAB.msgT));
  const H = LAB.hist.filter(v => v !== null);
  if (H.length > 1) {
    const gx = SW - 92 * u, gy = 112 * u, gw = 80 * u, gh = 30 * u, lo = Math.min(...H), hi = Math.max(...H), sp = Math.max(0.3, hi - lo);
    ctx.globalAlpha = 0.5; ctx.fillStyle = '#05070c'; ctx.fillRect(gx - 4 * u, gy - 4 * u, gw + 8 * u, gh + 8 * u); ctx.globalAlpha = 1;
    ctx.strokeStyle = '#ffd36a'; ctx.lineWidth = 1.5 * u; ctx.beginPath();
    let first = true;
    LAB.hist.forEach((v, i) => { if (v === null) return; const X = gx + gw * i / Math.max(1, LAB.hist.length - 1), Y = gy + gh * (v - lo) / sp; if (first) { ctx.moveTo(X, Y); first = false; } else ctx.lineTo(X, Y); });
    ctx.stroke();
    text('lap time', gx + gw / 2, gy + gh + 12 * u, 8, '#c9d1db', 0.7);
  }
  ctx.globalAlpha = 1; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
}
// on-screen buttons
const labBtn = document.createElement('button'), labSpd = document.createElement('button');
for (const b of [labBtn, labSpd]) {
  b.style.cssText = 'position:fixed;z-index:8;right:10px;padding:7px 11px;border-radius:10px;border:1px solid rgba(127,227,255,0.55);background:rgba(8,12,20,0.72);color:#7fe3ff;font:italic 800 12px system-ui,sans-serif;letter-spacing:0.5px;cursor:pointer;touch-action:manipulation';
  b.addEventListener('pointerdown', e => e.stopPropagation());
  document.body.appendChild(b);
}
labBtn.style.top = '10px'; labSpd.style.top = '46px';
function labButtons() {
  labBtn.textContent = LAB.on ? 'BACK TO DRIVING' : 'AI LAB' + (LAB.gen ? '  · gen ' + LAB.gen : '');
  labSpd.textContent = 'SPEED x' + LAB.speed; labSpd.style.display = LAB.on ? 'block' : 'none';
}
labBtn.addEventListener('click', e => { e.stopPropagation(); if (LAB.on) labStop(); else labStart(); labButtons(); });
labSpd.addEventListener('click', e => { e.stopPropagation(); LAB.speed = LAB.speed === 1 ? 4 : LAB.speed === 4 ? 8 : 1; labButtons(); });
labButtons();
"""

rep("""PCTL.a0 = 0.7; PCTL.aMin = 0.66; PCTL.aMax = 1.0;   // more angle""",
    """PCTL.a0 = 0.7; PCTL.aMin = 0.66; PCTL.aMax = 1.0;   // more angle
""" + LAB)
# the top speed is one of the things it learns
rep("""  const P = road.pts, last = road.fin - 1, top = CRUISE * car.cruiseMul, s0 = P[i].s + car.speed * PCTL.lead, gl = PCTL.lat * PH.g * PH.mu;""",
    """  const P = road.pts, last = road.fin - 1, top = CRUISE * car.cruiseMul * LABP.vTop, s0 = P[i].s + car.speed * PCTL.lead, gl = PCTL.lat * PH.g * PH.mu;""")
# ghosts: no donuts, no traffic bumps, no sparks/score/shake from their wall taps (they are counted instead)
rep("""  if (aiPad(dt, ri)) return;""", """  if (!LAB.on && aiPad(dt, ri)) return;""")
rep("""  if (!TEST.fix) { collideCar(dt); collideTraffic(); }""", """  if (!TEST.fix) { collideCar(dt); if (!LAB.ghost) collideTraffic(); }""")
rep("""function onWallHit(x, y, imp, nx, ny) {
  if (imp < 30) return;""", """function onWallHit(x, y, imp, nx, ny) {
  if (imp < 30) return;
  if (LAB.ghost) { LAB.ghost.hits++; if (imp > 130) LAB.ghost.big++; for (let k = 0; k < 6; k++) emitSpark(x, y, (rand() - 0.5) * 300, (rand() - 0.5) * 300, true); return; }""")
rep("""const userHolding = () => pointers.size > 0 || keys.size > 0;""", """const userHolding = () => !LAB.on && (pointers.size > 0 || keys.size > 0);""")
# the loop and the picture
rep("""  const a0 = performance.now();
  update(dt);
  const a1 = performance.now();""", """  const a0 = performance.now();
  if (LAB.on) labUpdate(dt); else update(dt);
  const a1 = performance.now();""")
rep("""  drawTraffic(k0);
  drawTrails(k0);
  drawCar(k0);
  drawSmoke(k0);
  drawKick(k0);
  drawSparks(k0); P_('live');
  drawGrading();
  drawScore(); P_('overlay');""", """  if (LAB.on) { drawLab(k0); drawSparks(k0); }
  else {
    drawTraffic(k0);
    drawTrails(k0);
    drawCar(k0);
    drawSmoke(k0);
    drawKick(k0);
    drawSparks(k0);
  }
  P_('live');
  drawGrading();
  if (!LAB.on) drawScore(); P_('overlay');""")
# keys: L = lab, F = lab speed
rep("""window.addEventListener('keydown', e => { if (e.repeat) return; if (e.code === 'KeyC') { if (CARS) nextCar(); return; }""",
    """window.addEventListener('keydown', e => { if (e.repeat) return; if (e.code === 'KeyC') { if (CARS) nextCar(); return; }
  if (e.code === 'KeyL') { if (LAB.on) labStop(); else labStart(); labButtons(); return; }
  if (e.code === 'KeyF' && LAB.on) { LAB.speed = LAB.speed === 1 ? 4 : LAB.speed === 4 ? 8 : 1; labButtons(); return; }""")
rep("""AI_K, AI, ASSIST, ORBIT, DRIFT, PH, PCTL, CTL, TGT, TRAF, DODGE, AVOID, SCORE,""",
    """AI_K, AI, ASSIST, ORBIT, DRIFT, PH, PCTL, CTL, TGT, TRAF, DODGE, AVOID, SCORE, LAB, labStart, labStop, labUpdate,""")
open(P, 'w').write(s)
print('ok', len(s))
