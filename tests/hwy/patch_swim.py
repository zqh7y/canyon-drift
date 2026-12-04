# the highway's traffic, steadier; the driver picking lanes to swim through it
p = '/home/claude/drift/game/index.html'
s = open(p).read()
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, (old[:90], n)
    s = s.replace(old, new)

# ---- traffic: knocked on the highway, it eases off (not stops dead in the lane, piling the rest up behind), gathers
# itself sooner; it sees a car coming over into its lane, not only one already in it; it moves over only when you're
# not coming up that lane fast
rep("""    if (tc.hitT > 0) { tc.hitT -= dt; acc = Math.min(acc, -TRAF.hard); }      // knocked: stand on the brakes""",
    """    if (tc.hitT > 0) { tc.hitT -= dt; acc = Math.min(acc, tc.hwy ? (tc.v > tc.cruise * 0.65 ? -TRAF.hard * 0.4 : 0) : -TRAF.hard); }   // knocked: on the brakes (on the highway: easing off)""")
rep("""    tc.yawV *= Math.exp(-3 * dt);""", """    tc.yawV *= Math.exp(-(tc.hwy ? 6 : 3) * dt);""")
rep("""    const kk = Math.exp(-4 * dt); tc.sx *= kk; tc.sy *= kk;""", """    const kk = Math.exp(-(tc.hwy ? 7 : 4) * dt); tc.sx *= kk; tc.sy *= kk;""")
rep("""        const w = (o.W + tc.W) / 2 + 3, now = Math.abs(o.lat - tc.lat) <= w;""",
    """        const w = (o.W + tc.W) / 2 + 3, now = Math.abs(o.lat - tc.lat) <= w || (tc.hwy && o.hwy && Math.abs((o.latT === undefined ? o.lat : o.latT) - tc.lat) <= w);""")
rep("""          let ok = to >= 0 && to < HWY.n && hwyAt(tc.s + 700) > 0.97 && !(rel > -260 && rel < 300 && Math.abs(ps.lat - lat1) < 60);
          if (ok) for (const o of TRAF.cars) if (o !== tc && o.live && Math.abs((o.latT === undefined ? o.lat : o.latT) - lat1) < 34 && o.s - tc.s > -170 && o.s - tc.s < 230) { ok = false; break; }""",
"""          const back = 180 + Math.max(0, ps.vs - tc.v) * 2.4, mine = Math.min(Math.abs(ps.lat - lat1), Math.abs((AI.swimGoal === undefined ? ps.lat : AI.swimGoal) - lat1));
          let ok = to >= 0 && to < HWY.n && hwyAt(tc.s + 700) > 0.97 && !(rel > -back && rel < 300 && mine < 70);
          if (ok) for (const o of TRAF.cars) if (o !== tc && o.live && Math.abs((o.latT === undefined ? o.lat : o.latT) - lat1) < 34 && o.s - tc.s > -(170 + Math.max(0, o.v - tc.v) * 2.5) && o.s - tc.s < 230) { ok = false; break; }""")

