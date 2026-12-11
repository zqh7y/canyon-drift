#!/usr/bin/env python3
# Night touge map: everything on the map is painted once into a single image per chunk (pine forest,
# gravel clearing, asphalt, paint, kerbs, guardrails with reflectors, street lamps and the light they
# throw). Per frame only chunk images are copied, then the car (with real headlights), smoke, sparks
# and tyre marks. No live trees, leaves, birds, fog or cliff layers any more.
import sys
P = sys.argv[1]
s = open(P).read()

def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt:
        sys.exit(f"expected {cnt}, found {n}: {old[:90]!r}")
    s = s.replace(old, new)

# ---------------------------------------------------------------- assets: the night set from Gemini
rep("""const NAMES = ['grass', 'canopy', 'asphalt', 'cliff'];
for (let i = 0; i < 4; i++) NAMES.push('pine_' + i, 'tree_' + i, 'bush_' + i, 'rock_' + i);
for (let i = 0; i < 16; i++) NAMES.push('leaf_' + i);
for (let i = 0; i < 3; i++) NAMES.push('car_' + i);
""", """const NAMES = ['canopy', 'gravel', 'asphalt', 'concrete'];
for (let i = 0; i < 4; i++) NAMES.push('pine_' + i, 'tree_' + i, 'bush_' + i, 'rock_' + i);
for (let i = 0; i < 3; i++) NAMES.push('car_' + i);
""")
rep("""const MAP_ART = /^(grass|canopy|asphalt|cliff|pine_\\d|tree_\\d|bush_\\d|rock_\\d)$/;   // the flat-style map set""",
    """const MAP_ART = /^(canopy|gravel|asphalt|concrete|pine_\\d|tree_\\d|bush_\\d|rock_\\d)$/;   // the night touge set""")
rep("""    im.src = (MAP_ART.test(n) ? 'assets_flat/' : 'assets/') + n + '.png';""",
    """    im.src = (MAP_ART.test(n) ? 'assets_night/' : 'assets/') + n + '.png';""")
rep("""  LEAVES = [];
  for (let i = 0; i < 16; i++) LEAVES.push(scaled(IMG['leaf_' + i], 34));
  for (const s of [...PINES, ...TREES, ...BUSHES, ...ROCKS]) SIL.set(s, silhouette(s, '#1b0f2f', 4));
  for (const s of LEAVES) SIL.set(s, silhouette(s, '#1b0f2f', 0));""",
    """  LEAVES = [];
  for (const s of [...PINES, ...TREES, ...BUSHES, ...ROCKS]) SIL.set(s, silhouette(s, '#05070c', 3));""")
rep("""  GLOW = radial(32, [[0, 'rgba(255,244,210,1)'], [0.3, 'rgba(255,222,165,0.55)'], [1, 'rgba(255,205,130,0)']]);
}""", """  GLOW = radial(32, [[0, 'rgba(255,244,210,1)'], [0.3, 'rgba(255,222,165,0.55)'], [1, 'rgba(255,205,130,0)']]);
  BEAM = radial(64, [[0, 'rgba(236,240,255,0.9)'], [0.35, 'rgba(214,224,255,0.42)'], [1, 'rgba(200,214,255,0)']]);
  TAIL = radial(32, [[0, 'rgba(255,70,60,1)'], [0.35, 'rgba(255,40,40,0.5)'], [1, 'rgba(255,20,20,0)']]);
}""")
rep("""let PINES, TREES, BUSHES, ROCKS, LEAVES, CARS, SMOKE, SMOKE_WARM, DUST, FOG, GLOW;""",
    """let PINES, TREES, BUSHES, ROCKS, LEAVES, CARS, SMOKE, SMOKE_WARM, DUST, FOG, GLOW, BEAM, TAIL;""")

# ---------------------------------------------------------------- chunks: one painted image each
rep("""  if (!c && create) { c = { cx, cy, k, x0: cx * CS, y0: cy * CS, gen: false, floor: null, leafC: null, fg: null, lg: null }; chunks.set(k, c); }""",
    """  if (!c && create) { c = { cx, cy, k, x0: cx * CS, y0: cy * CS, gen: true, floor: null, leafC: null, fg: null, lg: null, trees: [], ftrees: [], bushes: [], rocks: [], birds: [], leaves: [], grid: null }; chunks.set(k, c); }""")
