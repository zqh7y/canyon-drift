# the highway's traffic (four lanes, all one way, lots of it) and the drivers swimming through it
p = '/home/claude/drift/game/index.html'
s = open(p).read()
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, (old[:80], n)
    s = s.replace(old, new)

# ---- settings, lanes
rep("""const TRAF_LEN = [52, 61, 65, 61, 47], TRAF_W = [29.6, 30.2, 33.8, 31.7, 26.8];""",
"""const TRAF_LEN = [52, 61, 65, 61, 47], TRAF_W = [29.6, 30.2, 33.8, 31.7, 26.8];
// on the highway: many more of them (n), in four lanes all going your way, each lane its own pace (v, ± jit; the left
// lane slowest), at least gap apart in a lane; every lc seconds or so one moves over a lane (indicating first)
const TRAFH = { n: 28, v: [205, 228, 250, 272], jit: 14, gap: 230, lc: [5, 13], refill: [0.15, 0.7] };
const hwyLane = k => -HWY.hw + HWY.lane * (k + 0.5);""")
rep("""const laneLat = (tc, hw) => tc.dir * Math.max(TRAF.lane, hw * 0.48);""",
    """const laneLat = (tc, hw) => tc.hwy ? hwyLane(tc.lane) : tc.dir * Math.max(TRAF.lane, hw * 0.48);""")
rep("""function dropTraffic(tc) {
  tc.live = false; if (tc.spot) tc.spot.car = null; tc.spot = null; tc.pad = null;
  tc.wait = TRAF.delay[0] + rand() * (TRAF.delay[1] - TRAF.delay[0]);
}""",
"""function dropTraffic(tc) {
  tc.live = false; if (tc.spot) tc.spot.car = null; tc.spot = null; tc.pad = null;
  tc.wait = tc.hwy ? TRAFH.refill[0] + rand() * (TRAFH.refill[1] - TRAFH.refill[0]) : TRAF.delay[0] + rand() * (TRAF.delay[1] - TRAF.delay[0]);
  tc.hwy = false;
}""")

# ---- spawning: on the highway, a car in a lane somewhere up ahead (out of sight); off it, as before (not while you race)
rep("""function spawnTraffic(tc, sP, first) {
  const P = road.pts, sEnd = P[road.fin - 1].s - 300, sLo = sP + (first ? 450 : TRAF.ahead);
  if (sEnd - sLo < 150) return false;""",
"""function spawnHwy(tc, sP, sEnd) {
  for (let k = 0; k < 6; k++) {
    const ss = sP + 1250 + rand() * Math.max(0, sEnd - sP - 1250), r = roadAt(ss);
    if (r.hwy < 0.97 || hwyAt(ss + 600) < 0.97 || padAt(r.x, r.y, 60)) continue;        // (not by its end, nor in a lot)
    const lane = (rand() * HWY.n) | 0, lat = hwyLane(lane);
    if (!offScreen(r.x + r.nx * lat, r.y + r.ny * lat)) continue;
    let near = false;
    for (const o of TRAF.cars) if (o !== tc && o.live && Math.abs(o.s - ss) < (Math.abs(o.lat - lat) < 30 ? TRAFH.gap : 70) && Math.abs(o.lat - lat) < 45) near = true;
    if (near) continue;
    const kind = CAR_KINDS[(rand() * CAR_KINDS.length) | 0];
    tc.kind = kind; tc.L = TRAF_LEN[kind]; tc.W = TRAF_W[kind]; tc.wb = tc.L * 0.6;
    tc.dir = 1; tc.hwy = true; tc.lane = lane; tc.cruise = TRAFH.v[lane] + (rand() - 0.5) * 2 * TRAFH.jit; tc.v = tc.cruise; tc.lcT = TRAFH.lc[0] + rand() * (TRAFH.lc[1] - TRAFH.lc[0]);
    tc.brake = 0; tc.hitT = 0; tc.touch = 0; tc.gTouch = 0; tc.pad = null; tc.spot = null; tc.decided = null; tc.side = 0; tc.ahead = true;
    tc.blockT = 0; tc.blink = 0; tc.blinkT = 0; tc.hazard = 0; tc.flash = 0; tc.flashCool = 0; tc.cheer = 2;
    tc.state = 'drive'; tc.live = true; setTrafficAt(tc, ss, lat);
    return true;
  }
  return false;
}
function spawnTraffic(tc, sP, first) {
  const P = road.pts, sEnd = P[road.fin - 1].s - 300, sLo = sP + (first ? 450 : TRAF.ahead);
  if (hwyAt(sP + 1600) > 0.97 || hwyAt(sP + 2600) > 0.97) return spawnHwy(tc, sP, sEnd);
  if (RACE.state || sEnd - sLo < 150) return false;""")
