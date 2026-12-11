# Police: speed cameras beside the road now and then; pass one too fast and it flashes, and patrol cars come after
# you from behind with their lights going. A bar fills toward ESCAPED (stay well ahead: a bonus) or BUSTED (they sit
# on you, or you slow right down with them close: a fine, your combo gone, and you are pulled over for a moment).
import sys
p = sys.argv[1]; s = open(p).read()
def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count: sys.exit(f'pattern found {n}x (want {count}): {old[:90]!r}')
    s = s.replace(old, new)

# ------------------------------------------------------------------ art
rep("""for (let i = 0; i < 6; i++) NAMES.push('sakura_' + i);""", """for (let i = 0; i < 6; i++) NAMES.push('sakura_' + i);
for (let i = 0; i < 3; i++) NAMES.push('police_' + i);""")
rep("""  TRAFFIC_ART = TRAF_LEN.map((len, i) => carArt(i < CAR_KINDS.length ? IMG['traffic_' + i] : IMG['offroad_' + (i - CAR_KINDS.length)], len));""",
    """  TRAFFIC_ART = TRAF_LEN.map((len, i) => carArt(i >= POLICE_KINDS[0] ? IMG['police_' + (i - POLICE_KINDS[0])] : i < CAR_KINDS.length ? IMG['traffic_' + i] : IMG['offroad_' + (i - CAR_KINDS.length)], len));""")
rep("""  AMBER = radial(32, [[0, 'rgba(255,214,120,1)'], [0.35, 'rgba(255,170,50,0.55)'], [1, 'rgba(255,140,20,0)']]);""",
    """  AMBER = radial(32, [[0, 'rgba(255,214,120,1)'], [0.35, 'rgba(255,170,50,0.55)'], [1, 'rgba(255,140,20,0)']]);
  RED_GLOW = radial(64, [[0, 'rgba(255,70,60,1)'], [0.35, 'rgba(255,40,40,0.5)'], [1, 'rgba(255,20,20,0)']]);
  BLUE_GLOW = radial(64, [[0, 'rgba(120,170,255,1)'], [0.35, 'rgba(60,120,255,0.5)'], [1, 'rgba(40,90,255,0)']]);
  FLASH = radial(64, [[0, 'rgba(255,255,255,1)'], [0.3, 'rgba(240,246,255,0.55)'], [1, 'rgba(225,238,255,0)']]);""")
rep("""let SAKURA = null, SAK_TEX = null, PETALS = null, PETAL_PILES = null, PINK_GLOW = null;""",
    """let SAKURA = null, SAK_TEX = null, PETALS = null, PETAL_PILES = null, PINK_GLOW = null, RED_GLOW = null, BLUE_GLOW = null, FLASH = null;""")
rep("""const OFF_KINDS = OFF_ART.map((a, i) => { TRAF_LEN.push(a[0]); TRAF_W.push(a[0] * a[1]); return CAR_KINDS.length + i; });""",
    """const OFF_KINDS = OFF_ART.map((a, i) => { TRAF_LEN.push(a[0]); TRAF_W.push(a[0] * a[1]); return CAR_KINDS.length + i; });
// the patrol cars (assets/police_N.png, made in Gemini): length, width per length, where the light bar is (from the front)
const COP_ART = [[60, 104 / 200, 0.612], [60, 100 / 200, 0.578], [63, 108 / 200, 0.427]];
const POLICE_KINDS = COP_ART.map(a => { TRAF_LEN.push(a[0]); TRAF_W.push(a[0] * a[1]); return TRAF_LEN.length - 1; });""")

