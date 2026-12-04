#!/usr/bin/env python3
# Traffic: five everyday cars (Gemini art) share the road, and the self-driving learns to get past them.
import sys
P = sys.argv[1]
s = open(P).read()

def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt:
        sys.exit(f"expected {cnt}, found {n}: {old[:90]!r}")
    s = s.replace(old, new)

# ---------------------------------------------------------------- art
rep("""for (let i = 0; i < 3; i++) NAMES.push('car_' + i);""",
    """for (let i = 0; i < 3; i++) NAMES.push('car_' + i);
for (let i = 0; i < 5; i++) NAMES.push('traffic_' + i);""")
rep("""  CARS = [0, 1, 2].map(i => {
    const src = IMG['car_' + i], mips = [];
    for (let h = src.height; h >= 14; h = Math.round(h / 2)) mips.push(scaled(src, h));
    const s64 = scaled(src, 64), sh = silhouette(s64, '#1b0f2f', 2);
    const tint = (q, col) => { const c = mk(q.width, q.height), g = c.getContext('2d'); g.drawImage(q, 0, 0); g.globalCompositeOperation = 'multiply'; g.fillStyle = col; g.fillRect(0, 0, c.width, c.height); g.globalCompositeOperation = 'destination-in'; g.drawImage(q, 0, 0); return c; };
    return { mips, dark: mips.map(q => tint(q, '#8c96bc')), lit: mips.map(q => tint(q, '#fff1de')), sh, w: CAR_L * src.width / src.height, kx: sh.width / s64.width, ky: sh.height / s64.height };
  });""", """  // every car (yours and the traffic): sizes for each zoom, a moonlit and a lamp-lit version, a shadow
  const tint = (q, col) => { const c = mk(q.width, q.height), g = c.getContext('2d'); g.drawImage(q, 0, 0); g.globalCompositeOperation = 'multiply'; g.fillStyle = col; g.fillRect(0, 0, c.width, c.height); g.globalCompositeOperation = 'destination-in'; g.drawImage(q, 0, 0); return c; };
  const carArt = (src, len) => {
    const mips = [];
    for (let h = src.height; h >= 14; h = Math.round(h / 2)) mips.push(scaled(src, h));
    const s64 = scaled(src, 64), sh = silhouette(s64, '#1b0f2f', 2);
    return { mips, dark: mips.map(q => tint(q, '#8c96bc')), lit: mips.map(q => tint(q, '#fff1de')), sh, w: len * src.width / src.height, kx: sh.width / s64.width, ky: sh.height / s64.height };
  };
  CARS = [0, 1, 2].map(i => carArt(IMG['car_' + i], CAR_L));
  TRAFFIC_ART = TRAF_LEN.map((len, i) => carArt(IMG['traffic_' + i], len));""")

rep("""const STATS = { angSum: 0, links: 0, donuts: 0, t: 0, hits: 0, big: 0, wallT: 0, presses: 0, holdT: 0, driftT: 0, dist: 0 };""",
    """const STATS = { angSum: 0, links: 0, donuts: 0, t: 0, hits: 0, big: 0, wallT: 0, presses: 0, holdT: 0, driftT: 0, dist: 0, carHits: 0, carBig: 0, passes: 0, slowT: 0 };""")

