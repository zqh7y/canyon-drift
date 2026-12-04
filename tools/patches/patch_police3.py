# police round 2, tuning: the first car comes quickly and from close by; "seen" means a patrol car actually got to you;
# busted works like the NFS games (slow, with them on you; with more stars they can box you in sooner);
# head-on cars don't run into the traffic in front of them; sight uses what is really on screen
import sys
p = sys.argv[1]; s = open(p).read()
def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count: sys.exit(f'pattern found {n}x (want {count}): {old[:90]!r}')
    s = s.replace(old, new)
# what is actually on the screen (the view is VIEW_W across, 16:9 tall, the car a little below the middle)
rep("const speeding = () => car.speed * COP.kmh > COP.limit;",
    """const speeding = () => car.speed * COP.kmh > COP.limit;
function inView(x, y, m) { const cx = car.x + car.vx * 0.2, cy = car.y + car.vy * 0.2 - 250; return Math.abs(x - cx) < VIEW_W / 2 + m && Math.abs(y - cy) < VIEW_W * 8 / 9 + m; }
const trafficNear = (s, lat, ds, dl) => TRAF.cars.some(o => o.live && Math.abs(o.s - s) < ds && Math.abs(o.lat - lat) < dl);""")
# where the next one comes from: weighted, and from behind only from close enough to catch you
rep("  const tries = rand() < 0.5 ? ['lot', 'head', 'back'] : ['head', 'lot', 'back'];",
    """  const r0 = rand(), tries = r0 < 0.36 ? ['back', 'lot', 'head'] : r0 < 0.7 ? ['lot', 'head', 'back'] : ['head', 'back', 'lot'];""")
rep("      if (padAt(r.x, r.y, 80) || !offScreen(r.x + r.nx * lat, r.y + r.ny * lat)) continue;",
    "      if (padAt(r.x, r.y, 80) || !offScreen(r.x + r.nx * lat, r.y + r.ny * lat) || trafficNear(s, lat, 160, 60)) continue;")
rep("""      for (let back = 900; back < 2600; back += 150) {
        const s = ps.s - back;
        if (s < lo) break;
        const r = roadAt(s);
        if (!offScreen(r.x, r.y) || Math.hypot(r.x - car.x, r.y - car.y) < 760) continue;""",
    """      for (let back = 650; back <= 1300; back += 50) {
        const s = ps.s - back;
        if (s < lo) break;
        const r = roadAt(s);
        if (!offScreen(r.x, r.y) || trafficNear(s, 0, 130, 70)) continue;""")
# head-on: it slows for the traffic in front of it (going its way) instead of driving through it
rep("""      if (Math.abs(ps.lat - c.lat) < c.W / 2 + halfAcross(ps.ang) + 8 && dP > 0 && dP < 260) v0 = 0;   // you are coming right at it: it stops""",
    """      if (Math.abs(ps.lat - c.lat) < c.W / 2 + halfAcross(ps.ang) + 8 && dP > 0 && dP < 260) v0 = 0;   // you are coming right at it: it stops
      for (const o of TRAF.cars) {
        if (!o.live || o.dir > 0 || o.state === 'parked') continue;
        const d = c.s - o.s - (o.L + c.L) / 2 - 10;
        if (d > -20 && d < 240 && Math.abs(o.lat - c.lat) < (o.W + c.W) / 2 + 4) v0 = Math.min(v0, Math.max(0, o.v) + Math.sqrt(2 * COP.B * 0.6 * Math.max(0, d - 0.12 * c.v)));
      }""")
# who can see you / who is on you
rep("  let near = 1e9, sight = false;", "  let near = 1e9, sight = false, found = false, on = 0;")
rep("      if (c.state === 'parked') { if (!c.dark && !c.quit) { near = Math.min(near, Math.hypot(c.x - car.x, c.y - car.y)); sight = sight || Math.hypot(c.x - car.x, c.y - car.y) < COP.sight; } continue; }",
    "      if (c.state === 'parked') { if (!c.dark && !c.quit) { const d = Math.hypot(c.x - car.x, c.y - car.y); near = Math.min(near, d); if (d < COP.sight) sight = found = true; } continue; }")
rep("      near = Math.min(near, Math.hypot(c.x - car.x, c.y - car.y)); sight = true;\n      continue;",
    "      near = Math.min(near, Math.hypot(c.x - car.x, c.y - car.y)); sight = found = true;\n      continue;")
rep("    near = Math.min(near, d); sight = sight || d < COP.sight || (d < 950 && !offScreen(c.x, c.y));",
    "    near = Math.min(near, d); if (d < COP.near) on++;\n    if (d < COP.sight) sight = found = true; else if (d < 950 && inView(c.x, c.y, -30)) sight = true;")
rep("""  COP.t += dt; COP.sightNow = sight;
  if (sight) { COP.seen = true; COP.starT += dt; if (COP.starT > 25) addStar(); }
  const slow = car.speed < 70;
  if (near < COP.near && car.speed < 280) COP.bust += dt * (0.25 + 0.05 * COP.stars) * (slow ? 2.2 : 1);   // (flat out, a tail alone won't stop you)
  else if (slow && near < 260) COP.bust += dt * 0.5;
  else COP.bust = Math.max(0, COP.bust - dt * 0.2);
  if (!sight && COP.seen) COP.esc += dt / (4 + 2.5 * COP.stars);
  else if (sight) COP.esc = Math.max(0, COP.esc - dt * 0.35);
  if (!COP.seen && COP.t > 15) COP.esc = 1;                           // they never even found you""",
    """  COP.t += dt; COP.sightNow = sight && COP.seen;
  if (found) COP.seen = true;
  if (COP.seen && sight) { COP.starT += dt; if (COP.starT > 25) addStar(); }
  // busted: slow with them on you (with more stars they box you in at higher speeds); ESCAPED: out of their sight long enough
  const vBox = 90 + 40 * COP.stars;
  if (on && car.speed < vBox) COP.bust += dt * (0.4 + 0.06 * COP.stars) * (1 + 0.5 * (on - 1)) * (car.speed < 60 ? 2 : 1);
  else if (car.speed < 40 && near < 300) COP.bust += dt * 0.5;
  else COP.bust = Math.max(0, COP.bust - dt * 0.25);
  if (COP.seen && !sight) COP.esc += dt / (4 + 2.5 * COP.stars);
  else if (sight) COP.esc = Math.max(0, COP.esc - dt * 0.35);
  if (!COP.seen && COP.t > 20) COP.esc = 1;                           // they never even found you""")
open(p, 'w').write(s); print('ok')