# ------------------------------------------------------------------ the cameras, the chase
rep("""// the stretches of these runs that are dirt road
function dirtRuns(runs) {""", r"""// ---------------------------------------------------------------- police
// block: road points per stretch; camP: the chance a stretch has a speed camera (on a straight, away from the lots, not on
// the dirt); limit: km/h (kmh: km/h per px/s); max: patrol cars at most; back: how far behind you they turn up;
// vMax/aLat/A/B: their top speed, cornering, pick-up and braking; near: this close and they are on you
const COP = { block: 64, at: 20, camP: 0.085, limit: 80, kmh: 0.27, max: 3, back: 820, vMax: 560, aLat: 205, A: 320, B: 640, near: 72,
  chase: false, seen: false, heat: 0, meter: 0, t: 0, cars: [], lastI: -1, cool: 0, flash: 0, fx: 0, fy: 0, pullT: 0,
  res: '', resSub: '', resCol: '#fff', resT: 0, stats: { flashes: 0, chases: 0, busted: 0, escaped: 0 } };
function camAt(i) {
  const P = road.pts, p = P[i];
  if (!p || i >= road.fin || i % COP.block !== COP.at) return null;
  const blk = (i / COP.block) | 0;
  if (nh(blk, 611) > COP.camP || p.s < START_BACK + 3500 || p.k > 0.0016 || p.dirt > 0.5 || padHalfWidth(p.s) || padAt(p.x, p.y, 260)) return null;
  if (p.sk > 0.5 && nh(blk, 521) < TORII.tunnelP) return null;           // not in a tunnel of torii
  return { i, p, side: nh(blk, 612) < 0.5 ? -1 : 1 };
}
function camsIn(runs) {
  const out = [];
  for (const [i0, i1] of runs) for (let i = i0 - (i0 % COP.block) + COP.at; i <= i1; i += COP.block) { const c = i >= i0 ? camAt(i) : null; if (c) out.push(c); }
  return out;
}
const camPt = (c, lat, along) => { const p = c.p, w = c.side < 0 ? p.wl : p.wr; return [p.x + p.nx * c.side * (w + lat) + p.tx * along, p.y + p.ny * c.side * (w + lat) + p.ty * along]; };
// on the map: the limit sign a little before it, then a pole outside the rail with an arm over the edge of the road and
// the camera on the end, looking back down the road at whoever is coming
function drawCams(g, cams) {
  g.lineCap = 'round';
  for (const c of cams) {
    const [sx, sy] = camPt(c, 11, -74);
    g.fillStyle = 'rgba(0,0,0,0.5)'; g.beginPath(); g.arc(sx + 2, sy + 2.5, 7.2, 0, TAU); g.fill();
    g.fillStyle = '#d9342b'; g.beginPath(); g.arc(sx, sy, 7.2, 0, TAU); g.fill();
    g.fillStyle = '#f3f2ec'; g.beginPath(); g.arc(sx, sy, 5, 0, TAU); g.fill();
    g.fillStyle = '#25262b'; g.fillRect(sx - 2.6, sy - 1.6, 1.6, 3.2); g.fillRect(sx + 0.6, sy - 1.6, 1.8, 3.2);   // "80", as much as shows
    const [px, py] = camPt(c, 10, 0), [ax, ay] = camPt(c, -16, 0);
    g.strokeStyle = 'rgba(0,0,0,0.5)'; g.lineWidth = 3.6; g.beginPath(); g.moveTo(px + 2, py + 3); g.lineTo(ax + 2, ay + 3); g.stroke();
    g.strokeStyle = '#8b909a'; g.lineWidth = 2.6; g.beginPath(); g.moveTo(px, py); g.lineTo(ax, ay); g.stroke();
    g.fillStyle = '#3b3f47'; g.beginPath(); g.arc(px, py, 3.6, 0, TAU); g.fill();
    const box = (l0, l1, a0, a1) => { const q = [camPt(c, l0, a0), camPt(c, l1, a0), camPt(c, l1, a1), camPt(c, l0, a1)]; g.beginPath(); g.moveTo(q[0][0], q[0][1]); for (let m = 1; m < 4; m++) g.lineTo(q[m][0], q[m][1]); g.closePath(); };
    box(-22, -11, -8, 5); g.fillStyle = 'rgba(0,0,0,0.45)'; g.translate(2, 3); g.fill(); g.translate(-2, -3);
    box(-22, -11, -8, 5); g.fillStyle = '#2c3038'; g.fill();
    box(-20, -13, -10, -8); g.fillStyle = '#0f1115'; g.fill();
  }
  g.lineCap = 'butt';
}
// the camera you just went past: too fast, and it flashes (and, unless they have only just let you go, the police come)
function checkCams() {
  const h = car.hint;
  if (COP.lastI < 0 || h < COP.lastI || h - COP.lastI > 60 || car.orbit) { COP.lastI = h; return; }
  for (let i = COP.lastI + 1; i <= h; i++) if (i % COP.block === COP.at) { const c = camAt(i); if (c) camFire(c); }
  COP.lastI = h;
}
function camFire(c) {
  const kmh = Math.round(car.speed * COP.kmh);
  if (kmh <= COP.limit) return;
  [COP.fx, COP.fy] = camPt(c, -16, -9);
  COP.flash = 1; COP.stats.flashes++;
  pop('SPEED CAMERA  ' + kmh + ' km/h', '#ff6b5e', true);
  if (COP.cool > 0) return;
  if (!COP.chase) { COP.chase = true; COP.seen = false; COP.meter = 0; COP.t = 0; COP.heat = 1; COP.stats.chases++; copSpawn(0); if (rand() < 0.35) copSpawn(1); }
  else if (COP.heat < COP.max) { COP.heat++; copSpawn(COP.heat % 2 ? 1 : -1); }
}
function copSpawn(side) {
  if (COP.cars.filter(c => !c.quit).length >= COP.max) return;
  const P = road.pts, ps = playerRoad(), s = Math.max(P[(road.trimmed || 0) + 3].s + 30, ps.s - COP.back - Math.abs(side) * 200);
  const c = newTraffic(), k = (rand() * POLICE_KINDS.length) | 0;
  Object.assign(c, { cop: true, live: true, kind: POLICE_KINDS[k], L: TRAF_LEN[POLICE_KINDS[k]], W: TRAF_W[POLICE_KINDS[k]], dir: 1, state: 'chase',
    side, ph: rand(), quit: '', qT: 0, dark: false, v: clamp(ps.vs + 120, 220, COP.vMax) });
  c.wb = c.L * 0.6;
  setTrafficAt(c, s, 0);
  COP.cars.push(c);
}
function copEnd(how) {
  COP.chase = false; COP.cool = 6; COP.meter = 0;
  for (const c of COP.cars) if (!c.quit) { c.quit = how; c.qT = 0; }
}
function copBust() {
  const fine = Math.min(SCORE.total, 2000 + Math.round(SCORE.total * 0.0005) * 100);
  SCORE.total -= fine; SCORE.chain = 0; SCORE.shown = 0; SCORE.combo = 1; SCORE.lastDir = 0;
  Object.assign(COP, { res: 'BUSTED', resSub: (fine ? '−' + fmtN(fine) + '  ·  ' : '') + 'combo lost', resCol: '#ff5a4e', resT: 2.8, pullT: 1.8 });
  COP.stats.busted++; cam.shake = Math.min(1, cam.shake + 0.35);
  copEnd('bust');
}
function copEscape() {
  const bonus = 3000 * COP.heat;
  SCORE.total += bonus;
  Object.assign(COP, { res: 'ESCAPED', resSub: '+' + fmtN(bonus), resCol: '#5dff9a', resT: 2.8 });
  COP.stats.escaped++;
  copEnd('gone');
}
function updateCops(dt) {
  COP.flash = Math.max(0, COP.flash - dt * 2.6); COP.cool = Math.max(0, COP.cool - dt); if (COP.resT > 0) COP.resT -= dt;
  if (LAB.on) { if (COP.cars.length || COP.chase) { COP.cars.length = 0; COP.chase = false; } COP.pullT = 0; COP.lastI = -1; return; }
  checkCams();
  if (COP.pullT > 0) { COP.pullT -= dt; car.cruiseMul = 0.02; }      // busted: pulled over for a moment
  if (!COP.cars.length) return;
  const P = road.pts, ps = playerRoad(), lo = road.trimmed || 0, sTrim = P[lo].s + 40, sEnd = P[road.fin - 1].s - 40;
  let near = 1e9, gapMin = 1e9;
  for (let n = COP.cars.length - 1; n >= 0; n--) {
    const c = COP.cars[n], gap = ps.s - c.s;                         // + : you are ahead of it
    if (c.s < sTrim || c.s > sEnd || (c.quit && Math.abs(gap) > 900 && offScreen(c.x, c.y))) { COP.cars.splice(n, 1); continue; }
    const r = roadAt(c.s), hw = r.hw, i0 = r.i;
    // the speed it wants: close in fast, then sit on your tail (busted: stop just behind you; gave up: stop)
    let v0 = c.quit ? (c.quit === 'bust' && COP.pullT > 0 ? ps.vs + 2 * (gap - 80) : 0) : gap > 0 ? ps.vs + clamp(1.3 * (gap - 60), -160, 420) : ps.vs - 70;
    v0 = clamp(v0, 0, COP.vMax);
    for (let j = 2, m = Math.min(72, 8 + ((c.v * c.v / (2 * COP.B)) / DS) | 0); j <= m; j += 2) {   // slower for the bends ahead
      const k = P[clamp(i0 + j, lo, road.fin - 1)].k || 0;
      if (k < 2e-4) continue;
      const v2 = COP.aLat / k + 2 * COP.B * 0.6 * Math.max(0, j * DS - 12);
      if (v2 < v0 * v0) v0 = Math.sqrt(v2);
    }
    // never into the back of you or of a car in front: slow enough to stop in the room there is
    const room = (lat, d, w2, vo) => { if (d < 280 && d > -10 && Math.abs(lat - c.lat) < w2) v0 = Math.min(v0, Math.max(0, vo) + Math.sqrt(2 * COP.B * 0.7 * Math.max(0, d))); };
    room(ps.lat, gap - (c.L + CAR_L) / 2 - 10, (c.W + CAR_W) / 2 + 4, ps.vs);
    // across the road: the inside of the bends while it catches up, then right behind you (a second car alongside)
    let goal = gap > 260 || c.quit ? -Math.sign(r.ks) * (hw - 22) * clamp((r.k - 0.0012) / 0.004, 0, 1) : ps.lat + c.side * 42;
    if (c.quit) goal = (c.side || 1) * (hw - 16);                       // given up: over to the side
    for (const o of TRAF.cars) {
      if (!o.live) continue;
      const d = o.s - c.s, w2 = (o.W + c.W) / 2 + 8;
      if (d < -20 || d > 260) continue;
      if (Math.abs(o.lat - goal) < w2) goal = o.lat >= 0 ? o.lat - w2 - 2 : o.lat + w2 + 2;   // round it on the other side
      room(o.lat, d - (o.L + c.L) / 2 - 8, (o.W + c.W) / 2 + 2, o.state === 'parked' ? 0 : o.dir > 0 ? o.v : -o.v);
    }
    goal = clamp(goal, -(hw - 12), hw - 12);
    if (Math.abs(goal - c.goal) > 4) steerTo(c, goal, 40 + c.v * 0.45);
    const acc = clamp((v0 - c.v) * 3, -COP.B, COP.A);
    c.v = Math.max(0, c.v + acc * dt); c.brake += ((acc < -40 || c.v < 3 ? 1 : 0) - c.brake) * Math.min(1, dt * 10);
    // steering, as the traffic does: at a point on its path a little way ahead
    const Ld = clamp(20 + 0.5 * c.v, 26, 130), st = c.s + Ld, lt = pathLat(c, st), rt = roadAt(st);
    const dx = rt.x + rt.nx * lt - c.x, dy = rt.y + rt.ny * lt - c.y, dist = Math.hypot(dx, dy) || 1;
    const want = clamp(Math.atan(2 * c.wb * Math.sin(wrapAngle(Math.atan2(dx, -dy) - c.a)) / dist), -0.62, 0.62);
    c.steer += clamp(want - c.steer, -3 * dt, 3 * dt);
    c.a += (c.v * Math.tan(c.steer) / c.wb + c.yawV) * dt; c.yawV *= Math.exp(-3 * dt);
    c.x += (Math.sin(c.a) * c.v + c.sx) * dt; c.y += (-Math.cos(c.a) * c.v + c.sy) * dt;
    const kk = Math.exp(-4 * dt); c.sx *= kk; c.sy *= kk;
    trafficRoadPos(c);
    if (c.trans && c.s - c.trans.s0 > c.trans.len + 20) c.trans = null;
    if (c.quit) { c.qT += dt; if (c.quit === 'gone' && c.qT > 1.5) c.dark = true; continue; }
    near = Math.min(near, Math.hypot(c.x - car.x, c.y - car.y)); gapMin = Math.min(gapMin, gap);
  }
  if (!COP.chase) return;
  // the bar: on you (or you stopped with them close) runs it to BUSTED; well ahead of them runs it to ESCAPED
  COP.t += dt;
  if (near < 650) COP.seen = true;
  const slow = car.speed < 70;
  if (near < COP.near) COP.meter -= dt * (slow ? 0.9 : 0.42);
  else if (slow && near < 260) COP.meter -= dt * 0.5;
  else if (COP.seen && (gapMin > 650 || near > 950)) COP.meter += dt * 0.2;
  else if (COP.seen && gapMin > 360) COP.meter += dt * 0.07;
  if (!COP.seen && COP.t > 9) COP.meter = 1;                          // they never even got close
  if (COP.meter <= -1) copBust(); else if (COP.meter >= 1 || COP.t > 45) copEscape();
}
// the patrol cars: drawn like the traffic, then the light bar (red, blue) and its light all around
function drawCops(k0) {
  if (!COP.cars.length || !TRAFFIC_ART) return;
  const blinkOn = (T * 1.5) % 1 < 0.55;
  for (const c of COP.cars) {
    drawTrafficCar(c, k0, blinkOn);
    if (c.dark) continue;
    const sx = LCX + (c.x - LCAMX) * k0, sy = LCY + (c.y - LCAMY) * k0;
    if (sx < -220 || sy < -220 || sx > SW + 220 || sy > SH + 220) continue;
    const ph = (T * 2.3 + c.ph) % 1, on = p0 => (ph >= p0 && ph < p0 + 0.1) || (ph >= p0 + 0.18 && ph < p0 + 0.28);
    const A = COP_ART[c.kind - POLICE_KINDS[0]], Wd = TRAFFIC_ART[c.kind].w, ly = -c.L / 2 + A[2] * c.L;
    const cs = Math.cos(c.a) * k0, sn = Math.sin(c.a) * k0;
    ctx.setTransform(cs, sn, -sn, cs, sx, sy); ctx.globalCompositeOperation = 'lighter';
    for (const [lit, x, img] of [[on(0), -0.16 * Wd, RED_GLOW], [on(0.5), 0.16 * Wd, BLUE_GLOW]]) {
      ctx.globalAlpha = lit ? 1 : 0.2; ctx.drawImage(img, x - 8, ly - 8, 16, 16);
      if (lit) { ctx.globalAlpha = 0.5; ctx.drawImage(img, x - 85, ly - 85, 170, 170); }
    }
    ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  }
}
// on screen: the camera's flash, the police glow at the edge where they are coming from, the bar, the verdict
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
    const ex = clamp(sx, 0, SW), ey = clamp(sy, 0, SH), d = Math.hypot(sx - ex, sy - ey), r = 120 * u, red = (T * 2.3 + c.ph) % 1 < 0.5;
    ctx.globalAlpha = 0.65 * clamp(1 - d / (700 * k0), 0.15, 1); ctx.drawImage(red ? RED_GLOW : BLUE_GLOW, ex - r, ey - r, r * 2, r * 2);
  }
  ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
  const text = (t, x, y, size, col, a, al) => {
    ctx.globalAlpha = a; ctx.textAlign = al || 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
    ctx.font = 'italic 800 ' + Math.round(size * u) + 'px system-ui, -apple-system, Segoe UI, sans-serif';
    ctx.lineWidth = Math.max(2, size * u * 0.16); ctx.strokeStyle = 'rgba(8,10,16,0.85)'; ctx.strokeText(t, x, y); ctx.fillStyle = col; ctx.fillText(t, x, y);
  };
  if (COP.chase) {
    const y = 108 * u, w = 160 * u, h = 7 * u, x0 = cx - w / 2, red = (T * 2.3) % 1 < 0.5;
    text('POLICE', cx, y - 13 * u, 11, red ? '#ff5a52' : '#74a9ff', 1);
    ctx.globalAlpha = 0.8; ctx.fillStyle = 'rgba(8,10,16,0.8)'; ctx.fillRect(x0 - 2 * u, y - h / 2 - 2 * u, w + 4 * u, h + 4 * u);
    const gr = ctx.createLinearGradient(x0, 0, x0 + w, 0);
    gr.addColorStop(0, '#ff3b30'); gr.addColorStop(0.42, 'rgba(255,90,80,0.35)'); gr.addColorStop(0.58, 'rgba(90,255,150,0.35)'); gr.addColorStop(1, '#3dff8a');
    ctx.globalAlpha = 0.9; ctx.fillStyle = gr; ctx.fillRect(x0, y - h / 2, w, h);
    ctx.globalAlpha = 1; ctx.fillStyle = '#ffffff'; ctx.fillRect(cx + clamp(COP.meter, -1, 1) * w / 2 - 2 * u, y - h / 2 - 3 * u, 4 * u, h + 6 * u);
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

// the stretches of these runs that are dirt road
function dirtRuns(runs) {""")

