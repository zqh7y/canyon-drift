import re
p = '/home/claude/drift/game/index.html'
s = open(p).read()

def replace_func(name, new_body, gen=False):
    global s
    pat = r'\nfunction\*? ' + re.escape(name) + r'\('
    m = re.search(pat, s)
    assert m, name
    start = m.start() + 1
    end = s.index('\n}\n', start) + 3
    s = s[:start] + new_body.strip('\n') + '\n' + s[end:]

def remove_func(name):
    replace_func(name, '')

def sub(old, new):
    global s
    assert old in s, old[:100]
    s = s.replace(old, new, 1)

# ---------------- constants
sub("const CS = 256;              // chunk size", "const CS = 512;              // chunk size (world units)\nconst GN = CS / 32;          // 32-unit grid cells per chunk side")
sub("const MAX_PIX = 0.85e6;", "const MAX_PIX = 0.7e6;")
sub("const cellIdx = (ch, x, y) => clamp(Math.floor((y - ch.y0) / 32), 0, 7) * 8 + clamp(Math.floor((x - ch.x0) / 32), 0, 7);",
    "const cellIdx = (ch, x, y) => clamp(Math.floor((y - ch.y0) / 32), 0, GN - 1) * GN + clamp(Math.floor((x - ch.x0) / 32), 0, GN - 1);")
sub("""    const gx0 = clamp(Math.floor((x - r - ch.x0) / 32), 0, 7), gx1 = clamp(Math.floor((x + r - ch.x0) / 32), 0, 7);
    const gy0 = clamp(Math.floor((y - r - ch.y0) / 32), 0, 7), gy1 = clamp(Math.floor((y + r - ch.y0) / 32), 0, 7);
    for (let gy = gy0; gy <= gy1; gy++) for (let gx = gx0; gx <= gx1; gx++) {
      const cell = ch.grid[gy * 8 + gx];""", """    const gx0 = clamp(Math.floor((x - r - ch.x0) / 32), 0, GN - 1), gx1 = clamp(Math.floor((x + r - ch.x0) / 32), 0, GN - 1);
    const gy0 = clamp(Math.floor((y - r - ch.y0) / 32), 0, GN - 1), gy1 = clamp(Math.floor((y + r - ch.y0) / 32), 0, GN - 1);
    for (let gy = gy0; gy <= gy1; gy++) for (let gx = gx0; gx <= gx1; gx++) {
      const cell = ch.grid[gy * GN + gx];""")

