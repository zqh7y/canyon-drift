p = '/home/claude/drift/game/index.html'
s = open(p).read()
def sub(old, new, cnt=1):
    global s
    assert s.count(old) >= 1, ('missing', old[:100])
    s = s.replace(old, new, cnt)
# ---------------------------------------------------------------- new car model
a = s.index("function updateCar(dt) {")
b = s.index("// donut steering: circle a centre point")
s = s[:a] + r"""// Pro drift model: while drifting, the path follows the road exactly and the body hangs out at its own
// drift angle (35-60°, more in tight corners). The angle swings like a pendulum (weight transfer), so
// transitions flow from full lock one way to full lock the other. Letting go, it settles smoothly (never snaps to grip).
function holdCurve(ri, v, tv) {
  if (car.orbit) return car.orbit.dir * orbitYaw() / Math.max(v, 30);
  const P = road.pts, last = road.fin - 1, kr = P[Math.min(last, ri.i + ASSIST.kAhead)].ks || 0;
  if (Math.sign(kr) === car.dir && Math.abs(kr) > ASSIST.kMin) {
    const vv = Math.max(v, 60);
    const eth = wrapAngle(P[Math.min(last, ri.i + ASSIST.hAhead)].a - tv);
    const latT = clamp(AI.latOff || 0, -(ri.p.wl - 42), ri.p.wr - 42);
    const k = kr * ASSIST.ff + (eth * ASSIST.kh + (latT - ri.lat) * ASSIST.kl) / vv;
    return clamp(k * car.dir, ASSIST.wMin / vv, ASSIST.wMax / vv) * car.dir;
  }
  return car.dir * DRIFT.kFree;            // against the bend / on a straight: carve a steady arc
}
function updateCar(dt) {
  const ri = roadInfo(car.x, car.y, car.hint); car.hint = ri.i;
  car.onAsphalt = Math.abs(ri.lat) <= ri.p.hw + 4 || !!padAt(car.x, car.y, 0);
  const cruise = Math.min(cornerSpeed(ri.i), (car.onAsphalt ? CRUISE : CRUISE * 0.7) * (car.hold ? 0.92 : 1) * car.cruiseMul);
  car.holdT = car.hold ? Math.min(1, car.holdT + dt / 0.2) : Math.max(0, car.holdT - dt / DRIFT.release);
  let v = Math.hypot(car.vx, car.vy);
  if (v < cruise) v = Math.min(cruise, v + (car.hold ? 240 : 320) * dt);
  else v += (cruise - v) * Math.min(1, 2.5 * dt);
  let tv = v > 2 ? Math.atan2(car.vx, -car.vy) : car.a - car.slip;
  let wv, sT, wn;
  if (car.hold) {
    const k = holdCurve(ri, v, tv);
    wv = v * k;
    const mag = clamp(DRIFT.a0 + DRIFT.aK * Math.abs(k), DRIFT.aMin, DRIFT.aMax);
    sT = car.dir * mag * (car.feint > 0 ? -DRIFT.feint : 1);
    wn = DRIFT.swing;
  } else {
    wv = car.slip * DRIFT.carry * Math.min(1, v / 140);       // the car swings partly toward where it points
    sT = 0; wn = DRIFT.settle;
  }
  if (car.feint > 0) car.feint -= dt;
  car.sv += (wn * wn * (sT - car.slip) - 2 * DRIFT.damp * wn * car.sv) * dt;
  car.slip += car.sv * dt;
  tv += wv * dt;
  car.a = tv + car.slip; car.w = wv + car.sv;
  car.vx = Math.sin(tv) * v; car.vy = -Math.cos(tv) * v;
  car.x += car.vx * dt; car.y += car.vy * dt;
  collideCar(dt);
  car.speed = Math.hypot(car.vx, car.vy);
  if (car.speed > 2) car.slip = wrapAngle(car.a - Math.atan2(car.vx, -car.vy));   // walls knock the car around
}
""" + s[b:]
sub("  smokeAcc: 0, sparkAcc: 0, dustAcc: 0, grazeAcc: 0, cruiseMul: 1, orbit: null\n};", "  smokeAcc: 0, sparkAcc: 0, dustAcc: 0, grazeAcc: 0, cruiseMul: 1, orbit: null, sv: 0, feint: 0\n};")
sub("const DRIFT = { grip: 6, release: 0.38, straighten: 3.8, kh: 1.5, khMin: 1.2, khMax: 3.0, cornerK: 2.9, cornerMin: 230 };",
    "const DRIFT = { release: 0.38, a0: 0.42, aK: 130, aMin: 0.3, aMax: 1.05, swing: 7, settle: 4.5, damp: 0.72, carry: 1.5, kFree: 1 / 250, feint: 0.35, cornerK: 2.9, cornerMin: 230 };")
