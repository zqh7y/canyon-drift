// ---------------------------------------------------------------- police
// Speed cameras (rare) and patrol cars parked in some of the lots (speed traps): go past either too fast and you are
// WANTED, one star. The police come at you from where you'd expect them: out of a lot up ahead (lights going, waiting
// for you), head-on from up the road (they spin round as you go by), or up from behind (never popping up in view).
// While they can see you the stars climb (every so often, and for every camera or trap you pass and every police car
// you hit): more of them, faster, better through the bends. Out of their sight long enough (longer, the more stars):
// ESCAPED. Let them sit on you: BUSTED.
// camP: chance a stretch has a camera; trapP: chance a lot has a patrol car in it; limit: km/h (kmh: per px/s);
// near: this close and they are on you; sight: this close (or on screen) and they can see you
const COP = { block: 64, camP: 0.05, trapP: 0.09, limit: 60, kmh: 0.27, near: 125, sight: 720, A: 330, B: 680,
  chase: false, stars: 0, starT: 0, starPop: 0, bust: 0, esc: 0, seen: false, t: 0, cars: [], lots: new Set(), lastI: -1, cool: 0,
  flash: 0, fx: 0, fy: 0, pullT: 0, spawnT: 0, res: '', resSub: '', resCol: '#fff', resT: 0, showT: 0,
  stats: { flashes: 0, traps: 0, chases: 0, busted: 0, escaped: 0, stars: 0, fromLot: 0, headOn: 0, behind: 0 } };
