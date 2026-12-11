#!/usr/bin/env python3
# Traffic, rebuilt as real cars: each one is a car with a wheelbase that steers (pure pursuit) along its lane,
# picks its speed like a driver (smooth following, braking for bends ahead), changes lanes and parks along
# smooth curves, uses its indicators, brake lights and hazards, flashes its lights at you, and gets knocked
# sideways (then gathers itself) when you hit it.
import sys
P = sys.argv[1]
s = open(P).read()

def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt:
        sys.exit(f"expected {cnt}, found {n}: {old[:90]!r}")
    s = s.replace(old, new)

def cut(a_marker, b_marker, new):
    global s
    a = s.index(a_marker); b = s.index(b_marker, a)
    s = s[:a] + new + s[b:]

rep("""const TRAF = { n: 5, lane: 28, vMin: 140, vMax: 195, aLat: 125, acc: 85, dec: 150, hard: 460, gap: 24, headway: 0.85,
  park: 0.4, stay: [5, 14], delay: [10, 24], ahead: 1700, cars: [] };""",
    """const TRAF = { n: 5, lane: 28, vMin: 135, vMax: 185, aLat: 105, A: 70, B: 125, s0: 12, T: 1.1, hard: 430, lot: 70,
  park: 0.4, stay: [6, 15], delay: [10, 24], ahead: 1700, cars: [] };""")

