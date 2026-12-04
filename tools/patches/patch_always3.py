import sys, re
p = sys.argv[1]
s = open(p).read()
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, (n, old[:80])
    s = s.replace(old, new)

# 1. constants
i0 = s.index('// always drifting: on a straight it does a manji')
i1 = s.index('const ASSIST = {')
s = s[:i0] + '''// always drifting: a straight is no reason to straighten up. The slide carries on down it as a manji: the path
// curves gently the way the tail hangs out, and the tail swings over each time the car would otherwise run out past
// the line's edge. aM: the pull of that curve (share of the grip); A: how far across it swings (px each side);
// lead: the swing's delay (s); look: how far ahead (s) the road must be straight to start one; minV: no slower
const ALWAYS = { on: true, minV: 140, aM: 0.45, A: 30, inset: 22, lead: 0.15, minT: 0.35, look: 1.1, kPeak: 0.0009, ang: 1 };
''' + s[i1:]

# 2. planner: the manji's own path
rep("else if (auto && car.hold && AI.straight) thd = car.dir * Math.max(v, 60) * ALWAYS.kM;   // a manji: curve the way it slides",
    "else if (auto && car.hold && AI.straight) thd = manjiRate(ri, v, th);   // a manji: curve the way the tail hangs out")
rep("// holding: does the road bend the way the drift goes (then the assist follows it)?",
"""// a manji down a straight: the path curves the way the tail hangs out (car.dir) with the same gentle pull at any
// speed; sliding toward the wall on the far side faster than that pull can stop it short of it: pull harder
function manjiRate(ri, v, th) {
  const vv = Math.max(v, 60), he = wrapAngle(th - ri.p.a), latV = vv * Math.sin(he);
  if (Math.abs(he) > 1) return pathRate(ri, v, th);
  let a = ALWAYS.aM * PH.g * PH.mu;
  if (latV * car.dir < 0) {
    const room = (latV > 0 ? ri.p.wr - ri.lat : ri.p.wl + ri.lat) - CAR_R - PCTL.margin - 6;
    a = Math.max(a, latV * latV / (2 * Math.max(room, 4)));
  }
  return clamp(vv * (ri.p.ks || 0) + car.dir * a / (vv * Math.max(0.3, Math.cos(he))), -PCTL.maxRate, PCTL.maxRate);
}
// how far across a manji may swing here: the narrowest road just ahead, less the car and a margin
function manjiAmp(ri, i, step) {
  const P = road.pts, last = road.fin - 1;
  let w = Math.min(ri.p.wl, ri.p.wr);
  for (let j = i + 1, e = Math.min(last, i + Math.round(step * 0.6)); j <= e; j++) w = Math.min(w, P[j].wl, P[j].wr);
  return clamp(w - CAR_R - PCTL.margin - ALWAYS.inset, 6, ALWAYS.A);
}
// the sharpest point of the road between two points
function kPeak(i0, i1) {
  const P = road.pts, last = road.fin - 1;
  let m = 0;
  for (let j = Math.max(0, i0); j <= Math.min(last, i1); j++) { const k = Math.abs(P[j].ks || 0); if (k > m) m = k; }
  return m;
}
// holding: does the road bend the way the drift goes (then the assist follows it)?""")

# 3. slip: the manji's angle
rep("  } else mag = clamp(SAFE.a0 + SAFE.aK * Math.abs(road.pts[Math.min(road.fin - 1, ri.i + ASSIST.kAhead)].ks || 0), SAFE.aMin, SAFE.aMax);",
    "    if (AI.straight) mag *= ALWAYS.ang;\n  } else mag = clamp(SAFE.a0 + SAFE.aK * Math.abs(road.pts[Math.min(road.fin - 1, ri.i + ASSIST.kAhead)].ks || 0), SAFE.aMin, SAFE.aMax);")
rep(" * (ALWAYS.on && car.hold ? ALWAYS.dec : 1);", ";")

# 4. the decisions
a0 = s.index("  const kLong = avgK(i + 2, i + Math.round(step * ALWAYS.look)), kMax")
a1 = s.index("    const kS = Math.abs(kNow) > kStartE ? kNow")
s = s[:a0] + """  // always drifting: on a straight with nothing in the way the slide carries on as a manji, and hands over to the bend
  // when one comes (linked if it turns the other way)
  const kSoon = Math.max(Math.abs(kNow), Math.abs(kNext)), kLong = kPeak(i + 2, i + Math.round(step * ALWAYS.look));
  const open = ALWAYS.on && car.speed > ALWAYS.minV && calm < 0.5 && !DODGE.on && !AI.pad && !(AI.exitT > 0) && !(AI.postT > 0) && !padAt(car.x, car.y, 80);
  const manjiGo = open && kSoon < AI_K.kStay && kLong < ALWAYS.kPeak;          // a straight long enough for a swing or two
  if (car.hold && AI.straight) {
    if (!open || kSoon >= AI_K.kStay) { AI.straight = false; return; }          // a bend, traffic, a lot: back to the usual
    // swing the tail over once the car, curving the way it slides, would run past the edge of the swing before it stopped
    const A = manjiAmp(ri, i, step), a = ALWAYS.aM * PH.g * PH.mu, x = ri.lat * car.dir, xd = TGT.latV * car.dir;
    if (xd > 0 && AI.t > ALWAYS.minT && x + xd * ALWAYS.lead + xd * xd / (2 * a) > A) { car.dir = -car.dir; AI.t = 0; STATS.presses++; newStyle(); }
    return;
  }
  if (!car.hold) {
    AI.straight = false;
    if (AI.t < AI_K.gap) return;
    if (manjiGo) {                                         // a real straight: kick the tail out, start the manji
      car.hold = true; AI.straight = true; car.dir = (ri.lat + TGT.latV * 0.4) > 0 ? -1 : 1; AI.t = 0; STATS.presses++; newStyle();
      return;
    }
""" + s[a1:]
rep("  if (calm < 0.5 && Math.abs(kFar) > AI_K.kCarry && !(DODGE.on && DODGE.tIn < 2.2)) return;\n  if (manjiOK) { AI.straight = true; car.dir = ri.lat > 0 ? 1 : -1; AI.t = 0; return; }   // a real straight: on into a manji",
    "  if (manjiGo) { AI.straight = true; AI.t = 0; return; }                               // a real straight: on into a manji\n  if (calm < 0.5 && Math.abs(kFar) > AI_K.kCarry && !(DODGE.on && DODGE.tIn < 2.2)) return;\n  if (open && kSoon < AI_K.kStay) return;                                                 // a bend not far off: keep the slide till it's here")
open(p, 'w').write(s)
print('ok')
