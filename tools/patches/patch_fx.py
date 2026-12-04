#!/usr/bin/env python3
# Effects that make a run feel good: a drift score that builds while you slide (bigger angle, more speed, longer
# chains = more), combo for every link and near miss, popups ("LINK x3", "NEAR MISS", "+12,340"), exhaust pops
# when the throttle snaps shut, red tail-light streaks at speed, leaves kicked up off the edges. All cheap.
import sys
P = sys.argv[1]
s = open(P).read()

def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt:
        sys.exit(f"expected {cnt}, found {n}: {old[:90]!r}")
    s = s.replace(old, new)

FX = r"""
// ---------------------------------------------------------------- the feel: score, combo, popups, little effects
// The drift score builds while the car slides: angle × speed, times the combo. Every link (the slide swapping
// sides) and every near miss with traffic adds to the combo. When the slide ends the chain is banked;
// a hit on a wall or a car loses it.
const SCORE = { total: 0, chain: 0, combo: 1, idle: 0, lastDir: 0, pulse: 0, shown: 0, pops: [] };
const fmtN = v => Math.round(v).toLocaleString('en-US');
function pop(text, col, big) {
  if (SCORE.pops.length > 6) SCORE.pops.shift();
  SCORE.pops.push({ text, col, big: !!big, t: 0, x: (rand() - 0.5) * 0.12 });
}
function scoreUpdate(dt) {
  const drifting = car.speed > 110 && Math.abs(car.slip) > 0.2;
  if (drifting) {
    SCORE.chain += dt * (car.speed / 10) * (Math.abs(car.slip) * 57.3 / 12) * SCORE.combo;
    SCORE.idle = 0;
    const d = Math.sign(car.slip);
    if (SCORE.lastDir && d !== SCORE.lastDir) { SCORE.combo = Math.min(9, SCORE.combo + 1); pop('LINK  x' + SCORE.combo, '#7fe3ff'); SCORE.pulse = 1; }
    SCORE.lastDir = d;
  } else if ((SCORE.idle += dt) > 1.3 && SCORE.chain > 0) {
    const v = Math.round(SCORE.chain); SCORE.total += v;
    pop('+' + fmtN(v), '#ffd36a', true); SCORE.chain = 0; SCORE.combo = 1; SCORE.lastDir = 0;
  }
  SCORE.pulse = Math.max(0, SCORE.pulse - dt * 3);
  SCORE.shown += (SCORE.chain - SCORE.shown) * Math.min(1, dt * 12);
  for (const p of SCORE.pops) p.t += dt;
  while (SCORE.pops.length && SCORE.pops[0].t > 1.3) SCORE.pops.shift();
}
function scoreCrash() {
  if (SCORE.chain > 50) pop('CRASH', '#ff5a4e');
  SCORE.chain = 0; SCORE.shown = 0; SCORE.combo = 1; SCORE.lastDir = 0;
}
function scoreNearMiss() {
  if (Math.abs(car.slip) < 0.2 || car.speed < 110) return;
  SCORE.combo = Math.min(9, SCORE.combo + 1); SCORE.chain += 250 * SCORE.combo; SCORE.pulse = 1;
  pop('NEAR MISS  +' + 250 * SCORE.combo, '#b8ff8a');
}
function drawScore() {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  const cx = SW / 2, u = PX;
  const text = (t, x, y, size, col, a) => {
    ctx.globalAlpha = a; ctx.font = 'italic 800 ' + Math.round(size * u) + 'px system-ui, -apple-system, Segoe UI, sans-serif';
    ctx.lineWidth = Math.max(2, size * u * 0.16); ctx.strokeStyle = 'rgba(8,10,16,0.85)'; ctx.strokeText(t, x, y);
    ctx.fillStyle = col; ctx.fillText(t, x, y);
  };
  if (SCORE.total > 0) text(fmtN(SCORE.total), cx, 22 * u, 13, '#e9edf5', 0.85);
  if (SCORE.chain > 1) {
    const sc = 1 + 0.18 * SCORE.pulse;
    text(fmtN(SCORE.shown), cx, 48 * u, 28 * sc, '#ffffff', 1);
    if (SCORE.combo > 1) text('x' + SCORE.combo, cx + (fmtN(SCORE.shown).length * 9 + 26) * u * sc, 46 * u, 18 * sc, '#7fe3ff', 1);
  }
  for (const p of SCORE.pops) {
    const k = p.t / 1.3, a = k < 0.12 ? k / 0.12 : 1 - Math.max(0, (k - 0.6) / 0.4), grow = k < 0.12 ? 0.7 + 0.3 * k / 0.12 : 1;
    text(p.text, cx + p.x * SW, (p.big ? 84 : 76) * u - k * 34 * u, (p.big ? 22 : 15) * grow, p.col, Math.max(0, a));
  }
  ctx.globalAlpha = 1; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
}
// exhaust pops: the throttle snaps shut at speed and the exhaust spits a flame
const POPS = [];
let lastSpin = 0;
function exhaustPops(dt) {
  const drop = lastSpin - CTL.spin; lastSpin = CTL.spin;
  if (car.speed > 150 && drop > 90 * dt * 60 && POPS.length < 5 && rand() < 0.55) {
    POPS.push({ t: 0, life: 0.07 + rand() * 0.08, s: 7 + rand() * 7, o: (rand() - 0.5) * 6 });
    if (rand() < 0.4) POPS.push({ t: -0.06 - rand() * 0.05, life: 0.06 + rand() * 0.05, s: 5 + rand() * 5, o: (rand() - 0.5) * 6 });
  }
  for (let i = POPS.length - 1; i >= 0; i--) { POPS[i].t += dt; if (POPS[i].t > POPS[i].life) POPS.splice(i, 1); }
}
// red streaks behind the tail lights at speed
const TRAIL = [];
function trailUpdate() {
  const fx = Math.sin(car.a), fy = -Math.cos(car.a), rx = -fy, ry = fx, b = CAR_L / 2 - 4, w = 10;
  TRAIL.push([car.x - fx * b - rx * w, car.y - fy * b - ry * w, car.x - fx * b + rx * w, car.y - fy * b + ry * w, car.speed]);
  if (TRAIL.length > 14) TRAIL.shift();
}
function drawTrails(k0) {
  if (TRAIL.length < 3 || car.speed < 140) return;
  ctx.setTransform(k0, 0, 0, k0, LCX - LCAMX * k0, LCY - LCAMY * k0);
  ctx.globalCompositeOperation = 'lighter'; ctx.lineCap = 'round';
  const n = TRAIL.length, f = clamp((car.speed - 140) / 160, 0, 1);
  for (let side = 0; side < 4; side += 2) for (let i = 1; i < n; i++) {
    const a = TRAIL[i - 1], b = TRAIL[i], k = i / n;
    ctx.globalAlpha = 0.32 * k * f; ctx.lineWidth = 1.2 + 2.2 * k; ctx.strokeStyle = '#ff3b2f';
    ctx.beginPath(); ctx.moveTo(a[side], a[side + 1]); ctx.lineTo(b[side], b[side + 1]); ctx.stroke();
  }
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; ctx.lineCap = 'butt';
}
// leaves kicked up when the car slides along the edge of the road
const KICK = [];
function kickLeaves(dt) {
  for (let i = KICK.length - 1; i >= 0; i--) {
    const q = KICK[i]; q.t += dt;
    if (q.t > q.life) { KICK.splice(i, 1); continue; }
    q.x += q.vx * dt; q.y += q.vy * dt; q.vx *= Math.exp(-2 * dt); q.vy *= Math.exp(-2 * dt); q.r += q.vr * dt;
  }
  if (!LEAVES.length || car.speed < 120 || Math.abs(car.slip) < 0.25 || KICK.length > 18) return;
  const ri = roadInfo(car.x, car.y, car.hint);
  if (Math.abs(ri.lat) < ri.p.hw - 16 && !(!car.onAsphalt)) return;      // only out by the edges, where the leaves lie
  if (rand() > dt * 9) return;
  const W = wheels(), k = rand() < 0.5 ? 0 : 2, a = rand() * TAU, sp = 40 + rand() * 90;
  KICK.push({ x: W[k], y: W[k + 1], vx: -car.vx * 0.25 + Math.cos(a) * sp, vy: -car.vy * 0.25 + Math.sin(a) * sp, r: rand() * TAU, vr: (rand() - 0.5) * 14,
    t: 0, life: 0.7 + rand() * 0.6, img: LEAVES[(rand() * LEAVES.length) | 0], s: 6 + rand() * 4 });
}
function drawKick(k0) {
  for (const q of KICK) {
    const a = 1 - q.t / q.life, sc = 1 + 0.6 * Math.sin(Math.PI * q.t / q.life);   // up and back down
    const c = Math.cos(q.r) * k0 * sc, s2 = Math.sin(q.r) * k0 * sc;
    ctx.setTransform(c, s2, -s2, c, LCX + (q.x - LCAMX) * k0, LCY + (q.y - LCAMY) * k0);
    ctx.globalAlpha = Math.min(1, a * 1.6) * 0.8; ctx.drawImage(q.img, -q.s / 2, -q.s / 2, q.s, q.s);
  }
  ctx.globalAlpha = 1;
}
"""
rep("""
// ---------------------------------------------------------------- particles""", FX + """
// ---------------------------------------------------------------- particles""")

