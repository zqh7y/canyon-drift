p = '/home/claude/drift/game/index.html'
s = open(p).read()
def sub(old, new, cnt=1):
    global s
    assert s.count(old) >= 1, ('missing', old[:100])
    s = s.replace(old, new, cnt)

# ---- forest layout repeating every 3x3 chunks; plain forest chunks share 9 pre-drawn tiles
sub("function genChunk(ch) {", r"""// ---------------------------------------------------------------- forest: one big repeating layout (3x3 chunks)
// Chunks with no road nearby all show one of 9 pre-drawn tiles, so most of the map costs nothing to build.
const FPER = 3;
let FOREST = null;
const TILES = [], TILEQ = [];
const fq = (cx, cy) => (((cx % FPER) + FPER) % FPER) + (((cy % FPER) + FPER) % FPER) * FPER;
function buildForest() {
  FOREST = [];
  for (let q = 0; q < FPER * FPER; q++) {
    const rnd = mulberry32(hash2(q % FPER, (q / FPER) | 0, SEED + 77)), list = [];
    for (let gy = 0; gy < GN; gy++) for (let gx = 0; gx < GN; gx++) {
      if (rnd() > 0.6) continue;
      const x = (gx + 0.1 + rnd() * 0.8) * 32, y = (gy + 0.1 + rnd() * 0.8) * 32;
      const kr = rnd();
      let img, size, h, set = -1;
      if (kr < 0.70) { const v = rnd(); size = 42 + v * 56; img = PINES[Math.min(3, (v * 4) | 0)]; h = 26 + v * 38 + rnd() * 8; }
      else { set = kr < 0.86 ? (rnd() < 0.5 ? 0 : 1) : (kr < 0.93 ? 2 : 3); img = TREES[set]; size = 50 + rnd() * 30; h = 22 + rnd() * 16; }
      list.push({ x, y, img, size, h, set, rot: (rnd() - 0.5) * 0.5 });
    }
    FOREST.push(list);
  }
  for (let q = 0; q < FPER * FPER; q++) TILEQ.push(q);
}
function* bakeTileJob(q) {
  const qx = q % FPER, qy = (q / FPER) | 0, fake = { cx: qx, cy: qy, x0: qx * CS, y0: qy * CS };
  chunkGeom(fake);
  const c = mk(fake.S, fake.S); c.getContext('2d', { alpha: false }); c.shared = true;
  const g = c.getContext('2d'), X0 = fake.ox, Y0 = fake.oy, E = fake.ext;
  worldXf(g, fake);
  g.fillStyle = pattern(g, IMG.canopy, 1.0); g.fillRect(X0, Y0, E, E);
  g.fillStyle = 'rgba(255,214,150,0.10)'; g.fillRect(X0, Y0, E, E);
  const trees = [];
  for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
    const ox = (qx + dx) * CS, oy = (qy + dy) * CS;
    for (const f of FOREST[fq(qx + dx, qy + dy)]) {
      const x = ox + f.x, y = oy + f.y, r = f.size * 0.75 + f.h * SHADOW_K;
      if (x + r < X0 || x - r > X0 + E || y + r < Y0 || y - r > Y0 + E) continue;
      trees.push({ x, y, img: f.img, sh: SIL.get(f.img), size: f.size, h: f.h, rot: f.rot });
    }
  }
  trees.sort((a, b) => a.h - b.h || a.x - b.x || a.y - b.y);
  let n = 0;
  for (const t of trees) {
    const sl = t.h * SHADOW_K;
    drawSpriteWorld(g, fake, t.sh, t.x + SUN_X * sl, t.y + SUN_Y * sl, t.size * t.sh.k, t.rot, 0.5);
    if (++n % 40 === 0) yield;
  }
  for (const t of trees) { drawSpriteWorld(g, fake, t.img, t.x, t.y, t.size, t.rot, 1); if (++n % 40 === 0) yield; }
  g.setTransform(1, 0, 0, 1, 0, 0);
  TILES[q] = c;
}
function genChunk(ch) {""")
# genChunk: trees come from the shared layout (same rotation everywhere), canyon test a bit wider so
# a plain chunk never needs a tree that the road removed
sub("""for (let i = iA; i <= iB && !near; i++) {
    const p = P[i], m = Math.max(p.wl, p.wr) + 90;""", """for (let i = iA; i <= iB && !near; i++) {
    const p = P[i], m = Math.max(p.wl, p.wr) + 140;""")