# ---------------- chunk data
replace_func('genChunk', r'''
function genChunk(ch) {
  if (ch.gen) return;
  ch.gen = true;
  ensureRoad(ch.y0 - 900);
  const rnd = mulberry32(hash2(ch.cx, ch.cy, SEED));
  const P = road.pts;
  const iA = idxForY(ch.y0 + CS + 420), iB = idxForY(ch.y0 - 420);
  let minX = 1e9, maxX = -1e9;
  for (let i = iA; i <= iB; i++) {
    const p = P[i];
    minX = Math.min(minX, p.x - (p.wl + p.rl + 40));
    maxX = Math.max(maxX, p.x + (p.wr + p.rr + 40));
  }
  ch.canyon = maxX > ch.x0 && minX < ch.x0 + CS;
  ch.trees = []; ch.ftrees = []; ch.bushes = []; ch.rocks = []; ch.birds = []; ch.leaves = []; ch.grid = null;
  // forest on the plateaus
  for (let gy = 0; gy < GN; gy++) for (let gx = 0; gx < GN; gx++) {
    if (rnd() > 0.6) continue;
    const x = ch.x0 + (gx + 0.1 + rnd() * 0.8) * 32, y = ch.y0 + (gy + 0.1 + rnd() * 0.8) * 32;
    const kr = rnd();
    let img, size, h, set = -1;
    if (kr < 0.70) { const v = rnd(); size = 42 + v * 56; img = PINES[Math.min(3, (v * 4) | 0)]; h = 26 + v * 38 + rnd() * 8; }
    else { set = kr < 0.86 ? (rnd() < 0.5 ? 0 : 1) : (kr < 0.93 ? 2 : 3); img = TREES[set]; size = 50 + rnd() * 30; h = 22 + rnd() * 16; }
    if (ch.canyon) {
      const ri = roadInfo(x, y), p = ri.p, m = size * 0.18;
      if (ri.lat > -(p.wl + p.rl - m) && ri.lat < p.wr + p.rr - m) continue;
    }
    ch.trees.push(newTree(x, y, img, size, h, rnd, set));
  }
  if (!ch.canyon) return;
  const jA = idxForY(ch.y0 + CS), jB = idxForY(ch.y0);
  const pick = () => P[jA + ((rnd() * (jB - jA + 1)) | 0)];
  for (let k = 0; k < 20; k++) {               // rocks at the cliff feet
    const p = pick(), side = rnd() < 0.5 ? -1 : 1, w = side < 0 ? p.wl : p.wr;
    const lat = side * (w - 3 - rnd() * 12), x = p.x + p.nx * lat, y = p.y + p.ny * lat;
    if (!inChunk(ch, x, y) || padAt(x, y, 30)) continue;
    ch.rocks.push({ x, y, img: ROCKS[(rnd() * 4) | 0], size: 22 + rnd() * 24, rot: (rnd() - 0.5) * 0.6 });
  }
  for (let k = 0; k < 20; k++) {               // bushes in the margins
    const p = pick(), side = rnd() < 0.5 ? -1 : 1, w = side < 0 ? p.wl : p.wr;
    const inner = ROAD_HW + CURB_W + 12;
    if (w - inner < 22) continue;
    const lat = side * (inner + rnd() * (w - inner - 16)), x = p.x + p.nx * lat, y = p.y + p.ny * lat;
    if (!inChunk(ch, x, y) || padAt(x, y, 20)) continue;
    const b = newTree(x, y, BUSHES[(rnd() * 4) | 0], 20 + rnd() * 12, 7, rnd, -1);
    b.bush = true; b.rot = 0; ch.bushes.push(b);
  }
  for (let k = 0; k < 8; k++) {                // small trees at the cliff feet
    const p = pick(), side = rnd() < 0.5 ? -1 : 1, w = side < 0 ? p.wl : p.wr;
    const lat = side * (w - 12 - rnd() * 10), x = p.x + p.nx * lat, y = p.y + p.ny * lat;
    if (!inChunk(ch, x, y) || padAt(x, y, 25)) continue;
    const deci = rnd() < 0.35, set = deci ? (rnd() < 0.5 ? 2 : 3) : -1;
    const ft = newTree(x, y, deci ? TREES[set] : PINES[(rnd() * 3) | 0], 34 + rnd() * 14, 24 + rnd() * 12, rnd, set);
    ft.rot = 0; ft.floor = true; ch.ftrees.push(ft);
  }
  for (let f = 0; f < 2; f++) {                // little flocks of birds resting on the road
    if (rnd() > 0.45) continue;
    const p = pick();
    if (p.s <= START_BACK + 320) continue;
    const lat = (rnd() - 0.5) * 90, x = p.x + p.nx * lat, y = p.y + p.ny * lat;
    if (!inChunk(ch, x, y)) continue;
    const flock = { birds: [] }, n = 3 + ((rnd() * 5) | 0);
    for (let k = 0; k < n; k++) {
      const b = { x: x + (rnd() - 0.5) * 40, y: y + (rnd() - 0.5) * 40, z: 0, a: rnd() * TAU, hop: rnd() * 2, peck: 0, t: rnd() * TAU, flock, ch, size: 2.3 + rnd() * 0.6 };
      flock.birds.push(b); ch.birds.push(b);
    }
  }
  // fallen leaves covering the canyon floor
  ch.grid = []; for (let i = 0; i < GN * GN; i++) ch.grid.push([]);
  const N = Math.round(CS * CS / 80);
  for (let k = 0; k < N; k++) {
    const x = ch.x0 + rnd() * CS, y = ch.y0 + rnd() * CS;
    const ri = roadInfo(x, y), p = ri.p, lat = ri.lat;
    if (lat < -p.wl + 3 || lat > p.wr - 3) continue;
    let d = Math.abs(lat) <= ROAD_HW + CURB_W + 2 ? 0.95 : (padAt(x, y, 4) ? 0.95 : 0.3);
    d *= 0.3 + noise2(x / 110, y / 110, SEED + 7) * 1.15;
    if (rnd() > d) continue;
    addLeaf(ch, x, y, rnd() * TAU, 18 + rnd() * 9, ROAD_LEAVES[(rnd() * ROAD_LEAVES.length) | 0]);
  }
}''')