rep("""function markDirty(ch, x0, y0, x1, y1) {
  if (!ch.comp || ch.frozen) return;""", """function markDirty(ch, x0, y0, x1, y1) {
  if (!ch.comp || ch.frozen || !ch.floor) return;      // night map: tyre marks go straight into the one image""")

NIGHT = r"""// ---------------------------------------------------------------- the night touge map
// One image per chunk, painted once: pine forest, a gravel clearing, the road and its paint, kerbs,
// guardrails, trees along the forest edge, and street lamps. Then the whole picture is lit: a moonlit
// blue everywhere, warm sodium light pooled under each lamp. Reflectors and lamp heads glow on top.
const NIGHT = { ambient: '#353f5c', lampGap: 300, lampR: 200, lampCol: 'rgba(255,186,105,', treeStep: 3 };
const nh = (i, k) => { let h = Math.imul(i ^ (k * 0x9e3779b1), 0x85ebca6b) ^ SEED; h ^= h >>> 13; h = Math.imul(h, 0xc2b2ae35); h ^= h >>> 16; return (h >>> 0) / 4294967296; };
// is (x, y) clear of every road (and parking lot) by at least `gap` beyond its walls?
function offRoad(x, y, gap) {
  const j = nearestGrid(x, y);
  if (j >= 0) {
    const q = road.pts[j], lat = (x - q.x) * q.nx + (y - q.y) * q.ny, along = (x - q.x) * q.tx + (y - q.y) * q.ty;
    if (Math.abs(along) < 40 && (lat > 0 ? lat < q.wr + gap : -lat < q.wl + gap)) return false;
    if (Math.hypot(x - q.x, y - q.y) < Math.max(q.wl, q.wr) + gap) return false;
  }
  return !padAt(x, y, gap + 10);
}
function lampsIn(runs) {
  const P = road.pts, out = [];
  for (const [i0, i1] of runs) for (let i = Math.max(1, i0); i <= i1; i++) {
    const a = Math.floor(P[i - 1].s / NIGHT.lampGap), b = Math.floor(P[i].s / NIGHT.lampGap);
    if (a === b) continue;
    const p = P[i], side = nh(b, 7) < 0.5 ? -1 : 1, w = side < 0 ? p.wl : p.wr;
    if (padAt(p.x, p.y, 20)) continue;
    out.push({ px: p.x + p.nx * side * (w + 4), py: p.y + p.ny * side * (w + 4), lx: p.x + p.nx * side * (w - 22), ly: p.y + p.ny * side * (w - 22), r: NIGHT.lampR * (0.9 + nh(b, 3) * 0.25) });
  }
  return out;
}
function* bakeNightJob(ch) {
  chunkGeom(ch);
  const S = ch.S, X0 = ch.ox, Y0 = ch.oy, E = ch.ext, P = road.pts;
  const comp = acquire(S, true), g = comp.getContext('2d'), world = () => worldXf(g, ch);
  const runs = roadRuns(X0 - 320, Y0 - 320, X0 + E + 320, Y0 + E + 320);
  const pads = padsNear(ch.x0 + CS / 2, ch.y0 + CS / 2, CS + 500);
  world();
  g.fillStyle = pattern(g, IMG.canopy, 0.62); g.fillRect(X0, Y0, E, E);
  g.lineJoin = 'round'; g.lineCap = 'butt';
  const ribbon = (lo, hi) => {
    g.beginPath();
    for (const [i0, i1] of runs) {
      for (let i = i0; i <= i1; i++) { const p = P[i], o = -lo(p); if (i === i0) g.moveTo(p.x + p.nx * o, p.y + p.ny * o); else g.lineTo(p.x + p.nx * o, p.y + p.ny * o); }
      for (let i = i1; i >= i0; i--) { const p = P[i], o = hi(p); g.lineTo(p.x + p.nx * o, p.y + p.ny * o); }
      g.closePath();
    }
  };
  // the clearing the road was cut through: forest shade at its edge, then gravel
  for (const side of [-1, 1]) { pathOffsetM(g, runs, p => side * ((side < 0 ? p.wl : p.wr) + 12)); g.lineWidth = 26; g.strokeStyle = 'rgba(4,8,6,0.45)'; g.stroke(); }
  ribbon(p => p.wl + 10, p => p.wr + 10); g.fillStyle = pattern(g, IMG.gravel, 0.42); g.fill();
  for (const pd of pads) { stadium(g, pd, CURB_W + 14); g.fillStyle = pattern(g, IMG.gravel, 0.42); g.fill(); }
  yield;
  // trees and rocks along the forest edge (the same ones whichever chunk draws them)
  world();
  const edge = [];
  for (const [i0, i1] of runs) for (let i = i0 - (i0 % NIGHT.treeStep); i <= i1; i += NIGHT.treeStep) {
    if (i < 0) continue;
    const p = P[i];
    for (const side of [-1, 1]) {
      const r1 = nh(i, side + 11), r2 = nh(i, side + 23), r3 = nh(i, side + 37);
      if (r1 > 0.62) continue;
      const w = side < 0 ? p.wl : p.wr, rock = r3 < 0.12, off = w + (rock ? 4 + r2 * 8 : 16 + r2 * 46), x = p.x + p.nx * side * off, y = p.y + p.ny * side * off;
      if (x < X0 - 90 || y < Y0 - 90 || x > X0 + E + 90 || y > Y0 + E + 90) continue;
      if (!offRoad(x, y, rock ? 2 : 10)) continue;
      const kind = rock ? ROCKS : r3 < 0.62 ? PINES : r3 < 0.86 ? TREES : BUSHES;
      const size = rock ? 16 + r2 * 14 : kind === BUSHES ? 30 + r1 * 30 : 52 + r1 * 60;
      edge.push({ x, y, img: kind[(nh(i, side + 51) * 4) | 0], size, rot: kind === PINES ? 0 : (nh(i, side + 61) - 0.5) * (rock ? 2 : 0.8) });
    }
  }
  edge.sort((a, b) => a.size - b.size);
  for (const t of edge) { const sh = SIL.get(t.img); drawSpriteWorld(g, ch, sh, t.x + 3, t.y + 4, t.size * sh.k * 1.08, t.rot, 0.55); }
  for (const t of edge) drawSpriteWorld(g, ch, t.img, t.x, t.y, t.size, t.rot, 1);
  yield;
  // asphalt, parking lots, old rubber in the tight corners
  world();
  ribbon(p => p.hw + 3, p => p.hw + 3); g.fillStyle = 'rgba(12,12,14,0.55)'; g.fill();
  const asp = pattern(g, IMG.asphalt, 0.5);
  ribbon(p => p.hw, p => p.hw); g.fillStyle = asp; g.fill();
  for (const pd of pads) { stadium(g, pd, 0); g.fillStyle = pattern(g, IMG.concrete, 0.6); g.fill(); }
  g.lineWidth = 5; g.lineCap = 'round';
  for (const [f, a] of [[0.22, 0.10], [0.4, 0.09], [0.58, 0.06]]) {
    pathRunsM(g, runs, p => -Math.sign(p.ks) * p.hw * f, p => p.k > 0.0022);
    g.strokeStyle = 'rgba(8,8,10,' + a + ')'; g.stroke();
  }
  g.lineCap = 'butt';
  // paint (kept off the parking lots): white edge lines, the orange centre line of a Japanese mountain road
  g.save();
  if (pads.length) { g.beginPath(); g.rect(X0 - 10, Y0 - 10, E + 20, E + 20); for (const pd of pads) stadiumSub(g, pd, -2); g.clip('evenodd'); }
  g.lineWidth = 2.8;
  for (const side of [-1, 1]) { pathOffsetM(g, runs, p => side * (p.hw - 4)); g.strokeStyle = 'rgba(240,240,236,0.92)'; g.stroke(); }
  pathOffsetM(g, runs, () => 0); g.lineWidth = 3.2; g.strokeStyle = 'rgba(244,168,48,0.95)'; g.stroke();
  // red and white kerbs on the inside of the hairpins
  for (const side of [-1, 1]) {
    const keep = p => p.k > 0.0042 && side === Math.sign(p.ks);
    pathRunsM(g, runs, p => side * (p.hw + 3), keep); g.lineWidth = 8; g.strokeStyle = '#ece7dc'; g.stroke();
    g.setLineDash([10, 10]); g.strokeStyle = '#d23a30'; g.stroke(); g.setLineDash([]);
  }
  g.restore();
  for (const pd of pads) drawPadMarks(g, pd);
  yield;
  // guardrails at the walls (the car really stops there): shadow, rail, posts
  world();
  for (const side of [-1, 1]) {
    const keep = p => !padHalfWidth(p.s);
    const off = p => side * ((side < 0 ? p.wl : p.wr) - 3);
    pathRunsM(g, runs, off, keep, 2.5, 3.5); g.lineWidth = 4; g.strokeStyle = 'rgba(0,0,0,0.5)'; g.stroke();
    pathRunsM(g, runs, off, keep); g.lineWidth = 3.2; g.strokeStyle = '#e9e8e2'; g.stroke();
    g.setLineDash([2.6, 16]); g.lineWidth = 4.4; g.strokeStyle = '#6f6c68'; g.stroke(); g.setLineDash([]);
  }
  // chevron boards on the outside of the tightest corners
  for (const side of [-1, 1]) {
    const keep = p => p.k > 0.0055 && side === -Math.sign(p.ks);
    pathRunsM(g, runs, p => side * ((side < 0 ? p.wl : p.wr) - 8), keep);
    g.lineWidth = 6; g.strokeStyle = '#f2efe6'; g.stroke();
    g.setLineDash([9, 9]); g.strokeStyle = '#d6392e'; g.stroke(); g.setLineDash([]);
  }
  const lamps = lampsIn(runs);
  for (const L of lamps) {                      // lamp posts and the arm reaching over the road
    g.lineCap = 'round'; g.lineWidth = 3; g.strokeStyle = 'rgba(0,0,0,0.6)';
    g.beginPath(); g.moveTo(L.px + 2, L.py + 3); g.lineTo(L.lx + 2, L.ly + 3); g.stroke();
    g.lineWidth = 2.2; g.strokeStyle = '#4a4d55'; g.beginPath(); g.moveTo(L.px, L.py); g.lineTo(L.lx, L.ly); g.stroke();
    g.fillStyle = '#2b2d33'; g.beginPath(); g.arc(L.px, L.py, 3.4, 0, TAU); g.fill();
  }
  g.lineCap = 'butt';
  yield;
  // light it: moonlit blue everywhere, warm pools under the lamps
  const lm = acquire(S, true), lg = lm.getContext('2d');
  lg.setTransform(1, 0, 0, 1, 0, 0); lg.fillStyle = NIGHT.ambient; lg.fillRect(0, 0, S, S);
  worldXf(lg, ch); lg.globalCompositeOperation = 'lighter';
  for (const L of lamps) {
    const gr = lg.createRadialGradient(L.lx, L.ly, 0, L.lx, L.ly, L.r);
    gr.addColorStop(0, NIGHT.lampCol + '0.95)'); gr.addColorStop(0.35, NIGHT.lampCol + '0.55)'); gr.addColorStop(0.7, NIGHT.lampCol + '0.16)'); gr.addColorStop(1, NIGHT.lampCol + '0)');
    lg.fillStyle = gr; lg.fillRect(L.lx - L.r, L.ly - L.r, L.r * 2, L.r * 2);
  }
  lg.globalCompositeOperation = 'source-over';
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'multiply'; g.drawImage(lm, 0, 0); g.globalCompositeOperation = 'source-over';
  releaseCanvas(lm);
  yield;
  // things that shine by themselves: guardrail reflectors, the lamp heads
  world();
  g.globalCompositeOperation = 'lighter';
  for (const side of [-1, 1]) {
    pathRunsM(g, runs, p => side * ((side < 0 ? p.wl : p.wr) - 3), p => !padHalfWidth(p.s));
    g.setLineDash([2.2, 44]); g.lineWidth = 3.4; g.strokeStyle = side < 0 ? 'rgba(255,150,60,0.9)' : 'rgba(225,235,255,0.85)'; g.stroke(); g.setLineDash([]);
  }
  for (const L of lamps) {
    g.globalAlpha = 0.85; g.drawImage(GLOW, L.lx - 13, L.ly - 13, 26, 26);
    g.globalAlpha = 1; g.fillStyle = '#fff3d6'; g.beginPath(); g.arc(L.lx, L.ly, 2.6, 0, TAU); g.fill();
  }
  g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1;
  g.setTransform(1, 0, 0, 1, 0, 0);
  ch.maxI = runs.length ? runs[runs.length - 1][1] : -1;
  ch.comp = comp; ch.cg = g; ch.fg = g; ch.topDone = true;
}

let BAKES = 0, BAKE_MS = 0, JOB = null, JOBCH = null;"""
rep("let BAKES = 0, BAKE_MS = 0, JOB = null, JOBCH = null;", NIGHT)
rep("const needsBake = ch => !ch.topDone || (ch.canyon && !ch.comp);", "const needsBake = ch => !ch.comp;")
rep("""    if (!JOB && TILEQ.length) { JOB = bakeTileJob(TILEQ.shift()); JOBCH = null; }
    if (!JOB) {
      while (qi < BAKEQ.length && !needsBake(BAKEQ[qi])) qi++;
      if (qi >= BAKEQ.length) return;
      JOBCH = BAKEQ[qi];
      JOB = !JOBCH.topDone ? bakeTopJob(JOBCH) : bakeFloorJob(JOBCH);
    }""", """    if (!JOB) {
      while (qi < BAKEQ.length && !needsBake(BAKEQ[qi])) qi++;
      if (qi >= BAKEQ.length) return;
      JOBCH = BAKEQ[qi];
      JOB = bakeNightJob(JOBCH);
    }""")
