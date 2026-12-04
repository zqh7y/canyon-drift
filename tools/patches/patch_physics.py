#!/usr/bin/env python3
# Replace the scripted drift (path on rails + an angle spring) with real car physics:
# a rigid body on four tyres, rear-wheel drive, tyre grip that peaks and then slides,
# rear grip shared between drive and side grip, weight transfer. The self-driver only
# works steering, throttle and brakes.
import sys, re
P = sys.argv[1]
src = open(P).read()

def rep(old, new, count=1):
    global src
    n = src.count(old)
    if n != count:
        sys.exit(f"expected {count} match(es), found {n}: {old[:80]!r}")
    src = src.replace(old, new)

# ---- car state
rep("""  smokeAcc: 0, sparkAcc: 0, dustAcc: 0, grazeAcc: 0, cruiseMul: 1, orbit: null, sv: 0, feint: 0
};""", """  smokeAcc: 0, sparkAcc: 0, dustAcc: 0, grazeAcc: 0, cruiseMul: 1, orbit: null, sv: 0, feint: 0,
  axF: 0, rearSlide: 0, frontSlide: 0, prevF: null
};""")

# ---- the model and the driver (replaces followCurve / holdCurve / updateCar)
a = src.index("// Pro drift model: while drifting")
b = src.index("// donut steering: circle a centre point")
NEW = r"""// Real car physics. The car is a rigid body on four tyres: the front pair steers, the rear pair drives.
// A tyre's grip rises with slip to a peak and then settles to a lower sliding level, and the rear tyres
// share their grip between pushing the car forward and holding it sideways, so spinning them lets the
// tail step out (and easing off lets it grip again). Weight moves back under power and forward under
// braking. The driver (self-driving, or the drift assist while you hold) only works the steering,
// throttle and brakes; the slide itself (angle, momentum, the swing from side to side) is physics.
const PH = { g: 420, mu: 1, lf: 18, lr: 18, h: 9, iz: 360, B: 13, C: 1.45, vEps: 45, power: 70000, drag: 0.0006, roll: 12,
  steerMax: 1.0, steerRate: 9, spinMax: 700, spinRate: 5000, hz: 240 };
PH.L = PH.lf + PH.lr;
// the driver: how hard it chases the line, the drift angle and the speed
const PCTL = { wn: 2.6, z: 0.85, pre: 0.12, ks: 5, sRate: 3.4, kw: 14, kv: 1.6, aBrk: 320, aAcc: 400, sP: 55, sM: 9, sV: 140,
  hold: 2.5, lat: 0.8, dec: 200, donut: 1.05, edge: 44, maxRate: 4, a0: 0.5, aK: 70, aMin: 0.5, aMax: 0.95, feint: 0.4 };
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
const SPINS = [-1, -0.6, -0.3, -0.12, 0, 15, 35, 60, 90, 130, 180, 240, 320, 420, 550, 700];
const spinOf = (j, uf) => (SPINS[j] < 0 ? SPINS[j] * uf : SPINS[j]);
const CTL = { d: 0, spin: 0, brake: 0, gd: 0, gs: 0, n: 0, cost: 0 };
const TGT = { thd: 0, slip: 0, v: 0 };
const FT = new Float64Array(128), RT = new Float64Array(64), RB = new Uint8Array(32), DV = new Float64Array(64), SV = new Float64Array(32);
// the driver's hands and feet: the steering angle and wheel spin that best give the wanted turn of the
// travel direction, the wanted yaw (drift angle) and the wanted speed, from the tyres as they are right now
function bestControls(u, vl, w, v, s, fzf, fzr, brake, dxb, dyb) {
  const sd = Math.sin(s), cd = Math.cos(s), uf = Math.max(u, 0);
  const wDes = TGT.thd + clamp(PCTL.ks * (TGT.slip - s), -PCTL.sRate, PCTL.sRate);
  const wdDes = PCTL.kw * (wDes - w), apDes = v * TGT.thd, avDes = clamp(PCTL.kv * (TGT.v - v), -PCTL.aBrk, PCTL.aAcc);
  const iP = 1 / PCTL.sP, iM = 1 / PCTL.sM, iV = 1 / PCTL.sV, hk = PCTL.hold, d0 = CTL.d, s0 = CTL.spin;
  let bj = 1e18, bd = d0, bs = s0, ib = 4;
  const evalSet = (nd, ns) => {
    for (let a = 0; a < nd; a++) {
      const fxa = FT[a * 2] + dxb, fya = FT[a * 2 + 1] + dyb, ma = PH.lf * FT[a * 2 + 1], pd = DV[a] - d0;
      for (let b = 0; b < ns; b++) {
        if (RB[b]) continue;
        const Fx = fxa + RT[b * 2], Fy = fya + RT[b * 2 + 1];
        const e1 = (Fx * sd + Fy * cd - apDes) * iP, e2 = ((ma - PH.lr * RT[b * 2 + 1]) / PH.iz - wdDes) * iM, e3 = (Fx * cd - Fy * sd - avDes) * iV;
        const ps = (SV[b] - s0) / 300, j = e1 * e1 + e2 * e2 + e3 * e3 + hk * (pd * pd + ps * ps);
        if (j < bj) { bj = j; bd = DV[a]; bs = SV[b]; ib = b; }
      }
    }
  };
  const nd = 41, ns = SPINS.length;
  for (let a = 0; a < nd; a++) { const d = DV[a] = -PH.steerMax + a * (2 * PH.steerMax / (nd - 1)); frontForce(u, vl, w, d, brake, fzf, FF); FT[a * 2] = FF.x; FT[a * 2 + 1] = FF.y; }
  for (let b = 0; b < ns; b++) { const sp = SV[b] = spinOf(b, uf); rearForce(u, vl, w, sp, fzr, FR); RT[b * 2] = FR.x; RT[b * 2 + 1] = FR.y; RB[b] = FR.x > PH.power / Math.max(u + sp, 60) ? 1 : 0; }
  evalSet(nd, ns);
  // finer look around the best
  const lo = spinOf(Math.max(0, ib - 1), uf), hi = spinOf(Math.min(ns - 1, ib + 1), uf), cd0 = bd;
  for (let a = 0; a < 11; a++) { const d = DV[a] = clamp(cd0 - 0.05 + a * 0.01, -PH.steerMax, PH.steerMax); frontForce(u, vl, w, d, brake, fzf, FF); FT[a * 2] = FF.x; FT[a * 2 + 1] = FF.y; }
  for (let b = 0; b < 9; b++) { const sp = SV[b] = lo + (hi - lo) * b / 8; rearForce(u, vl, w, sp, fzr, FR); RT[b * 2] = FR.x; RT[b * 2 + 1] = FR.y; RB[b] = FR.x > PH.power / Math.max(u + sp, 60) ? 1 : 0; }
  evalSet(11, 9);
  CTL.gd = bd; CTL.gs = bs; CTL.cost = bj;
}
// one physics step
function drive(h) {
  const fx = Math.sin(car.a), fy = -Math.cos(car.a), rx = -fy, ry = fx;
  const u = car.vx * fx + car.vy * fy, vl = car.vx * rx + car.vy * ry, v = Math.hypot(u, vl), w = car.w;
  const s = v > 3 ? Math.atan2(-vl, u) : 0;                      // + when the nose points right of where the car is going
  const ax = car.axF, fmin = PH.g * 0.12;
  const fzf = Math.max(fmin, (PH.g * PH.lr - ax * PH.h) / PH.L), fzr = Math.max(fmin, (PH.g * PH.lf + ax * PH.h) / PH.L);
  const dr = PH.roll + PH.drag * v * v, dxb = v > 1 ? -dr * u / v : 0, dyb = v > 1 ? -dr * vl / v : 0;
  const brake = v > TGT.v + 25 ? clamp((v - TGT.v - 25) / 90, 0, 0.75) : 0;
  CTL.brake = brake;
  if ((CTL.n++ & 1) === 0) bestControls(u, vl, w, v, s, fzf, fzr, brake, dxb, dyb);
  CTL.d += clamp(CTL.gd - CTL.d, -PH.steerRate * h, PH.steerRate * h);
  CTL.spin += clamp(CTL.gs - CTL.spin, -PH.spinRate * h, PH.spinRate * h);
  CTL.spin = clamp(CTL.spin, -Math.max(u, 0), PH.spinMax);
  frontForce(u, vl, w, CTL.d, brake, fzf, FF);
  rearForce(u, vl, w, CTL.spin, fzr, FR);
  for (let k = 0; k < 4 && FR.x > PH.power / Math.max(u + CTL.spin, 60); k++) { CTL.spin *= 0.75; rearForce(u, vl, w, CTL.spin, fzr, FR); }
  const Fx = FF.x + FR.x + dxb, Fy = FF.y + FR.y + dyb;
  car.axF += (Fx - car.axF) * Math.min(1, h / 0.07);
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
  const latT = clamp(goal, -(p.wl - PCTL.edge), p.wr - PCTL.edge);
  const n = Math.max(1, Math.round(vv * PCTL.pre / DS));
  let kf = 0;
  for (let j = 1; j <= n; j++) kf += P[Math.min(last, i + j)].ks || 0;
  kf /= n; kf /= Math.max(0.4, 1 - kf * ri.lat);                // tighter on the inside of the bend
  const he = wrapAngle(th - p.a), e = ri.lat - latT, ed = vv * Math.sin(he);
  const acc = -PCTL.wn * PCTL.wn * e - 2 * PCTL.z * PCTL.wn * ed;
  return clamp(vv * kf + acc / (vv * Math.max(0.3, Math.cos(he))), -PCTL.maxRate, PCTL.maxRate);
}
// holding: does the road bend the way the drift goes (then the assist follows it)?
function holdFollows(ri) {
  const kr = road.pts[Math.min(road.fin - 1, ri.i + ASSIST.kAhead)].ks || 0;
  return Math.sign(kr) === car.dir && Math.abs(kr) > ASSIST.kMin;
}
// the drift angle the driver is going for
function slipTarget(auto, ri) {
  if (!car.hold) return 0;
  let mag;
  if (car.orbit) mag = PCTL.donut;
  else if (auto) {
    const t = T + (AI.ph || 0);
    mag = clamp(PCTL.a0 + PCTL.aK * (AI.kStyle || 0), PCTL.aMin, PCTL.aMax) * (AI.styleAng || 1) * (1 + 0.06 * Math.sin(t * 5.3) + 0.04 * Math.sin(t * 2.3 + 1.7));
  } else mag = clamp(PCTL.a0 + PCTL.aK * Math.abs(road.pts[Math.min(road.fin - 1, ri.i + ASSIST.kAhead)].ks || 0), PCTL.aMin, PCTL.aMax);
  return car.dir * mag * (car.feint > 0 ? -PCTL.feint : 1);
}
// the fastest the car can go here and still make the bends ahead on the grip it has
function speedTarget(i) {
  const P = road.pts, last = road.fin - 1, top = CRUISE * car.cruiseMul, s0 = P[i].s, gl = PCTL.lat * PH.g * PH.mu;
  let v = top;
  for (let j = i, e = Math.min(last, i + 72); j <= e; j++) {
    const k = P[j].k || 0;
    if (k < 1e-4) continue;
    const vl = gl / k, d = Math.max(0, P[j].s - s0 - 16), vv = vl + 2 * PCTL.dec * d;
    if (vv < v * v) v = Math.sqrt(vv);
  }
  return Math.max(v, 80);
}
function updateCar(dt) {
  const ri = roadInfo(car.x, car.y, car.hint); car.hint = ri.i;
  car.onAsphalt = Math.abs(ri.lat) <= ri.p.hw + 4 || !!padAt(car.x, car.y, 0);
  const v = Math.hypot(car.vx, car.vy), th = v > 3 ? Math.atan2(car.vx, -car.vy) : car.a;
  const auto = aiDriving();
  let thd;
  if (car.orbit && car.hold) thd = car.orbit.dir * orbitYaw();
  else if (auto || (car.hold && holdFollows(ri))) thd = pathRate(ri, v, th);
  else if (car.hold) thd = car.dir * Math.max(v, 60) * DRIFT.kFree;
  else thd = 0;
  TGT.thd = thd;
  TGT.slip = slipTarget(auto, ri);
  TGT.v = car.orbit ? Math.sqrt(PCTL.lat * 0.9 * PH.g * PH.mu * car.orbit.r) : speedTarget(ri.i) * (car.onAsphalt ? 1 : 0.7);
  if (car.feint > 0) car.feint -= dt;
  drive(dt);
  collideCar(dt);
  car.speed = Math.hypot(car.vx, car.vy);
  car.slip = car.speed > 3 ? wrapAngle(car.a - Math.atan2(car.vx, -car.vy)) : 0;
}
"""
src = src[:a] + NEW + src[b:]