# ---------------------------------------------------------------- traffic itself
TRAFFIC = r"""
// ---------------------------------------------------------------- traffic
// Five everyday cars share the road. They keep right (one lane each way), drive from parking lot to parking
// lot and sometimes pull in and park for a while, slow down for whoever is in front of them (you included),
// move over to the edge of their lane when you come through sideways, and wait outside a lot while you spin
// donuts in it. They only ever appear and disappear off screen.
const TRAF = { n: 5, lane: 28, vMin: 140, vMax: 195, aLat: 125, acc: 85, dec: 150, hard: 460, gap: 24, headway: 0.85,
  park: 0.4, stay: [5, 14], delay: [1.5, 6], ahead: 1100, cars: [] };
const TRAF_LEN = [52, 61, 65, 61, 47], TRAF_W = [29.6, 30.2, 33.8, 31.7, 26.8];
const CAR_W = 30;
let TRAFFIC_ART = null, S0 = null;
// the road at arc length s, between its sample points
const RP = { x: 0, y: 0, tx: 0, ty: -1, nx: 1, ny: 0, a: 0, hw: ROAD_HW, wl: EDGE, wr: EDGE, k: 0, i: 0 };
function roadAt(s) {
  const P = road.pts, lo = road.trimmed || 0, hi = road.fin - 2;
  if (S0 === null) S0 = P[road.fin - 1].s - (road.fin - 1) * DS;
  let f = (s - S0) / DS;
  if (f < lo) f = lo; else if (f > hi + 0.999) f = hi + 0.999;
  const i = Math.floor(f), t = f - i, p = P[i], q = P[i + 1];
  RP.i = i; RP.x = p.x + (q.x - p.x) * t; RP.y = p.y + (q.y - p.y) * t;
  RP.a = p.a + wrapAngle(q.a - p.a) * t; RP.tx = Math.sin(RP.a); RP.ty = -Math.cos(RP.a); RP.nx = -RP.ty; RP.ny = RP.tx;
  RP.hw = p.hw + (q.hw - p.hw) * t; RP.wl = p.wl; RP.wr = p.wr; RP.k = p.k || 0;
  return RP;
}
// where you are along the road, how fast along and across it, how far the car is turned from it
const PS = { s: 0, lat: 0, vs: 0, vl: 0, ang: 0 };
function playerRoad() {
  const ri = roadInfo(car.x, car.y, car.hint), p = ri.p;
  PS.s = p.s + (car.x - p.x) * p.tx + (car.y - p.y) * p.ty; PS.lat = ri.lat;
  PS.vs = car.vx * p.tx + car.vy * p.ty; PS.vl = car.vx * p.nx + car.vy * p.ny;
  let ang = Math.abs(wrapAngle(car.a - p.a)); if (ang > Math.PI / 2) ang = Math.PI - ang; PS.ang = ang;
  return PS;
}
const halfAcross = ang => 0.5 * CAR_L * Math.sin(ang) + 0.5 * CAR_W * Math.cos(ang);   // your car, turned by ang
const halfAlong = ang => 0.5 * CAR_L * Math.cos(ang) + 0.5 * CAR_W * Math.sin(ang);
function offScreen(x, y) {          // the camera sits ahead of the car; wide margins cover tall phones
  const cx = car.x + car.vx * 0.2, cy = car.y + car.vy * 0.2 - 250;
  return Math.abs(x - cx) > 620 || Math.abs(y - cy) > 1080;
}
function newTraffic() {
  return { live: false, wait: 0, kind: 0, L: 52, W: 30, s: 0, lat: 0, latV: 0, v: 0, dir: 1, cruise: 160, state: 'drive', t: 0,
    pad: null, spot: null, decided: null, brake: 0, hitT: 0, spin: 0, touch: 0, x: 0, y: 0, a: 0, side: 0, ahead: true };
}
const laneLat = (tc, hw) => tc.dir * Math.max(TRAF.lane, hw * 0.48);
// parking spaces along the sides of a lot, clear of the circle the donuts are spun round
function padSpots(pd) {
  if (!pd.spots) pd.spots = [[32, 1], [92, 1], [32, -1], [92, -1]].map(([u, side]) => ({ u, side, car: null }));
  return pd.spots;
}
function freeSpot(pd, side) { for (const sp of padSpots(pd)) if (sp.side === side && !sp.car) return sp; return null; }
function placeTraffic(tc) {
  const r = roadAt(tc.s);
  tc.x = r.x + r.nx * tc.lat; tc.y = r.y + r.ny * tc.lat;
  tc.a = r.a + (tc.dir < 0 ? Math.PI : 0) + tc.dir * Math.atan2(tc.latV, Math.max(tc.v, 25)) + tc.spin;
}
function dropTraffic(tc) {
  tc.live = false; if (tc.spot) tc.spot.car = null; tc.spot = null; tc.pad = null;
  tc.wait = TRAF.delay[0] + rand() * (TRAF.delay[1] - TRAF.delay[0]);
}
function trafficInLot(pd) {         // a car moving about in this lot (parked ones sit clear of the donuts)
  for (const tc of TRAF.cars) if (tc.live && tc.state !== 'parked' && Math.abs(tc.s - pd.s) < pd.hl + 30) return true;
  return false;
}
function spawnTraffic(tc, sP, first) {
  const P = road.pts, sEnd = P[road.fin - 1].s - 300, sLo = sP + (first ? 450 : TRAF.ahead);
  if (sEnd - sLo < 150) return false;
  tc.kind = (rand() * TRAF_LEN.length) | 0; tc.L = TRAF_LEN[tc.kind]; tc.W = TRAF_W[tc.kind];
  tc.dir = rand() < 0.6 ? -1 : 1; tc.cruise = TRAF.vMin + rand() * (TRAF.vMax - TRAF.vMin);
  tc.latV = 0; tc.brake = 0; tc.hitT = 0; tc.spin = 0; tc.touch = 0; tc.pad = null; tc.spot = null; tc.decided = null; tc.side = 0; tc.ahead = true;
  if (rand() < 0.3) {               // parked in a lot up ahead, leaving soon
    for (const pd of road.pads) {
      if (pd.s < sLo || pd.s > sEnd) continue;
      const sp = freeSpot(pd, tc.dir); if (!sp) continue;
      const ss = pd.s + sp.u, lat = sp.side * (pd.hw - 22), r = roadAt(ss);
      if (!offScreen(r.x + r.nx * lat, r.y + r.ny * lat)) continue;
      tc.s = ss; tc.lat = lat; tc.v = 0; tc.state = 'parked'; tc.t = 1 + rand() * 8;
      tc.pad = pd; tc.spot = sp; sp.car = tc; tc.decided = pd; tc.live = true; placeTraffic(tc);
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
    tc.s = ss; tc.lat = lat; tc.v = tc.cruise * 0.8; tc.state = 'drive'; tc.live = true; placeTraffic(tc);
    return true;
  }
  return false;
}
function updateTraffic(dt) {
  if (TEST.noTraffic || road.fin < 50) return;
  while (TRAF.cars.length < TRAF.n) { const tc = newTraffic(); tc.wait = 0.3 + TRAF.cars.length * 0.6; TRAF.cars.push(tc); }
  const P = road.pts, ps = playerRoad(), sP = ps.s, hp = halfAcross(ps.ang), haP = halfAlong(ps.ang);
  const sTrim = P[road.trimmed || 0].s + 40, sEnd = P[road.fin - 1].s - 40;
  const donut = car.orbit ? (AI.pad || padAt(car.x, car.y, 0)) : null;
  for (const tc of TRAF.cars) {
    if (!tc.live) {
      tc.wait -= dt;
      if (tc.wait <= 0 && !spawnTraffic(tc, sP, T < 4)) tc.wait = 0.4;
      continue;
    }
    if (tc.s < sTrim || tc.s > sEnd || (tc.s < sP - 450 && offScreen(tc.x, tc.y))) { dropTraffic(tc); continue; }
    if (tc.ahead && tc.s < sP - 40) { tc.ahead = false; STATS.passes++; }
    const r = roadAt(tc.s), hw = r.hw, i0 = r.i;
    let vT = tc.cruise, latT = laneLat(tc, hw);
    // corners ahead: only as fast as it can take them comfortably
    for (let j = 2, n = Math.min(64, 8 + ((tc.v * tc.v / (2 * TRAF.dec)) / DS) | 0); j <= n; j += 2) {
      const k = P[clamp(i0 + tc.dir * j, road.trimmed || 0, road.fin - 1)].k || 0;
      if (k < 2e-4) continue;
      const v2 = TRAF.aLat / k + 2 * TRAF.dec * Math.max(0, j * DS - 12);
      if (v2 < vT * vT) vT = Math.sqrt(v2);
    }
    // lots on the way: sometimes pull in and park for a while
    if (tc.state === 'drive') {
      for (const pd of road.pads) {
        const d = (pd.s - tc.s) * tc.dir;
        if (d < pd.hl || d > 700 || tc.decided === pd) continue;
        tc.decided = pd;
        if (pd !== donut && rand() < TRAF.park) { const sp = freeSpot(pd, tc.dir); if (sp) { tc.pad = pd; tc.spot = sp; sp.car = tc; tc.state = 'toPark'; } }
      }
    }
    if (tc.state === 'toPark') {
      const d = (tc.pad.s + tc.spot.u - tc.s) * tc.dir;
      if (d < 190) latT = tc.spot.side * (tc.pad.hw - 22);
      vT = Math.min(vT, Math.sqrt(2 * TRAF.dec * 0.6 * Math.max(0, d - 1)) + (d > 1 ? 6 : 0));
      if (d < 2 || (d < 25 && tc.v < 4)) { tc.state = 'parked'; tc.v = 0; tc.t = TRAF.stay[0] + rand() * (TRAF.stay[1] - TRAF.stay[0]); }
    }
    if (tc.state === 'parked') {
      vT = 0; latT = tc.lat;
      tc.t -= dt;
      if (tc.t <= 0 && tc.pad !== donut) {          // pull out only when nobody is coming up behind in the lane
        let clear = true;
        const dP = (sP - tc.s) * tc.dir;
        if (dP < 30 && dP > -480 && ps.vs * tc.dir > 30) clear = false;
        for (const o of TRAF.cars) if (o !== tc && o.live && o.dir === tc.dir && o.state !== 'parked') { const d = (o.s - tc.s) * tc.dir; if (d < 40 && d > -280) clear = false; }
        if (clear) tc.state = 'leave';
      }
    }
    if (tc.state === 'leave' && Math.abs(tc.lat - latT) < 5) { tc.state = 'drive'; if (tc.spot) tc.spot.car = null; tc.spot = null; tc.pad = null; }
    // you are spinning donuts in a lot it is coming to: wait at the edge of the lot
    if (donut && tc.pad !== donut && tc.state !== 'parked') {
      const d = (donut.s - tc.s) * tc.dir, stop = d - (donut.hl + 40);
      if (stop > -10 && d < 900) vT = Math.min(vT, Math.sqrt(2 * TRAF.dec * Math.max(0, stop)));
    }
    if (tc.state !== 'parked') {
      // whoever is in front in its lane: the next car, or you
      let gap = 1e9, leadV = 0;
      for (const o of TRAF.cars) {
        if (o === tc || !o.live || o.state === 'parked') continue;
        const d = (o.s - tc.s) * tc.dir;
        if (d <= 0 || d > 400 || Math.abs(o.lat - tc.lat) > (o.W + tc.W) / 2 + 2) continue;
        const g = d - (o.L + tc.L) / 2;
        if (g < gap) { gap = g; leadV = o.v * o.dir * tc.dir; }
      }
      const rel = (sP - tc.s) * tc.dir;              // + = you are ahead of it, along its way
      if (rel > -tc.L / 2 && rel < 500 && Math.abs(ps.lat - tc.lat) < tc.W / 2 + hp + 4) {
        const g = rel - tc.L / 2 - haP;
        if (g < gap) { gap = g; leadV = ps.vs * tc.dir; }
      }
      if (gap < 1e8) {
        const want = TRAF.gap + TRAF.headway * tc.v;
        const vf = leadV > 0 ? leadV + (gap - want) * 1.3 : (gap - 22) * 1.4;    // coming at it: stop short
        if (vf < vT) vT = Math.max(0, vf);
      }
      // you coming through: move over to the edge of the lane and ease off
      const vRel = ps.vs * tc.dir - tc.v;
      const tMeet = rel > 0 ? (vRel < -5 ? rel / -vRel : 9) : (vRel > 5 ? -rel / vRel : 9);
      if ((tMeet < 1.6 || Math.abs(rel) < 90) && tc.state === 'drive') {
        latT = tc.dir * Math.max(Math.abs(latT), hw - tc.W / 2 - 4);
        vT = Math.min(vT, tc.cruise * 0.8);
      }
    }
    if (tc.hitT > 0) { tc.hitT -= dt; vT = 0; }      // knocked: stop for a moment
    const dv = vT - tc.v, down = dv < -35 ? TRAF.hard : TRAF.dec * 1.4;
    tc.v = Math.max(0, tc.v + clamp(dv, -down * dt, TRAF.acc * dt));
    tc.brake += ((dv < -6 ? 1 : 0) - tc.brake) * Math.min(1, dt * 8);
    tc.latV += (2.6 * (latT - tc.lat) - 2.8 * tc.latV) * dt;          // steer into the lane / out to a space
    const lvMax = 14 + 0.35 * tc.v; tc.latV = clamp(tc.latV, -lvMax, lvMax);
    tc.lat += tc.latV * dt;
    tc.s += tc.dir * tc.v * dt;
    tc.spin *= Math.exp(-2.5 * dt);
    placeTraffic(tc);
  }
}
// bumping into traffic: both cars are two circles (front and back half); they push apart and trade speed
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
    const r = roadAt(tc.s), rtx = r.tx, rty = r.ty, rnx = r.nx, rny = r.ny;
    car.x += nx * pen * 0.6; car.y += ny * pen * 0.6;
    const mx = -nx * pen * 0.4, my = -ny * pen * 0.4;
    tc.s += mx * rtx + my * rty; tc.lat += mx * rnx + my * rny;
    const tvx = tc.dir * tc.v * rtx + tc.latV * rnx, tvy = tc.dir * tc.v * rty + tc.latV * rny;
    const vn = (car.vx - tvx) * nx + (car.vy - tvy) * ny;
    if (vn < 0) {
      const j = -1.25 * vn / 2;
      car.vx += j * nx; car.vy += j * ny;
      const ix = -j * nx, iy = -j * ny;
      tc.v = Math.max(0, tc.v + tc.dir * (ix * rtx + iy * rty)); tc.latV += ix * rnx + iy * rny;
      const side = (cx - tc.x) * gy - (cy - tc.y) * gx;
      tc.spin += clamp(-vn / 600, 0, 0.5) * (side > 0 ? 1 : -1); tc.hitT = Math.max(tc.hitT, 0.8);
      if (!tc.touch) onCarHit(cx, cy, -vn, nx, ny);
    }
    tc.touch = 1;
    placeTraffic(tc);
  }
}
function onCarHit(x, y, imp, nx, ny) {
  if (imp < 25) return;
  STATS.carHits++; if (imp > 110) STATS.carBig++;
  if (TEST.trace) TRACE.push(['car', +x.toFixed(1), +y.toFixed(1), Math.round(imp)]);
  cam.shake = Math.min(1, cam.shake + clamp(imp / 380, 0.1, 0.7));
  car.w += (rand() < 0.5 ? -1 : 1) * imp * 0.005;
  const n = clamp((imp / 12) | 0, 4, 24), tx = -ny, ty = nx;
  for (let k = 0; k < n; k++) {
    const sgn = rand() < 0.5 ? -1 : 1, sp = 120 + rand() * 260;
    emitSpark(x, y, (tx * sgn * (0.6 + rand()) + nx * (0.2 + rand() * 0.8)) * sp, (ty * sgn * (0.6 + rand()) + ny * (0.2 + rand() * 0.8)) * sp, rand() < 0.4);
  }
}
// The self-driving and traffic: for the next car it will meet, find the gap beside it (between the car and
// the wall, or between two cars), line up in it early, hold a smaller drift angle while going past, and slow
// down when it cannot get across in time; with no gap at all, wait behind it or stop short of it.
const DODGE = { on: false, lo: -1e9, hi: 1e9, tIn: 9, vCap: 1e9, slipK: 1 };
const AVOID = { horizon: 2.4, margin: 7, aLat: 220, slipMin: 0.45, slipT: 1.4, near: 0.7, stick: 25, follow: 34 };
function trafficPlan(auto) {
  DODGE.on = false; DODGE.vCap = 1e9; DODGE.slipK = 1; DODGE.tIn = 9; DODGE.lo = -1e9; DODGE.hi = 1e9;
  if (!auto || !TRAF.cars.length) return;
  const ps = playerRoad(), haP = halfAlong(ps.ang), enc = [];
  for (const tc of TRAF.cars) {
    if (!tc.live) continue;
    const ds = tc.s - ps.s;
    if (ds > 1100) continue;
    const vt = tc.dir * tc.v, vc = ps.vs - vt, half = haP + tc.L / 2 + 6;
    let tIn, tOut;
    if (ds > half) { if (vc < 4) continue; tIn = (ds - half) / vc; tOut = (ds + half) / vc; }
    else if (ds > -half) { tIn = 0; tOut = vc > 4 ? (ds + half) / vc : 0.6; }
    else { tc.side = 0; continue; }
    if (tIn > AVOID.horizon) continue;
    enc.push({ tc, tIn, tOut, ds, half, vt });
  }
  if (!enc.length) return;
  enc.sort((a, b) => a.tIn - b.tIn);
  const e0 = enc[0];
  const slipK = AVOID.slipMin + (1 - AVOID.slipMin) * clamp(e0.tIn / AVOID.slipT, 0, 1);
  const ang = Math.min(1.25, Math.max(e0.tIn < 0.5 ? ps.ang : ps.ang * 0.6, Math.abs(TGT.slip) * slipK));
  const hp = halfAcross(ang);
  const q = roadAt(e0.tc.s), lo0 = -(q.wl - CAR_R - PCTL.margin), hi0 = q.wr - CAR_R - PCTL.margin;
  // the cars it will be beside at the same time block bands across the road; the gaps are what is left
  const bands = [];
  for (const e of enc) if (e.tIn <= e0.tOut + 0.2) bands.push([e.tc.lat - e.tc.W / 2 - hp - AVOID.margin, e.tc.lat + e.tc.W / 2 + hp + AVOID.margin]);
  bands.sort((a, b) => a[0] - b[0]);
  const gaps = []; let cur = lo0;
  for (const [a, b] of bands) { if (a > cur) gaps.push([cur, Math.min(a, hi0)]); cur = Math.max(cur, b); }
  if (cur < hi0) gaps.push([cur, hi0]);
  const goal = AI.latT ? AI.latT : (AI.latOff || 0), lat = ps.lat;
  let pick = null, bc = 1e18;
  for (const g of gaps) {
    if (g[1] - g[0] < 0.5) continue;
    const cl = clamp(lat, g[0], g[1]), cg = clamp(goal, g[0], g[1]);
    const side = (g[0] + g[1]) / 2 < e0.tc.lat ? -1 : 1;
    let c = Math.abs(cl - lat) + 0.4 * Math.abs(cg - goal) - 0.5 * Math.min(g[1] - g[0], 40);
    if (e0.tc.side && side === e0.tc.side) c -= AVOID.stick;          // keep to the side it picked
    const tNeed = Math.sqrt(2 * Math.abs(cl - lat) / AVOID.aLat);
    if (tNeed > e0.tIn) c += 150 * (tNeed - e0.tIn);
    if (c < bc) { bc = c; pick = g; }
  }
  DODGE.on = true; DODGE.tIn = e0.tIn; DODGE.slipK = slipK;
  if (pick) {
    DODGE.lo = pick[0]; DODGE.hi = pick[1];
    e0.tc.side = (pick[0] + pick[1]) / 2 < e0.tc.lat ? -1 : 1;
    const need = lat < pick[0] ? pick[0] - lat : lat > pick[1] ? lat - pick[1] : 0;
    if (need > 1) {                                  // too far across to make it: give itself more time
      const tNeed = Math.sqrt(2 * need / AVOID.aLat) + 0.1, D = Math.max(0, e0.ds - e0.half);
      if (tNeed > e0.tIn) DODGE.vCap = Math.max(50, e0.vt + D / tNeed);
    }
  } else {                                           // no room beside it: wait behind / stop short of it
    const roomL = e0.tc.lat - e0.tc.W / 2 - lo0, roomR = hi0 - (e0.tc.lat + e0.tc.W / 2);
    DODGE.lo = DODGE.hi = roomR > roomL ? hi0 : lo0;
    const D = Math.max(0, e0.ds - e0.half - AVOID.follow);
    DODGE.vCap = e0.vt > 20 ? Math.max(0, e0.vt + D * 1.2) : Math.sqrt(2 * 300 * D);
    e0.tc.side = 0;
  }
  if (DODGE.vCap < ps.vs - 50) DODGE.slipK = Math.min(DODGE.slipK, 0.25);   // hard on the brakes: straighten up first
}
function drawTraffic(k0) {
  if (!TRAFFIC_ART) return;
  for (const tc of TRAF.cars) {
    if (!tc.live) continue;
    const sx = LCX + (tc.x - LCAMX) * k0, sy = LCY + (tc.y - LCAMY) * k0, R = (tc.L + 230) * k0;   // the beams reach ahead
    if (sx < -R || sy < -R || sx > SW + R || sy > SH + R) continue;
    const A = TRAFFIC_ART[tc.kind], L = tc.L, Wd = A.w, on = tc.state !== 'parked';
    const c = Math.cos(tc.a) * k0, s = Math.sin(tc.a) * k0;
    const at = (x, y) => ctx.setTransform(c, s, -s, c, LCX + (x - LCAMX) * k0, LCY + (y - LCAMY) * k0);
    at(tc.x + 2.5, tc.y + 3.5); ctx.globalAlpha = 0.5;
    ctx.drawImage(A.sh, -Wd * A.kx / 2, -L * A.ky / 2, Wd * A.kx, L * A.ky);
    at(tc.x, tc.y);
    if (on) { ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = 0.42; ctx.drawImage(BEAM, -50, -L / 2 - 175, 100, 196); ctx.globalCompositeOperation = 'source-over'; }
    ctx.globalAlpha = 1;
    const px = L * k0; let mi = 0;
    for (let i = 0; i < A.mips.length; i++) if (A.mips[i].height >= px) mi = i;
    ctx.drawImage(A.dark[mi], -Wd / 2, -L / 2, Wd, L);
    const lit = lampLight(tc.x, tc.y);
    if (lit > 0.02) { ctx.globalAlpha = lit; ctx.drawImage(A.lit[mi], -Wd / 2, -L / 2, Wd, L); }
    ctx.globalCompositeOperation = 'lighter';
    if (on) { ctx.globalAlpha = 0.75; ctx.drawImage(GLOW, -Wd / 2 + 1, -L / 2 - 3, 10, 10); ctx.drawImage(GLOW, Wd / 2 - 11, -L / 2 - 3, 10, 10); }
    ctx.globalAlpha = on ? 0.45 + 0.55 * tc.brake : 0.12;             // brake lights
    ctx.drawImage(TAIL, -Wd / 2, L / 2 - 9, 12, 12); ctx.drawImage(TAIL, Wd / 2 - 12, L / 2 - 9, 12, 12);
    ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  }
}

// ---------------------------------------------------------------- particles"""
rep("""
// ---------------------------------------------------------------- particles""", TRAFFIC)

