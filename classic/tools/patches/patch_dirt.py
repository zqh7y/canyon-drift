import sys
p = sys.argv[1]
s = open(p).read()
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, (n, old[:90])
    s = s.replace(old, new)

# 1. the dirt stretches: where, how long, how often
rep("const gen = { x: 0, y: START_BACK, a: 0, s: 0, rng: mulberry32(SEED ^ 0x9e3779b9), sincePad: 0, nextPad: 2400, first: true };\n",
"""const gen = { x: 0, y: START_BACK, a: 0, s: 0, rng: mulberry32(SEED ^ 0x9e3779b9), sincePad: 0, nextPad: 2400, first: true };
// dirt: now and then the asphalt runs out and the road carries on as a dirt track for a while (mud, ruts, puddles, no
// paint, no lamps). The tyres get less grip there (mu), so everything slides more. first / gap / len: px of road;
// ramp: how long the change-over is
const DIRT = { mu: 0.72, first: 3600, gapMin: 5600, gapVar: 5200, lenMin: 1800, lenVar: 1600, ramp: 150, toastT: 0, on: false };
gen.dirt = []; gen.nextDirt = DIRT.first; gen.drng = mulberry32(SEED ^ 0x5eed1);
function dirtAt(s) {
  let d = 0;
  for (let k = gen.dirt.length - 1; k >= 0; k--) {
    const r = gen.dirt[k];
    if (r[1] < s - 400) break;
    d = Math.max(d, smooth(clamp((s - r[0]) / DIRT.ramp, 0, 1)) * smooth(clamp((r[1] - s) / DIRT.ramp, 0, 1)));
  }
  return d;
}
const dirtNear = (s0, s1) => gen.dirt.some(r => r[0] < s1 && r[1] > s0);
""")
rep("  if (gen.sincePad > gen.nextPad && tryFeature(rPad)) { gen.sincePad = 0; gen.nextPad = 4200 + r() * 2800; return; }",
"""  if (gen.s > gen.nextDirt && gen.sincePad < gen.nextPad - 400) {          // the asphalt runs out for a while (not right by a lot)
    const dr = gen.drng, len = DIRT.lenMin + dr() * DIRT.lenVar;
    gen.dirt.push([gen.s + 60, gen.s + 60 + len]); if (gen.dirt.length > 8) gen.dirt.shift();
    gen.nextDirt = gen.s + len + DIRT.gapMin + dr() * DIRT.gapVar;
  }
  if (gen.sincePad > gen.nextPad && !dirtNear(gen.s - 400, gen.s + 1000) && tryFeature(rPad)) { gen.sincePad = 0; gen.nextPad = 4200 + r() * 2800; return; }""")
rep("    p.conc = noise1(s / 650, SEED + 61) > 0.05;\n", "    p.conc = noise1(s / 650, SEED + 61) > 0.05;\n    p.dirt = dirtAt(s);\n")

# 2. grip: the surface under this car; the speed plan reads the grip of each bit of road ahead
rep("  car.onAsphalt = Math.abs(ri.lat) <= ri.p.hw + 4 || !!padAt(car.x, car.y, 0);\n",
    "  car.onAsphalt = Math.abs(ri.lat) <= ri.p.hw + 4 || !!padAt(car.x, car.y, 0);\n  car.dirt = ri.p.dirt || 0; PH.mu = 1 - (1 - DIRT.mu) * car.dirt;      // dirt road: less grip\n")
rep("gl = lerp(PCTL.lat, Math.min(PCTL.lat, SAFE.lat), c) * PH.g * PH.mu;", "gl = lerp(PCTL.lat, Math.min(PCTL.lat, SAFE.lat), c) * PH.g;")
rep("    const vl = gl / k, d = Math.max(0, P[j].s - s0 - 16), vv = vl + 2 * dec * d;",
    "    const mj = 1 - (1 - DIRT.mu) * (P[j].dirt || 0), vl = gl * mj / k, d = Math.max(0, P[j].s - s0 - 16), vv = vl + 2 * dec * mj * d;   // less grip on dirt: slower there, and braking for it starts sooner")