NEWCARS = r"""function newTraffic() {
  return { live: false, wait: 0, kind: 0, L: 52, W: 30, wb: 31, x: 0, y: 0, a: 0, v: 0, steer: 0, sx: 0, sy: 0, yawV: 0,
    s: 0, lat: 0, i: 0, dir: 1, cruise: 160, state: 'drive', t: 0, pad: null, spot: null, decided: null, trans: null, goal: 0,
    latT: 0, brake: 0, blink: 0, hazard: 0, flash: 0, flashCool: 0, hitT: 0, touch: 0, side: 0, ahead: true, blockT: 0, cheer: 2 };
}
const laneLat = (tc, hw) => tc.dir * Math.max(TRAF.lane, hw * 0.48);
// parking spaces at the far end of the lot, well away from the donut circle
function padSpots(pd) {
  if (!pd.spots) pd.spots = [[100, 1], [152, 1], [100, -1], [152, -1]].map(([u, side]) => ({ u, side, car: null }));
  return pd.spots;
}
function freeSpot(pd, side) { for (const sp of padSpots(pd)) if (sp.side === side && !sp.car) return sp; return null; }
// where across the road it wants to be at arc length s: a smooth S from one offset to another, like a driver
function pathLat(tc, s) {
  const tr = tc.trans;
  if (!tr) return tc.goal;
  const u = clamp(((s - tr.s0) * tc.dir) / tr.len, 0, 1);
  return tr.lat0 + (tr.lat1 - tr.lat0) * u * u * (3 - 2 * u);
}
function steerTo(tc, lat1, len) {          // start moving across to lat1 over len of road
  if (Math.abs(lat1 - tc.goal) < 3 && tc.trans) return;
  tc.trans = { s0: tc.s, lat0: tc.lat, lat1, len: Math.max(40, len) }; tc.goal = lat1;
}
// its place on the road (nearest centre-line point near the last one)
function trafficRoadPos(tc) {
  const P = road.pts, lo = road.trimmed || 0, hi = road.fin - 2;
  let i = clamp(tc.i, lo, hi), bd = 1e18, bi = i;
  for (let j = Math.max(lo, i - 6), e = Math.min(hi, i + 6); j <= e; j++) { const q = P[j], d = (q.x - tc.x) ** 2 + (q.y - tc.y) ** 2; if (d < bd) { bd = d; bi = j; } }
  const p = P[bi];
  tc.i = bi; tc.s = p.s + (tc.x - p.x) * p.tx + (tc.y - p.y) * p.ty; tc.lat = (tc.x - p.x) * p.nx + (tc.y - p.y) * p.ny;
}
function dropTraffic(tc) {
  tc.live = false; if (tc.spot) tc.spot.car = null; tc.spot = null; tc.pad = null;
  tc.wait = TRAF.delay[0] + rand() * (TRAF.delay[1] - TRAF.delay[0]);
}
function trafficInLot(pd) {         // a car moving about in this lot, or parked in it
  for (const tc of TRAF.cars) if (tc.live && Math.abs(tc.s - pd.s) < pd.hl + 30) return true;
  return false;
}
function setTrafficAt(tc, s, lat) {
  const r = roadAt(s);
  tc.x = r.x + r.nx * lat; tc.y = r.y + r.ny * lat; tc.a = r.a + (tc.dir < 0 ? Math.PI : 0); tc.i = r.i;
  tc.steer = 0; tc.sx = tc.sy = tc.yawV = 0; tc.trans = null; tc.goal = lat;
  trafficRoadPos(tc); tc.latT = lat;
}
function spawnTraffic(tc, sP, first) {
  const P = road.pts, sEnd = P[road.fin - 1].s - 300, sLo = sP + (first ? 450 : TRAF.ahead);
  if (sEnd - sLo < 150) return false;
  tc.kind = (rand() * TRAF_LEN.length) | 0; tc.L = TRAF_LEN[tc.kind]; tc.W = TRAF_W[tc.kind]; tc.wb = tc.L * 0.6;
  tc.dir = rand() < 0.6 ? -1 : 1; tc.cruise = TRAF.vMin + rand() * (TRAF.vMax - TRAF.vMin);
  tc.brake = 0; tc.hitT = 0; tc.touch = 0; tc.pad = null; tc.spot = null; tc.decided = null; tc.side = 0; tc.ahead = true;
  tc.blockT = 0; tc.blink = 0; tc.hazard = 0; tc.flash = 0; tc.flashCool = 0; tc.cheer = 2;
  if (rand() < 0.3) {               // parked in a lot up ahead, leaving soon
    for (const pd of road.pads) {
      if (pd.s < sLo || pd.s > sEnd) continue;
      const sp = freeSpot(pd, tc.dir); if (!sp) continue;
      const ss = pd.s + sp.u, lat = sp.side * (pd.hw - 28), r = roadAt(ss);
      if (!offScreen(r.x + r.nx * lat, r.y + r.ny * lat)) continue;
      tc.v = 0; tc.state = 'parked'; tc.t = 1 + rand() * 8;
      tc.pad = pd; tc.spot = sp; sp.car = tc; tc.decided = pd; tc.live = true; setTrafficAt(tc, ss, lat);
      return true;
    }
  }
  for (let k = 0; k < 8; k++) {      // or already driving, somewhere up the road
    const ss = sLo + rand() * (sEnd - sLo), r = roadAt(ss);
    if (padAt(r.x, r.y, 60)) continue;
    const lat = laneLat(tc, r.hw);
    if (!offScreen(r.x + r.nx * lat, r.y + r.ny * lat)) continue;
    let near = false;
    for (const o of TRAF.cars) if (o !== tc && o.live && Math.abs(o.s - ss) < 280) near = true;
    if (near) continue;
    tc.v = tc.cruise * 0.8; tc.state = 'drive'; tc.live = true; setTrafficAt(tc, ss, lat);
    return true;
  }
  return false;
}
// how a driver picks the throttle and brake (the intelligent driver model): ease up to the speed it wants,
// keep a time gap to whatever is in front, close in on a stop point gently
function idm(v, v0, gap, dv) {
  const A = TRAF.A, free = 1 - Math.pow(v / Math.max(v0, 1), 4);
  if (gap > 1e8) return A * free;
  const ss = TRAF.s0 + Math.max(0, v * TRAF.T + v * dv / (2 * Math.sqrt(A * TRAF.B)));
  return A * (free - (ss / Math.max(gap, 0.5)) ** 2);
}
function updateTraffic(dt) {
  if (TEST.noTraffic || road.fin < 50) return;
  while (TRAF.cars.length < TRAF.n) { const tc = newTraffic(); tc.wait = 0.3 + TRAF.cars.length * 0.6; TRAF.cars.push(tc); }
  const P = road.pts, ps = playerRoad(), sP = ps.s, hp = halfAcross(ps.ang), haP = halfAlong(ps.ang);
  const sTrim = P[road.trimmed || 0].s + 40, sEnd = P[road.fin - 1].s - 40;
  let donut = car.orbit ? (AI.pad || padAt(car.x, car.y, 0)) : null;
  if (!donut && (AI.exitT > 0 || car.speed < 120 || ps.ang > 0.6)) donut = padAt(car.x, car.y, 30);
  for (const tc of TRAF.cars) {
    if (!tc.live) {
      tc.wait -= dt;
      if (tc.wait <= 0 && !spawnTraffic(tc, sP, T < 4)) tc.wait = 0.4;
      continue;
    }
    if (tc.s < sTrim || tc.s > sEnd || (tc.s < sP - 450 && offScreen(tc.x, tc.y))) { dropTraffic(tc); continue; }
    if (tc.ahead && tc.s < sP - 40) { tc.ahead = false; STATS.passes++; }
    const r = roadAt(tc.s), hw = r.hw, i0 = r.i, lane = laneLat(tc, hw);
    // the speed it wants: its own pace, slower for the bends ahead, crawling in a lot
    let v0 = tc.cruise;
    for (let j = 2, n = Math.min(64, 8 + ((tc.v * tc.v / (2 * TRAF.B)) / DS) | 0); j <= n; j += 2) {
      const k = P[clamp(i0 + tc.dir * j, road.trimmed || 0, road.fin - 1)].k || 0;
      if (k < 2e-4) continue;
      const v2 = TRAF.aLat / k + 2 * TRAF.B * 0.6 * Math.max(0, j * DS - 12);
      if (v2 < v0 * v0) v0 = Math.sqrt(v2);
    }
    if (padAt(tc.x, tc.y, 0)) v0 = Math.min(v0, TRAF.lot + 40);
    let acc = 1e9;
    const brakeFor = (gap, dv) => { const a = idm(tc.v, v0, gap, dv); if (a < acc) acc = a; };
    // lots on the way: sometimes pull in and park for a while ("from lot to lot")
    if (tc.state === 'drive') {
      for (const pd of road.pads) {
        const d = (pd.s - tc.s) * tc.dir;
        if (d < pd.hl || d > 700 || tc.decided === pd) continue;
        tc.decided = pd;
        if (pd !== donut && rand() < TRAF.park) { const sp = freeSpot(pd, tc.dir); if (sp) { tc.pad = pd; tc.spot = sp; sp.car = tc; tc.state = 'toPark'; } }
      }
    }
    if (tc.state === 'toPark') {                     // indicate, swing out of the lane and stop in the space
      const sS = tc.pad.s + tc.spot.u, d = (sS - tc.s) * tc.dir, lat1 = tc.spot.side * (tc.pad.hw - 28);
      if (d < 210 && tc.goal !== lat1) steerTo(tc, lat1, Math.max(60, d - 15));
      tc.blink = d < 360 ? Math.sign(lat1 - tc.lat) * tc.dir : 0;
      if (d < 260) v0 = Math.min(v0, TRAF.lot);
      brakeFor(Math.max(0, d - 2), tc.v);
      if (d < 3 || (d < 18 && tc.v < 3)) { tc.state = 'parked'; tc.v = 0; tc.blink = 0; tc.t = TRAF.stay[0] + rand() * (TRAF.stay[1] - TRAF.stay[0]); }
    }
    if (tc.state === 'parked') {
      tc.v = 0; acc = 0; tc.t -= dt;
      if (tc.t < 1.8 && tc.t > 0) tc.blink = Math.sign(lane - tc.lat) * tc.dir;   // indicator on before pulling out
      if (tc.t <= 0 && tc.pad !== donut) {          // pull out only when nobody is coming
        let clear = true;
        const dP = (sP - tc.s) * tc.dir, reach = Math.max(500, Math.abs(ps.vs) * 3.2);
        if (Math.abs(dP) < reach && (dP < 0 ? ps.vs * tc.dir > 20 : ps.vs * tc.dir < -20)) clear = false;
        for (const o of TRAF.cars) if (o !== tc && o.live && o.dir === tc.dir && o.state !== 'parked') { const d = (o.s - tc.s) * tc.dir; if (d < 40 && d > -280) clear = false; }
        if (clear) { tc.state = 'leave'; tc.blink = Math.sign(lane - tc.lat) * tc.dir; steerTo(tc, lane, 150); }
        else tc.t = 0.3;
      }
    }
    if (tc.state === 'leave') {
      v0 = Math.min(v0, TRAF.lot);
      if (Math.abs(tc.lat - lane) < 5) { tc.state = 'drive'; tc.blink = 0; if (tc.spot) tc.spot.car = null; tc.spot = null; tc.pad = null; }
    }
    // you are spinning donuts in a lot it is coming to: wait at its edge (and flash the lights now and then)
    if (donut && tc.state !== 'parked') {
      const d = (donut.s - tc.s) * tc.dir, stop = d - (donut.hl + 40);
      if (stop > -10 && d < 900) {
        brakeFor(Math.max(0, stop), tc.v);
        if (stop < 120 && tc.v < 5) { tc.cheer -= dt; if (tc.cheer < 0) { tc.flash = 0.5; tc.cheer = 2 + rand() * 3; } }
      }
    }
    if (tc.state !== 'parked') {
      // whatever is in front in its path: the next car, or you
      for (const o of TRAF.cars) {
        if (o === tc || !o.live || o.state === 'parked') continue;
        let d = (o.s - tc.s) * tc.dir;
        if (d <= 0 || d > 400 || Math.abs(o.lat - tc.lat) > (o.W + tc.W) / 2 + 3) continue;
        d *= clamp(1 - tc.lat * roadAt((o.s + tc.s) / 2).ks, 0.45, 1.6);
        brakeFor(d - (o.L + tc.L) / 2, o.dir === tc.dir ? tc.v - o.v : tc.v + o.v);
      }
      const rel = (sP - tc.s) * tc.dir * clamp(1 - tc.lat * roadAt((sP + tc.s) / 2).ks, 0.45, 1.6);   // + = you are ahead of it
      const inPath = Math.abs(ps.lat - tc.lat) < tc.W / 2 + hp + 4;
      if (rel > -tc.L / 2 && rel < 120 && tc.v < 5 && inPath) tc.blockT += dt; else tc.blockT = Math.max(0, tc.blockT - dt);
      if (rel > -tc.L / 2 && rel < 500 && inPath && tc.blockT < 2.5) brakeFor(rel - tc.L / 2 - haP, tc.v - ps.vs * tc.dir);
      // you coming through: move over to the edge of the lane, and flash the lights if you are coming at it
      const vRel = ps.vs * tc.dir - tc.v;
      const tMeet = rel > 0 ? (vRel < -5 ? rel / -vRel : 9) : (vRel > 5 ? -rel / vRel : 9);
      let goal = tc.state === 'drive' ? lane : tc.goal;
      if ((tMeet < 1.8 || Math.abs(rel) < 90) && tc.state === 'drive') {
        goal = tc.dir * Math.max(Math.abs(lane), hw - tc.W / 2 - 4);
        v0 = Math.min(v0, tc.cruise * 0.8);
        if (rel > 0 && tMeet < 1.5 && inPath && tc.flashCool <= 0) { tc.flash = 0.45; tc.flashCool = 3; }
      }
      if (tc.blockT > 2.5) goal = clamp(tc.lat + (tc.lat >= ps.lat ? 45 : -45), -(hw + 14), hw + 14);   // you are not moving off: go round
      if (tc.state === 'drive' && Math.abs(goal - tc.goal) > 3) steerTo(tc, goal, 50 + tc.v * 0.9);
      brakeFor(1e9, 0);
    }
    if (tc.hitT > 0) { tc.hitT -= dt; acc = Math.min(acc, -TRAF.hard); }      // knocked: stand on the brakes
    if (tc.hazard > 0) tc.hazard -= dt;
    if (tc.flash > 0) tc.flash -= dt;
    if (tc.flashCool > 0) tc.flashCool -= dt;
    // throttle / brake
    if (acc > 1e8) acc = 0;
    acc = clamp(acc, -TRAF.hard, TRAF.A);
    tc.v = Math.max(0, tc.v + acc * dt);
    tc.brake += ((acc < -20 || (tc.v < 3 && tc.state !== 'parked') ? 1 : 0) - tc.brake) * Math.min(1, dt * 10);
    // steering: aim at a point on its path a little way ahead (further at speed) and turn the wheels toward it
    const Ld = clamp(20 + 0.55 * tc.v, 26, 110), st = tc.s + tc.dir * Ld, lt = pathLat(tc, st), rt = roadAt(st);
    const dx = rt.x + rt.nx * lt - tc.x, dy = rt.y + rt.ny * lt - tc.y, dist = Math.hypot(dx, dy) || 1;
    const alpha = wrapAngle(Math.atan2(dx, -dy) - tc.a);
    const want = clamp(Math.atan(2 * tc.wb * Math.sin(alpha) / dist), -0.62, 0.62);
    tc.steer += clamp(want - tc.steer, -2.2 * dt, 2.2 * dt);
    // roll along on its wheels, plus any sideways slide from a knock (that dies away as the tyres bite)
    tc.a += (tc.v * Math.tan(tc.steer) / tc.wb + tc.yawV) * dt;
    tc.yawV *= Math.exp(-3 * dt);
    tc.x += (Math.sin(tc.a) * tc.v + tc.sx) * dt; tc.y += (-Math.cos(tc.a) * tc.v + tc.sy) * dt;
    const kk = Math.exp(-4 * dt); tc.sx *= kk; tc.sy *= kk;
    trafficRoadPos(tc);
    tc.latT = pathLat(tc, tc.s + tc.dir * 40);
    if (tc.trans && ((tc.s - tc.trans.s0) * tc.dir) > tc.trans.len + 20) { tc.lat0 = 0; tc.trans = null; }
  }
}
// bumping into traffic: both cars are two circles (front and back half); they push apart and trade speed,
// and the car you hit gets knocked sideways and turned, then gathers itself with its hazards on
function collideTraffic() {
  const fx = Math.sin(car.a), fy = -Math.cos(car.a), pr = CAR_W / 2, po = CAR_L / 2 - pr;
  for (const tc of TRAF.cars) {
    if (!tc.live) continue;
    const ddx = tc.x - car.x, ddy = tc.y - car.y;
    if (ddx * ddx + ddy * ddy > 8100) { tc.touch = 0; continue; }
    const tr = tc.W / 2, to = tc.L / 2 - tr, gx = Math.sin(tc.a), gy = -Math.cos(tc.a);
    let pen = 0, nx = 0, ny = 0, cx = 0, cy = 0;
    for (let ia = -1; ia <= 1; ia += 2) for (let ib = -1; ib <= 1; ib += 2) {
      const px = car.x + fx * po * ia, py = car.y + fy * po * ia, qx = tc.x + gx * to * ib, qy = tc.y + gy * to * ib;
      const dx = px - qx, dy = py - qy, d = Math.hypot(dx, dy), p = pr + tr - d;
      if (p > pen) { pen = p; nx = d > 1e-6 ? dx / d : 1; ny = d > 1e-6 ? dy / d : 0; cx = qx + nx * tr; cy = qy + ny * tr; }
    }
    if (pen <= 0) { tc.touch = 0; continue; }
    car.x += nx * pen * 0.6; car.y += ny * pen * 0.6;
    tc.x -= nx * pen * 0.4; tc.y -= ny * pen * 0.4;
    const tvx = gx * tc.v + tc.sx, tvy = gy * tc.v + tc.sy;
    const vn = (car.vx - tvx) * nx + (car.vy - tvy) * ny;
    if (vn < 0) {
      const j = -1.25 * vn / 2;
      car.vx += j * nx; car.vy += j * ny;
      const ix = -j * nx, iy = -j * ny, along = ix * gx + iy * gy;
      tc.v = Math.max(0, tc.v + along); tc.sx += ix - along * gx; tc.sy += iy - along * gy;
      const arm = (cx - tc.x) * iy - (cy - tc.y) * ix;               // a knock off centre turns it
      tc.yawV += clamp(arm / 900, -1.6, 1.6);
      tc.hitT = Math.max(tc.hitT, 1.3); tc.hazard = 6;
      if (!tc.touch) onCarHit(cx, cy, -vn, nx, ny);
    }
    tc.touch = 1;
    trafficRoadPos(tc);
  }
}
"""
cut("function newTraffic() {", "function onCarHit(", NEWCARS)