# ---------------------------------------------------------------- wiring
rep("""  if (!TEST.fix) collideCar(dt);""", """  if (!TEST.fix) { collideCar(dt); collideTraffic(); }""")
rep("""  planDrive(dt);
  const n = Math.max(2, Math.ceil(dt * PH.hz - 0.01));""", """  updateTraffic(dt);
  planDrive(dt);
  const n = Math.max(2, Math.ceil(dt * PH.hz - 0.01));""")
rep("""  drawCar(k0);""", """  drawTraffic(k0);
  drawCar(k0);""")
# the plan
rep("""  const auto = aiDriving();
  let thd;""", """  const auto = aiDriving();
  trafficPlan(auto && !car.orbit);
  let thd;""")
rep("""    TGT.latHi = wr - CAR_R - PCTL.margin; TGT.latLo = -(wl - CAR_R - PCTL.margin); }
  TGT.slip = slipTarget(auto, ri);""", """    TGT.latHi = wr - CAR_R - PCTL.margin; TGT.latLo = -(wl - CAR_R - PCTL.margin); }
  if (DODGE.on && DODGE.tIn < AVOID.near) {                       // traffic right there: its side is a wall
    TGT.latLo = Math.max(TGT.latLo, DODGE.lo); TGT.latHi = Math.min(TGT.latHi, DODGE.hi);
    if (TGT.latLo > TGT.latHi) TGT.latLo = TGT.latHi = (TGT.latLo + TGT.latHi) / 2;
  }
  TGT.slip = slipTarget(auto, ri) * DODGE.slipK;""")
