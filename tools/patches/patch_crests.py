# The jumps are rally crests now (трамплин), not wooden kickers: the dirt road rises over a hump and drops away
# behind it. Fans stand along the tape on both sides (some with their phones up), a campfire burns by the road,
# the trees are cleared round it, there are scuff marks where everyone lands, and the cameras flash as you fly.
import sys
p = sys.argv[1]; s = open(p).read()
def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count: sys.exit(f'pattern found {n}x (want {count}): {old[:90]!r}')
    s = s.replace(old, new)
a = s.index("function drawJumps(g, js) {")
b = s.index("\n}\n", a) + 3
s = s[:a] + """// the hump, as a picture: lit going up (your headlights), the crest, then dark where it drops away; soft at the sides
let CREST = null;
function crestImg() {
  if (CREST) return CREST;
  const c = mk(64, 200), g = c.getContext('2d'), gr = g.createLinearGradient(0, 200, 0, 0);   // bottom: the run-up, top: beyond
  gr.addColorStop(0, 'rgba(226,182,120,0)'); gr.addColorStop(0.35, 'rgba(226,182,120,0.15)'); gr.addColorStop(0.52, 'rgba(236,196,136,0.34)');
  gr.addColorStop(0.55, 'rgba(244,210,152,0.44)'); gr.addColorStop(0.57, 'rgba(12,9,6,0.52)'); gr.addColorStop(0.7, 'rgba(12,9,6,0.3)'); gr.addColorStop(1, 'rgba(12,9,6,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 64, 200);
  const side = g.createLinearGradient(0, 0, 64, 0);
  side.addColorStop(0, 'rgba(0,0,0,0)'); side.addColorStop(0.16, 'rgba(0,0,0,1)'); side.addColorStop(0.84, 'rgba(0,0,0,1)'); side.addColorStop(1, 'rgba(0,0,0,0)');
  g.globalCompositeOperation = 'destination-in'; g.fillStyle = side; g.fillRect(0, 0, 64, 200);
  return (CREST = c);
}
const FAN_COLS = ['#e8542f', '#f2c230', '#3a7bd5', '#e9edf2', '#d83a3a', '#2fae6a', '#23252d', '#ff8a2a'];
function crestOf(j) {                     // the fans along the tape either side, and their fire: where, decided once
  if (j.fans) return j;
  const r = roadAt(j.s), sd = Math.round(j.s), fans = [];
  for (const side of [-1, 1]) {
    const n = 6 + ((nh(sd, side > 0 ? 801 : 802) * 6) | 0);
    for (let k = 0; k < n; k++) {
      const u = nh(sd + k * 13, side > 0 ? 803 : 804), v = nh(sd + k * 7, side > 0 ? 805 : 806);
      const f = { lat: side * (r.hw + 36 + v * 38), ds: -150 + u * 205, col: FAN_COLS[(nh(sd + k * 3, side > 0 ? 807 : 808) * FAN_COLS.length) | 0],
        hat: nh(sd + k * 11, 814) < 0.4 ? FAN_COLS[(nh(sd + k, 815) * FAN_COLS.length) | 0] : '#2b2420', phone: nh(sd + k * 5, side > 0 ? 809 : 810) < 0.3, side };
      [f.x, f.y] = jumpPt(j, f.lat, f.ds); fans.push(f);
    }
  }
  const fs = nh(sd, 812) < 0.5 ? -1 : 1;
  j.fire = { lat: fs * (r.hw + 100), ds: -80 + nh(sd, 813) * 60 }; [j.fire.x, j.fire.y] = jumpPt(j, j.fire.lat, j.fire.ds);
  j.fans = fans;
  return j;
}
const crestClear = (s, lat) => road.jumps.some(j => Math.abs(s - j.s) < 250 && Math.abs(lat) < ROAD_HW + 160);
function drawJumps(g, js) {
  for (const j of js) {
    crestOf(j);
    const r = roadAt(j.s), w = r.hw;
    g.save(); g.translate(r.x, r.y); g.rotate(r.a);           // here: x across the road, y down it (ahead is −y)
    g.drawImage(crestImg(), -w - 34, -90, 2 * w + 68, 200);   // the hump, from 110 before the crest to 90 past it
    g.fillStyle = 'rgba(18,12,6,0.22)';                       // scuffs where everyone comes down
    for (let k = 0; k < 9; k++) {
      const u = nh(Math.round(j.s) + k, 816), v = nh(Math.round(j.s) + k, 817), d = 290 + u * 150, l = (v < 0.5 ? -1 : 1) * (12 + nh(Math.round(j.s) + k, 818) * 14);
      g.beginPath(); g.ellipse(l, -d, 5 + u * 4, 16 + v * 18, 0, 0, TAU); g.fill();
    }
    for (const side of [-1, 1]) {                             // the tape, on little posts
      const x = side * (w + 22);
      g.lineWidth = 1.6; g.strokeStyle = '#d8342b'; g.setLineDash([7, 7]);
      g.beginPath(); g.moveTo(x, 175); g.lineTo(x, -100); g.stroke();
      g.strokeStyle = '#f2f0ea'; g.lineDashOffset = 7; g.stroke(); g.setLineDash([]); g.lineDashOffset = 0;
      g.fillStyle = '#2a2622'; for (let y = 175; y >= -100; y -= 46) { g.beginPath(); g.arc(x, y, 1.8, 0, TAU); g.fill(); }
    }
    const f0 = j.fire;                                        // the fire: a ring of stones, logs, embers
    g.fillStyle = 'rgba(0,0,0,0.35)'; g.beginPath(); g.arc(f0.lat + 1.5, -f0.ds + 2, 11, 0, TAU); g.fill();
    g.fillStyle = '#5d5a55'; for (let k = 0; k < 8; k++) { const an = k / 8 * TAU; g.beginPath(); g.arc(f0.lat + Math.cos(an) * 9, -f0.ds + Math.sin(an) * 9, 2.4, 0, TAU); g.fill(); }
    g.strokeStyle = '#3b2616'; g.lineWidth = 3; g.lineCap = 'round';
    g.beginPath(); g.moveTo(f0.lat - 6, -f0.ds - 4); g.lineTo(f0.lat + 6, -f0.ds + 4); g.moveTo(f0.lat - 6, -f0.ds + 4); g.lineTo(f0.lat + 6, -f0.ds - 4); g.stroke();
    g.lineCap = 'butt'; g.fillStyle = '#ff7a2a'; g.beginPath(); g.arc(f0.lat, -f0.ds, 3.6, 0, TAU); g.fill();
    for (const f of j.fans) {                                 // the fans: shoulders along the road (they face it), a head
      const x = f.lat, y = -f.ds;
      g.fillStyle = 'rgba(0,0,0,0.4)'; g.beginPath(); g.ellipse(x + 1.6, y + 2.2, 4.6, 7, 0, 0, TAU); g.fill();
      g.fillStyle = f.col; g.beginPath(); g.ellipse(x, y, 4.4, 6.8, 0, 0, TAU); g.fill();
      g.fillStyle = f.hat; g.beginPath(); g.arc(x - f.side * 0.8, y, 3.1, 0, TAU); g.fill();
    }
    g.restore();
  }
}
""" + s[b:]
rep("  for (const [i0, i1] of runs) { const s0 = P[i0].s - 300, s1 = P[i1].s + 60; for (const j of road.jumps) if (j.s > s0 && j.s < s1 && !out.includes(j)) out.push(j); }",
    "  for (const [i0, i1] of runs) { const s0 = P[i0].s - 480, s1 = P[i1].s + 220; for (const j of road.jumps) if (j.s > s0 && j.s < s1 && !out.includes(j)) out.push(j); }")
