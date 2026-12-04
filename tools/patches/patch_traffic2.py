#!/usr/bin/env python3
# Traffic, second pass: two-lane passing rules for the self-driving (oncoming cars are passed on their inside,
# cars going the same way on their left, never squeeze between both), overtakes only with no car coming,
# lots with parked cars get no donuts, cars wait for donuts, cars that are stuck behind you go round you.
import sys
P = sys.argv[1]
s = open(P).read()

def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt:
        sys.exit(f"expected {cnt}, found {n}: {old[:90]!r}")
    s = s.replace(old, new)

rep("""  park: 0.4, stay: [5, 14], delay: [1.5, 6], ahead: 1100, cars: [] };""",
    """  park: 0.4, stay: [5, 14], delay: [3, 9], ahead: 1700, cars: [] };""")
# parking spaces at the far end of the lot, well away from the donut circle
rep("""  if (!pd.spots) pd.spots = [[32, 1], [92, 1], [32, -1], [92, -1]].map(([u, side]) => ({ u, side, car: null }));""",
    """  if (!pd.spots) pd.spots = [[100, 1], [152, 1], [100, -1], [152, -1]].map(([u, side]) => ({ u, side, car: null }));""")
rep("""      const ss = pd.s + sp.u, lat = sp.side * (pd.hw - 22), r = roadAt(ss);""",
    """      const ss = pd.s + sp.u, lat = sp.side * (pd.hw - 28), r = roadAt(ss);""")
rep("""      if (d < 190) latT = tc.spot.side * (tc.pad.hw - 22);""", """      if (d < 190) latT = tc.spot.side * (tc.pad.hw - 28);""")
rep("""function trafficInLot(pd) {         // a car moving about in this lot (parked ones sit clear of the donuts)
  for (const tc of TRAF.cars) if (tc.live && tc.state !== 'parked' && Math.abs(tc.s - pd.s) < pd.hl + 30) return true;
  return false;
}""", """function trafficInLot(pd) {         // a car moving about in this lot, or parked in it
  for (const tc of TRAF.cars) if (tc.live && Math.abs(tc.s - pd.s) < pd.hl + 30) return true;
  return false;
}""")
# every car that is not parked waits outside a lot while you spin donuts in it
rep("""    if (donut && tc.pad !== donut && tc.state !== 'parked') {""", """    if (donut && tc.state !== 'parked') {""")
# stuck behind / in front of you for a while: go round you
rep("""      if (gap < 1e8) {
        const want = TRAF.gap + TRAF.headway * tc.v;""", """      if (rel > -tc.L / 2 && rel < 120 && tc.v < 5 && Math.abs(ps.lat - tc.lat) < tc.W / 2 + hp + 4) tc.blockT += dt; else tc.blockT = Math.max(0, tc.blockT - dt);
      if (tc.blockT > 2.5) {                         // you are not moving off: steer round you
        latT = clamp(tc.lat + (tc.lat >= ps.lat ? 45 : -45), -(hw + 14), hw + 14);
        if (gap < 1e8 && Math.abs(ps.lat - tc.lat) >= tc.W / 2 + hp - 2) gap = 1e9;
      }
      if (gap < 1e8) {
        const want = TRAF.gap + TRAF.headway * tc.v;""")
rep("""    pad: null, spot: null, decided: null, brake: 0, hitT: 0, spin: 0, touch: 0, x: 0, y: 0, a: 0, side: 0, ahead: true };""",
    """    pad: null, spot: null, decided: null, brake: 0, hitT: 0, spin: 0, touch: 0, x: 0, y: 0, a: 0, side: 0, ahead: true, blockT: 0 };""")
rep("""  tc.latV = 0; tc.brake = 0; tc.hitT = 0; tc.spin = 0; tc.touch = 0; tc.pad = null; tc.spot = null; tc.decided = null; tc.side = 0; tc.ahead = true;""",
    """  tc.latV = 0; tc.brake = 0; tc.hitT = 0; tc.spin = 0; tc.touch = 0; tc.pad = null; tc.spot = null; tc.decided = null; tc.side = 0; tc.ahead = true; tc.blockT = 0;""")

