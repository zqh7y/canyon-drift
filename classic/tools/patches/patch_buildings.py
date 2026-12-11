import sys
p = sys.argv[1]
s = open(p).read()
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, (n, old[:90])
    s = s.replace(old, new)

rep("// the stretches of these runs that are dirt road\nfunction dirtRuns(runs) {",
"""// buildings: now and then a farmhouse, a shed or a little shop back from the road in a clearing, sometimes a few
// together (a hamlet), so the forest isn't all trees. Each hangs off one road point, so whichever map piece draws it,
// it's the same one. step: road points between spots; hamlet: points per stretch that is or isn't a hamlet
const BLD = { step: 11, hamlet: 150, hamletP: 0.38, inP: 0.6, soloP: 0.035 };
const ROOFS = [['#4f566a', '#383d4d', '#717a96'], ['#7a4b3b', '#5c392c', '#9a6650'], ['#435d4f', '#33473c', '#62806d'], ['#717b88', '#5b636f', '#8e98a6']];
function bldBase(i) {                       // the dice for spot i (no checks yet)
  if (i < 0 || i % BLD.step || nh(i, 302) > (nh(Math.floor(i / BLD.hamlet), 301) < BLD.hamletP ? BLD.inP : BLD.soloP)) return null;
  const r = nh(i, 304), type = r < 0.58 ? 0 : r < 0.82 ? 1 : 2;      // house, shed, shop
  return { side: nh(i, 303) < 0.5 ? -1 : 1, type,
    L: type === 2 ? 74 + nh(i, 305) * 30 : type === 1 ? 56 + nh(i, 305) * 30 : 52 + nh(i, 305) * 26,
    D: type === 2 ? 52 + nh(i, 306) * 18 : type === 1 ? 38 + nh(i, 306) * 16 : 38 + nh(i, 306) * 14 };
}
function buildingAt(i) {
  const P = road.pts, p = P[i], b = bldBase(i);
  if (!b || !p || p.stage === undefined) return null;
  const pb = bldBase(i - BLD.step);
  if (pb && pb.side === b.side && (pb.L + b.L) / 2 > BLD.step * DS - 8) return null;     // would touch the one before
  const w = b.side < 0 ? p.wl : p.wr, off = w + 30 + nh(i, 307) * 60 + b.D / 2;
  const x = p.x + p.nx * b.side * off, y = p.y + p.ny * b.side * off, rot = Math.atan2(p.ty, p.tx) + (nh(i, 308) - 0.5) * 0.36, c = Math.cos(rot), sn = Math.sin(rot);
  for (const [u, v] of [[0, 0], [1, 1], [1, -1], [-1, 1], [-1, -1], [1, 0], [-1, 0], [0, 1], [0, -1]]) {   // clear of every road and lot
    const hx = u * (b.L / 2 + 8), hy = v * (b.D / 2 + 8);
    if (!offRoad(x + c * hx - sn * hy, y + sn * hx + c * hy, 12)) return null;
  }
  return Object.assign(b, { x, y, rot, c, s: sn, i, lit: nh(i, 309) < (b.type === 1 ? 0.3 : 0.75), roof: ROOFS[b.type === 1 ? 3 : (nh(i, 310) * 3) | 0] });
}
function buildingsIn(runs, X0, Y0, E) {
  const out = [];
  for (const [i0, i1] of runs) for (let i = i0 - (i0 % BLD.step); i <= i1; i += BLD.step) {
    const b = i >= 0 ? buildingAt(i) : null;
    if (b && b.x > X0 - 160 && b.y > Y0 - 160 && b.x < X0 + E + 160 && b.y < Y0 + E + 160) out.push(b);
  }
  return out;
}
function inBuilding(blds, x, y, m) {
  for (const b of blds) { const dx = x - b.x, dy = y - b.y, u = dx * b.c + dy * b.s, v = -dx * b.s + dy * b.c; if (Math.abs(u) < b.L / 2 + 14 + m && Math.abs(v) < b.D / 2 + 12 + m) return true; }
  return false;
}
// on the ground: the clearing and yard, the shadow, the roof (tiles, tin or a flat roof with its plant)
function drawBuildings(g, blds) {
  for (const b of blds) {
    const L = b.L, D = b.D, h2 = D / 2, l2 = L / 2;
    g.save(); g.translate(b.x, b.y); g.rotate(b.rot);
    g.fillStyle = 'rgba(30,34,26,0.55)'; g.beginPath(); g.ellipse(0, 0, l2 + 30, h2 + 26, 0, 0, TAU); g.fill();      // the clearing
    g.fillStyle = 'rgba(86,78,62,0.7)'; g.fillRect(-l2 - 12, -h2 - 10, L + 24, D + 20);                       // the yard
    const sx = 5 * b.c + 6 * b.s, sy = -5 * b.s + 6 * b.c;                                                  // shadow falls like the trees'
    g.fillStyle = 'rgba(0,0,0,0.5)'; g.fillRect(-l2 + sx, -h2 + sy, L, D);
    if (b.type === 0) {                                // a house: two slopes of tiles meeting at the ridge
      g.fillStyle = b.roof[0]; g.fillRect(-l2, -h2, L, h2); g.fillStyle = b.roof[1]; g.fillRect(-l2, 0, L, h2);
      g.beginPath(); for (let u = -l2 + 4; u < l2; u += 4.5) { g.moveTo(u, -h2); g.lineTo(u, h2); }
      g.lineWidth = 1; g.strokeStyle = 'rgba(0,0,0,0.2)'; g.stroke();
      g.lineWidth = 3; g.strokeStyle = b.roof[2]; g.beginPath(); g.moveTo(-l2, 0); g.lineTo(l2, 0); g.stroke();
    } else if (b.type === 1) {                         // a shed: one slope of tin, a bit of rust
      g.fillStyle = b.roof[0]; g.fillRect(-l2, -h2, L, D);
      g.beginPath(); for (let u = -l2 + 2.5; u < l2; u += 3) { g.moveTo(u, -h2); g.lineTo(u, h2); }
      g.lineWidth = 1; g.strokeStyle = 'rgba(255,255,255,0.08)'; g.stroke();
      g.fillStyle = 'rgba(0,0,0,0.2)'; g.fillRect(-l2, h2 - 5, L, 5);
      g.fillStyle = 'rgba(122,70,40,0.45)'; g.fillRect(-l2 + nh(b.i, 311) * (L - 16), -h2 + 4, 12, D * 0.5);
    } else {                                           // a shop: flat roof, a parapet, the air-con units, a skylight
      g.fillStyle = '#4c4f57'; g.fillRect(-l2, -h2, L, D);
      g.lineWidth = 3; g.strokeStyle = '#666a73'; g.strokeRect(-l2 + 1.5, -h2 + 1.5, L - 3, D - 3);
      g.fillStyle = '#868b95'; g.fillRect(l2 - 20, -h2 + 8, 11, 11); g.fillRect(l2 - 20, -h2 + 23, 11, 11);
      g.fillStyle = 'rgba(0,0,0,0.35)'; g.fillRect(l2 - 18, -h2 + 10, 7, 7); g.fillRect(l2 - 18, -h2 + 25, 7, 7);
      g.fillStyle = '#5d6f80'; g.fillRect(-l2 + 10, -6, L * 0.32, 12);
    }
    g.lineWidth = 1.2; g.strokeStyle = 'rgba(0,0,0,0.4)'; g.strokeRect(-l2, -h2, L, D);
    g.restore();
  }
}
// what shines at night: warm windows under the eaves, a shop's sign (after the light pass, added on top)
function drawBuildingLights(g, blds) {
  for (const b of blds) {
    if (!b.lit) continue;
    g.save(); g.translate(b.x, b.y); g.rotate(b.rot);
    const L = b.L, h2 = b.D / 2, front = -b.side * h2;      // the side facing the road
    if (b.type === 2) {
      const col = ['255,80,80', '90,200,255', '120,255,170', '255,220,90'][(nh(b.i, 312) * 4) | 0];
      g.lineCap = 'round'; g.lineWidth = 7; g.strokeStyle = 'rgba(' + col + ',0.25)'; g.beginPath(); g.moveTo(-L * 0.25, front * 0.92); g.lineTo(L * 0.25, front * 0.92); g.stroke();
      g.lineWidth = 2.6; g.strokeStyle = 'rgba(' + col + ',0.95)'; g.stroke(); g.lineCap = 'butt';
    } else {
      const n = 2 + ((nh(b.i, 313) * 2) | 0);
      g.fillStyle = 'rgba(255,208,134,0.9)';
      for (let k = 1; k <= n; k++) { const u = -L / 2 + k * L / (n + 1); g.fillRect(u - 3, front * 0.9 - 1, 6, 2.2); if (nh(b.i * 5 + k, 314) < 0.5) g.fillRect(u - 3, -front * 0.9 - 1, 6, 2.2); }
    }
    g.restore();
  }
}
// the stretches of these runs that are dirt road
function dirtRuns(runs) {""")

