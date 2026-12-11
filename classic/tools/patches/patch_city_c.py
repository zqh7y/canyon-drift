# The city, part C: intersections. Where the avenue crosses a street of the grid: the sidewalks open up, the paint
# stops, zebra crossings and stop lines either side; signal heads on mast arms over the lanes (green, yellow, red; the
# cross street gets the other turn). The traffic stops for red. When the avenue has red the cross street's cars go
# over, holding back if you're about to come through.
import sys
p = sys.argv[1]; s = open(p).read()
def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count: sys.exit(f'pattern found {n}x (want {count}): {old[:90]!r}')
    s = s.replace(old, new)
rep("const road = { pts: [], pads: [], jumps: [], fin: 0 };", "const road = { pts: [], pads: [], jumps: [], isects: [], fin: 0 };")
rep("  if (road.jumps.length && road.jumps[0].s < cs) { const keep = road.jumps.filter(j => j.s >= cs); road.jumps.length = 0; road.jumps.push(...keep); }",
    "  if (road.jumps.length && road.jumps[0].s < cs) { const keep = road.jumps.filter(j => j.s >= cs); road.jumps.length = 0; road.jumps.push(...keep); }\n  if (road.isects.length && road.isects[0].s1 < cs) { const keep = road.isects.filter(q => q.s1 >= cs); road.isects.length = 0; road.isects.push(...keep); }")
# where a city point crosses a grid street (straight bits only, not in a lot), and the list of intersections
rep("    p.dirt = dirtAt(s); p.sk = sakAt(s); p.race = raceAt(s);",
    """    p.dirt = dirtAt(s); p.sk = sakAt(s); p.race = raceAt(s);
    p.xg = null;
    if (p.city > 0.5 && !pw) {
      const G = CITY.grid, h = CITY.street / 2 + 3;
      if (Math.abs(Math.sin(p.a)) < 0.12) { const k = Math.round(p.y / G); if (Math.abs(p.y - k * G) < h) p.xg = 'h' + k; }
      else if (Math.abs(Math.cos(p.a)) < 0.12) { const k = Math.round(p.x / G); if (Math.abs(p.x - k * G) < h) p.xg = 'v' + k; }
    }
    if (p.xg) {
      const L = road.isects[road.isects.length - 1];
      if (L && L.id === p.xg && s - L.s1 < 3 * DS) L.s1 = s;
      else road.isects.push({ s0: s, s1: s, id: p.xg, ph: nh(Math.round(s), 911) * TLIGHT.cyc, cam: nh(Math.round(s), 912) < 0.3, next: 0 });
    }""")
# ---- the bake: sidewalks open at the crossings; street patches; zebras and stop lines; no paint through them
rep("""    g.fillStyle = '#5c5e64'; g.fill();
    g.lineWidth = 1; g.strokeStyle = 'rgba(0,0,0,0.18)';        // the joints in the paving""",
    """    g.fillStyle = '#5c5e64'; g.fill();
    for (const is of isectsIn(runs)) {             // where a cross street meets the avenue: street, not sidewalk
      const r0 = roadAt(is.s0 - 2), r1 = roadAt(is.s1 + 2), w = Math.max(r0.wl, r0.wr) + 14;
      g.beginPath(); g.moveTo(r0.x - r0.nx * w, r0.y - r0.ny * w); g.lineTo(r0.x + r0.nx * w, r0.y + r0.ny * w); g.lineTo(r1.x + r1.nx * w, r1.y + r1.ny * w); g.lineTo(r1.x - r1.nx * w, r1.y - r1.ny * w); g.closePath();
      g.fillStyle = '#34363c'; g.fill();
    }
    g.lineWidth = 1; g.strokeStyle = 'rgba(0,0,0,0.18)';        // the joints in the paving""")
rep("""    for (const [i0, i1] of cruns) for (let i = i0 - (i0 % 4); i <= i1; i += 4) { if (i < i0) continue; const q = P[i]; for (const sd of [-1, 1]) {""",
    """    for (const [i0, i1] of cruns) for (let i = i0 - (i0 % 4); i <= i1; i += 4) { if (i < i0 || P[i].xg || P[i + 1] && P[i + 1].xg || P[i - 1] && P[i - 1].xg) continue; const q = P[i]; for (const sd of [-1, 1]) {""")
rep("""  if (cruns.length) {                            // the city: double yellow down the middle, dashed lanes, white edges
    const urban = q => q.city > 0.5;""", """  if (cruns.length) {                            // the city: double yellow down the middle, dashed lanes, white edges
    const urban = q => q.city > 0.5 && !q.xg;""")