rep("""    if (r.done) { JOB = null; JOBCH = null; }""", """    if (r.done) { JOB = null; JOBCH = null; BAKES++; }""")

# ---------------------------------------------------------------- per frame: no live nature any more
rep("""  drawSittingBirds(k0);
  if (!DIAG.skipFx) { drawFlyingLeaves(false); drawPuffs(dust, k0, DUST); }
  drawCar(k0);
  if (!DIAG.skipFx) { drawPuffs(smoke, k0, SMOKE); drawSparks(k0); }
  drawActive(k0); P_('live');
  if (!DIAG.skipFx) { drawFlyingLeaves(true); drawBirdsAir(); }
  if (!DIAG.skipAmb) drawAmbience(); P_('air');
  drawGrading(); P_('overlay');
  drawDiag();""", """  drawPuffs(dust, k0, DUST);
  drawCar(k0);
  drawPuffs(smoke, k0, SMOKE);
  drawSparks(k0); P_('live');
  drawGrading(); P_('overlay');""")
rep("""  updateNature(dt);
  blowLeaves();""", "")
rep("""  updateAmbience(dt);
""", "")
rep("""  buildForest();
""", "")
rep("""  initAmbience();
""", "")
rep("""  if (OV && !TIER && !DIAG.skipAmb) ctx.drawImage(OV, 0, 0);""", "")
# the one-time speed test is done with: the map itself is the fix
rep("""  diagFrame(real, a1 - a0, a2 - a1);
  if (DIAG.done) watchSpeed(real);            // no quality changes while the speed test measures""", """  watchSpeed(real);""")

