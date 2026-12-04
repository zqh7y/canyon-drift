import re
p = '/home/claude/drift/game/index.html'
s = open(p).read()
def sub(old, new, count=1):
    global s
    n = s.count(old)
    assert n >= 1, ('missing', old[:120])
    s = s.replace(old, new, count)

# ---- camera a little closer, fewer canvas pixels
sub("const VIEW_W = 1800;", "const VIEW_W = 1500;")
sub("const MAX_PIX = 0.7e6;          // cap on canvas pixels so phones stay smooth",
    "const MAX_PIX = 0.5e6;          // cap on canvas pixels so phones stay smooth")

# ---- numeric chunk keys (no string garbage every lookup)
sub("  const k = cx + ',' + cy;\n  let c = chunks.get(k);", "  const k = cx * 1048576 + cy;\n  let c = chunks.get(k);")
sub("const ch = chunks.get(cx + ',' + cy); if (ch) fn(ch);", "const ch = chunks.get(cx * 1048576 + cy); if (ch) fn(ch);")

# ---- canvas pool + exact chunk geometry
sub("""function chunkCanvas(ch) {
  const res = RES, S = Math.ceil(CS * res) + BLEED * 2;
  ch.res = res; ch.ox = ch.x0 - BLEED / res; ch.oy = ch.y0 - BLEED / res; ch.ext = S / res; ch.S = S;
  return mk(S, S);
}""", """// chunk canvases are reused (no new canvases while driving) and baked at exactly the screen's pixels per unit
const POOL = { o: [], a: [] };
function acquire(S, opaque) {
  const pool = opaque ? POOL.o : POOL.a;
  while (pool.length) {
    const c = pool.pop();
    if (c.width !== S || c.height !== S) continue;
    const g = c.getContext('2d');
    if (g.reset) g.reset();
    else {
      for (let i = 0; i < 6; i++) g.restore();
      g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
      g.setLineDash([]); g.lineJoin = 'miter'; g.lineCap = 'butt'; g.lineWidth = 1; g.clearRect(0, 0, S, S);
    }
    return c;
  }
  const c = mk(S, S); c.opaque = opaque;
  c.getContext('2d', { alpha: !opaque });
  return c;
}
function release(c) {
  if (!c) return;
  const pool = c.opaque ? POOL.o : POOL.a;
  if (pool.length < 48) pool.push(c);
}
function releaseChunk(ch) {
  release(ch.top); release(ch.floor); release(ch.leafC); release(ch.comp);
  ch.top = ch.floor = ch.leafC = ch.comp = null; ch.fg = ch.lg = ch.cg = null; ch.topDone = false; ch.dirty = null;
}
let RES_LOCKED = false;
function chunkGeom(ch) {
  RES_LOCKED = true;
  const res = RES, S = Math.round(CS * res) + BLEED * 2;
  ch.res = res; ch.ox = ch.x0 - BLEED / res; ch.oy = ch.y0 - BLEED / res; ch.ext = S / res; ch.S = S;
}""")

# ---- top job: pooled canvas (opaque when no road passes), finer slices
sub("""    if (!n.gen) { genChunk(n); yield; }
  }
  BAKES++;
  const top = chunkCanvas(ch), g = top.getContext('2d');""", """    if (!n.gen) { genChunk(n); yield 0; }
  }
  BAKES++;
  chunkGeom(ch);
  const top = acquire(ch.S, !ch.canyon), g = top.getContext('2d');""")
sub("""    drawSpriteWorld(g, ch, t.sh, t.x + SUN_X * sl, t.y + SUN_Y * sl, t.size * t.sh.k, t.rot, 0.5);
    if (++n % 160 === 0) yield;""", """    drawSpriteWorld(g, ch, t.sh, t.x + SUN_X * sl, t.y + SUN_Y * sl, t.size * t.sh.k, t.rot, 0.5);
    if (++n % 40 === 0) yield;""")
sub("""    g.globalCompositeOperation = 'destination-out'; g.fillStyle = '#000'; g.fill(); g.globalCompositeOperation = 'source-over';
    bakeWalls(g, i0, i1);
    g.lineJoin = 'round';""", """    g.globalCompositeOperation = 'destination-out'; g.fillStyle = '#000'; g.fill(); g.globalCompositeOperation = 'source-over';
    yield;
    bakeWalls(g, i0, i1);
    yield;
    worldXf(g, ch);
    g.lineJoin = 'round';""")
sub("""    // white guardrails on the valley side (shadow, rail, posts)
    for (const side of [-1, 1]) {""", """    yield;
    worldXf(g, ch); g.lineJoin = 'round'; g.globalAlpha = 1;
    // white guardrails on the valley side (shadow, rail, posts)
    for (const side of [-1, 1]) {""")