# ---------------- leaves: skip tiny shadows when far away
replace_func('drawLeafInto', r'''
function drawLeafInto(ch, L) {
  const g = ch.lg, img = LEAVES[L.t], h = L.s / 2;
  if (ch.res >= 0.9) {
    const sh = SIL.get(img);
    g.globalAlpha = 0.32; leafXform(g, ch, L.x + 1.4, L.y + 1.2, L.r);
    g.drawImage(sh, -h * sh.k, -h * sh.k, L.s * sh.k, L.s * sh.k);
    g.globalAlpha = 1;
  }
  leafXform(g, ch, L.x, L.y, L.r);
  g.drawImage(img, -h, -h, L.s, L.s);
  markDirty(ch, L.x - L.s, L.y - L.s, L.x + L.s + 2, L.y + L.s + 2);
}''')
replace_func('flushDirty', r'''
function flushDirty() {
  for (const ch of DIRTY) {
    const D = ch.dirty; ch.dirty = null;
    if (!ch.comp || !D) continue;
    const w = D[2] - D[0], h = D[3] - D[1];
    ch.cg.drawImage(ch.floor, D[0], D[1], w, h, D[0], D[1], w, h);
    ch.cg.drawImage(ch.leafC, D[0], D[1], w, h, D[0], D[1], w, h);
    ch.cg.drawImage(ch.top, D[0], D[1], w, h, D[0], D[1], w, h);
  }
  DIRTY.clear();
}''')