rep("""      if (pd.s < sLo || pd.s > sEnd) continue;
      const sp = freeSpot(pd, tc.dir, tc.dir); if (!sp) continue;""",
    """      if (pd.s < sLo || pd.s > sEnd || hwyAt(pd.s) > 0.05) continue;
      const sp = freeSpot(pd, tc.dir, tc.dir); if (!sp) continue;""")
rep("""    const ss = ss0, r = roadAt(ss);
    if (padAt(r.x, r.y, 60)) continue;""",
    """    const ss = ss0, r = roadAt(ss);
    if (padAt(r.x, r.y, 60) || r.hwy > 0.05 || (tc.dir < 0 && hwyAt(ss - 1400) > 0.05)) continue;   // (never one going the wrong way onto the bridge)""")
rep("""  tc.dir = rand() < 0.6 ? -1 : 1; tc.cruise = TRAF.vMin + rand() * (TRAF.vMax - TRAF.vMin);""",
    """  tc.dir = rand() < 0.6 ? -1 : 1; tc.cruise = TRAF.vMin + rand() * (TRAF.vMax - TRAF.vMin); tc.hwy = false;""")

# ---- the count: many on the highway, the usual few elsewhere
rep("""  while (TRAF.cars.length < TRAF.n) { const tc = newTraffic(); tc.wait = 0.3 + TRAF.cars.length * 0.6; TRAF.cars.push(tc); }
  const P = road.pts, ps = playerRoad(), sP = ps.s, hp = halfAcross(ps.ang), haP = halfAlong(ps.ang);""",
"""  while (TRAF.cars.length < Math.max(TRAF.n, TRAFH.n)) { const tc = newTraffic(); tc.wait = 0.3 + TRAF.cars.length * 0.6; TRAF.cars.push(tc); }
  const P = road.pts, ps = playerRoad(), sP = ps.s, hp = halfAcross(ps.ang), haP = halfAlong(ps.ang);
  const nWant = hwyAt(sP + 1600) > 0.97 || hwyAt(sP) > 0.5 ? TRAFH.n : TRAF.n;
  let nLive = 0; for (const tc of TRAF.cars) if (tc.live) nLive++;""")
rep("""      if (tc.wait <= 0 && (RACE.state || !spawnTraffic(tc, sP, T < 4))) tc.wait = 0.4;
      continue;""",
    """      if (tc.wait <= 0) { if (nLive < nWant && spawnTraffic(tc, sP, T < 4)) nLive++; else tc.wait = 0.4; }
      continue;""")
rep("""    if (tc.s < sTrim || tc.s > sEnd || (tc.s < sP - 450 && offScreen(tc.x, tc.y))) { dropTraffic(tc); continue; }""",
"""    if (tc.s < sTrim || tc.s > sEnd || (tc.s < sP - 450 && offScreen(tc.x, tc.y))) { dropTraffic(tc); continue; }
    // onto the bridge: into a lane of the highway; off it at the far end: back to a one-lane road (out of sight: gone);
    // one coming down the other way toward the bridge: gone before it gets there
    if (!tc.hwy && tc.dir > 0 && hwyAt(tc.s) > 0.97 && hwyAt(tc.s + 400) > 0.97) { tc.hwy = true; tc.lane = clamp(Math.round((tc.lat + HWY.hw) / HWY.lane - 0.5), 0, HWY.n - 1); tc.lcT = TRAFH.lc[0]; tc.blinkT = 0; steerTo(tc, hwyLane(tc.lane), 200); }
    if (tc.hwy && hwyAt(tc.s + 450) < 0.9) {
      if (offScreen(tc.x, tc.y)) { dropTraffic(tc); continue; }
      tc.hwy = false; steerTo(tc, tc.dir * Math.max(TRAF.lane, ROAD_HW * 0.48), 300);
    }
    if (!tc.hwy && tc.dir < 0 && hwyAt(tc.s - 260) > 0.05 && offScreen(tc.x, tc.y)) { dropTraffic(tc); continue; }""")
