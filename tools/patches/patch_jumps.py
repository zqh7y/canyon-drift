# Rally jumps on the dirt: a wooden kicker across the road at the end of a straight run-up, a long straight to land
# on. Over it at speed the car flies (no grip in the air, it carries on as it left the ramp, bigger: nearer the camera,
# its shadow left on the ground), lands with a thump and a cloud of dust, and scores AIR (more for a long one, double
# for a straight landing). The AI lines up straight for them and doesn't drift over them.
import sys
p = sys.argv[1]; s = open(p).read()
def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count: sys.exit(f'pattern found {n}x (want {count}): {old[:90]!r}')
    s = s.replace(old, new)
rep("const road = { pts: [], pads: [], fin: 0 };", "const road = { pts: [], pads: [], jumps: [], fin: 0 };")
rep("  const P = road.pts, n0 = P.length, st = { x: gen.x, y: gen.y, a: gen.a, s: gen.s, pads: road.pads.length };",
    "  const P = road.pts, n0 = P.length, st = { x: gen.x, y: gen.y, a: gen.a, s: gen.s, pads: road.pads.length, jumps: road.jumps.length };")
rep("    P.length = n0; road.pads.length = st.pads;", "    P.length = n0; road.pads.length = st.pads; road.jumps.length = st.jumps;")
rep("  if (road.pads.length && road.pads[0].s < cs) { const keep = road.pads.filter(pd => pd.s >= cs); road.pads.length = 0; road.pads.push(...keep); }",
    "  if (road.pads.length && road.pads[0].s < cs) { const keep = road.pads.filter(pd => pd.s >= cs); road.pads.length = 0; road.pads.push(...keep); }\n  if (road.jumps.length && road.jumps[0].s < cs) { const keep = road.jumps.filter(j => j.s >= cs); road.jumps.length = 0; road.jumps.push(...keep); }")
# ---- the road: a jump, and the rally mix
rep("""// which roads each kind of stage is made of, and how often (tarmac, dirt, sakura)""",
    """// ---- the rally road (dirt): a jump. A straight run-up, the kicker, a long straight to land on
function rallyJump(r) {
  if (Math.abs(gen.a) > 0.06) rCurve(300, -gen.a);
  rStraight(250 + r() * 120);
  road.jumps.push({ s: gen.s });
  rStraight(660 + r() * 180);
}
// which roads each kind of stage is made of, and how often (tarmac, dirt, sakura)""")
rep("  [[switchbacks, 0.42], [kinks, 0.2], [hook, 0.12], [straightRun, 0.12], [steps, 0.14]],                           // dirt: rally",
    "  [[switchbacks, 0.38], [rallyJump, 0.16], [kinks, 0.17], [hook, 0.1], [straightRun, 0.05], [steps, 0.14]],      // dirt: rally")
# ---- the car: in the air
rep("  smokeAcc: 0, sparkAcc: 0, dustAcc: 0, grazeAcc: 0, cruiseMul: 1, orbit: null, sv: 0, feint: 0,",
    "  smokeAcc: 0, sparkAcc: 0, dustAcc: 0, grazeAcc: 0, cruiseMul: 1, orbit: null, sv: 0, feint: 0, air: null,")
rep("""function drive(h) {
  const fx = Math.sin(car.a), fy = -Math.cos(car.a), rx = -fy, ry = fx;""",
    """// in the air: no grip at all. It flies on the way it left the ramp (a little drag) and keeps turning as it was
function airStep(h) {
  const v = Math.hypot(car.vx, car.vy), d = 1 - PH.drag * v * h * 0.5;
  car.vx *= d; car.vy *= d;
  car.a += car.w * h; car.w *= Math.exp(-0.6 * h);
  car.x += car.vx * h; car.y += car.vy * h;
  car.rearSlide *= Math.exp(-8 * h); car.frontSlide *= Math.exp(-8 * h);
}
function drive(h) {
  if (car.air) { airStep(h); return; }
  const fx = Math.sin(car.a), fy = -Math.cos(car.a), rx = -fy, ry = fx;""")
rep("  if (!TEST.fix) { collideCar(dt); if (!LAB.ghost) collideTraffic(); }",
    "  if (!TEST.fix) { collideCar(dt); if (!LAB.ghost && !car.air) collideTraffic(); }   // (in the air you fly over the cars)")
