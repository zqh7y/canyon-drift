#!/usr/bin/env python3
# Always drifting, take 2. Bends stay exactly as they were (brake first, throw it in, link, carry: the clean,
# tested part). What changes is the straights: where it used to straighten up, it now does a manji, a slalom
# drift down the straight (it really curves the way it slides and swings the tail across each time it has
# drifted over to one side), and it lets go in time for the next bend so that bend is thrown in properly.
# Not in parking lots, not right after a donut, not near traffic (there it holds the old, calmer line).
import sys
P = sys.argv[1]
s = open(P).read()
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt: sys.exit(f"expected {cnt}, found {n}: {old[:90]!r}")
    s = s.replace(old, new)
rep("""const ASSIST = { kAhead: 8,""", """// always drifting: on a straight it does a manji (slalom drift). kM: how hard it curves the way it slides;
// side: how far across it lets itself drift before swinging the tail over; look: how far ahead (s) the road must
// be straight for it to start one (it lets go of it once a bend is nearer than that)
const ALWAYS = { on: true, minV: 150, kM: 0.002, side: 16, minT: 0.3, look: 1.9 };
const ASSIST = { kAhead: 8,""")
# where is a real straight (no bend for `look` seconds)?
rep("""  if (!car.hold) {
    if (AI.t < AI_K.gap) return;""", """  const kLong = avgK(i + 2, i + Math.round(step * ALWAYS.look)), kMax = Math.max(Math.abs(kNow), Math.abs(kNext), Math.abs(kFar), Math.abs(kLong) * 1.5);
  const manjiOK = ALWAYS.on && kMax < AI_K.kStay && car.speed > ALWAYS.minV && calm < 0.5 && !DODGE.on && !AI.pad && !(AI.exitT > 0) && !(AI.postT > 0) && !padAt(car.x, car.y, 80);
  if (car.hold && AI.straight) {
    // a manji down the straight: swing the tail across each time it has drifted over to one side; let go when a
    // bend is coming (it's thrown in properly from a straight line) or it's no place for it
    if (!manjiOK) { car.hold = false; AI.straight = false; AI.t = 0; return; }
    if (ri.lat * car.dir > ALWAYS.side && AI.t > ALWAYS.minT) { car.dir = -car.dir; AI.t = 0; STATS.presses++; newStyle(); }
    return;
  }
  if (!car.hold) {
    if (AI.t < AI_K.gap) return;
    if (manjiOK) {                                         // a real straight: kick the tail out, start the slalom
      car.hold = true; AI.straight = true; car.dir = ri.lat > 0 ? 1 : -1; AI.t = 0; STATS.presses++; newStyle();
      return;
    }""")
rep("""  car.hold = false; AI.t = 0;                                                            // a real straight: settle""",
    """  if (manjiOK) { AI.straight = true; car.dir = ri.lat > 0 ? 1 : -1; AI.t = 0; return; }   // a real straight: on into a manji
  car.hold = false; AI.t = 0;                                                            // a real straight: settle""")
# the yaw the car aims for in a manji: curve the way it slides
rep("""  else if (auto || (car.hold && holdFollows(ri))) thd = pathRate(ri, v, th);""",
    """  else if (auto && car.hold && AI.straight) thd = car.dir * Math.max(v, 60) * ALWAYS.kM;   // a manji: curve the way it slides
  else if (auto || (car.hold && holdFollows(ri))) thd = pathRate(ri, v, th);""")
rep("""AI_K, AI, ASSIST, ORBIT, DRIFT, PH, PCTL, CTL, TGT, TRAF, DODGE, AVOID, SCORE,""", """AI_K, AI, ASSIST, ALWAYS, ORBIT, DRIFT, PH, PCTL, CTL, TGT, TRAF, DODGE, AVOID, SCORE,""")
open(P, 'w').write(s); print('ok', len(s))
