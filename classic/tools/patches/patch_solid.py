# Cars are solid to each other: the traffic and the police can no longer drive into / through one another. Every
# frame, any two that overlap (as boxes, the size of their pictures) are pushed apart and trade speed like a real
# bump: the one hit brakes with its hazards on, a hard knock throws sparks. Plus: nothing spawns on top of a police
# car, and busted, the police stop in a line behind you instead of on top of each other.
import sys
p = sys.argv[1]; s = open(p).read()
def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count: sys.exit(f'pattern found {n}x (want {count}): {old[:90]!r}')
    s = s.replace(old, new)
rep("""function onCarHit(x, y, imp, nx, ny) {""", """// ---- the traffic and the police are solid to each other
// Two cars that overlap (however it came about: a knock from you, a car pulling out of a lot, a police car cutting
// in) are pushed apart along the shortest way out (boxes the size of their pictures: separating axes) and trade speed
// like a real bump. A parked car is heavy (handbrake on), a police car a bit heavier than the traffic.
const SOLID = [], SOLID_HIT = { n: 0, big: 0 };
const carIM = c => c.state === 'parked' ? 0.15 : c.cop ? 0.75 : 1;          // 1 / mass
function collideCars() {
  SOLID.length = 0;
  for (const c of TRAF.cars) if (c.live) SOLID.push(c);
  for (const c of COP.cars) SOLID.push(c);
  const n = SOLID.length;
  if (n < 2) return;
  for (let it = 0; it < 3; it++) {
    let any = false;
    for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) {
      const A = SOLID[i], B = SOLID[j], dx = B.x - A.x, dy = B.y - A.y, rr = (A.L + B.L) / 2 + 2;
      if (dx * dx + dy * dy < rr * rr && boxHit(A, B, dx, dy)) any = true;
    }
    if (!any) break;
  }
}
function boxHit(A, B, dx, dy) {
  const afx = Math.sin(A.a), afy = -Math.cos(A.a), bfx = Math.sin(B.a), bfy = -Math.cos(B.a);
  const ahl = A.L / 2, ahw = A.W / 2, bhl = B.L / 2, bhw = B.W / 2;
  let best = 1e9, nx = 0, ny = 0, own = 0;
  for (let k = 0; k < 4; k++) {                    // the axes: each box's length and width
    const ux = k === 0 ? afx : k === 1 ? -afy : k === 2 ? bfx : -bfy, uy = k === 0 ? afy : k === 1 ? afx : k === 2 ? bfy : bfx;
    const ra = ahl * Math.abs(afx * ux + afy * uy) + ahw * Math.abs(afx * uy - afy * ux);
    const rb = bhl * Math.abs(bfx * ux + bfy * uy) + bhw * Math.abs(bfx * uy - bfy * ux);
    const d = dx * ux + dy * uy, o = ra + rb - Math.abs(d);
    if (o <= 0) return false;                      // a gap this way: not touching
    if (o < best) { best = o; own = k; nx = d < 0 ? -ux : ux; ny = d < 0 ? -uy : uy; }   // (pointing from A to B)
  }
  // where they touch: the corner of the one that pokes deepest into the other
  const P = own < 2 ? B : A, pfx = own < 2 ? bfx : afx, pfy = own < 2 ? bfy : afy, phl = P.L / 2, phw = P.W / 2;
  let cx = P.x, cy = P.y, m = own < 2 ? 1e9 : -1e9;
  for (let s1 = -1; s1 <= 1; s1 += 2) for (let s2 = -1; s2 <= 1; s2 += 2) {
    const vx = P.x + pfx * phl * s1 - pfy * phw * s2, vy = P.y + pfy * phl * s1 + pfx * phw * s2, pr = vx * nx + vy * ny;
    if (own < 2 ? pr < m : pr > m) { m = pr; cx = vx; cy = vy; }
  }
  const ia = carIM(A), ib = carIM(B), sum = ia + ib, k = (best + 0.5) / sum;
  A.x -= nx * k * ia; A.y -= ny * k * ia; B.x += nx * k * ib; B.y += ny * k * ib;
  const vn = (bfx * B.v + B.sx - afx * A.v - A.sx) * nx + (bfy * B.v + B.sy - afy * A.v - A.sy) * ny;
  if (vn < 0) {                                    // closing: a bump
    const J = -1.25 * vn / sum;
    carKick(A, -J * ia * nx, -J * ia * ny, cx, cy, afx, afy);
    carKick(B, J * ib * nx, J * ib * ny, cx, cy, bfx, bfy);
    if (-vn > 40) {
      SOLID_HIT.n++;
      for (const c of [A, B]) if (!c.cop) { c.hitT = Math.max(c.hitT, -vn > 100 ? 1.1 : 0.6); c.hazard = 5; }
      if (-vn > 100) {
        SOLID_HIT.big++;
        if (!offScreen(cx, cy)) for (let q = 0, nq = clamp((-vn / 25) | 0, 3, 10); q < nq; q++) {
          const sg = rand() < 0.5 ? -1 : 1, sp = 90 + rand() * 200;
          emitSpark(cx, cy, (-ny * sg * (0.6 + rand()) + nx * (rand() - 0.5)) * sp, (nx * sg * (0.6 + rand()) + ny * (rand() - 0.5)) * sp, rand() < 0.4);
        }
      }
    }
  }
  trafficRoadPos(A); trafficRoadPos(B);
  return true;
}
// a bump changes its speed: along it (it slows, or gets shoved on), and across it (it slides), and off centre it turns
function carKick(c, ix, iy, cx, cy, fx, fy) {
  const vx = fx * c.v + c.sx + ix, vy = fy * c.v + c.sy + iy, va = Math.max(0, vx * fx + vy * fy);
  c.v = va; c.sx = vx - fx * va; c.sy = vy - fy * va;
  c.yawV += clamp(((cx - c.x) * iy - (cy - c.y) * ix) / 1500, -1.1, 1.1);
}
function onCarHit(x, y, imp, nx, ny) {""")
rep("  updateTraffic(dt);\n  updateCops(dt);\n", "  updateTraffic(dt);\n  updateCops(dt);\n  collideCars();\n")
# nothing new turns up on top of a police car either
rep("const trafficNear = (s, lat, ds, dl) => TRAF.cars.some(o => o.live && Math.abs(o.s - s) < ds && Math.abs(o.lat - lat) < dl);",
    "const trafficNear = (s, lat, ds, dl) => TRAF.cars.some(o => o.live && Math.abs(o.s - s) < ds && Math.abs(o.lat - lat) < dl) || COP.cars.some(o => Math.abs(o.s - s) < ds && Math.abs(o.lat - lat) < dl);")
rep("    for (const o of TRAF.cars) if (o !== tc && o.live && Math.abs(o.s - ss) < 280) near = true;",
    "    for (const o of TRAF.cars) if (o !== tc && o.live && Math.abs(o.s - ss) < 280) near = true;\n    for (const o of COP.cars) if (Math.abs(o.s - ss) < 280) near = true;")
# busted: they stop behind you in their places (one behind, the others either side), not all on one spot
rep("      if (c.quit) goal = (c.wing || 1) * (hw - 16);                     // given up: over to the side",
    "      if (c.quit === 'bust') goal = ps.lat + c.wing * 52;               // you're done: they box you in, each in its place\n      else if (c.quit) goal = (c.wing || 1) * (hw - 16);                // given up: over to the side")
# side by side with another police car: keep apart sideways too (not only from the one in front)
rep("        if (d < -20 || d > 260 || (o.cop && d < 5)) continue;",
    "        if (d < -20 || d > 260) continue;\n        if (o.cop && d < 5) { if (Math.abs(o.lat - goal) < w2) goal = o.lat + (goal >= o.lat ? w2 : -w2); continue; }")
open(p, 'w').write(s); print('ok')