# ---- walls: scraping along one kills the spin; a hit knocks the car's yaw
rep("""    car.a += clamp(diff, -5 * dt, 5 * dt);""", """    car.a += clamp(diff, -5 * dt, 5 * dt); car.w *= Math.max(0, 1 - 6 * dt);""")
rep("""  car.sv += (rand() < 0.5 ? -1 : 1) * imp * 0.004;""", """  car.w += (rand() < 0.5 ? -1 : 1) * imp * 0.006;""")

# ---- physics steps
rep("""  const n = Math.max(2, Math.ceil(dt * 120));
  for (let i = 0; i < n; i++) updateCar(dt / n);""", """  const n = Math.max(4, Math.ceil(dt * PH.hz));
  for (let i = 0; i < n; i++) updateCar(dt / n);""")

# ---- the feint needs real speed, not the old scripted 220
rep("""car.speed > 220 && rand() < 0.6) car.feint""", """car.speed > 170 && rand() < 0.6) car.feint""")

# ---- effects: smoke and marks come from how fast the rubber actually slides
a = src.index("function wheels() {")
b = src.index("// ---------------------------------------------------------------- camera & world management")
EFF = r"""function wheels() {
  const fx = Math.sin(car.a), fy = -Math.cos(car.a), rx = -fy, ry = fx;
  return [car.x - rx * 12 - fx * 18, car.y - ry * 12 - fy * 18, car.x + rx * 12 - fx * 18, car.y + ry * 12 - fy * 18];
}
function frontWheels() {
  const fx = Math.sin(car.a), fy = -Math.cos(car.a), rx = -fy, ry = fx;
  return [car.x - rx * 12 + fx * 18, car.y - ry * 12 + fy * 18, car.x + rx * 12 + fx * 18, car.y + ry * 12 + fy * 18];
}
function skid(x1, y1, x2, y2, amt, asphalt) {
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
  const W = wheels();
  // the rear tyres burn in proportion to how fast the rubber slides over the road (wheelspin + sideways)
  const burn = car.speed > 30 ? clamp((car.rearSlide - 45) / 240, 0, 1.4) : 0;
  if (burn > 0) {
    const amt = Math.min(1, burn);
    if (car.prevW) { skid(car.prevW[0], car.prevW[1], W[0], W[1], amt, car.onAsphalt); skid(car.prevW[2], car.prevW[3], W[2], W[3], amt, car.onAsphalt); }
    car.prevW = W;
    car.smokeAcc += dt * (24 + 70 * car.charge) * burn * (car.onAsphalt ? 1 : 0.35);
    while (car.smokeAcc >= 1) { car.smokeAcc -= 1; const k = rand() < 0.5 ? 0 : 2; emitSmoke(W[k], W[k + 1], car.charge); }
    if (car.charge > 0.42 && car.onAsphalt) {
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
    if (car.prevF) { skid(car.prevF[0], car.prevF[1], F[0], F[1], amt, car.onAsphalt); skid(car.prevF[2], car.prevF[3], F[2], F[3], amt, car.onAsphalt); }
    car.prevF = F;
  } else car.prevF = null;
  if (!car.onAsphalt && car.speed > 90) {
    car.dustAcc += dt * 24;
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

"""
src = src[:a] + EFF + src[b:]

# ---- tuning hooks
rep("""AI_K, AI, ASSIST, ORBIT, DRIFT, get view()""", """AI_K, AI, ASSIST, ORBIT, DRIFT, PH, PCTL, CTL, TGT, get view()""")

open(P, 'w').write(src)
print("ok", len(src))