# ------------------------------------------------------------------ the bake: cameras on the map, their red light
rep("""    g.fillStyle = '#2b2d33'; g.beginPath(); g.arc(L.px, L.py, 3.4, 0, TAU); g.fill();
  }
  g.lineCap = 'butt';
  yield;""", """    g.fillStyle = '#2b2d33'; g.beginPath(); g.arc(L.px, L.py, 3.4, 0, TAU); g.fill();
  }
  g.lineCap = 'butt';
  const cams = camsIn(runs);
  if (cams.length) drawCams(g, cams);
  yield;""")
rep("""  if (blds.length) drawBuildingLights(g, blds);""", """  if (blds.length) drawBuildingLights(g, blds);
  for (const c of cams) { const [x, y] = camPt(c, -16.5, -9); g.globalAlpha = 0.9; g.drawImage(TAIL, x - 5, y - 5, 10, 10); g.globalAlpha = 1; }""")

# ------------------------------------------------------------------ traffic drawing, one car at a time (the police use it too)
rep("""function drawTraffic(k0) {
  if (!TRAFFIC_ART) return;
  const blinkOn = (T * 1.5) % 1 < 0.55;
  for (const tc of TRAF.cars) {
    if (!tc.live) continue;
    const sx = LCX + (tc.x - LCAMX) * k0, sy = LCY + (tc.y - LCAMY) * k0, R = (tc.L + 200) * k0;   // the beams reach ahead
    if (sx < -R || sy < -R || sx > SW + R || sy > SH + R) continue;
    const A = TRAFFIC_ART[tc.kind], L = tc.L, Wd = A.w, on = tc.state !== 'parked', off = tc.kind >= CAR_KINDS.length, bike = isBike(tc.kind);""",
    """function drawTraffic(k0) {
  if (!TRAFFIC_ART) return;
  const blinkOn = (T * 1.5) % 1 < 0.55;
  for (const tc of TRAF.cars) if (tc.live) drawTrafficCar(tc, k0, blinkOn);
}
function drawTrafficCar(tc, k0, blinkOn) {
  {
    const sx = LCX + (tc.x - LCAMX) * k0, sy = LCY + (tc.y - LCAMY) * k0, R = (tc.L + 200) * k0;   // the beams reach ahead
    if (sx < -R || sy < -R || sx > SW + R || sy > SH + R) return;
    const A = TRAFFIC_ART[tc.kind], L = tc.L, Wd = A.w, on = tc.state !== 'parked', off = OFF_KINDS.includes(tc.kind), bike = isBike(tc.kind);""")

