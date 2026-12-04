#!/usr/bin/env python3
# AI LAB, take 8: the learned brain is a road racer. In your game it also hands back to the PRO's manners in and
# around the parking lots (going in, donuts, coming out), which the lab doesn't race, and settles back gently.
import sys
P = sys.argv[1]
s = open(P).read()
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt: sys.exit(f"expected {cnt}, found {n}: {old[:90]!r}")
    s = s.replace(old, new)
rep("""// your car with a learned brain: near traffic it hands back to the PRO's manners, all 14 instincts
function labBlend(dt) {
  let near = false;
  if (!TEST.noTraffic && TRAF.cars.length) {
    const ps = playerRoad();
    for (const tc of TRAF.cars) if (tc.live && tc.s - ps.s > -250 && tc.s - ps.s < 1800) { near = true; break; }
  }
  LAB.calm = (LAB.calm || 0) + ((near ? 1 : 0) - (LAB.calm || 0)) * (1 - Math.exp(-4 * dt));""",
"""// your car with a learned brain: it learned to race the road, so near traffic and in and around the parking
// lots (going in, donuts, coming out) it hands back to the PRO's manners, all 14 instincts, and takes over
// again gently once it is back on the open road
function labBlend(dt) {
  let near = !!AI.pad || AI.exitT > 0 || !!car.orbit || !!padAt(car.x, car.y, 60);
  if (!near && !TEST.noTraffic && TRAF.cars.length) {
    const ps = playerRoad();
    for (const tc of TRAF.cars) if (tc.live && tc.s - ps.s > -250 && tc.s - ps.s < 1800) { near = true; break; }
  }
  LAB.calm = (LAB.calm || 0) + ((near ? 1 : 0) - (LAB.calm || 0)) * (1 - Math.exp(-(near ? 6 : 1.2) * dt));""")
open(P, 'w').write(s); print('ok', len(s))