rep("""  { const he = Math.abs(wrapAngle(th - ri.p.a)); if (!car.orbit && he > 1.1) TGT.v = Math.min(TGT.v, 230 - 70 * Math.min(1, (he - 1.1) / 0.8)); }   // turned round: slow enough to come back""",
    """  { const he = Math.abs(wrapAngle(th - ri.p.a)); if (!car.orbit && he > 1.1) TGT.v = Math.min(TGT.v, 230 - 70 * Math.min(1, (he - 1.1) / 0.8)); }   // turned round: slow enough to come back
  if (DODGE.vCap < TGT.v) { TGT.v = DODGE.vCap; STATS.slowT += dt; }""")
rep("""  const latT = clamp(goal, -(p.wl - PCTL.edge), p.wr - PCTL.edge);""",
    """  let latT = clamp(goal, -(p.wl - PCTL.edge), p.wr - PCTL.edge);
  if (DODGE.on) latT = DODGE.lo + 3 < DODGE.hi - 3 ? clamp(latT, DODGE.lo + 3, DODGE.hi - 3) : (DODGE.lo + DODGE.hi) / 2;""")
# donuts: not while traffic moves about in the lot
rep("""    if ((toC < ORBIT.lead && lat * AI.padDir < -ORBIT.side) || (toC < 0 && Math.abs(lat) > 30)) {
      const dir = lat < 0 ? 1 : -1;""", """    if ((toC < ORBIT.lead && lat * AI.padDir < -ORBIT.side) || (toC < 0 && Math.abs(lat) > 30)) {
      if (trafficInLot(pd)) { endDonut(); return false; }            // a car is driving through: not now
      const dir = lat < 0 ? 1 : -1;""")
rep("""  if ((AI.swept > AI.padTurns * TAU && facing) || AI.padT > 9 || d > R * 3) {""",
    """  if ((AI.swept > AI.padTurns * TAU && facing) || AI.padT > 9 || d > R * 3 || (trafficInLot(pd) && AI.padT > 0.4)) {""")
# test hooks
rep("""AI_K, AI, ASSIST, ORBIT, DRIFT, PH, PCTL, CTL, TGT,""", """AI_K, AI, ASSIST, ORBIT, DRIFT, PH, PCTL, CTL, TGT, TRAF, DODGE, AVOID,""")

open(P, 'w').write(s)
print('ok', len(s))