# 3. the look: dirt over the asphalt, no paint or kerbs or lamps there, wooden rails
rep("""  ribbon(p => p.hw, p => p.hw); g.fillStyle = asp; g.fill();
  for (const pd of pads) { stadium(g, pd, 0); g.fillStyle = pattern(g, IMG.concrete, 0.6); g.fill(); g.fillStyle = 'rgba(18,18,22,0.34)'; g.fill(); }""",
"""  ribbon(p => p.hw, p => p.hw); g.fillStyle = asp; g.fill();
  const druns = dirtRuns(runs);
  if (druns.length) drawDirtRoad(g, ch, druns);
  for (const pd of pads) { stadium(g, pd, 0); g.fillStyle = pattern(g, IMG.concrete, 0.6); g.fill(); g.fillStyle = 'rgba(18,18,22,0.34)'; g.fill(); }""")
rep("    pathRunsM(g, runs, p => -Math.sign(p.ks) * p.hw * f, p => p.k > 0.0022);",
    "    pathRunsM(g, runs, p => -Math.sign(p.ks) * p.hw * f, p => p.k > 0.0022 && !(p.dirt > 0.5));", 2)
rep("""  for (const side of [-1, 1]) { pathOffsetM(g, runs, p => side * (p.hw - 4)); g.strokeStyle = 'rgba(240,240,236,0.92)'; g.stroke(); }
  pathOffsetM(g, runs, () => 0); g.lineWidth = 3.2; g.strokeStyle = 'rgba(244,168,48,0.95)'; g.stroke();""",
"""  const paved = p => !(p.dirt > 0.5);
  for (const side of [-1, 1]) { pathRunsM(g, runs, p => side * (p.hw - 4), paved); g.strokeStyle = 'rgba(240,240,236,0.92)'; g.stroke(); }
  pathRunsM(g, runs, () => 0, paved); g.lineWidth = 3.2; g.strokeStyle = 'rgba(244,168,48,0.95)'; g.stroke();""")
rep("    const keep = p => p.k > 0.0042 && side === Math.sign(p.ks);",
    "    const keep = p => p.k > 0.0042 && side === Math.sign(p.ks) && !(p.dirt > 0.5);")
rep("""    const keep = p => !padHalfWidth(p.s);
    const off = p => side * ((side < 0 ? p.wl : p.wr) - 3);
    pathRunsM(g, runs, off, keep, 2.5, 3.5); g.lineWidth = 4; g.strokeStyle = 'rgba(0,0,0,0.5)'; g.stroke();
    pathRunsM(g, runs, off, keep); g.lineWidth = 3.2; g.strokeStyle = '#e9e8e2'; g.stroke();
    g.setLineDash([2.6, 16]); g.lineWidth = 4.4; g.strokeStyle = '#6f6c68'; g.stroke(); g.setLineDash([]);""",
"""    const keep = p => !padHalfWidth(p.s), metal = p => keep(p) && !(p.dirt > 0.5), wood = p => keep(p) && p.dirt > 0.5;
    const off = p => side * ((side < 0 ? p.wl : p.wr) - 3);
    pathRunsM(g, runs, off, keep, 2.5, 3.5); g.lineWidth = 4; g.strokeStyle = 'rgba(0,0,0,0.5)'; g.stroke();
    pathRunsM(g, runs, off, metal); g.lineWidth = 3.2; g.strokeStyle = '#e9e8e2'; g.stroke();
    g.setLineDash([2.6, 16]); g.lineWidth = 4.4; g.strokeStyle = '#6f6c68'; g.stroke(); g.setLineDash([]);
    pathRunsM(g, runs, off, wood); g.lineWidth = 3.4; g.strokeStyle = '#7a5a3c'; g.stroke();          // out on the dirt: an old wooden fence
    g.setLineDash([3.2, 14]); g.lineWidth = 5.2; g.strokeStyle = '#4a3424'; g.stroke(); g.setLineDash([]);""")