sub("""  for (const t of trees) {
    drawSpriteWorld(g, ch, t.img, t.x, t.y, t.size, t.rot, 1);
    if (++n % 160 === 0) yield;
  }""", """  for (const t of trees) {
    drawSpriteWorld(g, ch, t.img, t.x, t.y, t.size, t.rot, 1);
    if (++n % 40 === 0) yield;
  }""")

# ---- floor job: pooled canvases, more slices, and skid marks only once the floor is finished
sub("""  ch.floor = mk(S, S); ch.leafC = mk(S, S);
  const g = ch.fg = ch.floor.getContext('2d');
  ch.lg = ch.leafC.getContext('2d');""", """  ch.floor = acquire(S, true); ch.leafC = acquire(S, false);
  const g = ch.floor.getContext('2d');""")
sub("""  ribbon(1); g.fillStyle = asp; g.fill();
  g.fillStyle = 'rgba(22,26,44,0.10)'; g.fill();""", """  ribbon(1); g.fillStyle = asp; g.fill();
  g.fillStyle = 'rgba(22,26,44,0.10)'; g.fill();
  yield;
  world();""")
sub("""  g.restore();
  // concrete drain gutter at the foot of cut slopes""", """  g.restore();
  yield;
  world();
  // concrete drain gutter at the foot of cut slopes""")
sub("""  for (const pd of pads) drawPadMarks(g, pd);
  drawWallShadows(g, i0, i1);""", """  for (const pd of pads) drawPadMarks(g, pd);
  yield;
  world();
  drawWallShadows(g, i0, i1);""")
sub("""  world();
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
}""", """  world();
  yield;
  ch.lg = ch.leafC.getContext('2d');
  let n = 0;
  for (const L of gather(ch, 'leaves', L => L.s)) {
    if (!L.alive) continue;
    drawLeafInto(ch, L);
    if (++n % 60 === 0) yield;
  }
  void res;
  ch.comp = acquire(S, true); ch.cg = ch.comp.getContext('2d');
  ch.cg.drawImage(ch.floor, 0, 0); ch.cg.drawImage(ch.leafC, 0, 0); ch.cg.drawImage(ch.top, 0, 0);
  ch.fg = g;
}""")

# ---- bake pump: time budget + a cap on drawing slices per frame
sub("""function pumpBakes(ms) {
  const t0 = performance.now();
  for (let qi = 0; performance.now() - t0 < ms;) {""", """function pumpBakes(ms, maxSlices) {
  const t0 = performance.now();
  let slices = 0;
  for (let qi = 0; performance.now() - t0 < ms && slices < maxSlices;) {""")
sub("""    const r = JOB.next();
    BAKE_MS += performance.now() - bt;""", """    const r = JOB.next();
    if (r.value !== 0) slices++;
    BAKE_MS += performance.now() - bt;""")
sub("  pumpBakes(T < 1.6 ? 30 : 5);", "  pumpBakes(T < 1.6 ? 30 : 4, T < 1.6 ? 1e9 : 6);")
sub("""        chunks.delete(k); DIRTY.delete(ch);
        if (JOBCH === ch) { JOB = null; JOBCH = null; }""", """        chunks.delete(k); DIRTY.delete(ch);
        if (JOBCH === ch) { JOB = null; JOBCH = null; }
        releaseChunk(ch);""")

# ---- no camera breathing (keeps the world drawn 1:1)
sub("  cam.z += ((1 - 0.06 * car.charge) - cam.z) * (1 - Math.exp(-1.5 * dt));\n", "")

# ---- no fog banks
sub("  for (let i = 0; i < 3; i++) fogs.push(spawnFog({}, true));\n", "")

# ---- effects: fewer, recycled
sub("""function emitSmoke(x, y, c) {
  if (smoke.length > 90) return;
  smoke.push({""", """function recycle(arr, cap) {             // full: reuse the oldest puff so the newest always shows
  if (arr.length < cap) return null;
  let best = 0, bt = -1;
  for (let i = 0; i < arr.length; i++) { const t = arr[i].life / arr[i].max; if (t > bt) { bt = t; best = i; } }
  return best;
}
function emitSmoke(x, y, c) {
  const ri = recycle(smoke, 64);
  if (ri !== null) { smoke[ri] = smoke[smoke.length - 1]; smoke.pop(); }
  smoke.push({""")
sub("""function emitDust(x, y, c) {
  if (dust.length > 80) return;""", """function emitDust(x, y, c) {
  if (dust.length > 48) return;""")
sub("  if (sparks.length > 120) return;", "  if (sparks.length > 80) return;")
sub("  if (flying.length > 180) return;", "  if (flying.length > 120) return;")
sub("  for (let k = 0; k < n && flying.length < 200; k++) {", "  for (let k = 0; k < n && flying.length < 130; k++) {")