DRAW = r"""function drawTraffic(k0) {
  if (!TRAFFIC_ART) return;
  const blinkOn = (T * 1.5) % 1 < 0.55;
  for (const tc of TRAF.cars) {
    if (!tc.live) continue;
    const sx = LCX + (tc.x - LCAMX) * k0, sy = LCY + (tc.y - LCAMY) * k0, R = (tc.L + 200) * k0;   // the beams reach ahead
    if (sx < -R || sy < -R || sx > SW + R || sy > SH + R) continue;
    const A = TRAFFIC_ART[tc.kind], L = tc.L, Wd = A.w, on = tc.state !== 'parked';
    const c = Math.cos(tc.a) * k0, s = Math.sin(tc.a) * k0;
    const at = (x, y) => ctx.setTransform(c, s, -s, c, LCX + (x - LCAMX) * k0, LCY + (y - LCAMY) * k0);
    at(tc.x + 2.5, tc.y + 3.5); ctx.globalAlpha = 0.5;
    ctx.drawImage(A.sh, -Wd * A.kx / 2, -L * A.ky / 2, Wd * A.kx, L * A.ky);
    at(tc.x, tc.y);
    if (on) {                                   // headlights on the road (a flash: high beams for a moment)
      const fl = tc.flash > 0 && (tc.flash * 7) % 1 < 0.55;
      ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = fl ? 0.85 : 0.4;
      if (fl) ctx.drawImage(BEAM, -54, -L / 2 - 200, 108, 222); else ctx.drawImage(BEAM, -40, -L / 2 - 140, 80, 156);
      ctx.globalCompositeOperation = 'source-over';
    }
    ctx.globalAlpha = 1;
    // the front wheels, turned the way it is steering (they peek out at the sides)
    ctx.fillStyle = '#121114';
    const tw = 4.6, tl = 10, wx = Wd / 2 - 3.2, wy = -tc.wb / 2, cs = Math.cos(tc.steer), sn = Math.sin(tc.steer);
    for (const sd of [-1, 1]) { at(tc.x, tc.y); ctx.transform(cs, sn, -sn, cs, sd * wx, wy); ctx.fillRect(-tw / 2, -tl / 2, tw, tl); }
    at(tc.x, tc.y);
    const px = L * k0; let mi = 0;
    for (let i = 0; i < A.mips.length; i++) if (A.mips[i].height >= px) mi = i;
    ctx.drawImage(A.dark[mi], -Wd / 2, -L / 2, Wd, L);
    const lit = lampLight(tc.x, tc.y);
    if (lit > 0.02) { ctx.globalAlpha = lit; ctx.drawImage(A.lit[mi], -Wd / 2, -L / 2, Wd, L); }
    ctx.globalCompositeOperation = 'lighter';
    if (on) { ctx.globalAlpha = 0.75; ctx.drawImage(GLOW, -Wd / 2 + 1, -L / 2 - 3, 10, 10); ctx.drawImage(GLOW, Wd / 2 - 11, -L / 2 - 3, 10, 10); }
    ctx.globalAlpha = on ? 0.45 + 0.55 * tc.brake : 0.12;             // brake lights
    ctx.drawImage(TAIL, -Wd / 2, L / 2 - 9, 12, 12); ctx.drawImage(TAIL, Wd / 2 - 12, L / 2 - 9, 12, 12);
    if (blinkOn && (tc.blink || tc.hazard > 0)) {                      // indicators / hazard lights
      ctx.globalAlpha = 0.95;
      for (const sd of tc.hazard > 0 ? [-1, 1] : [tc.blink]) {
        const ix = sd > 0 ? Wd / 2 - 8 : -Wd / 2 - 2;
        ctx.drawImage(AMBER, ix, -L / 2 - 1, 10, 10); ctx.drawImage(AMBER, ix, L / 2 - 9, 10, 10);
      }
    }
    ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  }
}
"""
cut("function drawTraffic(k0) {", "\n// ---------------------------------------------------------------- particles", DRAW)

rep("""  TAIL = radial(32, [[0, 'rgba(255,70,60,1)'], [0.35, 'rgba(255,40,40,0.5)'], [1, 'rgba(255,20,20,0)']]);""",
    """  TAIL = radial(32, [[0, 'rgba(255,70,60,1)'], [0.35, 'rgba(255,40,40,0.5)'], [1, 'rgba(255,20,20,0)']]);
  AMBER = radial(32, [[0, 'rgba(255,214,120,1)'], [0.35, 'rgba(255,170,50,0.55)'], [1, 'rgba(255,140,20,0)']]);""")
rep("""let SMOKE_NIGHT, SMOKE_LAMP;""", """let SMOKE_NIGHT, SMOKE_LAMP, AMBER;""")
open(P, 'w').write(s)
print('ok', len(s))