sub("const ASSIST = { kAhead: 8, hAhead: 4, ff: 1.05, kh: 2.2, kl: 0.006, kMin: 0.0007, wMin: 0.3, wMax: 3.4 };",
    "const ASSIST = { kAhead: 8, hAhead: 4, ff: 1.0, kh: 3.0, kl: 0.008, kMin: 0.0007, wMin: 0.3, wMax: 3.4 };")
sub("  car.w += (rand() < 0.5 ? -1 : 1) * imp * 0.0025;", "  car.sv += (rand() < 0.5 ? -1 : 1) * imp * 0.004;")
# ---------------------------------------------------------------- thicker smoke as the drift builds
sub("    car.smokeAcc += dt * (20 + 55 * car.charge) * (car.onAsphalt ? 1 : 0.35);", "    car.smokeAcc += dt * (26 + 70 * car.charge) * (car.onAsphalt ? 1 : 0.35);")
sub("    r: 5 + rand() * 3 + c * 5, gr: 15 + rand() * 10 + c * 24,", "    r: 6 + rand() * 4 + c * 7, gr: 18 + rand() * 12 + c * 30,")
# ---------------------------------------------------------------- AI: linked drifts, feint entries, outside line
sub("""    if (Math.abs(e) > AI_K.eOn * (against ? AI_K.againstK : 1) || early) { car.hold = true; car.dir = e > 0 ? 1 : -1; AI.t = 0; STATS.presses++; }""",
    """    if (Math.abs(e) > AI_K.eOn * (against ? AI_K.againstK : 1) || early) {
      car.hold = true; car.dir = e > 0 ? 1 : -1; AI.t = 0; STATS.presses++;
      // straight into a proper corner: flick the tail the other way first (feint), then swing in
      if (Math.abs(car.slip) < 0.2 && Math.abs(kF) > AI_K.kFeint && car.speed > 220) car.feint = AI_K.feintT;
    }""")
sub("""    const bendOn = Math.sign(kN) === car.dir && Math.abs(kN) > (AI.inBend ? AI_K.kStay : AI_K.kBend);
    AI.inBend = bendOn;""", """    const bendOn = Math.sign(kN) === car.dir && Math.abs(kN) > (AI.inBend ? AI_K.kStay : AI_K.kBend);
    AI.inBend = bendOn;
    AI.latOff = bendOn ? -car.dir * AI_K.outside : 0;                 // run the outside line, tail near the wall
    // linked drifts: the next bend goes the other way -> swing straight across (no straightening)
    if (!bendOn && AI.t > AI_K.minHold && Math.sign(kF) === -car.dir && Math.abs(kF) > AI_K.kLink) {
      car.dir = -car.dir; AI.t = 0; AI.inBend = false; AI.latOff = 0; STATS.presses++; STATS.links = (STATS.links || 0) + 1;
      return;
    }""")
sub("    if (letGo) { car.hold = false; AI.t = 0; AI.inBend = false; }", "    if (letGo) { car.hold = false; AI.t = 0; AI.inBend = false; AI.latOff = 0; }")
sub("  if (!AI.on || TEST.noAI || userHolding()) { AI.t = 0; if (AI.pad) endDonut(); return; }", "  if (!AI.on || TEST.noAI || userHolding()) { AI.t = 0; AI.latOff = 0; if (AI.pad) endDonut(); return; }")
sub("const AI_K = { look: 0.8,", "const AI_K = { kFeint: 0.0024, feintT: 0.13, outside: 22, kLink: 0.0012, look: 0.8,")
sub("eOff: 0.035, againstK: 2.0 };", "eOff: 0.035, againstK: 2.0 };\nAI_K.carry = 0.48;")
open(p, 'w').write(s)
print('ok')