# ---------------------------------------------------------------- the car at night: headlights and tail lights
rep("""  // headlights on the road
  ctx.globalCompositeOperation = 'lighter';
  at(car.x, car.y); ctx.globalAlpha = 0.22;
  ctx.drawImage(GLOW, -22, -L / 2 - 50, 44, 58);
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';""", """  // headlights throwing light down the road, tail lights (brighter on the brakes)
  ctx.globalCompositeOperation = 'lighter';
  at(car.x, car.y); ctx.globalAlpha = 0.5;
  ctx.drawImage(BEAM, -46, -L / 2 - 150, 92, 168);
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';""")
rep("""  ctx.drawImage(m, -Wd / 2, -L / 2, Wd, L);
}""", """  ctx.drawImage(m, -Wd / 2, -L / 2, Wd, L);
  ctx.globalCompositeOperation = 'lighter';                   // the lamps themselves, on top of the body
  ctx.globalAlpha = 0.8;
  ctx.drawImage(GLOW, -Wd / 2 + 1, -L / 2 - 3, 11, 11); ctx.drawImage(GLOW, Wd / 2 - 12, -L / 2 - 3, 11, 11);
  ctx.globalAlpha = CTL.brake > 0.05 || CTL.spin < -20 ? 1 : 0.6;
  ctx.drawImage(TAIL, -Wd / 2, L / 2 - 9, 13, 13); ctx.drawImage(TAIL, Wd / 2 - 13, L / 2 - 9, 13, 13);
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
}""")

open(P, 'w').write(s)
print('ok', len(s))