const copVmax = () => 520 + 32 * COP.stars, copLat = () => 188 + 20 * COP.stars;
const copWant = () => Math.min(4, COP.stars);
// ---- the cameras: a stretch's camera (or none), at its straightest point, decided once the whole stretch is built
const CAMC = new Map();
function camOf(blk) {
  if (CAMC.has(blk)) return CAMC.get(blk);
  const P = road.pts, i0 = blk * COP.block + 8, i1 = (blk + 1) * COP.block - 8;
  if (i1 >= road.fin) return null;
  let c = null;
  if (nh(blk, 611) < COP.camP) {
    let bi = -1, bk = 1e9;
    for (let i = i0; i <= i1; i += 2) if (P[i].k < bk) { bk = P[i].k; bi = i; }
    const p = P[bi];
    if (bk < 0.003 && p.s > START_BACK + 3500 && !(p.dirt > 0.5) && !padHalfWidth(p.s) && !padAt(p.x, p.y, 260) && !(p.sk > 0.5 && nh(blk, 521) < TORII.tunnelP))
      c = { i: bi, p, side: nh(blk, 612) < 0.5 ? -1 : 1 };
  }
  CAMC.set(blk, c);
  return c;
}
const camAt = i => { const c = camOf((i / COP.block) | 0); return c && c.i === i ? c : null; };
function camsIn(runs) {
  const out = [];
  for (const [i0, i1] of runs) for (let b = (i0 / COP.block) | 0; b <= ((i1 / COP.block) | 0); b++) { const c = camOf(b); if (c && c.i >= i0 && c.i <= i1 && !out.includes(c)) out.push(c); }
  return out;
}
const camPt = (c, lat, along) => { const p = c.p, w = c.side < 0 ? p.wl : p.wr; return [p.x + p.nx * c.side * (w + lat) + p.tx * along, p.y + p.ny * c.side * (w + lat) + p.ty * along]; };
// on the map: the limit sign a little before it, then a pole outside the rail with an arm over the edge of the road and
// a light grey camera on the end, looking back down the road at whoever is coming
function drawCams(g, cams) {
  g.lineCap = 'round';
  for (const c of cams) {
    const [sx, sy] = camPt(c, 11, -74);
    g.fillStyle = 'rgba(0,0,0,0.5)'; g.beginPath(); g.arc(sx + 2, sy + 2.5, 7.2, 0, TAU); g.fill();
    g.fillStyle = '#d9342b'; g.beginPath(); g.arc(sx, sy, 7.2, 0, TAU); g.fill();
    g.fillStyle = '#f3f2ec'; g.beginPath(); g.arc(sx, sy, 5, 0, TAU); g.fill();
    g.fillStyle = '#25262b'; g.fillRect(sx - 2.6, sy - 1.6, 1.6, 3.2); g.fillRect(sx + 0.6, sy - 1.6, 1.8, 3.2);   // "60", as much as shows
    const [px, py] = camPt(c, 10, 0), [ax, ay] = camPt(c, -18, 0);
    g.strokeStyle = 'rgba(0,0,0,0.5)'; g.lineWidth = 3.6; g.beginPath(); g.moveTo(px + 2, py + 3); g.lineTo(ax + 2, ay + 3); g.stroke();
    g.strokeStyle = '#b4bac4'; g.lineWidth = 3; g.beginPath(); g.moveTo(px, py); g.lineTo(ax, ay); g.stroke();
    g.fillStyle = '#5a5f68'; g.beginPath(); g.arc(px, py, 3.8, 0, TAU); g.fill();
    const box = (l0, l1, a0, a1) => { const q = [camPt(c, l0, a0), camPt(c, l1, a0), camPt(c, l1, a1), camPt(c, l0, a1)]; g.beginPath(); g.moveTo(q[0][0], q[0][1]); for (let m = 1; m < 4; m++) g.lineTo(q[m][0], q[m][1]); g.closePath(); };
    box(-26, -8, -11, 8); g.fillStyle = 'rgba(0,0,0,0.45)'; g.fill();
    box(-27, -9, -12, 7); g.fillStyle = '#d3d8e0'; g.fill();                 // a light grey box (it shows up at night)
    box(-27, -9, 2, 7); g.fillStyle = '#9aa1ac'; g.fill();
    box(-24, -12, -14, -12); g.fillStyle = '#0d0f13'; g.fill();              // the lens end
  }
  g.lineCap = 'butt';
}
const speeding = () => car.speed * COP.kmh > COP.limit;
// the camera you just went past: too fast, and it flashes
function checkCams() {
  const h = car.hint;
  if (COP.lastI < 0 || h < COP.lastI || h - COP.lastI > 60 || car.orbit) { COP.lastI = h; return; }
  for (let i = COP.lastI + 1; i <= h; i++) { const c = camAt(i); if (c) camFire(c); }
  COP.lastI = h;
}
function camFire(c) {
  if (!speeding()) return;
  [COP.fx, COP.fy] = camPt(c, -18, -13);
  COP.flash = 1; COP.stats.flashes++;
  pop('SPEED CAMERA  ' + Math.round(car.speed * COP.kmh) + ' km/h', '#ff6b5e', true);
  offence();
}
// you broke the law where they could see it: wanted (or more wanted)
function offence() {
  if (!COP.chase) {
    if (COP.cool > 0) return false;
    Object.assign(COP, { chase: true, stars: 1, starT: 0, starPop: 1, bust: 0, esc: 0, seen: false, t: 0, spawnT: 0.6, showT: 0 });
    COP.stats.chases++; COP.stats.stars = Math.max(COP.stats.stars, 1);
    return true;
  }
  addStar();
  return true;
}
function addStar() {
  if (COP.stars >= 5) return;
  COP.stars++; COP.starT = 0; COP.starPop = 1; COP.spawnT = Math.min(COP.spawnT, 0.8);
  COP.stats.stars = Math.max(COP.stats.stars, COP.stars);
  pop('WANTED  ' + '★'.repeat(COP.stars), '#ffd36a');
}
function copHit() { if (!COP.chase) offence(); else { addStar(); COP.bust = Math.min(1, COP.bust + 0.25); } }
// a patrol car: like a traffic car, plus what the police need
function copNew(state, s, lat, dir, v, lights) {
  const c = newTraffic(), k = (rand() * POLICE_KINDS.length) | 0;
  Object.assign(c, { cop: true, live: true, kind: POLICE_KINDS[k], L: TRAF_LEN[POLICE_KINDS[k]], W: TRAF_W[POLICE_KINDS[k]], dir, state, v,
    ph: rand(), quit: '', qT: 0, dark: !lights, wing: 0, tT: 0, turnDir: 1, trap: false, ambush: false, pad: null, spot: null });
  c.wb = c.L * 0.6;
  setTrafficAt(c, s, lat);
  COP.cars.push(c);
  return c;
}
const copActive = c => !c.quit && !(c.state === 'parked' && c.dark);
// where the next one comes from: out of a lot up ahead, head-on from up the road, or up from behind; never in view
function copSpawn() {
  const P = road.pts, ps = playerRoad(), sEnd = P[road.fin - 1].s - 60, wings = [0, 1, -1, 0];
  const wing = wings[COP.cars.filter(copActive).length % 4];
  const tries = rand() < 0.5 ? ['lot', 'head', 'back'] : ['head', 'lot', 'back'];
  for (const how of tries) {
    if (how === 'lot') {                       // a lot ahead: it waits there, lights going, and pulls out as you pass
      for (const pd of road.pads) {
        const d = pd.s - ps.s;
        if (d < 500 || d > 2300 || pd.s > sEnd || COP.cars.some(c => c.pad === pd)) continue;
        const sp = freeSpot(pd, 1) || freeSpot(pd, -1);
        if (!sp) continue;
        const ss = pd.s + sp.u, lat = sp.side * (pd.hw - 28), r = roadAt(ss);
        if (!offScreen(r.x + r.nx * lat, r.y + r.ny * lat)) continue;
        const c = copNew('parked', ss, lat, 1, 0, true);
        c.ambush = true; c.pad = pd; c.spot = sp; sp.car = c; c.wing = wing; COP.stats.fromLot++;
        return c;
      }
    } else if (how === 'head') {               // head-on from up the road, on its side, slowing as it comes
      const s = ps.s + 1700 + rand() * 400;
      if (s > sEnd) continue;
      const r = roadAt(s), lat = -Math.max(TRAF.lane, r.hw * 0.55);
      if (padAt(r.x, r.y, 80) || !offScreen(r.x + r.nx * lat, r.y + r.ny * lat)) continue;
      const c = copNew('oncoming', s, lat, -1, 300, true);
      c.wing = wing; COP.stats.headOn++;
      return c;
    } else {                                   // from behind: far enough back to be out of view
      const lo = P[(road.trimmed || 0) + 3].s + 30;
      for (let back = 900; back < 2600; back += 150) {
        const s = ps.s - back;
        if (s < lo) break;
        const r = roadAt(s);
        if (!offScreen(r.x, r.y) || Math.hypot(r.x - car.x, r.y - car.y) < 760) continue;
        const c = copNew('chase', s, 0, 1, clamp(ps.vs + 120, 220, copVmax()), true);
        c.wing = wing; COP.stats.behind++;
        return c;
      }
    }
  }
  return null;
}
// the patrol cars waiting in some lots (speed traps): set up before you can see the lot
function copLots() {
  const ps = playerRoad();
  for (const pd of road.pads) {
    const d = pd.s - ps.s;
    if (d < 1300 || d > 2800 || COP.lots.has(pd)) continue;
    COP.lots.add(pd); if (COP.lots.size > 60) COP.lots.delete(COP.lots.values().next().value);
    if (nh(Math.round(pd.s), 701) > COP.trapP || pd.s > road.pts[road.fin - 1].s - 60) continue;
    const sp = freeSpot(pd, 1) || freeSpot(pd, -1);
    if (!sp) continue;
    const ss = pd.s + sp.u, lat = sp.side * (pd.hw - 28), r = roadAt(ss);
    if (!offScreen(r.x + r.nx * lat, r.y + r.ny * lat)) continue;
    const c = copNew('parked', ss, lat, 1, 0, false);
    c.trap = true; c.pad = pd; c.spot = sp; sp.car = c;
  }
}
function copEnd(how) {
  COP.chase = false; COP.cool = 12; COP.bust = 0; COP.esc = 0;
  for (const c of COP.cars) if (!c.quit) { c.quit = how; c.qT = 0; if (c.state === 'parked' && c.dark) c.quit = 'gone'; }
}
function copBust() {
  const fine = Math.min(SCORE.total, 1000 * COP.stars + Math.round(SCORE.total * 0.0005) * 100);
  SCORE.total -= fine; SCORE.chain = 0; SCORE.shown = 0; SCORE.combo = 1; SCORE.lastDir = 0;
  Object.assign(COP, { res: 'BUSTED', resSub: (fine ? '−' + fmtN(fine) + '  ·  ' : '') + 'combo lost', resCol: '#ff5a4e', resT: 2.8, pullT: 1.8 });
  COP.stats.busted++; cam.shake = Math.min(1, cam.shake + 0.35);
  copEnd('bust');
}
function copEscape() {
  const bonus = 2000 * COP.stars + 1000 * COP.stars * COP.stars;
  SCORE.total += bonus;
  Object.assign(COP, { res: 'ESCAPED', resSub: '★'.repeat(COP.stars) + '   +' + fmtN(bonus), resCol: '#5dff9a', resT: 2.8 });
  COP.stats.escaped++;
  copEnd('gone');
}
function copRelease(c) { if (c.spot && c.spot.car === c) c.spot.car = null; c.spot = null; c.pad = null; }
function updateCops(dt) {
  COP.flash = Math.max(0, COP.flash - dt * 2.6); COP.cool = Math.max(0, COP.cool - dt); COP.starPop = Math.max(0, COP.starPop - dt * 2.5);
  if (COP.resT > 0) COP.resT -= dt;
  if (LAB.on) { if (COP.cars.length || COP.chase) { for (const c of COP.cars) copRelease(c); COP.cars.length = 0; COP.chase = false; COP.stars = 0; } COP.pullT = 0; COP.lastI = -1; return; }
  checkCams(); copLots();
  if (COP.pullT > 0) { COP.pullT -= dt; car.cruiseMul = 0.02; }      // busted: pulled over for a moment
  if (COP.chase) { COP.spawnT -= dt; if (COP.spawnT <= 0) { COP.spawnT = 3; if (COP.cars.filter(copActive).length < copWant()) copSpawn(); } }
  if (!COP.cars.length) { if (COP.chase) { COP.t += dt; if (COP.t > 15) copEscape(); } return; }
  const P = road.pts, ps = playerRoad(), lo = road.trimmed || 0, sTrim = P[lo].s + 40, sEnd = P[road.fin - 1].s - 40, vMax = copVmax(), aLat = copLat();
  let near = 1e9, sight = false;
  for (let n = COP.cars.length - 1; n >= 0; n--) {
    const c = COP.cars[n], gap = ps.s - c.s;                         // + : you are ahead of it
    const parkedOff = c.state === 'parked' && c.dark;
    if (c.s < sTrim || c.s > sEnd || ((c.quit || parkedOff) && gap > 900 && offScreen(c.x, c.y)) || (c.quit && gap < -900 && offScreen(c.x, c.y))) { copRelease(c); COP.cars.splice(n, 1); continue; }
    const r = roadAt(c.s), hw = r.hw, i0 = r.i;
    // ---- waiting in a lot: a trap goes for you if you pass too fast; an ambush goes as soon as you pass
    if (c.state === 'parked') {
      c.v = 0; c.brake = 1;
      if (gap > 15 && gap < 500 && !c.quit) {
        let go = c.ambush && COP.chase;
        if (c.trap && speeding() && COP.cool <= 0) { if (offence()) { COP.stats.traps++; go = true; pop('POLICE!', '#ff6b5e', true); } }
        if (c.trap) c.trap = false;
        if (go) { c.state = 'chase'; c.dark = false; c.v = 30; copRelease(c); steerTo(c, clamp(ps.lat, -(hw - 16), hw - 16), 120); }
      }
      if (c.state === 'parked') { if (!c.dark && !c.quit) { near = Math.min(near, Math.hypot(c.x - car.x, c.y - car.y)); sight = sight || Math.hypot(c.x - car.x, c.y - car.y) < COP.sight; } continue; }
    }
    // ---- head-on: on its side of the road, slowing as you come; once you are by, it spins round after you
    if (c.state === 'oncoming') {
      const dP = c.s - ps.s;                                           // how far up the road it still is
      let v0 = c.quit ? 0 : dP < 500 ? 170 : 300;
      const edge = -(hw - c.W / 2 - 6);
      if (Math.abs(c.goal - edge) > 4 && dP < 900) steerTo(c, edge, 80);
      if (Math.abs(ps.lat - c.lat) < c.W / 2 + halfAcross(ps.ang) + 8 && dP > 0 && dP < 260) v0 = 0;   // you are coming right at it: it stops
      c.v = Math.max(0, c.v + clamp((v0 - c.v) * 3, -COP.B, COP.A) * dt);
      if (gap > 10 && !c.quit) { c.state = 'turn'; c.tT = 0; c.turnDir = (c.lat < 0 ? 1 : -1); }
    }
    if (c.state === 'turn') {                                        // the spin: brakes on, back end round, tyres smoking
      c.tT += dt; c.v = Math.max(0, c.v - 900 * dt);
      c.a += c.turnDir * Math.PI / 0.75 * dt;
      if (rand() < dt * 30) emitSmoke(c.x - Math.sin(c.a) * c.L * 0.35, c.y + Math.cos(c.a) * c.L * 0.35, 0.5);
      if (c.tT >= 0.75) { c.state = 'chase'; c.dir = 1; c.a = r.a; c.v = 60; c.steer = 0; c.trans = null; c.goal = c.lat; }
      trafficRoadPos(c);
      near = Math.min(near, Math.hypot(c.x - car.x, c.y - car.y)); sight = true;
      continue;
    }
    if (c.state === 'chase') {
      // the speed it wants: close in fast, then sit on your tail (busted: stop just behind you; gave up: stop)
      const G = (80 + 0.22 * Math.max(0, ps.vs)) * (c.wing ? 0.7 : 1);
      let v0 = c.quit ? (c.quit === 'bust' && COP.pullT > 0 ? ps.vs + 2 * (gap - 130) : 0) : gap > 0 ? ps.vs + clamp(1.4 * (gap - G), -220, 460) : ps.vs - 90;
      v0 = clamp(v0, 0, vMax);
      for (let j = 2, m = Math.min(72, 8 + ((c.v * c.v / (2 * COP.B)) / DS) | 0); j <= m; j += 2) {   // slower for the bends ahead
        const k = P[clamp(i0 + j, lo, road.fin - 1)].k || 0;
        if (k < 2e-4) continue;
        const v2 = aLat / k + 2 * COP.B * 0.6 * Math.max(0, j * DS - 12);
        if (v2 < v0 * v0) v0 = Math.sqrt(v2);
      }
      const room = (lat, d, w2, vo) => { if (d < 300 && d > -30 && Math.abs(lat - c.lat) < w2) v0 = Math.min(v0, Math.max(0, vo) + Math.sqrt(2 * COP.B * 0.6 * Math.max(0, d - 0.12 * c.v))); };
      room(ps.lat, gap - c.L / 2 - halfAlong(ps.ang) - 10, c.W / 2 + halfAcross(ps.ang) + 6, ps.vs);   // never into the back of you
      let goal = gap > 260 || c.quit ? -Math.sign(r.ks) * (hw - 22) * clamp((r.k - 0.0012) / 0.004, 0, 1) : ps.lat + c.wing * 52;
      if (c.quit) goal = (c.wing || 1) * (hw - 16);                     // given up: over to the side
      else if (gap < 20) goal = (ps.lat > 0 ? -1 : 1) * (hw - 16);     // got ahead of you: out of your way, and let you by
      for (const o of TRAF.cars) {
        if (!o.live) continue;
        const d = o.s - c.s, w2 = (o.W + c.W) / 2 + 8;
        if (d < -20 || d > 260) continue;
        if (Math.abs(o.lat - goal) < w2) goal = o.lat >= 0 ? o.lat - w2 - 2 : o.lat + w2 + 2;   // round it on the other side
        room(o.lat, d - (o.L + c.L) / 2 - 8, (o.W + c.W) / 2 + 2, o.state === 'parked' ? 0 : o.dir > 0 ? o.v : -o.v);
      }
      goal = clamp(goal, -(hw - 12), hw - 12);
      if (Math.abs(goal - c.goal) > 4) steerTo(c, goal, 40 + c.v * 0.45);
      const acc = clamp((v0 - c.v) * 4, -COP.B, COP.A + 20 * COP.stars);
      c.v = Math.max(0, c.v + acc * dt);
      c.brake += ((acc < -40 || c.v < 3 ? 1 : 0) - c.brake) * Math.min(1, dt * 10);
    }
    // steering, as the traffic does: at a point on its path a little way ahead
    const Ld = clamp(20 + 0.5 * c.v, 26, 130), st = c.s + c.dir * Ld, lt = pathLat(c, st), rt = roadAt(st);
    const dx = rt.x + rt.nx * lt - c.x, dy = rt.y + rt.ny * lt - c.y, dist = Math.hypot(dx, dy) || 1;
    const want = clamp(Math.atan(2 * c.wb * Math.sin(wrapAngle(Math.atan2(dx, -dy) - c.a)) / dist), -0.62, 0.62);
    c.steer += clamp(want - c.steer, -3 * dt, 3 * dt);
    c.a += (c.v * Math.tan(c.steer) / c.wb + c.yawV) * dt; c.yawV *= Math.exp(-3 * dt);
    c.x += (Math.sin(c.a) * c.v + c.sx) * dt; c.y += (-Math.cos(c.a) * c.v + c.sy) * dt;
    const kk = Math.exp(-4 * dt); c.sx *= kk; c.sy *= kk;
    trafficRoadPos(c);
    if (c.trans && (c.s - c.trans.s0) * c.dir > c.trans.len + 20) c.trans = null;
    if (c.quit) { c.qT += dt; if (c.quit === 'gone' && c.qT > 1.5) c.dark = true; continue; }
    const d = Math.hypot(c.x - car.x, c.y - car.y);
    near = Math.min(near, d); sight = sight || d < COP.sight || !offScreen(c.x, c.y);
  }
  if (!COP.chase) return;
  // in their sight the stars climb; out of it long enough (longer, the more stars) and you got away; on you: busted
  COP.t += dt; COP.sightNow = sight;
  if (sight) { COP.seen = true; COP.starT += dt; if (COP.starT > 20) addStar(); }
  const slow = car.speed < 70;
  if (near < COP.near) COP.bust += dt * (0.3 + 0.06 * COP.stars) * (slow ? 2.2 : 1);
  else if (slow && near < 260) COP.bust += dt * 0.5;
  else COP.bust = Math.max(0, COP.bust - dt * 0.2);
  if (!sight && COP.seen) COP.esc += dt / (5 + 3 * COP.stars);
  else if (sight) COP.esc = Math.max(0, COP.esc - dt * 0.35);
  if (!COP.seen && COP.t > 15) COP.esc = 1;                           // they never even found you
  if (COP.bust >= 1) copBust(); else if (COP.esc >= 1) copEscape();
}
// the patrol cars: drawn like the traffic, then the light bar (red, blue: two flashes each) and its light all around
function drawCops(k0) {
  if (!COP.cars.length || !TRAFFIC_ART) return;
  const blinkOn = (T * 1.5) % 1 < 0.55;
  for (const c of COP.cars) {
    drawTrafficCar(c, k0, blinkOn);
    if (c.dark) continue;
    const sx = LCX + (c.x - LCAMX) * k0, sy = LCY + (c.y - LCAMY) * k0;
    if (sx < -220 || sy < -220 || sx > SW + 220 || sy > SH + 220) continue;
    const ph = (T * 2.1 + c.ph) % 1, on = p0 => (ph >= p0 && ph < p0 + 0.16) || (ph >= p0 + 0.22 && ph < p0 + 0.38);
    const A = COP_ART[c.kind - POLICE_KINDS[0]], Wd = TRAFFIC_ART[c.kind].w, ly = -c.L / 2 + A[2] * c.L;
    const cs = Math.cos(c.a) * k0, sn = Math.sin(c.a) * k0;
    ctx.setTransform(cs, sn, -sn, cs, sx, sy); ctx.globalCompositeOperation = 'lighter';
    for (const [lit, x, img] of [[on(0), -0.16 * Wd, RED_GLOW], [on(0.5), 0.16 * Wd, BLUE_GLOW]]) {
      ctx.globalAlpha = lit ? 1 : 0.35; ctx.drawImage(img, x - 9, ly - 9, 18, 18);
      if (lit) { ctx.globalAlpha = 0.62; ctx.drawImage(img, x - 95, ly - 95, 190, 190); }
    }
    ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  }
}
function drawStar(x, y, r, fill, a) {
  ctx.globalAlpha = a; ctx.beginPath();
  for (let k = 0; k < 10; k++) { const an = -Math.PI / 2 + k * Math.PI / 5, rr = k % 2 ? r * 0.46 : r; ctx.lineTo(x + Math.cos(an) * rr, y + Math.sin(an) * rr); }
  ctx.closePath();
  ctx.lineJoin = 'round'; ctx.lineWidth = Math.max(1.5, r * 0.22); ctx.strokeStyle = 'rgba(8,10,16,0.9)'; ctx.stroke();
  ctx.fillStyle = fill; ctx.fill();
}
// on screen: the camera's flash, the police glow at the edge where they are coming from, the stars, the bar, the verdict
function drawPoliceHud() {
  const u = PX, cx = SW / 2, k0 = LZ;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (COP.flash > 0) {
    const fx = LCX + (COP.fx - LCAMX) * k0, fy = LCY + (COP.fy - LCAMY) * k0, r = (180 + 120 * (1 - COP.flash)) * k0;
    ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = COP.flash; ctx.drawImage(FLASH, fx - r, fy - r, r * 2, r * 2);
    ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 0.42 * COP.flash * COP.flash; ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, SW, SH);
  }
  ctx.globalCompositeOperation = 'lighter';
  for (const c of COP.cars) {
    if (c.dark || c.quit) continue;
    const sx = LCX + (c.x - LCAMX) * k0, sy = LCY + (c.y - LCAMY) * k0;
    if (sx > 0 && sy > 0 && sx < SW && sy < SH) continue;
    const ex = clamp(sx, 0, SW), ey = clamp(sy, 0, SH), d = Math.hypot(sx - ex, sy - ey), r = 120 * u, red = (T * 2.1 + c.ph) % 1 < 0.5;
    ctx.globalAlpha = 0.65 * clamp(1 - d / (700 * k0), 0.15, 1); ctx.drawImage(red ? RED_GLOW : BLUE_GLOW, ex - r, ey - r, r * 2, r * 2);
  }
  ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
  // the stars, top right: lit for how wanted you are; blinking while they can't see you; fading once it's over
  const showing = COP.chase || COP.resT > 0;
  COP.showT = clamp((COP.showT || 0) + (showing ? 0.08 : -0.04), 0, 1);
  if (COP.showT > 0 && COP.stars > 0) {
    const r = 10.5 * u, gap = 25 * u, y0 = 22 * u, blink = COP.chase && !COP.sightNow && COP.seen && (T * 3) % 1 < 0.45;
    for (let i = 0; i < 5; i++) {
      const x = SW - 16 * u - (4 - i) * gap, lit = i < COP.stars, pop = lit && i === COP.stars - 1 ? 1 + 0.7 * COP.starPop : 1;
      drawStar(x, y0, r * pop, lit ? (blink ? 'rgba(255,240,190,0.35)' : '#ffe9a6') : 'rgba(30,34,44,0.55)', COP.showT * (lit ? 1 : 0.8));
    }
  }
  const text = (t, x, y, size, col, a, al) => {
    ctx.globalAlpha = a; ctx.textAlign = al || 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
    ctx.font = 'italic 800 ' + Math.round(size * u) + 'px system-ui, -apple-system, Segoe UI, sans-serif';
    ctx.lineWidth = Math.max(2, size * u * 0.16); ctx.strokeStyle = 'rgba(8,10,16,0.85)'; ctx.strokeText(t, x, y); ctx.fillStyle = col; ctx.fillText(t, x, y);
  };
  // the bar: BUSTED fills to the left while they are on you, ESCAPE to the right while they can't see you
  if (COP.chase) {
    const y = 121 * u, w = 160 * u, h = 7 * u, x0 = cx - w / 2, red = (T * 2.1) % 1 < 0.5;
    text(COP.sightNow ? 'POLICE' : 'LOSING THEM…', cx, y - 13 * u, 11, COP.sightNow ? (red ? '#ff5a52' : '#74a9ff') : '#7dffb0', 1);
    ctx.globalAlpha = 0.8; ctx.fillStyle = 'rgba(8,10,16,0.8)'; ctx.fillRect(x0 - 2 * u, y - h / 2 - 2 * u, w + 4 * u, h + 4 * u);
    ctx.globalAlpha = 0.25; ctx.fillStyle = '#ff5a52'; ctx.fillRect(x0, y - h / 2, w / 2, h); ctx.fillStyle = '#3dff8a'; ctx.fillRect(cx, y - h / 2, w / 2, h);
    ctx.globalAlpha = 1; ctx.fillStyle = '#ff3b30'; ctx.fillRect(cx - COP.bust * w / 2, y - h / 2, COP.bust * w / 2, h);
    ctx.fillStyle = '#3dff8a'; ctx.fillRect(cx, y - h / 2, COP.esc * w / 2, h);
    ctx.fillStyle = '#ffffff'; ctx.fillRect(cx - 1 * u, y - h / 2 - 2 * u, 2 * u, h + 4 * u);
    text('BUSTED', x0 - 6 * u, y, 8, '#ff7a70', 0.95, 'right');
    text('ESCAPE', x0 + w + 6 * u, y, 8, '#7dffb0', 0.95, 'left');
  }
  if (COP.resT > 0) {
    const a = Math.min(1, COP.resT * 2, (2.8 - COP.resT) * 5);
    text(COP.res, cx, 186 * u, 30, COP.resCol, a);
    text(COP.resSub, cx, 212 * u, 12, '#e9edf5', a * 0.9);
  }
  ctx.globalAlpha = 1; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
}

