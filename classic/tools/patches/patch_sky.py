# The city, again: tons of skyscrapers, wide 4-way crossroads, tons of traffic.
# The buildings stand up: seen from a drone over the avenue, each leans away from it by its height, so you see the
# face that looks at the road (its windows, many lit) and its roof further out; the nearer ones stand in front of the
# ones behind. Lit windows are lit through the light map (so a roof in front still hides them). The cross streets are
# four lanes now, the blocks bigger, the traffic twice as much, the cross traffic in two lanes each way.
import sys
p = sys.argv[1]; s = open(p).read()
def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count: sys.exit(f'pattern found {n}x (want {count}): {old[:90]!r}')
    s = s.replace(old, new)
rep("const CITY = { hw: 96, walk: 26, sep: 440, grid: 330, street: 34, n: 11, lanes: [0.27, 0.74] };",
    "const CITY = { hw: 96, walk: 26, sep: 460, grid: 430, street: 76, n: 20, lanes: [0.27, 0.74] };")
rep("const CROSS = { cars: [], v: 175, max: 7 };", "const CROSS = { cars: [], v: 175, max: 14 };")
# heights (world units) and which way each building leans (away from the avenue), decided with the block
rep("""    const hgt = 0.22 + Math.pow(rnd(), 1.7) * 0.95, roof = ROOFS[(rnd() * ROOFS.length) | 0], seed = (rnd() * 1e9) | 0;
    if (!L || L.x1 - L.x0 < 24 || L.y1 - L.y0 < 24) continue;
    b.blds.push(Object.assign(L, { h: hgt, roof, seed }));""", """    const H = 46 + Math.pow(rnd(), 0.75) * 330, roof = ROOFS[(rnd() * ROOFS.length) | 0], seed = (rnd() * 1e9) | 0, ft = (rnd() * 4) | 0;
    if (!L || L.x1 - L.x0 < 24 || L.y1 - L.y0 < 24) continue;
    b.blds.push(Object.assign(L, { H, h: H / 376, roof, seed, ft }));""")
rep("""  // which sides face the main road (shop fronts, signs): an edge whose outside, a little way out, is the road
  for (const B of b.blds) {""", """  // which way each leans: straight away from the nearest bit of road (a drone up over the road sees them so)
  const near = [], P = road.pts;
  for (const [i0, i1] of roadRuns(b.x0 - 900, b.y0 - 900, b.x1 + 900, b.y1 + 900)) for (let i = i0 - (i0 % 2); i <= i1; i += 2) if (i >= 0) near.push(P[i]);
  for (const B of b.blds) {
    const mx = (B.x0 + B.x1) / 2, my = (B.y0 + B.y1) / 2;
    let q = null, bd = 1e18;
    for (const t of near) { const d = (t.x - mx) ** 2 + (t.y - my) ** 2; if (d < bd) { bd = d; q = t; } }
    let dx = 0, dy = -1, dist = 600;
    if (q) { const lat = (mx - q.x) * q.nx + (my - q.y) * q.ny; dx = Math.sign(lat || 1) * q.nx; dy = Math.sign(lat || 1) * q.ny; dist = Math.sqrt(bd); }
    B.dist = dist; B.lx = dx * B.H * SKY.k; B.ly = dy * B.H * SKY.k; B.dx = dx; B.dy = dy;
  }
  // which sides face the main road (shop fronts, signs): an edge whose outside, a little way out, is the road
  for (const B of b.blds) {""")