# draw them: clearing and roof after the gravel, before the trees; no tree where a house stands
rep("""  for (const pd of pads) { stadium(g, pd, CURB_W + 14); g.fillStyle = pattern(g, IMG.gravel, 0.42); g.fill(); }
  yield;
  // trees and rocks along the forest edge (the same ones whichever chunk draws them)""",
"""  for (const pd of pads) { stadium(g, pd, CURB_W + 14); g.fillStyle = pattern(g, IMG.gravel, 0.42); g.fill(); }
  const blds = buildingsIn(runs, X0, Y0, E);
  if (blds.length) drawBuildings(g, blds);
  yield;
  // trees and rocks along the forest edge (the same ones whichever chunk draws them)""")
rep("      if (!offRoad(x, y, rock ? 2 : 10)) continue;\n      const kind = rock ? ROCKS",
    "      if (!offRoad(x, y, rock ? 2 : 10)) continue;\n      if (blds.length && inBuilding(blds, x, y, rock ? 0 : 6)) continue;   // a house stands there\n      const kind = rock ? ROCKS")
# light: warm pools round the lit houses, a cool one round a shop
rep("""  for (const v of vends) {
    const cx = v.x + v.fx * 26, cy = v.y + v.fy * 26, r = 110, gr = lg.createRadialGradient(cx, cy, 0, cx, cy, r);""",
"""  for (const b of blds) {
    if (!b.lit) continue;
    const r = Math.max(b.L, b.D) * 1.25, fx = b.x + b.s * b.side * b.D * 0.3, fy = b.y - b.c * b.side * b.D * 0.3;   // a little toward the road
    const col = b.type === 2 ? '205,222,255' : '255,184,112', gr = lg.createRadialGradient(fx, fy, 0, fx, fy, r);
    gr.addColorStop(0, 'rgba(' + col + ',0.7)'); gr.addColorStop(0.5, 'rgba(' + col + ',0.28)'); gr.addColorStop(1, 'rgba(' + col + ',0)');
    lg.fillStyle = gr; lg.fillRect(fx - r, fy - r, r * 2, r * 2);
  }
  for (const v of vends) {
    const cx = v.x + v.fx * 26, cy = v.y + v.fy * 26, r = 110, gr = lg.createRadialGradient(cx, cy, 0, cx, cy, r);""")
rep("""  for (const L of lamps) {
    g.globalAlpha = 0.85; g.drawImage(GLOW, L.lx - 13, L.ly - 13, 26, 26);""",
"""  if (blds.length) drawBuildingLights(g, blds);
  for (const L of lamps) {
    g.globalAlpha = 0.85; g.drawImage(GLOW, L.lx - 13, L.ly - 13, 26, 26);""")
open(p, 'w').write(s)
print('ok')