rep("    const p = P[i], side = nh(b, 7) < 0.5 ? -1 : 1, w = side < 0 ? p.wl : p.wr;\n    if (padAt(p.x, p.y, 20)) continue;",
    "    const p = P[i], side = nh(b, 7) < 0.5 ? -1 : 1, w = side < 0 ? p.wl : p.wr;\n    if (padAt(p.x, p.y, 20) || p.dirt > 0.3) continue;            // no street lamps out on the dirt")
rep("function lampsIn(runs) {",
"""// the stretches of these runs that are dirt road
function dirtRuns(runs) {
  const P = road.pts, out = [];
  for (const [i0, i1] of runs) {
    let a = -1;
    for (let i = i0; i <= i1; i++) {
      const d = (P[i].dirt || 0) > 0.5;
      if (d && a < 0) a = i;
      if ((!d || i === i1) && a >= 0) { out.push([a, d ? i : i - 1]); a = -1; }
    }
  }
  return out;
}
// a dirt track over the asphalt: brown and rutted, a strip of grass up the middle, stones, puddles holding the moonlight,
// broken asphalt where it starts and ends. Plain fills and strokes (no texture patterns: some graphics chips draw those slowly)
function drawDirtRoad(g, ch, druns) {
  const P = road.pts, X0 = ch.ox - 60, Y0 = ch.oy - 60, X1 = ch.ox + ch.ext + 60, Y1 = ch.oy + ch.ext + 60;
  const near = p => p.x > X0 - 80 && p.y > Y0 - 80 && p.x < X1 + 80 && p.y < Y1 + 80;
  const lo = p => p.hw + 3 + 5 * noise1(p.s / 37, SEED + 91), hi = p => p.hw + 3 + 5 * noise1(p.s / 41, SEED + 97);
  g.beginPath();
  for (const [i0, i1] of druns) {
    for (let i = i0; i <= i1; i++) { const p = P[i], o = -lo(p), x = p.x + p.nx * o, y = p.y + p.ny * o; if (i === i0) g.moveTo(x, y); else g.lineTo(x, y); }
    for (let i = i1; i >= i0; i--) { const p = P[i], o = hi(p); g.lineTo(p.x + p.nx * o, p.y + p.ny * o); }
    g.closePath();
  }
  g.fillStyle = '#4d3b2a'; g.fill();
  const all = () => true;
  g.lineCap = 'round';
  // darker, wetter along the edges
  for (const side of [-1, 1]) { pathRunsM(g, druns, p => side * ((side < 0 ? lo(p) : hi(p)) - 5), all); g.lineWidth = 12; g.strokeStyle = 'rgba(26,18,10,0.32)'; g.stroke(); }
  // the wheel ruts (two each way) and the grass up the middle
  for (const f of [-0.71, -0.29, 0.29, 0.71]) {
    pathRunsM(g, druns, p => f * p.hw + 2.5 * noise1(p.s / 90, SEED + 101 + f * 10), all);
    g.lineWidth = 8; g.strokeStyle = 'rgba(24,16,9,0.42)'; g.stroke();
    g.lineWidth = 3; g.strokeStyle = 'rgba(16,11,6,0.35)'; g.stroke();
  }
  pathRunsM(g, druns, p => 1.5 * noise1(p.s / 70, SEED + 131), all); g.lineWidth = 7; g.strokeStyle = 'rgba(44,62,32,0.55)'; g.stroke();
  g.lineCap = 'butt';
  // grit and stones: two batches of tiny squares
  const lite = new Path2D(), dark = new Path2D();
  for (const [i0, i1] of druns) for (let i = i0; i <= i1; i++) {
    const p = P[i];
    if (!near(p)) continue;
    for (let k = 0; k < 4; k++) {
      const j = i * 4 + k, lat = (nh(j, 201) - 0.5) * 2 * (p.hw - 2), al = (nh(j, 202) - 0.5) * DS, sz = 1.1 + nh(j, 203) * 2.3;
      (nh(j, 204) < 0.45 ? lite : dark).rect(p.x + p.nx * lat + p.tx * al, p.y + p.ny * lat + p.ty * al, sz, sz);
    }
  }
  g.fillStyle = 'rgba(158,136,104,0.5)'; g.fill(lite);
  g.fillStyle = 'rgba(18,12,7,0.5)'; g.fill(dark);
  // puddles in the ruts: wet mud round dark water, the moon caught along one edge
  for (const [i0, i1] of druns) for (let i = i0 - (i0 % 7); i <= i1; i += 7) {
    if (i < i0 + 4 || i > i1 - 4 || nh(i, 211) > 0.42) continue;
    const p = P[i];
    if (!near(p)) continue;
    const f = [-0.71, -0.29, 0.29, 0.71][(nh(i, 212) * 4) | 0], lat = f * p.hw + (nh(i, 213) - 0.5) * 8;
    const x = p.x + p.nx * lat, y = p.y + p.ny * lat, rx = 10 + nh(i, 214) * 16, ry = 5 + nh(i, 215) * 6, rot = Math.atan2(p.ty, p.tx);
    g.fillStyle = 'rgba(28,20,12,0.55)'; g.beginPath(); g.ellipse(x, y, rx + 4, ry + 3, rot, 0, TAU); g.fill();
    g.fillStyle = 'rgba(13,15,21,0.92)'; g.beginPath(); g.ellipse(x, y, rx, ry, rot, 0, TAU); g.fill();
    g.lineWidth = 1.4; g.strokeStyle = 'rgba(176,196,236,0.3)'; g.beginPath(); g.ellipse(x, y, rx - 1.5, ry - 1.2, rot, 3.6, 5.6); g.stroke();
  }
  // where the asphalt breaks up: chunks of it out on the dirt, mud trodden onto it
  const chunksP = new Path2D(), mud = new Path2D();
  for (const [i0, i1] of druns) for (const [b, dir] of [[i0, 1], [i1, -1]]) {
    const pb = P[Math.max(0, b - dir)];
    if (!pb || (pb.dirt || 0) > 0.5 || !near(P[b])) continue;      // the run just ends at the edge of the map piece, not at the asphalt
    for (let k = 0; k < 26; k++) {
      const j = b * 31 + k, t = nh(j, 221), q = P[clamp(b + dir * Math.round(t * t * 6), i0, i1)], lat = (nh(j, 222) - 0.5) * 2 * (q.hw - 4), sz = 2 + nh(j, 223) * 5;
      chunksP.rect(q.x + q.nx * lat, q.y + q.ny * lat, sz, sz * (0.6 + nh(j, 224) * 0.6));
      const m = P[Math.max(0, b - dir * (1 + Math.round(nh(j, 225) * 4)))], ml = (nh(j, 226) - 0.5) * 2 * (m.hw - 4);
      mud.moveTo(m.x + m.nx * ml + 6, m.y + m.ny * ml); mud.arc(m.x + m.nx * ml, m.y + m.ny * ml, 2 + nh(j, 227) * 5, 0, TAU);
    }
  }
  g.fillStyle = 'rgba(44,44,48,0.92)'; g.fill(chunksP);
  g.fillStyle = 'rgba(70,54,38,0.6)'; g.fill(mud);
}
function lampsIn(runs) {""")