# wiring: update
rep("""  emitEffects(dt);
  updateParticles(dt);
}""", """  emitEffects(dt);
  updateParticles(dt);
  scoreUpdate(dt); exhaustPops(dt); trailUpdate(); kickLeaves(dt);
}""")
# a hit loses the chain; a close pass while drifting is a near miss
rep("""function onWallHit(x, y, imp, nx, ny) {
  if (imp < 30) return;
  STATS.hits++; if (imp > 120) STATS.big++;""", """function onWallHit(x, y, imp, nx, ny) {
  if (imp < 30) return;
  STATS.hits++; if (imp > 120) STATS.big++;
  if (imp > 60) scoreCrash();""")
rep("""function onCarHit(x, y, imp, nx, ny) {
  if (imp < 25) return;
  STATS.carHits++; if (imp > 110) STATS.carBig++;""", """function onCarHit(x, y, imp, nx, ny) {
  if (imp < 25) return;
  STATS.carHits++; if (imp > 110) STATS.carBig++;
  scoreCrash();""")
rep("""    if (tc.ahead && tc.s < sP - 40) { tc.ahead = false; STATS.passes++; }""",
    """    if (Math.abs(tc.s - sP) < 90) tc.minD = Math.min(tc.minD || 1e9, Math.hypot(tc.x - car.x, tc.y - car.y));
    if (tc.ahead && tc.s < sP - 40) { tc.ahead = false; STATS.passes++; if ((tc.minD || 1e9) < (tc.W + CAR_W) / 2 + 22 && !tc.touch) scoreNearMiss(); tc.minD = 1e9; }""")