rep("""function onWallHit(x, y, imp, nx, ny) {""", """// ---- the jumps: going over one at speed sends you flying; how long for depends on how fast
const JUMP = { lastS: -1e9 };
const airH = () => { const a = car.air; if (!a) return 0; const u = clamp(a.t / a.T, 0, 1); return 4 * u * (1 - u) * a.h; };
function jumpAhead(s, v) {
  const reach = Math.max(330, v * 1.45);
  for (const j of road.jumps) { if (j.s < s - 30) continue; return j.s < s + reach; }
  return false;
}
function airUpdate(dt) {
  const p = road.pts[car.hint]; if (!p || LAB.on) { car.air = null; return; }
  const s = p.s + (car.x - p.x) * p.tx + (car.y - p.y) * p.ty;
  if (car.air) { car.air.t += dt; if (car.air.t >= car.air.T) land(); }
  else if (s > JUMP.lastS && s - JUMP.lastS < 90 && car.speed > 90 && !car.orbit) {
    for (const j of road.jumps) {
      if (j.s <= JUMP.lastS) continue;
      if (j.s <= s && Math.abs((car.x - p.x) * p.nx + (car.y - p.y) * p.ny) < p.hw + 6) takeOff(j);
      break;
    }
  }
  JUMP.lastS = s;
}
function takeOff(j) {
  const r = roadAt(j.s), v = car.speed, T = clamp(0.3 + v / 430, 0.45, 1.2);
  const u = car.vx * r.tx + car.vy * r.ty, l = car.vx * r.nx + car.vy * r.ny;
  car.vx = r.tx * u + r.nx * l * 0.4; car.vy = r.ty * u + r.ny * l * 0.4;      // the ramp sends you along its line
  car.w *= 0.5;
  car.air = { t: 0, T, h: 0.45 + 0.55 * clamp((T - 0.45) / 0.75, 0, 1) };
  STATS.jumps = (STATS.jumps || 0) + 1;
  for (let k = 0; k < 6; k++) emitDust(car.x + (rand() - 0.5) * 30, car.y + (rand() - 0.5) * 30, 0.7);
}
function land() {
  const a = car.air; car.air = null;
  const clean = Math.abs(car.slip) < 0.3 && Math.abs(car.w) < 1.2;
  cam.shake = Math.min(1, cam.shake + 0.16 + 0.3 * a.h);
  for (let k = 0; k < 18; k++) emitDust(car.x + (rand() - 0.5) * 50, car.y + (rand() - 0.5) * 50, 1);
  car.vx *= 0.94; car.vy *= 0.94;
  const pts = Math.round(a.T * 1500 / 50) * 50 * (clean ? 2 : 1);
  SCORE.total += pts; STATS.airT = (STATS.airT || 0) + a.T; if (clean) STATS.clean = (STATS.clean || 0) + 1;
  pop((a.T > 0.85 ? 'BIG AIR' : 'AIR') + '  +' + fmtN(pts) + (clean ? '  CLEAN' : ''), '#ffd36a', a.T > 0.85);
}
function onWallHit(x, y, imp, nx, ny) {""")
rep("  for (let i = 0; i < n; i++) updateCar(dt / n);\n", "  for (let i = 0; i < n; i++) updateCar(dt / n);\n  airUpdate(dt);\n")
# the AI: straight and steady over a jump
rep("  if (!LAB.on && aiPad(dt, ri)) return;\n",
    """  if (!LAB.on && aiPad(dt, ri)) return;
  if (!LAB.on && (car.air || jumpAhead(ri.p.s, car.speed))) {        // a jump coming up (or flying): straight, no drift
    if (car.hold) { car.hold = false; AI.straight = false; AI.t = 0; AI.exitT = PCTL.exitT; }
    AI.latOff = (AI.latOff || 0) * Math.exp(-2.5 * dt);
    return;
  }
""")
# no smoke, marks or drift score off the ground
rep("""function emitEffects(dt) {
  const drifting = car.speed > 110 && Math.abs(car.slip) > 0.16;""", """function emitEffects(dt) {
  if (car.air) return;                            // off the ground: no smoke, no marks
  const drifting = car.speed > 110 && Math.abs(car.slip) > 0.16;""")