# the light: the fire's warm pool (and a little over the crest), instead of the amber floodlights
rep("""  for (const j of jumps) for (const side of [-1, 1]) {   // a jump is lit, both sides, so you see it at night
    const [x, y] = jumpPt(j, side * 34, -18), r = 120, gr = lg.createRadialGradient(x, y, 0, x, y, r);
    gr.addColorStop(0, 'rgba(255,196,128,0.85)'); gr.addColorStop(0.45, 'rgba(255,180,110,0.32)'); gr.addColorStop(1, 'rgba(255,170,100,0)');
    lg.fillStyle = gr; lg.fillRect(x - r, y - r, r * 2, r * 2);
  }""", """  for (const j of jumps) {                        // the fans' fire lights them (and the crest a little)
    const { x, y } = crestOf(j).fire, r = 190, gr = lg.createRadialGradient(x, y, 0, x, y, r);
    gr.addColorStop(0, 'rgba(255,178,96,0.95)'); gr.addColorStop(0.4, 'rgba(255,160,84,0.42)'); gr.addColorStop(1, 'rgba(255,150,80,0)');
    lg.fillStyle = gr; lg.fillRect(x - r, y - r, r * 2, r * 2);
    for (const f of j.fans) if (f.phone) { const pr = 34, pg = lg.createRadialGradient(f.x, f.y, 0, f.x, f.y, pr); pg.addColorStop(0, 'rgba(225,235,255,0.5)'); pg.addColorStop(1, 'rgba(225,235,255,0)'); lg.fillStyle = pg; lg.fillRect(f.x - pr, f.y - pr, pr * 2, pr * 2); }
  }""")