# drawing: trails under the car, pops and kicked leaves over it, score on top of everything
rep("""  drawTraffic(k0);
  drawCar(k0);
  drawSmoke(k0);
  drawSparks(k0); P_('live');
  drawGrading(); P_('overlay');""", """  drawTraffic(k0);
  drawTrails(k0);
  drawCar(k0);
  drawSmoke(k0);
  drawKick(k0);
  drawSparks(k0); P_('live');
  drawGrading();
  drawScore(); P_('overlay');""")
# the flame itself, drawn at the exhaust right after the body
rep("""  ctx.globalCompositeOperation = 'lighter';                   // the lamps themselves, on top of the body""",
    """  ctx.globalCompositeOperation = 'lighter';                   // the lamps themselves, on top of the body
  for (const p of POPS) {                                      // exhaust flame
    if (p.t < 0) continue;
    const k = 1 - p.t / p.life;
    ctx.globalAlpha = k; ctx.drawImage(FLAME, -p.s / 2 + p.o + 4, L / 2 - 2, p.s, p.s * 1.6);
  }""")
rep("""  AMBER = radial(32,""", """  FLAME = radial(32, [[0, 'rgba(255,250,220,1)'], [0.25, 'rgba(255,200,90,0.9)'], [0.6, 'rgba(255,110,30,0.45)'], [1, 'rgba(255,60,10,0)']]);
  AMBER = radial(32,""")
rep("""let SMOKE_NIGHT, SMOKE_LAMP, AMBER;""", """let SMOKE_NIGHT, SMOKE_LAMP, AMBER, FLAME;""")
# test hooks
rep("""AI_K, AI, ASSIST, ORBIT, DRIFT, PH, PCTL, CTL, TGT, TRAF, DODGE, AVOID,""", """AI_K, AI, ASSIST, ORBIT, DRIFT, PH, PCTL, CTL, TGT, TRAF, DODGE, AVOID, SCORE,""")
open(P, 'w').write(s)
print('ok', len(s))