# 4. effects: mud-brown marks, dust instead of white smoke, no sparks on dirt
rep("""    if (car.prevW) { skid(car.prevW[0], car.prevW[1], W[0], W[1], amt, car.onAsphalt); skid(car.prevW[2], car.prevW[3], W[2], W[3], amt, car.onAsphalt); }
    car.prevW = W;
    car.smokeAcc += dt * (10 + 28 * car.charge) * burn * (car.onAsphalt ? 1 : 0.35);""",
"""    if (car.prevW) { skid(car.prevW[0], car.prevW[1], W[0], W[1], amt, hard); skid(car.prevW[2], car.prevW[3], W[2], W[3], amt, hard); }
    car.prevW = W;
    car.smokeAcc += dt * (10 + 28 * car.charge) * burn * (hard ? 1 : 0.35);
    if (onDirt) { car.dustAcc += dt * 46 * amt; while (car.dustAcc >= 1) { car.dustAcc -= 1; const k = rand() < 0.5 ? 0 : 2; emitDust(W[k], W[k + 1], 0.6 + 0.4 * amt); } }   // a dirt drift throws up a cloud""")
rep("    if (car.charge > 0.42 && car.onAsphalt) {", "    if (car.charge > 0.42 && hard) {")
rep("    if (car.prevF) { skid(car.prevF[0], car.prevF[1], F[0], F[1], amt, car.onAsphalt); skid(car.prevF[2], car.prevF[3], F[2], F[3], amt, car.onAsphalt); }",
    "    if (car.prevF) { skid(car.prevF[0], car.prevF[1], F[0], F[1], amt, hard); skid(car.prevF[2], car.prevF[3], F[2], F[3], amt, hard); }")