# ---- colour grading moves to a CSS layer above the canvas (free for the canvas)
sub("""let OV = null;
function buildOverlay() {""", """const grade = document.createElement('div');
grade.style.cssText = 'position:absolute;pointer-events:none;';
document.body.appendChild(grade);
function placeGrade() {
  const w = GW, h = GH, R1 = Math.max(w, h) * 0.95, ang = Math.atan2(w, -h) * 180 / Math.PI;
  const r0 = Math.min(w, h) * 0.32, R2 = Math.hypot(w, h) * 0.62;
  grade.style.left = cv.style.left; grade.style.top = cv.style.top; grade.style.width = w + 'px'; grade.style.height = h + 'px';
  grade.style.background =
    'radial-gradient(circle ' + R2.toFixed(1) + 'px at 50% 56%, rgba(8,6,18,0) ' + r0.toFixed(1) + 'px, rgba(8,6,18,0.36) ' + R2.toFixed(1) + 'px),' +
    'linear-gradient(' + ang.toFixed(2) + 'deg, rgba(60,48,120,0) 50%, rgba(60,48,120,0.24) 100%),' +
    'radial-gradient(circle ' + R1.toFixed(1) + 'px at ' + (w * 0.05).toFixed(1) + 'px ' + (h * 0.02).toFixed(1) + 'px, rgba(255,214,150,0.32) 0px, rgba(255,200,140,0.10) ' + (R1 * 0.5).toFixed(1) + 'px, rgba(255,190,130,0) ' + R1.toFixed(1) + 'px)';
}
let OV = null;
function buildOverlay() {""")
sub("""  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.drawImage(OV, 0, 0, SW, SH);
  if (T < 1.6)""", """  ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (T < 1.6)""")
sub("  if (IMG.canopy) buildOverlay();\n", "")
sub("  buildOverlay();\n", "")

# ---- exact chunk scale; snap the camera to whole pixels; world drawn as plain copies
sub("""  if (!RES) RES = clamp(Math.round(GW * sc / VIEW_W * 20) / 20, 0.3, 1.75);
  sc *= QUALITY;""", """  if (!RES_LOCKED && GW >= 60) RES = Math.max(48, Math.round(CS * GW * sc / VIEW_W)) / CS;
  if (!RES) RES = 0.3;
  sc *= QUALITY;""")
sub("  ZOOM = SW / VIEW_W;\n", "  ZOOM = RES * QUALITY;\n")
sub("""  cv.style.left = Math.round((ww - GW) / 2) + 'px'; cv.style.top = Math.round((wh - GH) / 2) + 'px';
  applyScale();""", """  cv.style.left = Math.round((ww - GW) / 2) + 'px'; cv.style.top = Math.round((wh - GH) / 2) + 'px';
  applyScale();
  placeGrade();""")
sub("""  LZ = ZOOM * cam.z; LCX = SW / 2; LCY = SH / 2; LCAMX = cam.x + cam.sx; LCAMY = cam.y + cam.sy;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  ctx.fillStyle = '#26352a'; ctx.fillRect(0, 0, SW, SH);""", """  LZ = ZOOM * cam.z; LCX = SW >> 1; LCY = SH >> 1;
  LCAMX = Math.round((cam.x + cam.sx) * LZ) / LZ; LCAMY = Math.round((cam.y + cam.sy) * LZ) / LZ;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';""")
sub("""function drawWorld() {
  const k0 = setLayer(0);
  for (const ch of VIS) {
    const c = ch.comp || (ch.topDone && !ch.canyon ? ch.top : null);
    if (c) ctx.drawImage(c, ch.ox, ch.oy, ch.ext, ch.ext);
  }
  return k0;
}""", """function drawWorld() {
  const k0 = layerK(0);
  let full = true;
  for (const ch of VIS) if (!(ch.comp || (ch.topDone && !ch.canyon))) { full = false; break; }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (!full) { ctx.fillStyle = '#26352a'; ctx.fillRect(0, 0, SW, SH); }
  const exact = Math.abs(k0 - RES) < 1e-7;     // chunk pixels == screen pixels: plain copies, no resampling
  if (!exact) setLayer(0);
  for (const ch of VIS) {
    const c = ch.comp || (ch.topDone && !ch.canyon ? ch.top : null);
    if (!c) continue;
    if (exact) ctx.drawImage(c, LCX + Math.round((ch.ox - LCAMX) * k0), LCY + Math.round((ch.oy - LCAMY) * k0));
    else ctx.drawImage(c, ch.ox, ch.oy, ch.ext, ch.ext);
  }
  return k0;
}""")
open(p, 'w').write(s)
print('patched')