# ------------------------------------------------------------------ hooks
rep("""function collideTraffic() {
  const fx = Math.sin(car.a), fy = -Math.cos(car.a), pr = CAR_W / 2, po = CAR_L / 2 - pr;
  for (const tc of TRAF.cars) {""", """function collideTraffic() {
  const fx = Math.sin(car.a), fy = -Math.cos(car.a), pr = CAR_W / 2, po = CAR_L / 2 - pr;
  for (const list of [TRAF.cars, COP.cars]) for (const tc of list) {""")
rep("""      if (!tc.touch) onCarHit(cx, cy, -vn, nx, ny);""", """      if (!tc.touch) { onCarHit(cx, cy, -vn, nx, ny); if (tc.cop && COP.chase) COP.meter -= 0.3; }   // hitting the police: they have you""")
rep("""  updateTraffic(dt);
  planDrive(dt);""", """  updateTraffic(dt);
  updateCops(dt);
  planDrive(dt);""")
rep("""    drawTraffic(k0);
    drawTrails(k0);""", """    drawTraffic(k0);
    drawCops(k0);
    drawTrails(k0);""")
rep("""  if (LAB.on) drawLabHud(); else { drawScore(); if (LAB.newsT > 0)""", """  if (LAB.on) drawLabHud(); else { drawScore(); drawPoliceHud(); if (LAB.newsT > 0)""")
rep("""      if (!pd.aiWant || trafficInLot(pd)) { pd.aiDone = true; continue; }""",
    """      if (!pd.aiWant || trafficInLot(pd) || COP.chase) { pd.aiDone = true; continue; }   // (no donuts with the police behind)""")
rep("""    car, cam, road, chunks, setHold, TEST, flying, smoke, birdsAir, nextCar, toriiAt, PET,""",
    """    car, cam, road, chunks, setHold, TEST, flying, smoke, birdsAir, nextCar, toriiAt, PET, COP, camAt,""")
rep("""  car.hold = false; car.orbit = null; POPS.length = 0;""", """  car.hold = false; car.orbit = null; POPS.length = 0; COP.cars.length = 0; COP.chase = false; COP.pullT = 0;""")
open(p, 'w').write(s); print('ok')