rep("""function drawCityGround(g, blocks) {
  const G = CITY.grid, h = CITY.street / 2;
  g.fillStyle = '#34363c';                                     // the streets
  for (const b of blocks) g.fillRect(b.bx * G, b.by * G, G, G);
  g.lineWidth = 1.6; g.strokeStyle = 'rgba(236,232,220,0.55)'; g.setLineDash([10, 12]);   // their centre lines
  for (const b of blocks) { g.beginPath(); g.moveTo(b.bx * G, b.by * G); g.lineTo((b.bx + 1) * G, b.by * G); g.moveTo(b.bx * G, b.by * G); g.lineTo(b.bx * G, (b.by + 1) * G); g.stroke(); }
  g.setLineDash([]);""", """// the faces: a tile of windows (8 x 8), the same picture for the map and, white where a window is lit, for the light
const SKY = { k: 0.3, tw: 40, th: 46 };
let FAC = null;
function facadeTiles() {
  if (FAC) return FAC;
  FAC = { base: [], lm: [] };
  for (let t = 0; t < 4; t++) {
    const a = mk(64, 64), b = mk(64, 64), ga = a.getContext('2d'), gb = b.getContext('2d'), r = mulberry32(777 + t * 31);
    ga.fillStyle = ['#2c323e', '#33343a', '#2a3038', '#38342f'][t]; ga.fillRect(0, 0, 64, 64);
    ga.fillStyle = 'rgba(255,255,255,0.05)'; for (let c = 0; c < 8; c++) ga.fillRect(c * 8, 0, 1.2, 64);     // the mullions
    const lit = 0.3 + t * 0.06;
    for (let row = 0; row < 8; row++) for (let col = 0; col < 8; col++) {
      const x = col * 8 + 2, y = row * 8 + 2, on = r() < lit, warm = r() < 0.72;
      ga.fillStyle = on ? (warm ? '#ffd690' : '#c9e0ff') : 'rgba(10,14,22,0.92)'; ga.fillRect(x, y, 4.6, 5);
      if (on) { gb.fillStyle = '#ffffff'; gb.fillRect(x - 0.5, y - 0.5, 5.6, 6); }
    }
    FAC.base.push(a); FAC.lm.push(b);
  }
  return FAC;
}
// the faces that look toward the avenue: (from a corner) along the edge, and up (the lean)
function facadeQuads(B) {
  const out = [];
  if (B.dx > 0.05) out.push([B.x0, B.y1, 0, B.y0 - B.y1]);          // the west face
  if (B.dx < -0.05) out.push([B.x1, B.y0, 0, B.y1 - B.y0]);         // the east face
  if (B.dy > 0.05) out.push([B.x0, B.y0, B.x1 - B.x0, 0]);          // the north face
  if (B.dy < -0.05) out.push([B.x1, B.y1, B.x0 - B.x1, 0]);         // the south face
  return out;
}
function drawFacades(g, B, light) {
  const T = facadeTiles(), img = light ? T.lm[B.ft] : T.base[B.ft];
  for (const [ox, oy, ex, ey] of facadeQuads(B)) {
    const len = Math.hypot(ex, ey), nU = Math.max(1, Math.round(len / SKY.tw)), nV = Math.max(1, Math.round(B.H / SKY.th));
    for (let i = 0; i < nU; i++) for (let j = 0; j < nV; j++) {
      g.save();
      g.transform(ex / (64 * nU), ey / (64 * nU), -B.lx / (64 * nV), -B.ly / (64 * nV), ox + ex * i / nU + B.lx * (1 - j / nV), oy + ey * i / nU + B.ly * (1 - j / nV));
      g.drawImage(img, 0, 0); g.restore();
    }
  }
}
const sortByDist = blocks => { const all = []; for (const b of blocks) for (const B of b.blds) all.push(B); return all.sort((a, b) => b.dist - a.dist); };
function drawCityGround(g, blocks) {
  const G = CITY.grid, h = CITY.street / 2;
  g.fillStyle = '#34363c';                                     // the streets
  for (const b of blocks) g.fillRect(b.bx * G, b.by * G, G, G);
  g.lineWidth = 1.5; g.strokeStyle = 'rgba(244,196,52,0.8)';  // four lanes: double yellow, dashed lanes
  for (const b of blocks) for (const o of [-2.4, 2.4]) { g.beginPath(); g.moveTo(b.bx * G, b.by * G + o); g.lineTo((b.bx + 1) * G, b.by * G + o); g.moveTo(b.bx * G + o, b.by * G); g.lineTo(b.bx * G + o, (b.by + 1) * G); g.stroke(); }
  g.strokeStyle = 'rgba(236,232,220,0.6)'; g.setLineDash([12, 14]);
  for (const b of blocks) for (const o of [-h / 2, h / 2]) { g.beginPath(); g.moveTo(b.bx * G, b.by * G + o); g.lineTo((b.bx + 1) * G, b.by * G + o); g.moveTo(b.bx * G + o, b.by * G); g.lineTo(b.bx * G + o, (b.by + 1) * G); g.stroke(); }
  g.setLineDash([]);""")