rep("""    for (const sd of [-1, 1]) { pathRunsM(g, runs, q => sd * (q.hw - 4), urban); g.stroke(); }
  }
  g.restore();""", """    for (const sd of [-1, 1]) { pathRunsM(g, runs, q => sd * (q.hw - 4), urban); g.stroke(); }
    for (const is of isectsIn(runs)) {             // zebra crossings both sides of the junction, stop lines before them
      for (const [sa, sb] of [[is.s0 - 22, is.s0 - 6], [is.s1 + 6, is.s1 + 22]]) {
        const ra = roadAt(sa), rb = roadAt(sb);
        for (let l = -ra.hw + 6; l < ra.hw - 6; l += 11) {
          g.beginPath(); g.moveTo(ra.x + ra.nx * l, ra.y + ra.ny * l); g.lineTo(ra.x + ra.nx * (l + 6), ra.y + ra.ny * (l + 6));
          g.lineTo(rb.x + rb.nx * (l + 6), rb.y + rb.ny * (l + 6)); g.lineTo(rb.x + rb.nx * l, rb.y + rb.ny * l); g.closePath();
          g.fillStyle = 'rgba(236,236,230,0.82)'; g.fill();
        }
      }
      g.lineWidth = 3; g.strokeStyle = 'rgba(240,240,234,0.9)';
      for (const [sl, l0, l1] of [[is.s0 - 28, 4, 1], [is.s1 + 28, -1, -4]]) {
        const r = roadAt(sl), a = l0 > 0 ? 4 : -(r.hw - 3), b = l0 > 0 ? r.hw - 3 : -4;
        g.beginPath(); g.moveTo(r.x + r.nx * a, r.y + r.ny * a); g.lineTo(r.x + r.nx * b, r.y + r.ny * b); g.stroke();
      }
    }
  }
  g.restore();""")
rep("  for (const side of [-1, 1]) { pathRunsM(g, runs, p => side * (p.hw + 1.2), p => p.city > 0.5 && !padHalfWidth(p.s)); g.lineWidth = 3; g.strokeStyle = '#8f9198'; g.stroke(); }   // the city's kerbs",
    "  for (const side of [-1, 1]) { pathRunsM(g, runs, p => side * (p.hw + 1.2), p => p.city > 0.5 && !padHalfWidth(p.s) && !p.xg); g.lineWidth = 3; g.strokeStyle = '#8f9198'; g.stroke(); }   // the city's kerbs")