rep("  const drifting = car.speed > 110 && Math.abs(car.slip) > 0.2;\n", "  const drifting = car.speed > 110 && Math.abs(car.slip) > 0.2 && !car.air;\n")
# the car in the air: bigger (nearer the camera), its shadow on the ground, left behind toward the middle of the screen
rep("""  const C = CARS[carIdx], L = CAR_L, Wd = C.w;
  const c = Math.cos(car.a) * k0, s = Math.sin(car.a) * k0;
  const at = (x, y) => ctx.setTransform(c, s, -s, c, LCX + (x - LCAMX) * k0, LCY + (y - LCAMY) * k0);
  const sl = CAR_H * SHADOW_K * 0.35;          // night: the shadow sits under the car
  at(car.x + SUN_X * sl, car.y + SUN_Y * sl);
  ctx.globalAlpha = 0.5;
  ctx.drawImage(C.sh, -Wd * C.kx / 2, -L * C.ky / 2, Wd * C.kx, L * C.ky);""", """  const C = CARS[carIdx], L = CAR_L, Wd = C.w;
  const air = airH(), sc = 1 + 0.36 * air;      // in the air: nearer the camera
  const c = Math.cos(car.a) * k0 * sc, s = Math.sin(car.a) * k0 * sc;
  const at = (x, y) => ctx.setTransform(c, s, -s, c, LCX + (x - LCAMX) * k0, LCY + (y - LCAMY) * k0);
  const sl = CAR_H * SHADOW_K * 0.35;          // night: the shadow sits under the car (in the air: left on the ground)
  at(car.x + SUN_X * sl + (cam.x - car.x) * 0.14 * air, car.y + SUN_Y * sl + (cam.y - car.y) * 0.14 * air);
  ctx.globalAlpha = 0.5 * (1 - 0.4 * air);
  const ks = (1 - 0.15 * air) / sc;
  ctx.drawImage(C.sh, -Wd * C.kx / 2 * ks, -L * C.ky / 2 * ks, Wd * C.kx * ks, L * C.ky * ks);""")
rep("  at(car.x, car.y); ctx.globalAlpha = 0.6;\n  ctx.drawImage(BEAM, -58, -L / 2 - 200, 116, 222);",
    "  at(car.x, car.y); ctx.globalAlpha = 0.6 * (1 - 0.7 * air);\n  ctx.drawImage(BEAM, -58, -L / 2 - 200, 116, 222);")