# ---- driving: on the highway no crawling through lots, no parking, no pulling over for you; a lane change now and then
rep("""    for (const pd of road.pads) {                 // through a lot it crawls (easing off on the way in, not braking hard at the edge)
      const u = (pd.s - tc.s) * tc.dir;""",
    """    for (const pd of tc.hwy ? [] : road.pads) {   // through a lot it crawls (easing off on the way in, not braking hard at the edge)
      const u = (pd.s - tc.s) * tc.dir;""")
rep("""    if (tc.state === 'drive') {
      for (const pd of road.pads) {
        const d = (pd.s - tc.s) * tc.dir;""",
    """    if (tc.state === 'drive' && !tc.hwy) {
      for (const pd of road.pads) {
        const d = (pd.s - tc.s) * tc.dir;""")
rep("""      let goal = tc.state === 'drive' ? lane : tc.goal;
      if ((tMeet < 1.8 || Math.abs(rel) < 90) && tc.state === 'drive') {""",
"""      let goal = tc.state === 'drive' ? lane : tc.goal;
      if (tc.hwy && tc.state === 'drive') {         // the highway: keep to the lane; now and then move over one (if there's room)
        if ((tc.lcT -= dt) <= 0) {
          tc.lcT = TRAFH.lc[0] + rand() * (TRAFH.lc[1] - TRAFH.lc[0]);
          const to = tc.lane + (rand() < 0.5 ? -1 : 1), lat1 = hwyLane(to);
          let ok = to >= 0 && to < HWY.n && hwyAt(tc.s + 700) > 0.97 && !(rel > -260 && rel < 300 && Math.abs(ps.lat - lat1) < 60);
          if (ok) for (const o of TRAF.cars) if (o !== tc && o.live && Math.abs((o.latT === undefined ? o.lat : o.latT) - lat1) < 34 && o.s - tc.s > -170 && o.s - tc.s < 230) { ok = false; break; }
          if (ok) { tc.lane = to; tc.blinkT = 1.7; }
        }
        goal = hwyLane(tc.lane);
        tc.blinkT = Math.max(0, (tc.blinkT || 0) - dt); tc.blink = tc.blinkT > 0 ? Math.sign(goal - tc.lat) || 0 : 0;
        if (Math.abs(goal - tc.goal) > 3) steerTo(tc, goal, 200 + tc.v * 0.7);
      }
      if ((tMeet < 1.8 || Math.abs(rel) < 90) && tc.state === 'drive' && !tc.hwy) {""")
rep("""      if (tc.state === 'drive' && COP.chase) {
        let yd = 1e9;""", """      if (tc.state === 'drive' && COP.chase && !tc.hwy) {
        let yd = 1e9;""")
rep("""      if (tc.state === 'drive') { tc.yieldT = Math.max(0, (tc.yieldT || 0) - dt); tc.blink = tc.yieldT > 0 && tc.v > 8 ? 1 : 0; }
      if (tc.blockT > 2.5) goal = clamp(tc.lat + (tc.lat >= ps.lat ? 45 : -45), -(hw + 14), hw + 14);   // you are not moving off: go round
      if (tc.state === 'drive' && Math.abs(goal - tc.goal) > 3) steerTo(tc, goal, 50 + tc.v * 0.9);""",
    """      if (tc.state === 'drive' && !tc.hwy) { tc.yieldT = Math.max(0, (tc.yieldT || 0) - dt); tc.blink = tc.yieldT > 0 && tc.v > 8 ? 1 : 0; }
      if (tc.blockT > 2.5 && !tc.hwy) goal = clamp(tc.lat + (tc.lat >= ps.lat ? 45 : -45), -(hw + 14), hw + 14);   // you are not moving off: go round
      if (tc.state === 'drive' && !tc.hwy && Math.abs(goal - tc.goal) > 3) steerTo(tc, goal, 50 + tc.v * 0.9);""")