rep("""  for (const b of blocks) for (const B of b.blds) {            // the shadows, longer from the taller ones
    const ox = 4 + 15 * B.h, oy = 6 + 19 * B.h;
    g.fillStyle = 'rgba(0,0,0,0.5)'; g.fillRect(B.x0 + ox, B.y0 + oy, B.x1 - B.x0, B.y1 - B.y0);
  }
  for (const b of blocks) for (const B of b.blds) drawRoof(g, B);
}""", """  for (const B of sortByDist(blocks)) {                        // far ones first: the nearer stand in front of them
    drawFacades(g, B, false);
    g.save(); g.translate(B.lx, B.ly); drawRoof(g, B); g.restore();
  }
}
// in the light: the lit windows white (so they keep their colour), each roof back to the dark (it hides what's behind it)
function cityWindowsLight(lg, blocks) {
  for (const B of sortByDist(blocks)) {
    drawFacades(lg, B, true);
    lg.fillStyle = NIGHT.ambient; lg.fillRect(B.x0 + B.lx, B.y0 + B.ly, B.x1 - B.x0, B.y1 - B.y0);
  }
}""")
rep("    for (const [x, y, on] of B.sky || []) if (on) { g.globalAlpha = 0.9; g.fillStyle = '#ffd99a'; g.fillRect(x - 3.4, y - 2, 6.8, 4); }\n    if (B.beacon) { g.globalAlpha = 0.9; g.drawImage(TAIL, B.beacon[0] - 6, B.beacon[1] - 6, 12, 12); }",
    "    for (const [x, y, on] of B.sky || []) if (on) { g.globalAlpha = 0.9; g.fillStyle = '#ffd99a'; g.fillRect(x + B.lx - 3.4, y + B.ly - 2, 6.8, 4); }\n    if (B.beacon) { g.globalAlpha = 0.9; g.drawImage(TAIL, B.beacon[0] + B.lx - 6, B.beacon[1] + B.ly - 6, 12, 12); }")
rep("  { const [mx, my, mw] = moonMap(X0, Y0, E); lg.drawImage(MOONC, mx, my, mw, mw); }",
    "  { const [mx, my, mw] = moonMap(X0, Y0, E); lg.drawImage(MOONC, mx, my, mw, mw); }\n  if (cityBl.length) cityWindowsLight(lg, cityBl);")
# the cross traffic: two lanes each way on the wider streets
rep("    const g = crossGeo(is), sd = rand() < 0.5 ? -1 : 1, dx = g.ax * sd, dy = g.ay * sd, lane = 8.5;",
    "    const g = crossGeo(is), sd = rand() < 0.5 ? -1 : 1, dx = g.ax * sd, dy = g.ay * sd, lane = rand() < 0.5 ? 10 : 28;")
rep("    if (!offScreen(sx, sy) || C.some(c => c.is === is && c.dx === dx && c.u < -300)) { is.next = T + 0.5; continue; }",
    "    if (!offScreen(sx, sy) || C.some(c => c.is === is && c.dx === dx && c.lane === lane && c.u < -300)) { is.next = T + 0.3; continue; }")
rep("    Object.assign(c, { cross: true, live: true, kind,", "    Object.assign(c, { lane, cross: true, live: true, kind,")
rep("    C.push(c); is.next = T + 1.4 + rand() * 1.2;", "    C.push(c); is.next = T + 0.6 + rand() * 0.7;")
rep("      if (o === c || o.dx !== c.dx || o.dy !== c.dy || o.is !== is) continue;", "      if (o === c || o.dx !== c.dx || o.dy !== c.dy || o.is !== is || o.lane !== c.lane) continue;")
open(p, 'w').write(s); print('ok')
