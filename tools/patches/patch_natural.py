p = '/home/claude/drift/game/index.html'
s = open(p).read()
def sub(old, new, cnt=1):
    global s
    assert s.count(old) >= 1, ('missing', old[:100])
    s = s.replace(old, new, cnt)
# speed scrubs with the drift angle (slower sideways, pulls out of the corner after)
sub("  const cruise = Math.min(cornerSpeed(ri.i), (car.onAsphalt ? CRUISE : CRUISE * 0.7) * (car.hold ? 0.92 : 1) * car.cruiseMul);\n  car.holdT",
    "  const cruise = Math.min(cornerSpeed(ri.i), (car.onAsphalt ? CRUISE : CRUISE * 0.7) * (car.hold ? 0.95 : 1) * car.cruiseMul) * (1 - DRIFT.scrub * Math.abs(Math.sin(car.slip)));\n  car.holdT")
# path reacts to the body: a feint really moves the car, and the swing of the tail tugs the line
sub("""  const wv = k !== null ? v * k : car.slip * DRIFT.carry * Math.min(1, v / 140);   // let go: swings partly toward where it points""",
    """  if (k !== null && car.feint > 0 && !car.orbit) k -= car.dir * DRIFT.feintK;          // a feint really steps the car out first
  const wv = (k !== null ? v * k : car.slip * DRIFT.carry * Math.min(1, v / 140)) + DRIFT.couple * car.sv;""")
# autopilot angle: from the bend itself (small on easy bends, big in hairpins), per-drift style + small corrections
sub("""    const kk = auto && !car.orbit ? (AI.kStyle || 0) : Math.abs(k || 0);
    const mag = clamp(DRIFT.a0 + DRIFT.aK * kk, DRIFT.aMin, DRIFT.aMax);""",
    """    let mag;
    if (auto && !car.orbit) {
      const t = T + (AI.ph || 0);
      mag = clamp(0.18 + 175 * (AI.kStyle || 0), 0.1, DRIFT.aMax) * (AI.styleAng || 1) * (1 + 0.07 * Math.sin(t * 7.3) + 0.05 * Math.sin(t * 3.1 + 1.7));
    } else mag = clamp(DRIFT.a0 + DRIFT.aK * Math.abs(k || 0), DRIFT.aMin, DRIFT.aMax);""")
sub("const DRIFT = { release: 0.38,", "const DRIFT = { scrub: 0.2, couple: 0.12, feintK: 0.0022, release: 0.38,")
# autopilot line: wider when the angle is bigger, never exactly the same twice
sub("""  const goal = Math.abs(kL) > AI_K.kStay ? -Math.sign(kL) * AI_K.outside : 0;""",
    """  const wob = Math.sin(T * 0.7 + (AI.ph || 0)) * 6;
  const goal = Math.abs(kL) > AI_K.kStay ? -Math.sign(kL) * ((AI.styleLine || AI_K.outside) + Math.abs(car.slip) * 18) + wob : wob;""")
# every drift gets its own style (angle, line, feint or not)
sub("""      car.hold = true; car.dir = kS > 0 ? 1 : -1; AI.t = 0; STATS.presses++;
      // straight into a proper corner: flick the tail the other way first (feint), then swing in
      if (Math.abs(car.slip) < 0.2 && Math.abs(kS) > AI_K.kFeint && car.speed > 220) car.feint = AI_K.feintT;""",
    """      car.hold = true; car.dir = kS > 0 ? 1 : -1; AI.t = 0; STATS.presses++;
      newStyle();
      // straight into a proper corner: sometimes flick the tail the other way first (feint), then swing in
      if (Math.abs(car.slip) < 0.2 && Math.abs(kS) > AI_K.kFeint && car.speed > 220 && rand() < 0.6) car.feint = AI_K.feintT * (0.7 + rand() * 0.6);""")
sub("""    car.dir = -car.dir; AI.t = 0; STATS.presses++; STATS.links++;
    return;""", """    car.dir = -car.dir; AI.t = 0; STATS.presses++; STATS.links++; newStyle();
    return;""")
sub("function aiDrive(dt) {", """function newStyle() {
  AI.styleAng = 0.86 + rand() * 0.28;
  AI.styleLine = 12 + rand() * 18;
  AI.ph = rand() * 100;
}
function aiDrive(dt) {""")
open(p, 'w').write(s)
print('ok')