# ---- the lane planner
rep("""function trafficPlan(auto) {""",
"""// swimming: which of the four lanes to be in. Each lane: how long till it would run up behind the next car in it (at
// the speed it's doing, against theirs; a car moving into the lane counts in it); a lane with a car beside it right
// now can't be got into (nor past). It goes for the best it can reach, a lane over costing a little, and sticks with
// the one it picked unless another is clearly better. look: as far ahead as it looks (s); near / keep: what a lane
// over costs, and what staying is worth; margin: room it wants nose to tail; end: near the bridge's end, only the
// middle two (the road narrows in the tunnel)
const SWP = { look: 3.2, near: 0.32, keep: 0.5, margin: 16, end: 900 };
const SWT = [0, 0, 0, 0], SWB = [false, false, false, false];
function swimLanes(ps, hp) {
  const n = HWY.n, vs = Math.max(ps.vs, 1);
  for (let k = 0; k < n; k++) { SWT[k] = SWP.look; SWB[k] = false; }
  for (const tc of TRAF.cars) {
    if (!tc.live || !tc.hwy) continue;
    const ds = tc.s - ps.s;
    if (ds < -200 || ds > vs * SWP.look + 300) continue;
    const l2 = tc.latT === undefined ? tc.lat : tc.latT, half = (tc.L + CAR_L) / 2 + SWP.margin, wd = tc.W / 2 + hp + 2;
    for (let k = 0; k < n; k++) {
      const lk = hwyLane(k);
      if (Math.abs(tc.lat - lk) > wd && Math.abs(l2 - lk) > wd) continue;
      if (ds > -half && ds < half + Math.max(0, vs - tc.v) * 0.35) SWB[k] = true;          // beside it (or about to be): not that lane now
      if (ds > 0) { const vc = vs - tc.v, t = vc > 5 ? (ds - half) / vc : SWP.look; if (t < SWT[k]) SWT[k] = Math.max(0, t); }
    }
  }
}
function swimPlan(ps) {
  const n = HWY.n, cur = clamp(Math.round((ps.lat + HWY.hw) / HWY.lane - 0.5), 0, n - 1);
  swimLanes(ps, halfAcross(Math.max(ps.ang, 0.3)));
  const endSoon = hwyAt(ps.s + SWP.end) < 0.5, keep = AI.swimLane === undefined ? cur : AI.swimLane;
  let best = keep, bestV = -1e9;
  for (let k = 0; k < n; k++) {
    if (endSoon && (k === 0 || k === n - 1)) continue;
    let ok = true;
    for (let j = Math.min(cur, k); j <= Math.max(cur, k); j++) if (j !== cur && SWB[j]) { ok = false; break; }
    if (!ok) continue;
    const v = SWT[k] - SWP.near * Math.abs(k - cur) + (k === keep ? SWP.keep : 0);
    if (v > bestV) { bestV = v; best = k; }
  }
  AI.swimLane = best; AI.swimGoal = hwyLane(best);
}
function trafficPlan(auto) {""")
rep("""  const ps = playerRoad(), haP = halfAlong(ps.ang), enc = [], hwyNow = roadAt(ps.s).hwy > 0.5;""",
    """  const ps = playerRoad(), haP = halfAlong(ps.ang), enc = [], hwyNow = roadAt(ps.s).hwy > 0.5;
  if (hwyNow) swimPlan(ps); else AI.swimLane = AI.swimGoal = undefined;""")
rep("""  const goal = AI.latT ? AI.latT : (AI.latOff || 0), lat = ps.lat;""",
    """  const goal = hwyNow && AI.swimGoal !== undefined && !AI.pad ? AI.swimGoal : AI.latT ? AI.latT : (AI.latOff || 0), lat = ps.lat, wGoal = hwyNow ? 1.3 : 0.4;""")
rep("""      let c = Math.abs(cl - lat) + 0.4 * Math.abs(cg - goal) - 0.5 * Math.min(g[1] - g[0], 40);""",
    """      let c = Math.abs(cl - lat) + wGoal * Math.abs(cg - goal) - 0.5 * Math.min(g[1] - g[0], 40);""")
# the swim: its centre the lane picked (kept inside the gap the traffic leaves, if a car's right there)
rep("""    let c = AI.swimC === undefined || !AI.straight ? ri.lat : AI.swimC, A = SWIM.A;
    if (DODGE.on && DODGE.hi - DODGE.lo < 1e6) {
      const lo = DODGE.lo, hi = DODGE.hi; A = clamp((hi - lo) / 2 - SWIM.edge, SWIM.aMin, SWIM.A);
      c = hi - lo > 2 * A ? clamp(c, lo + A, hi - A) : (lo + hi) / 2;
    } else c += (clamp(c, -HWY.hw + 40, HWY.hw - 40) - c) * Math.min(1, dt * 0.8);""",
"""    let c = AI.swimGoal === undefined ? (AI.swimC === undefined || !AI.straight ? ri.lat : AI.swimC) : AI.swimGoal, A = SWIM.A;
    if (DODGE.on && DODGE.hi - DODGE.lo < 1e6) {
      const lo = DODGE.lo, hi = DODGE.hi; A = clamp((hi - lo) / 2 - SWIM.edge, SWIM.aMin, SWIM.A);
      c = hi - lo > 2 * A ? clamp(c, lo + A, hi - A) : (lo + hi) / 2;
    }""")
rep("""const SWIM = { ang: 0.95, A: 30, aM: 0.3, aMove: 0.6,""", """const SWIM = { ang: 0.95, A: 22, aM: 0.3, aMove: 0.6,""")
open(p, 'w').write(s)
print('swim ok')