a = s.index("  // forest on the plateaus\n  for (let gy = 0; gy < GN; gy++) for (let gx = 0; gx < GN; gx++) {")
b = s.index("  if (!ch.canyon) return;", a)
s = s[:a] + """  // forest on the plateaus (from the shared repeating layout)
  for (const f of FOREST[fq(ch.cx, ch.cy)]) {
    const x = ch.x0 + f.x, y = ch.y0 + f.y;
    if (ch.canyon) {
      const ri = roadInfo(x, y), p = ri.p, m = f.size * 0.18;
      if (ri.lat > -(p.wl + p.rl - m) && ri.lat < p.wr + p.rr - m) continue;
    }
    const t = newTree(x, y, f.img, f.size, f.h, rnd, f.set); t.rot = f.rot;
    ch.trees.push(t);
  }
""" + s[b:]
# top job: plain chunks just point at their tile
sub("""  BAKES++;
  chunkGeom(ch);
  const top = acquire(ch.S, !ch.canyon), g = top.getContext('2d');
  const X0 = ch.ox, Y0 = ch.oy, E = ch.ext;
  worldXf(g, ch);
  g.fillStyle = pattern(g, IMG.canopy, 0.9); g.fillRect(X0, Y0, E, E);""", """  BAKES++;
  chunkGeom(ch);
  const tile = !ch.canyon && TILES[fq(ch.cx, ch.cy)];
  if (tile) { ch.top = tile; ch.topDone = true; return; }
  const top = acquire(ch.S, !ch.canyon), g = top.getContext('2d');
  const X0 = ch.ox, Y0 = ch.oy, E = ch.ext;
  worldXf(g, ch);
  g.fillStyle = pattern(g, IMG.canopy, 1.0); g.fillRect(X0, Y0, E, E);""")
sub("function releaseCanvas(c) {\n  if (!c) return;", "function releaseCanvas(c) {\n  if (!c || c.shared) return;")
# bake pump: tiles first; budget follows the display's frame time (120 Hz screens get less per frame)
sub("""    if (!JOB) {
      while (qi < BAKEQ.length && !needsBake(BAKEQ[qi])) qi++;""", """    if (!JOB && TILEQ.length) { JOB = bakeTileJob(TILEQ.shift()); JOBCH = null; }
    if (!JOB) {
      while (qi < BAKEQ.length && !needsBake(BAKEQ[qi])) qi++;""")
sub("  pumpBakes(T < 1.6 ? 30 : 4, T < 1.6 ? 1e9 : 6);", "  pumpBakes(T < 1.6 ? 30 : clamp(FRAME_MS * 0.22, 1.2, 4), T < 1.6 ? 1e9 : clamp(Math.round(FRAME_MS / 2.8), 2, 6));")
sub("let fpsT = 0, fpsN = 0, fps = 0, JS_U = 0, JS_R = 0, JS_N = 0;", "let fpsT = 0, fpsN = 0, fps = 0, JS_U = 0, JS_R = 0, JS_N = 0;\nlet FRAME_MS = 16.7;\nconst FTS = [];")
sub("  adaptQuality(real);", "  adaptQuality(real);\n  if (real > 0 && real < 0.1) { FTS.push(real * 1000); if (FTS.length > 40) FTS.shift(); if (FTS.length >= 10 && (frameN & 15) === 0) FRAME_MS = FTS.slice().sort((u, v) => u - v)[FTS.length >> 1]; }")
# build the forest layout once the tree sprites exist
sub("async function start() {\n  resize();\n  await prepAssets();", "async function start() {\n  resize();\n  await prepAssets();\n  buildForest();")
# ---- colour grading back on the canvas, pre-drawn at full size and copied 1:1 (cost never depends on the screen's resolution)
a = s.index("const grade = document.createElement('div');")
b = s.index("const WALLC = [], CONCC = [];")
s = s[:a] + """let OV = null;
function buildOverlay() {
  const w = SW, h = SH;
  if (OV && OV.width === w && OV.height === h) return;
  OV = mk(w, h);
  const g = OV.getContext('2d');
  let gr = g.createRadialGradient(w * 0.05, h * 0.02, 0, w * 0.05, h * 0.02, Math.max(w, h) * 0.95);
  gr.addColorStop(0, 'rgba(255,214,150,0.32)'); gr.addColorStop(0.5, 'rgba(255,200,140,0.10)'); gr.addColorStop(1, 'rgba(255,190,130,0)');
  g.fillStyle = gr; g.fillRect(0, 0, w, h);
  gr = g.createLinearGradient(0, 0, w, h);
  gr.addColorStop(0.5, 'rgba(60,48,120,0)'); gr.addColorStop(1, 'rgba(60,48,120,0.24)');
  g.fillStyle = gr; g.fillRect(0, 0, w, h);
  gr = g.createRadialGradient(w / 2, h * 0.56, Math.min(w, h) * 0.32, w / 2, h * 0.56, Math.hypot(w, h) * 0.62);
  gr.addColorStop(0, 'rgba(8,6,18,0)'); gr.addColorStop(1, 'rgba(8,6,18,0.36)');
  g.fillStyle = gr; g.fillRect(0, 0, w, h);
}
""" + s[b:]
sub("""  ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (T < 1.6)""", """  ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (OV) ctx.drawImage(OV, 0, 0);
  if (T < 1.6)""")
sub("  applyScale();\n  placeGrade();", "  applyScale();")
sub("  ZOOM = RES * QUALITY;\n", "  ZOOM = RES * QUALITY;\n  buildOverlay();\n")
open(p, 'w').write(s)
print('ok')
