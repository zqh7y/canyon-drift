#!/usr/bin/env python3
# Always drifting: the AI never straightens up on the open road. Between bends it keeps the slide going and on a
# real straight it swings it side to side (a "manji": tail one way, then the other, all the way down), and when
# it isn't sliding at all (say, after a lot) it kicks it out straight away. It only straightens up when it must:
# too slow to slide, coming out of a donut, or having to stop for a car. Near traffic it holds one steady slide
# (no swinging across the lane), with the smaller angle it already uses there.
import sys
P = sys.argv[1]
s = open(P).read()
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt: sys.exit(f"expected {cnt}, found {n}: {old[:90]!r}")
    s = s.replace(old, new)
rep("""const ASSIST = { kAhead: 8,""", """const ALWAYS = { on: true, minV: 105, swing: [0.8, 1.25] };   // always sideways: how fast it has to be going, how often it swings on a straight
const ASSIST = { kAhead: 8,""")
rep("""    if (kS && car.speed < TGT.v + PCTL.brakeFirst) {          // brake in a straight line first, then throw it in
      car.hold = true; car.dir = kS > 0 ? 1 : -1; AI.t = 0; STATS.presses++;
      newStyle();
      // straight into a proper corner: sometimes flick the tail the other way first (feint), then swing in
      if (Math.abs(car.slip) < 0.2 && Math.abs(kS) > AI_K.kFeint && car.speed > 170 && !DODGE.on && arand() < 0.6) car.feint = AI_K.feintT * (0.7 + arand() * 0.6);
    }
    return;
  }""", """    if (kS && car.speed < TGT.v + PCTL.brakeFirst) {          // brake in a straight line first, then throw it in
      car.hold = true; car.dir = kS > 0 ? 1 : -1; AI.t = 0; STATS.presses++;
      newStyle();
      // straight into a proper corner: sometimes flick the tail the other way first (feint), then swing in
      if (Math.abs(car.slip) < 0.2 && Math.abs(kS) > AI_K.kFeint && car.speed > 170 && !DODGE.on && arand() < 0.6) car.feint = AI_K.feintT * (0.7 + arand() * 0.6);
    } else if (ALWAYS.on && car.speed > ALWAYS.minV && AI.exitT <= 0 && !(AI.postT > 0) && !(DODGE.on && DODGE.vCap < 60)) {
      // always sideways: no bend to throw it into, so kick it out on the straight (the way the next bend goes)
      car.hold = true; car.dir = Math.abs(kFar) > AI_K.kStay ? Math.sign(kFar) : -(AI.lastDir || 1); AI.t = 0; STATS.presses++;
      AI.swingT = ALWAYS.swing[0] + arand() * (ALWAYS.swing[1] - ALWAYS.swing[0]);
      newStyle();
    }
    return;
  }
  AI.lastDir = car.dir;""")
rep("""  if (calm < 0.5 && Math.abs(kFar) > AI_K.kCarry && !(DODGE.on && DODGE.tIn < 2.2)) return;
  car.hold = false; AI.t = 0;                                                            // a real straight: settle""",
    """  if (calm < 0.5 && Math.abs(kFar) > AI_K.kCarry && !(DODGE.on && DODGE.tIn < 2.2)) return;
  if (ALWAYS.on && car.speed > ALWAYS.minV - 15) {
    // a real straight, and it never straightens up: swing the tail side to side all the way down it (near
    // traffic, one steady slide instead of swinging across the lane)
    if (calm < 0.5 && !DODGE.on && AI.t > (AI.swingT || 1)) {
      car.dir = -car.dir; AI.t = 0; STATS.presses++; newStyle();
      AI.swingT = ALWAYS.swing[0] + arand() * (ALWAYS.swing[1] - ALWAYS.swing[0]);
    }
    return;
  }
  car.hold = false; AI.t = 0;                                                            // a real straight: settle""")
rep("""AI_K, AI, ASSIST, ORBIT, DRIFT, PH, PCTL, CTL, TGT, TRAF, DODGE, AVOID, SCORE,""", """AI_K, AI, ASSIST, ALWAYS, ORBIT, DRIFT, PH, PCTL, CTL, TGT, TRAF, DODGE, AVOID, SCORE,""")
open(P, 'w').write(s); print('ok', len(s))