# ---------------------------------------------------------------- the planner, rewritten
a = s.index("// The self-driving and traffic: for the next car it will meet")
b = s.index("function drawTraffic(k0) {")
PLAN = r"""// The self-driving and traffic, by the rules of a two-lane road: a car coming the other way is passed with it
// on your left, a car going your way is overtaken on its left, a standing car on whichever side has room. For
// the first car it will meet it finds the room left between all the cars it will be beside at the same time,
// lines up in it early, holds a smaller drift angle while going past, and slows down when it cannot get across
// in time. An overtake that would put it between two cars (one coming) is not started: it follows instead.
const DODGE = { on: false, lo: -1e9, hi: 1e9, tIn: 9, vCap: 1e9, slipK: 1, follow: null };
const AVOID = { horizon: 2.4, range: 2300, margin: 7, aLat: 220, slipMin: 0.45, slipT: 1.4, near: 0.7, stick: 25, follow: 40, overlap: 0.5, minW: 4 };
function trafficPlan(auto) {
  DODGE.on = false; DODGE.vCap = 1e9; DODGE.slipK = 1; DODGE.tIn = 9; DODGE.lo = -1e9; DODGE.hi = 1e9; DODGE.follow = null;
  if (!auto || !TRAF.cars.length) return;
  const ps = playerRoad(), haP = halfAlong(ps.ang), enc = [];
  for (const tc of TRAF.cars) {
    if (!tc.live) continue;
    const ds = tc.s - ps.s;
    if (ds > AVOID.range) continue;
    const vt = tc.dir * tc.v, vc = ps.vs - vt, half = haP + tc.L / 2 + 6;
    let tIn, tOut;
    if (ds > half) { if (vc < 4) continue; tIn = (ds - half) / vc; tOut = (ds + half) / vc; }
    else if (ds > -half) { tIn = 0; tOut = vc > 4 ? (ds + half) / vc : 9; }
    else { tc.side = 0; continue; }
    enc.push({ tc, tIn, tOut, ds, half, vt, kind: vt > 15 ? 1 : vt < -15 ? -1 : 0 });
  }
  let e0 = null;
  for (const e of enc) if (e.tIn <= AVOID.horizon && (!e0 || e.tIn < e0.tIn)) e0 = e;
  if (!e0) return;
  const slipK = AVOID.slipMin + (1 - AVOID.slipMin) * clamp(e0.tIn / AVOID.slipT, 0, 1);
  const ang = Math.min(1.25, Math.max(e0.tIn < 0.5 ? ps.ang : ps.ang * 0.6, Math.abs(TGT.slip) * slipK));
  const hp = halfAcross(ang), m = AVOID.margin;
  const q = roadAt(e0.tc.s), lo0 = -(q.wl - CAR_R - PCTL.margin), hi0 = q.wr - CAR_R - PCTL.margin;
  const goal = AI.latT ? AI.latT : (AI.latOff || 0), lat = ps.lat;
  let set = enc.filter(e => e.tIn <= e0.tOut + AVOID.overlap), pick = null, tFirst = e0.tIn;
  for (let round = 0; round < 3 && set.length; round++) {
    // the room it can be in: right of every car coming, left of every car going its way, round standing ones
    let lo = lo0, hi = hi0; const stand = [];
    for (const e of set) {
      const a = e.tc.lat - e.tc.W / 2 - hp - m, b = e.tc.lat + e.tc.W / 2 + hp + m;
      if (e.kind < 0) lo = Math.max(lo, b); else if (e.kind > 0) hi = Math.min(hi, a); else stand.push([a, b, e]);
    }
    const gaps = [];
    if (hi - lo > AVOID.minW) {
      stand.sort((u, v) => u[0] - v[0]);
      let cur = lo;
      for (const [a, b] of stand) { if (a > cur) gaps.push([cur, Math.min(a, hi)]); cur = Math.max(cur, b); }
      if (cur < hi) gaps.push([cur, hi]);
    }
    tFirst = Math.min(...set.map(e => e.tIn));
    let bc = 1e18;
    for (const g of gaps) {
      if (g[1] - g[0] < AVOID.minW) continue;
      const cl = clamp(lat, g[0], g[1]), cg = clamp(goal, g[0], g[1]);
      let c = Math.abs(cl - lat) + 0.4 * Math.abs(cg - goal) - 0.5 * Math.min(g[1] - g[0], 40);
      for (const [a, b, e] of stand) if (e.tc.side && ((g[0] + g[1]) / 2 < e.tc.lat ? -1 : 1) === e.tc.side) c -= AVOID.stick;
      const tNeed = Math.sqrt(2 * Math.abs(cl - lat) / AVOID.aLat);
      if (tNeed > tFirst) c += 150 * (tNeed - tFirst);
      if (c < bc) { bc = c; pick = g; }
    }
    if (pick) break;
    // no room to get past all of them: stay behind the nearest car going its way, and plan the rest without it
    const same = set.filter(e => e.kind > 0).sort((u, v) => u.ds - v.ds)[0];
    if (!same || DODGE.follow) break;
    DODGE.follow = same;
    set = set.filter(e => e !== same && (e.kind < 0 || e.ds < same.ds));
    if (!set.length) { pick = [lo0, hi0]; tFirst = 9; }
  }
  DODGE.on = true; DODGE.slipK = slipK;
  if (DODGE.follow) {
    const f = DODGE.follow, D = f.ds - f.half - AVOID.follow;
    DODGE.vCap = Math.max(0, f.vt + D * 1.2);
  }
  if (pick) {
    DODGE.lo = pick[0]; DODGE.hi = pick[1]; DODGE.tIn = tFirst;
    for (const e of set) if (e.kind === 0) e.tc.side = (pick[0] + pick[1]) / 2 < e.tc.lat ? -1 : 1;
    const need = lat < pick[0] ? pick[0] - lat : lat > pick[1] ? lat - pick[1] : 0;
    if (need > 1 && set.length) {                    // too far across to make it in time: give itself more time
      const e1 = set.reduce((u, v) => (v.tIn < u.tIn ? v : u));
      const tNeed = Math.sqrt(2 * need / AVOID.aLat) + 0.1, D = Math.max(0, e1.ds - e1.half);
      if (tNeed > e1.tIn) DODGE.vCap = Math.min(DODGE.vCap, Math.max(40, e1.vt + D / tNeed));
    }
  } else {
    // nothing fits: stop short of the first car in the way, keeping right of anything coming the other way
    const first = set.filter(e => e.kind >= 0).sort((u, v) => u.ds - v.ds)[0] || e0;
    const D = Math.max(0, first.ds - first.half - AVOID.follow);
    DODGE.vCap = Math.min(DODGE.vCap, first.vt > 20 ? first.vt + D * 1.2 : Math.sqrt(2 * 300 * D));
    let lo = lo0; for (const e of set) if (e.kind < 0) lo = Math.max(lo, e.tc.lat + e.tc.W / 2 + hp + m);
    DODGE.lo = DODGE.hi = Math.min(lo, hi0); DODGE.tIn = tFirst;
  }
  if (DODGE.vCap < ps.vs - 50) DODGE.slipK = Math.min(DODGE.slipK, 0.25);   // hard on the brakes: straighten up first
}
"""
s = s[:a] + PLAN + s[b:]

# donuts: never in a lot with cars in it (moving or parked)
rep("""      if (pd.aiWant === undefined) pd.aiWant = rand() < 0.75;
      if (!pd.aiWant) { pd.aiDone = true; continue; }""", """      if (pd.aiWant === undefined) pd.aiWant = rand() < 0.75;
      if (!pd.aiWant || trafficInLot(pd)) { pd.aiDone = true; continue; }""")
open(P, 'w').write(s)
print('ok', len(s))