# ---- the racer bumps into the traffic too (its own touch flag; your score untouched)
rep("""function collideTraffic() {
  const fx = Math.sin(car.a), fy = -Math.cos(car.a), pr = CAR_W / 2, po = CAR_L / 2 - pr;
  for (const list of [TRAF.cars, COP.cars]) for (const tc of list) {
    if (!tc.live) continue;
    const ddx = tc.x - car.x, ddy = tc.y - car.y;
    if (ddx * ddx + ddy * ddy > 8100) { tc.touch = 0; continue; }""",
"""function collideTraffic() {
  const fx = Math.sin(car.a), fy = -Math.cos(car.a), pr = CAR_W / 2, po = CAR_L / 2 - pr, gh = LAB.ghost, TK = gh ? 'gTouch' : 'touch';
  for (const list of [TRAF.cars, COP.cars]) for (const tc of list) {
    if (!tc.live) continue;
    const ddx = tc.x - car.x, ddy = tc.y - car.y;
    if (ddx * ddx + ddy * ddy > 8100) { tc[TK] = 0; continue; }""")
rep("""    if (pen <= 0) { tc.touch = 0; continue; }""", """    if (pen <= 0) { tc[TK] = 0; continue; }""")
rep("""      if (!tc.touch) { onCarHit(cx, cy, -vn, nx, ny); if (tc.cop) copHit(); }   // hitting the police: more wanted, and nearer busted
    }
    tc.touch = 1;""",
"""      if (!tc[TK]) {
        if (!gh) { onCarHit(cx, cy, -vn, nx, ny); if (tc.cop) copHit(); }   // hitting the police: more wanted, and nearer busted
        else if (-vn > 25) { if (-vn > 60) raceCrash(RACE.sOp); if (!offScreen(cx, cy)) for (let k = 0; k < 8; k++) emitSpark(cx, cy, (rand() - 0.5) * 300, (rand() - 0.5) * 300, rand() < 0.4); }
      }
    }
    tc[TK] = 1;""")
rep("""  if (!TEST.fix) { collideCar(dt); if (!LAB.ghost) collideTraffic(); }""",
    """  if (!TEST.fix) { collideCar(dt); if (!LAB.ghost || LAB.ghost.racer) collideTraffic(); }""")

# ---- the plan through traffic: on the highway every car is something to get round on either side; only the cars it
# meets at about the same time are planned round together; only one right there in its strip makes it hold back
rep("""  const ps = playerRoad(), haP = halfAlong(ps.ang), enc = [];""",
    """  const ps = playerRoad(), haP = halfAlong(ps.ang), enc = [], hwyNow = roadAt(ps.s).hwy > 0.5;""")
rep("""    enc.push({ tc, tIn, tOut, ds, half, vt, kind: vt > 15 ? 1 : vt < -15 ? -1 : 0 });""",
    """    enc.push({ tc, tIn, tOut, ds, half, vt, kind: hwyNow && tc.hwy ? 0 : vt > 15 ? 1 : vt < -15 ? -1 : 0 });""")
rep("""    for (const e of enc) if (e.ds > 0 && e.kind >= 0 && Math.abs(ps.lat - e.tc.lat) < e.tc.W / 2 + hpNow + 2) { DODGE.on = true; DODGE.vCap = Math.min(DODGE.vCap, followCap(e)); } }""",
    """    for (const e of enc) if (e.ds > 0 && e.kind >= 0 && Math.abs(ps.lat - e.tc.lat) < e.tc.W / 2 + hpNow + 2 && (!hwyNow || e.tIn < SWIM.strip)) { DODGE.on = true; DODGE.vCap = Math.min(DODGE.vCap, followCap(e)); } }""")