rep("""  for (const j of jumps) {                        // amber markers on the corners of the lip, and on the boards
    const r = roadAt(j.s), w = r.hw + 3;
    for (const [l, d] of [[-w, -1], [w, -1], [-(r.hw + 16), -300], [r.hw + 16, -300], [-(r.hw + 16), -170], [r.hw + 16, -170]]) {
      const [x, y] = jumpPt(j, l, d);
      g.globalAlpha = 0.3; g.fillStyle = '#ffb04a'; g.beginPath(); g.arc(x, y, 7, 0, TAU); g.fill();
      g.globalAlpha = 0.95; g.fillStyle = '#ffd08a'; g.beginPath(); g.arc(x, y, 2.3, 0, TAU); g.fill();
    }
  }
  g.globalAlpha = 1;""", """  for (const j of jumps) {                        // the fire's flames, the fans' phone screens
    const { x, y } = crestOf(j).fire;
    g.globalAlpha = 0.35; g.fillStyle = '#ff8a3a'; g.beginPath(); g.arc(x, y, 15, 0, TAU); g.fill();
    g.globalAlpha = 0.8; g.fillStyle = '#ffb45a'; g.beginPath(); g.arc(x, y, 6.5, 0, TAU); g.fill();
    g.globalAlpha = 1; g.fillStyle = '#fff0c0'; g.beginPath(); g.arc(x, y, 2.6, 0, TAU); g.fill();
    for (const f of j.fans) if (f.phone) {
      const px = f.x - roadAt(j.s).nx * f.side * 4, py = f.y - roadAt(j.s).ny * f.side * 4;
      g.globalAlpha = 0.3; g.fillStyle = '#dfe9ff'; g.beginPath(); g.arc(px, py, 5, 0, TAU); g.fill();
      g.globalAlpha = 1; g.fillStyle = '#f4f8ff'; g.beginPath(); g.arc(px, py, 1.6, 0, TAU); g.fill();
    }
  }
  g.globalAlpha = 1;""")
# trees cleared round a crest (the fans stand there)
rep("""      const ri = roadInfo(x, y), p = ri.p, m = f.size * 0.18;
      if (ri.lat > -(p.wl + p.rl - m) && ri.lat < p.wr + p.rr - m) continue;""", """      const ri = roadInfo(x, y), p = ri.p, m = f.size * 0.18;
      if (ri.lat > -(p.wl + p.rl - m) && ri.lat < p.wr + p.rr - m) continue;
      if (road.jumps.length && crestClear(p.s, ri.lat)) continue;""")
# the cameras flash as you fly over
rep("""  for (let k = 0; k < 6; k++) emitDust(car.x + (rand() - 0.5) * 30, car.y + (rand() - 0.5) * 30, 0.7);
}""", """  for (let k = 0; k < 6; k++) emitDust(car.x + (rand() - 0.5) * 30, car.y + (rand() - 0.5) * 30, 0.7);
  const fans = crestOf(j).fans;
  for (let k = 0; k < 7 && fans.length; k++) { const f = fans[(rand() * fans.length) | 0]; FLASHES.push({ x: f.x, y: f.y, t: -rand() * 0.7 }); }
}
const FLASHES = [];
function drawFlashes(k0, dt) {
  if (!FLASHES.length) return;
  ctx.globalCompositeOperation = 'lighter';
  for (let i = FLASHES.length - 1; i >= 0; i--) {
    const f = FLASHES[i]; f.t += dt;
    if (f.t > 0.14) { FLASHES.splice(i, 1); continue; }
    if (f.t < 0) continue;
    const a = 1 - f.t / 0.14, sx = LCX + (f.x - LCAMX) * k0, sy = LCY + (f.y - LCAMY) * k0, r = 34 * k0;
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = a; ctx.drawImage(GLOW, sx - r, sy - r, r * 2, r * 2);
  }
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
}""")
open(p, 'w').write(s); print('ok')