# ---------------- baking as time-sliced jobs
remove_func('bakePlat')
replace_func('bakeFloor', r'''
function chunkCanvas(ch) {
  const res = RES, S = Math.ceil(CS * res) + BLEED * 2;
  ch.res = res; ch.ox = ch.x0 - BLEED / res; ch.oy = ch.y0 - BLEED / res; ch.ext = S / res; ch.S = S;
  return mk(S, S);
}
function worldXf(g, ch) { g.setTransform(ch.res, 0, 0, ch.res, -ch.ox * ch.res, -ch.oy * ch.res); }
// things from this chunk and its neighbours that reach into this chunk's canvas
function gather(ch, key, reach) {
  const out = [], X0 = ch.ox, Y0 = ch.oy, E = ch.ext;
  for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
    const n = getChunk(ch.cx + dx, ch.cy + dy, false);
    if (!n || !n[key]) continue;
    for (const t of n[key]) {
      const r = reach(t);
      if (t.x + r < X0 || t.x - r > X0 + E || t.y + r < Y0 || t.y - r > Y0 + E) continue;
      out.push(t);
    }
  }
  return out;
}
function bakeWalls(g, i0, i1) {
  const P = road.pts;
  for (const side of [-1, 1]) {
    const B = [], R = [], F = [];
    for (let i = i0; i <= i1; i += 2) {
      const p = P[i], w = side < 0 ? p.wl : p.wr, r = side < 0 ? p.rl : p.rr;
      const ob = (w + jag(p.s, side, 0)) * side, orr = (w + r + jag(p.s, side, 1)) * side;
      B.push(p.x + p.nx * ob, p.y + p.ny * ob); R.push(p.x + p.nx * orr, p.y + p.ny * orr);
      F.push(clamp(0.5 - 0.62 * (-side * p.nx * SUN_X - side * p.ny * SUN_Y), 0, 1));
    }
    const n = F.length;
    if (n < 2) continue;
    g.beginPath(); g.moveTo(B[0], B[1]);
    for (let q = 1; q < n; q++) g.lineTo(B[q * 2], B[q * 2 + 1]);
    for (let q = n - 1; q >= 0; q--) g.lineTo(R[q * 2], R[q * 2 + 1]);
    g.closePath(); g.fillStyle = WALLC[12]; g.fill();
    let cur = -1;
    for (let q = 0; q < n - 1; q++) {
      const c = Math.round((F[q] + F[q + 1]) * 12);
      if (c !== cur) { if (cur >= 0) g.fill(); g.fillStyle = WALLC[c]; g.beginPath(); cur = c; }
      g.moveTo(B[q * 2], B[q * 2 + 1]); g.lineTo(B[q * 2 + 2], B[q * 2 + 3]);
      g.lineTo(R[q * 2 + 2], R[q * 2 + 3]); g.lineTo(R[q * 2], R[q * 2 + 1]); g.closePath();
    }
    if (cur >= 0) g.fill();
    g.lineWidth = 1.6; g.strokeStyle = 'rgba(34,20,30,0.26)';
    for (const f of [0.34, 0.66]) {
      g.beginPath();
      for (let q = 0; q < n; q++) {
        const ff = f + Math.sin(q * 0.7 + f * 9) * 0.05;
        const x = lerp(B[q * 2], R[q * 2], ff), y = lerp(B[q * 2 + 1], R[q * 2 + 1], ff);
        if (q === 0) g.moveTo(x, y); else g.lineTo(x, y);
      }
      g.stroke();
    }
    g.lineWidth = 3; g.strokeStyle = 'rgba(18,10,22,0.4)';
    g.beginPath(); g.moveTo(B[0], B[1]);
    for (let q = 1; q < n; q++) g.lineTo(B[q * 2], B[q * 2 + 1]);
    g.stroke();
  }
}
// Layer 1 ("top"): forest, cliffs and floor plants. Transparent over the canyon floor.
function* bakeTopJob(ch) {
  for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
    const n = getChunk(ch.cx + dx, ch.cy + dy, true);
    if (!n.gen) { genChunk(n); yield; }
  }
  BAKES++;
  const top = chunkCanvas(ch), g = top.getContext('2d');
  const X0 = ch.ox, Y0 = ch.oy, E = ch.ext;
  worldXf(g, ch);
  g.fillStyle = pattern(g, IMG.canopy, 0.9); g.fillRect(X0, Y0, E, E);
  g.fillStyle = 'rgba(255,214,150,0.10)'; g.fillRect(X0, Y0, E, E);
  const trees = gather(ch, 'trees', t => t.size * 0.75 + t.h * SHADOW_K);
  trees.sort((a, b) => a.h - b.h || a.x - b.x || a.y - b.y);
  let n = 0;
  for (const t of trees) {
    const sl = t.h * SHADOW_K;
    drawSpriteWorld(g, ch, t.sh, t.x + SUN_X * sl, t.y + SUN_Y * sl, t.size * t.sh.k, t.rot, 0.5);
    if (++n % 160 === 0) yield;
  }
  worldXf(g, ch);
  if (ch.canyon) {
    const P = road.pts, j0 = idxForY(ch.y0 + CS + 360), i0 = j0 - (j0 & 1), i1 = idxForY(ch.y0 - 360);
    const rimO = (p, side) => side * ((side < 0 ? p.wl + p.rl : p.wr + p.rr) + jag(p.s, side, 1));
    // open up the canyon (floor + cliffs), then paint the cliffs back in
    g.beginPath();
    let first = true;
    for (let i = i0; i <= i1; i += 2) { const p = P[i], o = rimO(p, -1); if (first) { g.moveTo(p.x + p.nx * o, p.y + p.ny * o); first = false; } else g.lineTo(p.x + p.nx * o, p.y + p.ny * o); }
    for (let i = i1 - ((i1 - i0) & 1); i >= i0; i -= 2) { const p = P[i], o = rimO(p, 1); g.lineTo(p.x + p.nx * o, p.y + p.ny * o); }
    g.closePath();
    g.globalCompositeOperation = 'destination-out'; g.fillStyle = '#000'; g.fill(); g.globalCompositeOperation = 'source-over';
    bakeWalls(g, i0, i1);
    g.lineJoin = 'round';
    for (const side of [-1, 1]) {
      g.beginPath(); first = true;
      for (let i = i0; i <= i1; i += 2) { const p = P[i], o = rimO(p, side); if (first) { g.moveTo(p.x + p.nx * o, p.y + p.ny * o); first = false; } else g.lineTo(p.x + p.nx * o, p.y + p.ny * o); }
      g.lineWidth = 10; g.strokeStyle = 'rgba(8,16,10,0.26)'; g.stroke();
      g.beginPath(); let open = false;
      for (let i = i0; i + 2 <= i1; i += 2) {
        const p = P[i], q = P[i + 2];
        const b = clamp(0.5 - 0.62 * (-side * p.nx * SUN_X - side * p.ny * SUN_Y), 0, 1);
        if (b < 0.55) { open = false; continue; }
        const o1 = rimO(p, side), o2 = rimO(q, side);
        if (!open) { g.moveTo(p.x + p.nx * o1, p.y + p.ny * o1); open = true; }
        g.lineTo(q.x + q.nx * o2, q.y + q.ny * o2);
      }
      g.lineWidth = 2.4; g.strokeStyle = 'rgba(255,224,170,0.55)'; g.stroke();
    }
    for (const t of gather(ch, 'bushes', t => t.size)) drawSpriteWorld(g, ch, t.img, t.x, t.y, t.size, 0, 1);
    for (const t of gather(ch, 'ftrees', t => t.size)) drawSpriteWorld(g, ch, t.img, t.x, t.y, t.size, 0, 1);
    yield;
  }
  for (const t of trees) {
    drawSpriteWorld(g, ch, t.img, t.x, t.y, t.size, t.rot, 1);
    if (++n % 160 === 0) yield;
  }
  g.setTransform(1, 0, 0, 1, 0, 0);
  ch.top = top; ch.topDone = true;
}
// Layer 0: canyon floor (ground, road, paint, shadows) + leaves, then the composite we draw.
function* bakeFloorJob(ch) {
  const S = ch.S, res = ch.res;
  ch.floor = mk(S, S); ch.leafC = mk(S, S);
  const g = ch.fg = ch.floor.getContext('2d');
  ch.lg = ch.leafC.getContext('2d');
  const X0 = ch.ox, Y0 = ch.oy, E = ch.ext, world = () => worldXf(g, ch);
  world();
  const P = road.pts;
  const i0 = idxForY(ch.y0 + CS + 320), i1 = idxForY(ch.y0 - 320);
  g.fillStyle = pattern(g, IMG.grass, 0.7); g.fillRect(X0, Y0, E, E);
  g.fillStyle = 'rgba(14,30,36,0.30)'; g.fillRect(X0, Y0, E, E);
  g.lineJoin = 'round'; g.lineCap = 'butt';
  for (const side of [-1, 1]) {
    pathOffset(g, i0, i1, p => side * ((side < 0 ? p.wl : p.wr) - 8));
    g.lineWidth = 30; g.strokeStyle = 'rgba(66,50,38,0.32)'; g.stroke();
  }
  const pads = padsNear(ch.x0 + CS / 2, ch.y0 + CS / 2, CS + 500);
  pathOffset(g, i0, i1, () => 0);
  g.lineWidth = (ROAD_HW + CURB_W) * 2 + 16; g.strokeStyle = 'rgba(38,32,28,0.34)'; g.stroke();
  const asp = pattern(g, IMG.asphalt, 0.55);
  for (const pd of pads) {
    stadium(g, pd, CURB_W + 9); g.fillStyle = 'rgba(38,32,28,0.32)'; g.fill();
    stadium(g, pd, 0); g.fillStyle = asp; g.fill();
  }
  pathOffset(g, i0, i1, () => 0);
  g.lineWidth = ROAD_HW * 2 + 2; g.strokeStyle = asp; g.stroke();
  g.strokeStyle = 'rgba(22,26,44,0.10)'; g.stroke();
  for (const pd of pads) { stadium(g, pd, 0); g.fillStyle = 'rgba(22,26,44,0.10)'; g.fill(); }
  g.save();
  if (pads.length) {
    g.beginPath(); g.rect(X0 - 10, Y0 - 10, E + 20, E + 20);
    for (const pd of pads) stadiumSub(g, pd, -2);
    g.clip('evenodd');
  }
  drawCurbs(g, i0, i1);
  g.lineWidth = 1.8;
  for (const side of [-1, 1]) { pathOffset(g, i0, i1, () => side * (ROAD_HW - 5)); g.strokeStyle = 'rgba(236,230,218,0.42)'; g.stroke(); }
  pathOffset(g, i0, i1, () => 0);
  g.setLineDash([22, 26]); g.lineDashOffset = P[i0].s % 48;
  g.lineWidth = 2.6; g.strokeStyle = 'rgba(240,228,205,0.55)'; g.stroke(); g.setLineDash([]);
  g.restore();
  for (const pd of pads) drawPadMarks(g, pd);
  drawWallShadows(g, i0, i1);
  for (const r of gather(ch, 'rocks', r => r.size)) {
    const sh = SIL.get(r.img), sl = r.size * 0.38 * SHADOW_K;
    drawSpriteWorld(g, ch, sh, r.x + SUN_X * sl, r.y + SUN_Y * sl, r.size * sh.k, r.rot, 0.45);
    drawSpriteWorld(g, ch, r.img, r.x, r.y, r.size, r.rot, 1);
  }
  for (const t of gather(ch, 'bushes', t => t.size + t.h * SHADOW_K).concat(gather(ch, 'ftrees', t => t.size + t.h * SHADOW_K))) {
    const sl = t.h * SHADOW_K;
    drawSpriteWorld(g, ch, t.sh, t.x + SUN_X * sl, t.y + SUN_Y * sl, t.size * t.sh.k, 0, 0.42);
  }
  world();
  yield;
  let n = 0;
  for (const L of gather(ch, 'leaves', L => L.s)) {
    if (!L.alive) continue;
    drawLeafInto(ch, L);
    if (++n % 500 === 0) yield;
  }
  void res;
  ch.comp = mk(S, S); ch.cg = ch.comp.getContext('2d');
  ch.cg.drawImage(ch.floor, 0, 0); ch.cg.drawImage(ch.leafC, 0, 0); ch.cg.drawImage(ch.top, 0, 0);
}
let BAKES = 0, BAKE_MS = 0, JOB = null, JOBCH = null;
const BAKEQ = [];
const needsBake = ch => !ch.topDone || (ch.canyon && !ch.comp);
function pumpBakes(ms) {
  const t0 = performance.now();
  for (let qi = 0; performance.now() - t0 < ms;) {
    if (!JOB) {
      while (qi < BAKEQ.length && !needsBake(BAKEQ[qi])) qi++;
      if (qi >= BAKEQ.length) return;
      JOBCH = BAKEQ[qi];
      JOB = !JOBCH.topDone ? bakeTopJob(JOBCH) : bakeFloorJob(JOBCH);
    }
    const bt = performance.now();
    const r = JOB.next();
    BAKE_MS += performance.now() - bt;
    if (r.done) { JOB = null; JOBCH = null; }
  }
}''')
s = s.replace("\nlet BAKES = 0, BAKE_MS = 0;\nfunction chunkCanvas", "\nfunction chunkCanvas", 1)