rep("  if (!car.onAsphalt && car.speed > 90) {\n    car.dustAcc += dt * 24;",
    "  if ((!car.onAsphalt || onDirt) && car.speed > 90) {\n    car.dustAcc += dt * (onDirt ? 10 : 24);")
rep("  const W = wheels();\n  // the rear tyres burn",
    "  const W = wheels(), onDirt = car.onAsphalt && car.dirt > 0.5, hard = car.onAsphalt && !onDirt;   // on asphalt or out on the dirt\n  // the rear tyres burn")
rep("function emitDust(x, y, c) {\n  if (dust.length > 48) return;", "function emitDust(x, y, c) {\n  if (dust.length > 64) return;")

# 5. a word when the dirt starts
rep("  if (LAB.newsT > 0) LAB.newsT -= dt;\n",
    "  if (LAB.newsT > 0) LAB.newsT -= dt;\n  { const on = car.dirt > 0.5; if (on && !DIRT.on) DIRT.toastT = 2.4; DIRT.on = on; if (DIRT.toastT > 0) DIRT.toastT -= dt; }\n")
rep("else { drawScore(); if (LAB.newsT > 0) drawNews(); }", "else { drawScore(); if (LAB.newsT > 0) drawNews(); else if (DIRT.toastT > 0) drawDirtToast(); }")
rep("function drawLabHud() {",
"""function drawDirtToast() {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  const u = PX, cx = SW / 2, t = DIRT.toastT, a = Math.min(1, t * 1.5, (2.4 - t) * 3);
  const line = (tx, y, size, col) => {
    ctx.font = 'italic 800 ' + Math.round(size * u) + 'px system-ui, -apple-system, Segoe UI, sans-serif';
    ctx.lineWidth = Math.max(2, size * u * 0.16); ctx.strokeStyle = 'rgba(8,10,16,0.85)'; ctx.strokeText(tx, cx, y); ctx.fillStyle = col; ctx.fillText(tx, cx, y);
  };
  ctx.globalAlpha = Math.max(0, a);
  line('DIRT ROAD', 150 * u, 22, '#e0a45e');
  line('less grip · more slide', 174 * u, 10, '#f1d2a6');
  ctx.globalAlpha = 1; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
}
function drawLabHud() {""")
# the car starts on asphalt
rep("driftT: 0, noDrift: 1, charge: 0, hint: 0, prevW: null, onAsphalt: true,", "driftT: 0, noDrift: 1, charge: 0, hint: 0, prevW: null, onAsphalt: true, dirt: 0,")
open(p, 'w').write(s)
print('ok')