# ---- on the map: the kicker (planks, the lip, the drop's shadow), warning boards, and lights for the night
rep("""const speeding = () => car.speed * COP.kmh > COP.limit;""", """const speeding = () => car.speed * COP.kmh > COP.limit;
function jumpsIn(runs) {
  const out = [], P = road.pts;
  for (const [i0, i1] of runs) { const s0 = P[i0].s - 300, s1 = P[i1].s + 60; for (const j of road.jumps) if (j.s > s0 && j.s < s1 && !out.includes(j)) out.push(j); }
  return out;
}
const jumpPt = (j, lat, ds) => { const r = roadAt(j.s); return [r.x + r.nx * lat + r.tx * ds, r.y + r.ny * lat + r.ty * ds, r]; };
function drawJumps(g, js) {
  for (const j of js) {
    const r = roadAt(j.s), w = r.hw + 3;
    const quad = (l0, l1, d0, d1) => { const q = [[l0, d0], [l1, d0], [l1, d1], [l0, d1]].map(([l, d]) => [r.x + r.nx * l + r.tx * d, r.y + r.ny * l + r.ty * d]); g.beginPath(); g.moveTo(q[0][0], q[0][1]); for (let m = 1; m < 4; m++) g.lineTo(q[m][0], q[m][1]); g.closePath(); };
    quad(-w, w, 26, 0); g.fillStyle = 'rgba(0,0,0,0.22)'; g.fill();          // the drop off the lip: its shadow
    quad(-w, w, 14, 0); g.fillStyle = 'rgba(0,0,0,0.4)'; g.fill();
    quad(-w - 2, w + 2, -50, -44); g.fillStyle = 'rgba(70,48,28,0.8)'; g.fill();   // packed dirt at the foot
    quad(-w, w, -46, 0); g.fillStyle = '#6e4c2e'; g.fill();                   // the planks
    g.lineWidth = 1.3; g.strokeStyle = 'rgba(28,16,6,0.6)';
    for (let d = -40; d < 0; d += 6) { const [ax, ay] = jumpPt(j, -w, d), [bx, by] = jumpPt(j, w, d); g.beginPath(); g.moveTo(ax, ay); g.lineTo(bx, by); g.stroke(); }
    quad(-w, w, -14, 0); g.fillStyle = 'rgba(222,178,116,0.3)'; g.fill();     // the face near the top catches the light
    g.lineWidth = 3; g.strokeStyle = '#3a2614';
    for (const l of [-w, w]) { const [ax, ay] = jumpPt(j, l, -46), [bx, by] = jumpPt(j, l, 0); g.beginPath(); g.moveTo(ax, ay); g.lineTo(bx, by); g.stroke(); }
    { const [ax, ay] = jumpPt(j, -w, -0.8), [bx, by] = jumpPt(j, w, -0.8); g.lineWidth = 2.6; g.strokeStyle = '#e3bd84'; g.beginPath(); g.moveTo(ax, ay); g.lineTo(bx, by); g.stroke(); }
    for (const side of [-1, 1]) for (const d of [-300, -170]) {               // yellow warning boards on both sides
      const [x, y] = jumpPt(j, side * (r.hw + 16), d), a = r.a;
      g.save(); g.translate(x, y); g.rotate(a);
      g.fillStyle = 'rgba(0,0,0,0.5)'; g.fillRect(-7, -4, 16, 11);
      g.fillStyle = '#f2c230'; g.fillRect(-8, -6, 16, 11);
      g.strokeStyle = '#17130c'; g.lineWidth = 2; g.beginPath(); g.moveTo(-4.5, 2.5); g.lineTo(0, -2.5); g.lineTo(4.5, 2.5); g.stroke();
      g.restore();
    }
  }
}""")
rep("""  const cams = camsIn(runs);
  if (cams.length) drawCams(g, cams);
  yield;""", """  const cams = camsIn(runs), jumps = road.jumps.length ? jumpsIn(runs) : [];
  if (cams.length) drawCams(g, cams);
  if (jumps.length) drawJumps(g, jumps);
  yield;""")
rep("""  for (const c of cams) {                       // the camera has its own light, so you see it coming""",
    """  for (const j of jumps) for (const side of [-1, 1]) {   // a jump is lit, both sides, so you see it at night
    const [x, y] = jumpPt(j, side * 34, -18), r = 120, gr = lg.createRadialGradient(x, y, 0, x, y, r);
    gr.addColorStop(0, 'rgba(255,196,128,0.85)'); gr.addColorStop(0.45, 'rgba(255,180,110,0.32)'); gr.addColorStop(1, 'rgba(255,170,100,0)');
    lg.fillStyle = gr; lg.fillRect(x - r, y - r, r * 2, r * 2);
  }
  for (const c of cams) {                       // the camera has its own light, so you see it coming""")
rep("""  for (const c of cams) { const [x, y] = camPt(c, -18, -13); g.globalAlpha = 1; g.drawImage(TAIL, x - 7, y - 7, 14, 14); }""",
    """  for (const c of cams) { const [x, y] = camPt(c, -18, -13); g.globalAlpha = 1; g.drawImage(TAIL, x - 7, y - 7, 14, 14); }
  for (const j of jumps) {                        // amber markers on the corners of the lip, and on the boards
    const r = roadAt(j.s), w = r.hw + 3;
    for (const [l, d] of [[-w, -1], [w, -1], [-(r.hw + 16), -300], [r.hw + 16, -300], [-(r.hw + 16), -170], [r.hw + 16, -170]]) {
      const [x, y] = jumpPt(j, l, d);
      g.globalAlpha = 0.3; g.fillStyle = '#ffb04a'; g.beginPath(); g.arc(x, y, 7, 0, TAU); g.fill();
      g.globalAlpha = 0.95; g.fillStyle = '#ffd08a'; g.beginPath(); g.arc(x, y, 2.3, 0, TAU); g.fill();
    }
  }
  g.globalAlpha = 1;""")
open(p, 'w').write(s); print('ok')
