p = '/home/claude/drift/game/index.html'
s = open(p).read()
def sub(old, new, cnt=1):
    global s
    assert s.count(old) >= 1, ('missing', old[:100])
    s = s.replace(old, new, cnt)
# ---- the autopilot's path: always on its chosen line (pro line), style decided separately
sub("function holdCurve(ri, v, tv) {", """const aiDriving = () => AI.on && !TEST.noAI && !userHolding();
function followCurve(ri, v, tv) {
  const P = road.pts, last = road.fin - 1, vv = Math.max(v, 60);
  const kr = P[Math.min(last, ri.i + 5)].ks || 0;
  const eth = wrapAngle(P[Math.min(last, ri.i + 3)].a - tv);
  const goal = AI.latT ? AI.latT : (AI.latOff || 0);
  const latT = clamp(goal, -(ri.p.wl - 42), ri.p.wr - 42);
  return kr + (eth * ASSIST.kh + (latT - ri.lat) * ASSIST.kl) / vv;
}
function holdCurve(ri, v, tv) {""")
sub("""  let wv, sT, wn;
  if (car.hold) {
    const k = holdCurve(ri, v, tv);
    wv = v * k;
    const mag = clamp(DRIFT.a0 + DRIFT.aK * Math.abs(k), DRIFT.aMin, DRIFT.aMax);
    sT = car.dir * mag * (car.feint > 0 ? -DRIFT.feint : 1);
    wn = DRIFT.swing;
  } else {
    wv = car.slip * DRIFT.carry * Math.min(1, v / 140);       // the car swings partly toward where it points
    sT = 0; wn = DRIFT.settle;
  }""", """  const auto = aiDriving();
  let k = null;
  if (car.orbit && car.hold) k = car.orbit.dir * orbitYaw() / Math.max(v, 30);
  else if (auto) k = followCurve(ri, v, tv);
  else if (car.hold) k = holdCurve(ri, v, tv);
  const wv = k !== null ? v * k : car.slip * DRIFT.carry * Math.min(1, v / 140);   // let go: swings partly toward where it points
  let sT, wn;
  if (car.hold) {
    const kk = auto && !car.orbit ? (AI.kStyle || 0) : Math.abs(k || 0);
    const mag = clamp(DRIFT.a0 + DRIFT.aK * kk, DRIFT.aMin, DRIFT.aMax);
    sT = car.dir * mag * (car.feint > 0 ? -DRIFT.feint : 1);
    wn = DRIFT.swing;
  } else { sT = 0; wn = DRIFT.settle; }""")
# ---- autopilot style: drift into bends, link S-bends with a full swing, feint big entries, straighten on straights
a = s.index("  if (aiPad(dt, ri)) return;\n  const sp = Math.max(60, car.speed);")
b = s.index("\nconst ASSIST = {", a)
s = s[:a] + """  if (aiPad(dt, ri)) return;
  const sp = Math.max(60, car.speed), step = sp / DS;                 // road points per second
  const kNow = avgK(i + 2, i + Math.round(step * 0.3)), kNext = avgK(i + Math.round(step * 0.3), i + Math.round(step * 0.85));
  AI.kStyle = Math.max(Math.abs(kNow), Math.abs(kNext) * 0.6);
  // the line: outside of the bend (tail near the wall), sliding smoothly across between bends
  const kL = Math.abs(kNow) > AI_K.kStay ? kNow : kNext;
  const goal = Math.abs(kL) > AI_K.kStay ? -Math.sign(kL) * AI_K.outside : 0;
  AI.latOff = (AI.latOff || 0) + (goal - (AI.latOff || 0)) * (1 - Math.exp(-2.5 * dt));
  if (!car.hold) {
    if (AI.t < AI_K.gap) return;
    const kS = Math.abs(kNow) > AI_K.kStart ? kNow : (Math.abs(kNext) > AI_K.kStart ? kNext : 0);
    if (kS) {
      car.hold = true; car.dir = kS > 0 ? 1 : -1; AI.t = 0; STATS.presses++;
      // straight into a proper corner: flick the tail the other way first (feint), then swing in
      if (Math.abs(car.slip) < 0.2 && Math.abs(kS) > AI_K.kFeint && car.speed > 220) car.feint = AI_K.feintT;
    }
    return;
  }
  if (AI.t < AI_K.minHold) return;
  if (Math.sign(kNow) === car.dir && Math.abs(kNow) > AI_K.kStay) return;               // still in the bend
  if (Math.sign(kNext) === -car.dir && Math.abs(kNext) > AI_K.kLink) {                  // linked: swing across
    car.dir = -car.dir; AI.t = 0; STATS.presses++; STATS.links++;
    return;
  }
  if (Math.sign(kNext) === car.dir && Math.abs(kNext) > AI_K.kStay) return;             // the bend carries on
  car.hold = false; AI.t = 0;                                                            // a real straight: settle
}""" + s[b:]
sub("const AI_K = { kFeint: 0.0024, feintT: 0.13, outside: 22, kLink: 0.0012, look: 0.8,", "const AI_K = { kStart: 0.0014, kFeint: 0.0026, feintT: 0.13, outside: 22, kLink: 0.0012, look: 0.8,")
open(p, 'w').write(s)
print('ok')