rep("""  const slipK = AVOID.slipMin + (1 - AVOID.slipMin) * clamp(e0.tIn / AVOID.slipT, 0, 1);""",
    """  const sMin = hwyNow ? SWIM.slipMin : AVOID.slipMin, slipK = sMin + (1 - sMin) * clamp(e0.tIn / AVOID.slipT, 0, 1);""")
rep("""  let set = enc.filter(e => e.tIn <= e0.tOut + AVOID.overlap), pick = null, tFirst = e0.tIn;""",
    """  let set = enc.filter(e => e.tIn <= e0.tOut + (hwyNow ? SWIM.overlap : AVOID.overlap)), pick = null, tFirst = e0.tIn;""")

# ---- speed: flat out on the highway
rep("""  const P = road.pts, last = road.fin - 1, top = CRUISE * TUNE.top * car.cruiseMul * lerp(LABP.vTop, Math.min(LABP.vTop, SAFE.vTop), c);""",
    """  const P = road.pts, last = road.fin - 1, top = CRUISE * TUNE.top * car.cruiseMul * lerp(LABP.vTop, Math.min(LABP.vTop, SAFE.vTop), c) * (1 + (HWY.vTop - 1) * (P[i].hwy || 0));""")
rep("""  let a = ALWAYS.aM * PH.g * PH.mu;""", """  let a = (ri.p.hwy > 0.6 ? SWIM.aM : ALWAYS.aM) * PH.g * PH.mu;""")

# ---- swimming
rep("""  if (car.hold && AI.straight) {""",
"""  // on the highway: swimming. The slide never stops: a manji down the lanes with its swings centred on the gap the
  // traffic leaves (sliding across to the next gap as it comes), flat out; it only straightens up to brake hard
  const swim = ri.p.hwy > 0.6 && car.speed > ALWAYS.minV && !AI.pad && !(AI.exitT > 0) && !(AI.postT > 0) && !padAt(car.x, car.y, 140)
    && Math.abs(kNow) < SWIM.kMax && !(DODGE.on && DODGE.vCap < car.speed - SWIM.brake);
  if (swim) {
    let c = AI.swimC === undefined || !AI.straight ? ri.lat : AI.swimC, A = ALWAYS.A;
    if (DODGE.on && DODGE.hi - DODGE.lo < 1e6) {
      const lo = DODGE.lo, hi = DODGE.hi; A = clamp((hi - lo) / 2 - SWIM.edge, SWIM.aMin, ALWAYS.A);
      c = hi - lo > 2 * A ? clamp(c, lo + A, hi - A) : (lo + hi) / 2;
    } else c += (clamp(c, -HWY.hw + 40, HWY.hw - 40) - c) * Math.min(1, dt * 0.8);
    AI.swimC = c; AI.swimA = A;
    if (!car.hold || !AI.straight) { car.hold = true; AI.straight = true; car.dir = (ri.lat - c + TGT.latV * 0.4) > 0 ? -1 : 1; AI.t = 0; STATS.presses++; newStyle(); return; }
    const a = SWIM.aM * PH.g * PH.mu, x = (ri.lat - c) * car.dir, xd = TGT.latV * car.dir;
    if (xd > 0 && AI.t > ALWAYS.minT && x + xd * ALWAYS.lead + xd * xd / (2 * a) > A) { car.dir = -car.dir; AI.t = 0; STATS.presses++; }
    return;
  }
  if (car.hold && AI.straight) {""")
rep("""const ALWAYS = { on: true, minV: 140,""",
"""// swimming (the highway): aM: the manji's pull there (share of the grip); kMax: no swim through a bend sharper than
// this; brake: straighten up when the traffic wants it this much slower; edge / aMin: the swing's room inside a gap,
// and its least size; strip: only a car this soon (s) in its strip makes it hold back; overlap: cars met within this of
// each other are got round together; slipMin: the least angle near a car (share of the usual)
const SWIM = { aM: 0.58, kMax: 0.0013, brake: 120, edge: 6, aMin: 5, strip: 0.9, overlap: 0.35, slipMin: 0.7 };
const ALWAYS = { on: true, minV: 140,""")
open(p, 'w').write(s)
print('traf ok')