# ---- the lights, the waiting, the cross traffic (runtime)
rep("""// ---- the jumps: going over one at speed sends you flying; how long for depends on how fast""",
    """// ---- the city's junctions. TLIGHT: the avenue's cycle (s): green, then yellow, then red while the cross street goes
const TLIGHT = { cyc: 11.5, green: 6.4, yellow: 1.6, clear: 0.8 };
let GREEN_GLOW = null;
function isectsIn(runs) {
  const out = [], P = road.pts;
  for (const [i0, i1] of runs) { const s0 = P[i0].s - 60, s1 = P[i1].s + 60; for (const q of road.isects) if (q.s1 > s0 && q.s0 < s1 && !out.includes(q)) out.push(q); }
  return out;
}
const lightPh = is => (T + is.ph) % TLIGHT.cyc;
function lightOf(is) { const t = lightPh(is); return t < TLIGHT.green ? 0 : t < TLIGHT.green + TLIGHT.yellow ? 1 : 2; }   // the avenue's: 0 green 1 yellow 2 red
const sideGreen = is => lightPh(is) > TLIGHT.green + TLIGHT.yellow + TLIGHT.clear && lightPh(is) < TLIGHT.cyc - 0.9;
function nextIsect(s, dir) {                    // the next junction this way along the avenue
  const L = road.isects;
  if (dir > 0) { for (const q of L) if (q.s0 > s) return q; return null; }
  for (let k = L.length - 1; k >= 0; k--) if (L[k].s1 < s) return L[k];
  return null;
}
// the signal heads: on a pole at the corner, a mast arm out over the lanes that come to it, the lit lamp glowing
function drawSignals(k0) {
  if (!road.isects.length) return;
  if (!GREEN_GLOW) GREEN_GLOW = radial(64, [[0, 'rgba(120,255,170,1)'], [0.35, 'rgba(60,240,130,0.5)'], [1, 'rgba(40,220,110,0)']]);
  const ps = playerRoad(), sc = (x, y) => [LCX + (x - LCAMX) * k0, LCY + (y - LCAMY) * k0];
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.lineCap = 'round';
  for (const is of road.isects) {
    if (is.s1 < ps.s - 900 || is.s0 > ps.s + 1500) continue;
    const L = lightOf(is), side = sideGreen(is);
    for (const [sw, sd] of [[is.s0 - 30, 1], [is.s1 + 30, -1]]) {       // the avenue's two heads: each over its own lanes
      const r = roadAt(sw), px = r.x + r.nx * sd * (r.hw + 12), py = r.y + r.ny * sd * (r.hw + 12), hx = r.x + r.nx * sd * r.hw * 0.42, hy = r.y + r.ny * sd * r.hw * 0.42;
      const [a, b] = sc(px, py), [c, d] = sc(hx, hy);
      if (Math.max(a, c) < -60 || Math.min(a, c) > SW + 60 || Math.max(b, d) < -60 || Math.min(b, d) > SH + 60) continue;
      ctx.globalAlpha = 0.5; ctx.strokeStyle = '#000'; ctx.lineWidth = 3.4 * k0; ctx.beginPath(); ctx.moveTo(a + 3 * k0, b + 4 * k0); ctx.lineTo(c + 3 * k0, d + 4 * k0); ctx.stroke();
      ctx.globalAlpha = 1; ctx.strokeStyle = '#4b4e56'; ctx.lineWidth = 2.6 * k0; ctx.beginPath(); ctx.moveTo(a, b); ctx.lineTo(c, d); ctx.stroke();
      ctx.fillStyle = '#26282e'; ctx.beginPath(); ctx.arc(a, b, 3.6 * k0, 0, TAU); ctx.fill();
      const ux = (c - a), uy = (d - b), ul = Math.hypot(ux, uy) || 1;
      ctx.fillStyle = '#16171b';
      ctx.save(); ctx.translate(c, d); ctx.rotate(Math.atan2(uy, ux)); ctx.fillRect(-11 * k0, -3.6 * k0, 22 * k0, 7.2 * k0); ctx.restore();
      const lamp = (k, on, img, col) => { const x = c + ux / ul * (k * 7 * k0), y = d + uy / ul * (k * 7 * k0);
        ctx.fillStyle = on ? col : 'rgba(70,72,78,1)'; ctx.beginPath(); ctx.arc(x, y, 2.4 * k0, 0, TAU); ctx.fill();
        if (on) { ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = 0.85; ctx.drawImage(img, x - 15 * k0, y - 15 * k0, 30 * k0, 30 * k0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; } };
      lamp(-1, L === 2, RED_GLOW, '#ff5040'); lamp(0, L === 1, AMBER, '#ffc040'); lamp(1, L === 0, GREEN_GLOW, '#60ff9a');
    }
    for (const [sw, sd] of [[is.s0 - 30, -1], [is.s1 + 30, 1]]) {      // the cross street's: a small head at the other corners
      const r = roadAt(sw), x = r.x + r.nx * sd * (r.hw + 12), y = r.y + r.ny * sd * (r.hw + 12), [a, b] = sc(x, y);
      if (a < -40 || b < -40 || a > SW + 40 || b > SH + 40) continue;
      ctx.fillStyle = '#26282e'; ctx.beginPath(); ctx.arc(a, b, 3.6 * k0, 0, TAU); ctx.fill();
      ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = 0.75; ctx.drawImage(side ? GREEN_GLOW : RED_GLOW, a - 11 * k0, b - 11 * k0, 22 * k0, 22 * k0);
      ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
    }
  }
  ctx.lineCap = 'butt';
}
// the cross streets' traffic: goes over while the avenue has red; holds back for you; gone once it's well across
const CROSS = { cars: [], v: 150, max: 7 };
function crossGeo(is) {                         // the junction's middle, and which way its street runs
  const r = roadAt((is.s0 + is.s1) / 2), G = CITY.grid, k = +is.id.slice(1);
  return is.id[0] === 'h' ? { cx: r.x, cy: k * G, ax: 1, ay: 0, w: Math.max(r.wl, r.wr) } : { cx: k * G, cy: r.y, ax: 0, ay: 1, w: Math.max(r.wl, r.wr) };
}
function updateCross(dt) {
  const C = CROSS.cars, ps = playerRoad();
  if (LAB.on || !road.isects.length) { C.length = 0; return; }
  for (const is of road.isects) {               // new ones, out of sight up the cross street, when it's their turn
    if (is.s0 < ps.s + 120 || is.s0 > ps.s + 1500 || !sideGreen(is) || C.length >= CROSS.max || T < is.next) continue;
    const g = crossGeo(is), sd = rand() < 0.5 ? -1 : 1, dx = g.ax * sd, dy = g.ay * sd, lane = 8.5;
    const x = g.cx - dx * 420 + (-dy) * -lane * 0 + dy * 0, rx = -dy, ry = dx;     // its right: (−dy, dx); keep to the right
    const sx = g.cx - dx * 420 + rx * lane, sy = g.cy - dy * 420 + ry * lane;
    if (!offScreen(sx, sy) || C.some(c => c.is === is && c.dx === dx && c.u < -300)) { is.next = T + 0.5; continue; }
    const c = newTraffic(), kind = CAR_KINDS[(rand() * CAR_KINDS.length) | 0];
    Object.assign(c, { cross: true, live: true, kind, L: TRAF_LEN[kind], W: TRAF_W[kind], wb: TRAF_LEN[kind] * 0.6, x: sx, y: sy, a: Math.atan2(dx, -dy), v: CROSS.v * 0.8, dx, dy, is, cx: g.cx + rx * lane, cy: g.cy + ry * lane, w: g.w, u: -420, state: 'drive', dir: 1 });
    C.push(c); is.next = T + 1.4 + rand() * 1.2;
  }
  for (let n = C.length - 1; n >= 0; n--) {
    const c = C[n], is = c.is;
    c.u = (c.x - c.cx) * c.dx + (c.y - c.cy) * c.dy;
    if (c.u > c.w + 420 || (is.s1 < ps.s - 700 && offScreen(c.x, c.y))) { C.splice(n, 1); continue; }
    const before = c.u < -(c.w + 4 + c.L / 2);
    let vT = CROSS.v;
    if (before) {                                // not out on the avenue yet: wait at the line for its light, and for you
      const stop = -(c.w + 12 + c.L / 2) - c.u, yours = is.s0 - ps.s, tP = yours / Math.max(ps.vs, 40);
      if (!sideGreen(is) || (yours > -40 && yours < 560 && tP < 2.6) || (ps.s > is.s0 - 60 && ps.s < is.s1 + 60)) vT = Math.min(vT, Math.sqrt(Math.max(0, 2 * 260 * (stop - 2))));
    }
    for (const o of C) {                         // and for the car in front
      if (o === c || o.dx !== c.dx || o.dy !== c.dy || o.is !== is) continue;
      const d = o.u - c.u - (o.L + c.L) / 2 - 10;
      if (d > -5 && d < 200) vT = Math.min(vT, Math.max(0, o.v + Math.sqrt(2 * 260 * Math.max(0, d - 4))) * (d < 2 ? 0 : 1));
    }
    const acc = clamp((vT - c.v) * 3, -340, 150);
    c.v = Math.max(0, c.v + acc * dt); c.brake = acc < -30 || c.v < 3 ? 1 : 0;
    c.a = Math.atan2(c.dx, -c.dy) + (c.spin || 0); c.spin = (c.spin || 0) * Math.exp(-2 * dt) + c.yawV * dt; c.yawV *= Math.exp(-3 * dt);
    c.x += c.dx * c.v * dt + c.sx * dt; c.y += c.dy * c.v * dt + c.sy * dt;
    const kk = Math.exp(-4 * dt); c.sx *= kk; c.sy *= kk;
    if (c.hitT > 0) c.hitT -= dt; if (c.hazard > 0) c.hazard -= dt;
  }
}
// ---- the jumps: going over one at speed sends you flying; how long for depends on how fast""")
rep("  updateTraffic(dt);\n  updateCops(dt);\n  collideCars();\n", "  updateTraffic(dt);\n  updateCops(dt);\n  updateCross(dt);\n  collideCars();\n")
rep("""    // lots on the way: sometimes pull in and park for a while ("from lot to lot")""",
    """    if (r.city > 0.5 && tc.state === 'drive') {           // the lights: stop at the line on red (on yellow too, if it can)
      const is = nextIsect(tc.s + tc.dir * (tc.L / 2 - 6), tc.dir);
      if (is) {
        const d = ((tc.dir > 0 ? is.s0 - 28 : is.s1 + 28) - tc.s) * tc.dir - tc.L / 2, L = lightOf(is);
        if (d > -6 && d < 460 && (L === 2 || (L === 1 && d > tc.v * tc.v / (2 * TRAF.B * 0.9)))) brakeFor(Math.max(0, d), tc.v);
      }
    }
    // lots on the way: sometimes pull in and park for a while ("from lot to lot")""")
rep("  for (const list of [TRAF.cars, COP.cars]) for (const tc of list) {", "  for (const list of [TRAF.cars, COP.cars, CROSS.cars]) for (const tc of list) {")
rep("  for (const c of COP.cars) SOLID.push(c);", "  for (const c of COP.cars) SOLID.push(c);\n  for (const c of CROSS.cars) SOLID.push(c);")
rep("  for (const tc of TRAF.cars) if (tc.live) drawTrafficCar(tc, k0, blinkOn);\n}", "  for (const tc of TRAF.cars) if (tc.live) drawTrafficCar(tc, k0, blinkOn);\n  for (const tc of CROSS.cars) drawTrafficCar(tc, k0, blinkOn);\n}")
rep("    drawCar(k0);\n    drawSmoke(k0);\n    drawKick(k0);\n    drawSparks(k0);\n    drawFlashes(k0);",
    "    drawCar(k0);\n    drawSignals(k0);\n    drawSmoke(k0);\n    drawKick(k0);\n    drawSparks(k0);\n    drawFlashes(k0);")
open(p, 'w').write(s); print('ok')