replace_func('manageChunks', r'''
function manageChunks() {
  frameN++;
  const [x0, y0, x1, y1] = visibleRange(60);
  ensureRoad(y0 - 2400);
  const cx0 = Math.floor(x0 / CS), cx1 = Math.floor(x1 / CS), cy0 = Math.floor(y0 / CS), cy1 = Math.floor(y1 / CS);
  VIS.length = 0;
  for (let cy = cy0; cy <= cy1; cy++) for (let cx = cx0; cx <= cx1; cx++) VIS.push(getChunk(cx, cy, true));
  // build what is missing on screen first (nearest first), then the row ahead; a few ms per frame
  BAKEQ.length = 0;
  for (const ch of VIS) if (needsBake(ch)) BAKEQ.push(ch);
  const d = ch => Math.abs(ch.x0 + CS / 2 - cam.x) + Math.abs(ch.y0 + CS / 2 - cam.y);
  BAKEQ.sort((a, b) => d(a) - d(b));
  for (let cx = cx0; cx <= cx1; cx++) { const ch = getChunk(cx, cy0 - 1, true); if (needsBake(ch)) BAKEQ.push(ch); }
  pumpBakes(T < 1.6 ? 30 : 5);
  if (frameN % 90 === 0) {
    for (const [k, ch] of chunks) {
      if (Math.abs(ch.x0 + CS / 2 - cam.x) > 1900 || Math.abs(ch.y0 + CS / 2 - cam.y) > 2800) {
        chunks.delete(k); DIRTY.delete(ch);
        if (JOBCH === ch) { JOB = null; JOBCH = null; }
      }
    }
  }
}''')

