# police, round 2: wanted stars (top right), rarer cameras, speed traps in some lots, tougher to shake off, and the
# patrol cars arrive from somewhere (a lot ahead, head-on from up the road, or from out of view behind)
import sys
p = sys.argv[1]; s = open(p).read()
def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count: sys.exit(f'pattern found {n}x (want {count}): {old[:90]!r}')
    s = s.replace(old, new)
a = s.index('// ---------------------------------------------------------------- police')
b = s.index('// the stretches of these runs that are dirt road')
block = open('/home/claude/drift/tools/police2_block.js').read()
block += """function copClear() { for (const c of COP.cars) copRelease(c); COP.cars.length = 0; COP.chase = false; COP.stars = 0; COP.pullT = 0; COP.bust = COP.esc = 0; }

"""
s = s[:a] + block + s[b:]
rep("      if (!tc.touch) { onCarHit(cx, cy, -vn, nx, ny); if (tc.cop && COP.chase) COP.meter -= 0.3; }   // hitting the police: they have you",
    "      if (!tc.touch) { onCarHit(cx, cy, -vn, nx, ny); if (tc.cop) copHit(); }   // hitting the police: more wanted, and nearer busted")
rep("      if (!pd.aiWant || trafficInLot(pd) || COP.chase) { pd.aiDone = true; continue; }   // (no donuts with the police behind)",
    "      if (!pd.aiWant || trafficInLot(pd) || COP.chase || COP.cars.some(c => c.pad === pd)) { pd.aiDone = true; continue; }   // (no donuts with the police about)")
rep("  car.hold = false; car.orbit = null; POPS.length = 0; COP.cars.length = 0; COP.chase = false; COP.pullT = 0;",
    "  car.hold = false; car.orbit = null; POPS.length = 0; copClear();")
# your AI steers round the police cars it meets (head-on ones, ones pulling out) as it does round the traffic
rep("  if (!auto || !TRAF.cars.length) { AI.calmT = 0; return; }", "  if (!auto || (!TRAF.cars.length && !COP.cars.length)) { AI.calmT = 0; return; }")
rep("""  for (const tc of TRAF.cars) {
    if (!tc.live) continue;
    if (tc.s - ps.s > AVOID.range) continue;""", """  for (const tc of COP.cars.length ? TRAF.cars.concat(COP.cars) : TRAF.cars) {
    if (!tc.live) continue;
    if (tc.s - ps.s > AVOID.range) continue;""")
open(p, 'w').write(s); print('ok')