# ---------------- rendering: one image per chunk + live things
replace_func('drawFloor', r'''
function drawWorld() {
  const k0 = setLayer(0);
  for (const ch of VIS) {
    const c = ch.comp || (ch.topDone && !ch.canyon ? ch.top : null);
    if (c) ctx.drawImage(c, ch.ox, ch.oy, ch.ext, ch.ext);
  }
  return k0;
}''')
remove_func('drawSwaying')
remove_func('wallRange')
remove_func('drawWalls')
remove_func('drawPlateau')
sub("const BASE = [], RIM = [], FACE = [];\n", "")
replace_func('drawForest', r'''
function drawActive(k0) {
  for (const t of ACTIVE) {
    if (!onScreen(t.x, t.y, t.size, k0)) continue;
    const off = t.sa * t.size * 0.5;
    drawRotated(t.img, t.x + t.px * off, t.y + t.py * off, t.size, t.size, t.rot + t.sa * 0.5, k0);
  }
}''')
replace_func('render', r'''
function render(prof) {
  const P_ = prof || (() => {});
  flushDirty();
  LZ = ZOOM * cam.z; LCX = SW / 2; LCY = SH / 2; LCAMX = cam.x + cam.sx; LCAMY = cam.y + cam.sy;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  ctx.fillStyle = '#26352a'; ctx.fillRect(0, 0, SW, SH);
  const k0 = drawWorld(); P_('world');
  drawFloorShadows();
  drawSittingBirds(k0);
  drawFlyingLeaves(false);
  drawPuffs(dust, k0, DUST);
  drawCar(k0);
  drawPuffs(smoke, k0, SMOKE);
  drawSparks(k0);
  drawActive(k0); P_('live');
  drawFlyingLeaves(true);
  drawBirdsAir();
  drawAmbience(); P_('air');
  drawGrading(); P_('overlay');
  if (DEBUG) {
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = '#fff'; ctx.font = Math.round(12 * PX) + 'px monospace';
    ctx.fillText(fps + ' fps  q ' + QUALITY.toFixed(2) + '  ' + SW + 'x' + SH + '  chunks ' + chunks.size, 8 * PX, 18 * PX);
  }
}''')

# ---------------- leaner particle budgets
sub("function emitSmoke(x, y, c) {\n  if (smoke.length > 110) return;", "function emitSmoke(x, y, c) {\n  if (smoke.length > 90) return;")
sub("function emitSpark(x, y, vx, vy, hot) {\n  if (sparks.length > 160) return;", "function emitSpark(x, y, vx, vy, hot) {\n  if (sparks.length > 120) return;")
sub("if (flying.length > 260) return;", "if (flying.length > 180) return;")
sub("for (let k = 0; k < n && flying.length < 280; k++) {", "for (let k = 0; k < n && flying.length < 200; k++) {")

open(p, 'w').write(s)
print('patched', len(s))
