import re, sys
p = '/home/claude/drift/game/index.html'
s = open(p).read()

def replace_func(name, new_body):
    """Replace a top-level `function name(...) {...}` (ending at the first '\n}\n')."""
    global s
    m = re.search(r'\n(async )?function ' + re.escape(name) + r'\(', s)
    assert m, name
    start = m.start() + 1
    end = s.index('\n}\n', start) + 3
    s = s[:start] + new_body.strip('\n') + '\n' + s[end:]

def sub(old, new, count=1):
    global s
    assert s.count(old) >= 1, old[:80]
    s = s.replace(old, new, count)

# ---------- canvas / quality state
sub("let DPR = 1, SW = 1, SH = 1, ZOOM = 1, RES = 1;",
    "let DPR = 1, SW = 1, SH = 1, ZOOM = 1, RES = 0, PX = 1, QUALITY = 1, GW = 1, GH = 1;\nconst MAX_PIX = 1.0e6;          // cap on canvas pixels so phones stay smooth")

# ---------- bushes & small floor trees: no rotation (drawn every frame)
sub("    const b = newTree(x, y, BUSHES[(rnd() * 4) | 0], 20 + rnd() * 12, 7, rnd, -1);\n    b.bush = true; ch.bushes.push(b);",
    "    const b = newTree(x, y, BUSHES[(rnd() * 4) | 0], 20 + rnd() * 12, 7, rnd, -1);\n    b.bush = true; b.rot = 0; ch.bushes.push(b);")
sub("    ch.ftrees.push(newTree(x, y, deci ? TREES[set] : PINES[(rnd() * 3) | 0], 34 + rnd() * 14, 24 + rnd() * 12, rnd, set));",
    "    const ft = newTree(x, y, deci ? TREES[set] : PINES[(rnd() * 3) | 0], 34 + rnd() * 14, 24 + rnd() * 12, rnd, set);\n    ft.rot = 0; ch.ftrees.push(ft);")

# ---------- leaves: mark composite dirty
replace_func('drawLeafInto', r'''
function drawLeafInto(ch, L) {
  const g = ch.lg, img = LEAVES[L.t], sh = SIL.get(img), h = L.s / 2;
  g.globalAlpha = 0.32; leafXform(g, ch, L.x + 1.4, L.y + 1.2, L.r);
  g.drawImage(sh, -h * sh.k, -h * sh.k, L.s * sh.k, L.s * sh.k);
  g.globalAlpha = 1; leafXform(g, ch, L.x, L.y, L.r);
  g.drawImage(img, -h, -h, L.s, L.s);
  markDirty(ch, L.x - L.s, L.y - L.s, L.x + L.s + 2, L.y + L.s + 2);
}''')
replace_func('eraseLeafFrom', r'''
function eraseLeafFrom(ch, L) {
  const g = ch.lg, img = LEAVES[L.t], s = L.s * 1.22, h = s / 2;
  g.globalCompositeOperation = 'destination-out'; g.globalAlpha = 1;
  leafXform(g, ch, L.x, L.y, L.r); g.drawImage(img, -h, -h, s, s);
  leafXform(g, ch, L.x + 1.4, L.y + 1.2, L.r); g.drawImage(img, -h, -h, s, s);
  g.globalCompositeOperation = 'source-over';
  markDirty(ch, L.x - L.s, L.y - L.s, L.x + L.s + 2, L.y + L.s + 2);
}
// The floor of each canyon chunk is shown from one composite canvas (ground + leaves).
// Changes are collected as dirty rectangles and re-composited once per frame.
const DIRTY = new Set();
function markDirty(ch, x0, y0, x1, y1) {
  if (!ch.comp) return;
  const r = ch.res, S = ch.comp.width;
  const a = clamp(Math.floor((x0 - ch.ox) * r) - 1, 0, S), b = clamp(Math.floor((y0 - ch.oy) * r) - 1, 0, S);
  const c = clamp(Math.ceil((x1 - ch.ox) * r) + 1, 0, S), d = clamp(Math.ceil((y1 - ch.oy) * r) + 1, 0, S);
  if (c <= a || d <= b) return;
  const D = ch.dirty;
  if (D) { if (a < D[0]) D[0] = a; if (b < D[1]) D[1] = b; if (c > D[2]) D[2] = c; if (d > D[3]) D[3] = d; }
  else { ch.dirty = [a, b, c, d]; DIRTY.add(ch); }
}
function flushDirty() {
  for (const ch of DIRTY) {
    const D = ch.dirty; ch.dirty = null;
    if (!ch.comp || !D) continue;
    const w = D[2] - D[0], h = D[3] - D[1];
    ch.cg.drawImage(ch.floor, D[0], D[1], w, h, D[0], D[1], w, h);
    ch.cg.drawImage(ch.leafC, D[0], D[1], w, h, D[0], D[1], w, h);
  }
  DIRTY.clear();
}''')

# ---------- floor bake: bake bush/tree shadows, build the composite
sub("function bakeChunk(ch) {", "function bakeFloor(ch) {")
sub("""  world();
  // leaves (this chunk + neighbours' leaves that hang over the border)""",
"""  // shadows of bushes and the small trees on the canyon floor (they never move, so bake them)
  for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
    const n = getChunk(ch.cx + dx, ch.cy + dy, false);
    if (!n || !n.bushes) continue;
    for (const t of n.bushes.concat(n.ftrees)) {
      const sl = t.h * SHADOW_K, x = t.x + SUN_X * sl, y = t.y + SUN_Y * sl, r = t.size;
      if (x + r < X0 || x - r > X0 + E || y + r < Y0 || y - r > Y0 + E) continue;
      drawSpriteWorld(g, ch, t.sh, x, y, t.size * t.sh.k, 0, 0.42);
    }
  }
  world();
  // leaves (this chunk + neighbours' leaves that hang over the border)""")
sub("""      drawLeafInto(ch, L);
    }
  }
}""", """      drawLeafInto(ch, L);
    }
  }
  ch.comp = mk(S, S); ch.cg = ch.comp.getContext('2d');
  ch.cg.drawImage(ch.floor, 0, 0); ch.cg.drawImage(ch.leafC, 0, 0);
}
// The plateau (forest ground, tree shadows, trees, cliff lip) is baked per chunk too,
// and drawn every frame as one image per chunk at the plateau's height.
function bakePlat(ch) {
  if (ch.plat) return;
  for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) genChunk(getChunk(ch.cx + dx, ch.cy + dy, true));
  const res = RES, S = Math.ceil(CS * res) + BLEED * 2;
  ch.res = res; ch.ox = ch.x0 - BLEED / res; ch.oy = ch.y0 - BLEED / res; ch.ext = S / res;
  ch.plat = mk(S, S);
  const g = ch.plat.getContext('2d');
  const X0 = ch.ox, Y0 = ch.oy, E = ch.ext, world = () => g.setTransform(res, 0, 0, res, -X0 * res, -Y0 * res);
  world();
  g.fillStyle = pattern(g, IMG.canopy, 0.9); g.fillRect(X0, Y0, E, E);
  g.fillStyle = 'rgba(255,214,150,0.10)'; g.fillRect(X0, Y0, E, E);
  const list = [];
  for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
    const n = getChunk(ch.cx + dx, ch.cy + dy, false);
    if (!n || !n.trees) continue;
    for (const t of n.trees) {
      const r = t.size * 0.75 + t.h * SHADOW_K;
      if (t.x + r < X0 || t.x - r > X0 + E || t.y + r < Y0 || t.y - r > Y0 + E) continue;
      list.push(t);
    }
  }
  list.sort((a, b) => a.h - b.h || a.x - b.x || a.y - b.y);
  for (const t of list) {
    const sl = t.h * SHADOW_K;
    drawSpriteWorld(g, ch, t.sh, t.x + SUN_X * sl, t.y + SUN_Y * sl, t.size * t.sh.k, t.rot, 0.5);
  }
  world();
  if (ch.canyon) {
    const P = road.pts, j0 = idxForY(ch.y0 + CS + 360), i0 = j0 - (j0 & 1), i1 = idxForY(ch.y0 - 360);
    const rimO = (p, side) => side * ((side < 0 ? p.wl + p.rl : p.wr + p.rr) + jag(p.s, side, 1));
    // cut the canyon out of the plateau (same points as the wall tops)
    g.beginPath();
    let first = true;
    for (let i = i0; i <= i1; i += 2) { const p = P[i], o = rimO(p, -1); if (first) { g.moveTo(p.x + p.nx * o, p.y + p.ny * o); first = false; } else g.lineTo(p.x + p.nx * o, p.y + p.ny * o); }
    for (let i = i1 - ((i1 - i0) & 1); i >= i0; i -= 2) { const p = P[i], o = rimO(p, 1); g.lineTo(p.x + p.nx * o, p.y + p.ny * o); }
    g.closePath();
    g.globalCompositeOperation = 'destination-out'; g.fillStyle = '#000'; g.fill(); g.globalCompositeOperation = 'source-over';
    // soft occlusion along the cliff edge, then a sunlit lip where the rim faces the sun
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
      g.lineWidth = 1.8; g.strokeStyle = 'rgba(255,224,170,0.55)'; g.stroke();
    }
  }
  for (const t of list) drawSpriteWorld(g, ch, t.img, t.x, t.y, t.size, t.rot, 1);
  g.setTransform(1, 0, 0, 1, 0, 0);
}""")

# ---------- skid marks: mark composite dirty
sub("""    g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.stroke();
  });""", """    g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.stroke();
    markDirty(ch, Math.min(x1, x2) - 3, Math.min(y1, y2) - 3, Math.max(x1, x2) + 3, Math.max(y1, y2) + 3);
  });""")

# ---------- particle budgets
sub("function emitSmoke(x, y, c) {\n  if (smoke.length > 220) return;", "function emitSmoke(x, y, c) {\n  if (smoke.length > 110) return;")
sub("""    r: 5 + rand() * 4 + c * 6, gr: 18 + rand() * 12 + c * 30, life: 0, max: 0.8 + rand() * 0.5 + c * 1.2,""",
    """    r: 5 + rand() * 3 + c * 5, gr: 15 + rand() * 10 + c * 24, life: 0, max: 0.7 + rand() * 0.4 + c * 0.95,""")
sub("    car.smokeAcc += dt * (26 + 90 * car.charge) * (car.onAsphalt ? 1 : 0.35);", "    car.smokeAcc += dt * (20 + 55 * car.charge) * (car.onAsphalt ? 1 : 0.35);")
sub("function emitDust(x, y, c) {\n  if (dust.length > 160) return;", "function emitDust(x, y, c) {\n  if (dust.length > 80) return;")
sub("function emitSpark(x, y, vx, vy, hot) {\n  if (sparks.length > 240) return;", "function emitSpark(x, y, vx, vy, hot) {\n  if (sparks.length > 160) return;")
sub("if (flying.length > 360) return;", "if (flying.length > 260) return;")
sub("for (let k = 0; k < n && flying.length < 380; k++) {", "for (let k = 0; k < n && flying.length < 280; k++) {")

# ---------- chunk management: budgeted baking
replace_func('manageChunks', r'''
function manageChunks() {
  frameN++;
  const [x0, y0, x1, y1] = visibleRange(100);
  ensureRoad(y0 - 2400);
  const cx0 = Math.floor(x0 / CS), cx1 = Math.floor(x1 / CS), cy0 = Math.floor(y0 / CS), cy1 = Math.floor(y1 / CS);
  VIS.length = 0;
  for (let cy = cy0; cy <= cy1; cy++) for (let cx = cx0; cx <= cx1; cx++) {
    const ch = getChunk(cx, cy, true); genChunk(ch); VIS.push(ch);
  }
  // bake what is on screen (nearest first) within a small budget per frame, then prefetch ahead
  let budget = 4;
  const bake = ch => {
    if (ch.canyon && !ch.floor) { bakeFloor(ch); budget -= 2; }
    if (budget > 0 && !ch.plat) { bakePlat(ch); budget -= 1; }
  };
  const need = VIS.filter(ch => !ch.plat || (ch.canyon && !ch.floor));
  if (need.length) {
    const d = ch => Math.abs(ch.x0 + CS / 2 - cam.x) + Math.abs(ch.y0 + CS / 2 - cam.y);
    need.sort((a, b) => d(a) - d(b));
    for (const ch of need) { if (budget <= 0) break; bake(ch); }
  }
  for (let cy = cy0 - 1; cy >= cy0 - 2 && budget > 0; cy--) for (let cx = cx0; cx <= cx1 && budget > 0; cx++) {
    const ch = getChunk(cx, cy, true); genChunk(ch); bake(ch);
  }
  if (frameN % 90 === 0) {
    for (const [k, ch] of chunks) {
      if (Math.abs(ch.x0 + CS / 2 - cam.x) > 1100 || Math.abs(ch.y0 + CS / 2 - cam.y) > 1250) { chunks.delete(k); DIRTY.delete(ch); }
    }
  }
}''')

# ---------- ambience: lighter
sub("  for (let i = 0; i < 9; i++) fogs.push(spawnFog({}, true));\n  for (let i = 0; i < 12; i++) skyLeaves.push(spawnSkyLeaf({}, true));\n  for (let i = 0; i < 26; i++) motes.push(spawnMote({}, true));",
    "  for (let i = 0; i < 4; i++) fogs.push(spawnFog({}, true));\n  for (let i = 0; i < 10; i++) skyLeaves.push(spawnSkyLeaf({}, true));\n  for (let i = 0; i < 18; i++) motes.push(spawnMote({}, true));")
sub("  f.r = 230 + rand() * 260; f.a = 0.05 + rand() * 0.08;", "  f.r = 200 + rand() * 150; f.a = 0.06 + rand() * 0.07;")

# ---------- grading -> one low-res overlay image
replace_func('buildGrading', r'''
let OV = null;
function buildOverlay() {
  const w = Math.max(4, Math.round(SW / 4)), h = Math.max(4, Math.round(SH / 4));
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
}''')
replace_func('buildPatterns', r'''
const WALLC = [];
for (let i = 0; i <= 24; i++) {
  const b = i / 24;
  WALLC.push('rgb(' + Math.round(lerp(70, 212, b)) + ',' + Math.round(lerp(54, 158, b)) + ',' + Math.round(lerp(80, 106, b)) + ')');
}''')
s = re.sub(r"\nlet GR = null;\n", "\n", s)
s = re.sub(r"\nlet PAT = null;\n", "\n", s)
m = re.search(r"\nconst SHADE = \[\];\nfor \(let i = 0; i <= 32; i\+\+\) \{\n.*?\n\}\n", s, re.S)
assert m; s = s[:m.start()] + "\n" + s[m.end():]

# ---------- floor drawing from composites; shadows now baked
replace_func('drawFloor', r'''
function drawFloor() {
  const k0 = setLayer(0);
  for (const ch of VIS) if (ch.comp) ctx.drawImage(ch.comp, ch.ox, ch.oy, ch.ext, ch.ext);
  return k0;
}''')
replace_func('drawFloorShadows', r'''
function drawFloorShadows() {
  ctx.fillStyle = '#1b0f2f';
  setLayer(0);
  for (const b of birdsAir) {
    if (b.delay > 0 || b.z > 260) continue;
    ctx.globalAlpha = 0.25 * (1 - b.z / 260);
    const sl = b.z * SHADOW_K;
    ctx.beginPath(); ctx.ellipse(b.x + SUN_X * sl, b.y + SUN_Y * sl, 6, 3.5, b.a, 0, TAU); ctx.fill();
  }
  ctx.globalAlpha = 1;
}''')
replace_func('drawSwaying', r'''
function drawSwaying(t, baseH) {
  const k = layerK(baseH + t.h);
  if (!onScreen(t.x, t.y, t.size, k)) return;
  const off = t.sa * t.size * 0.5, s = t.size * k;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.drawImage(t.img, LCX + (t.x + t.px * off - LCAMX) * k - s / 2, LCY + (t.y + t.py * off - LCAMY) * k - s / 2, s, s);
}''')

# ---------- walls: flat shading, grouped by tone
replace_func('drawWalls', r'''
function drawWalls() {
  const P = road.pts, [jA, iB] = wallRange(), iA = jA - (jA & 1), k0 = layerK(0), kH = layerK(WALL_H);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  for (const side of [-1, 1]) {
    BASE.length = 0; RIM.length = 0; FACE.length = 0;
    for (let i = iA; i <= iB; i += 2) {
      const p = P[i], w = side < 0 ? p.wl : p.wr, r = side < 0 ? p.rl : p.rr;
      const ob = (w + jag(p.s, side, 0)) * side, orr = (w + r + jag(p.s, side, 1)) * side;
      BASE.push(LCX + (p.x + p.nx * ob - LCAMX) * k0, LCY + (p.y + p.ny * ob - LCAMY) * k0);
      RIM.push(LCX + (p.x + p.nx * orr - LCAMX) * kH, LCY + (p.y + p.ny * orr - LCAMY) * kH);
      FACE.push(clamp(0.5 - 0.62 * (-side * p.nx * SUN_X - side * p.ny * SUN_Y), 0, 1));
    }
    const n = FACE.length;
    if (n < 2) continue;
    // whole band in a mid tone first (hides seams between facets)
    ctx.beginPath(); ctx.moveTo(BASE[0], BASE[1]);
    for (let q = 1; q < n; q++) ctx.lineTo(BASE[q * 2], BASE[q * 2 + 1]);
    for (let q = n - 1; q >= 0; q--) ctx.lineTo(RIM[q * 2], RIM[q * 2 + 1]);
    ctx.closePath(); ctx.fillStyle = WALLC[12]; ctx.fill();
    let cur = -1;
    for (let q = 0; q < n - 1; q++) {
      const c = Math.round((FACE[q] + FACE[q + 1]) * 12);
      if (c !== cur) { if (cur >= 0) ctx.fill(); ctx.fillStyle = WALLC[c]; ctx.beginPath(); cur = c; }
      ctx.moveTo(BASE[q * 2], BASE[q * 2 + 1]); ctx.lineTo(BASE[q * 2 + 2], BASE[q * 2 + 3]);
      ctx.lineTo(RIM[q * 2 + 2], RIM[q * 2 + 3]); ctx.lineTo(RIM[q * 2], RIM[q * 2 + 1]); ctx.closePath();
    }
    if (cur >= 0) ctx.fill();
    ctx.lineWidth = 1.2 * PX; ctx.strokeStyle = 'rgba(34,20,30,0.26)';
    for (const f of [0.34, 0.66]) {
      ctx.beginPath();
      for (let q = 0; q < n; q++) {
        const ff = f + Math.sin(q * 0.7 + f * 9) * 0.05;
        const x = lerp(BASE[q * 2], RIM[q * 2], ff), y = lerp(BASE[q * 2 + 1], RIM[q * 2 + 1], ff);
        if (q === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();
    }
    ctx.lineWidth = 2.2 * PX; ctx.strokeStyle = 'rgba(18,10,22,0.4)';
    ctx.beginPath(); ctx.moveTo(BASE[0], BASE[1]);
    for (let q = 1; q < n; q++) ctx.lineTo(BASE[q * 2], BASE[q * 2 + 1]);
    ctx.stroke();
  }
}''')
sub("const BASE = [], RIM = [], FACE = [], RIMW = [];", "const BASE = [], RIM = [], FACE = [];")

# ---------- plateau from baked chunks; only trees that sway are drawn live
replace_func('drawPlateau', r'''
function drawPlateau() {
  setLayer(WALL_H);
  for (const ch of VIS) if (ch.plat) ctx.drawImage(ch.plat, ch.ox, ch.oy, ch.ext, ch.ext);
}''')
replace_func('drawForest', r'''
function drawForest() {
  const kH = layerK(WALL_H);
  for (const ch of VIS) {
    if (!ch.trees) continue;
    for (const t of ch.trees) {
      if (t.sa === 0 && t.sv === 0) continue;
      if (!onScreen(t.x, t.y, t.size, kH)) continue;
      const off = t.sa * t.size * 0.5;
      drawRotated(t.img, t.x + t.px * off, t.y + t.py * off, t.size, t.size, t.rot + t.sa * 0.5, kH);
    }
  }
}''')
sub("const TL = [];\n", "")
s = s.replace("\nfunction windSway(t) { return Math.sin(T * 0.9 + t.ph) * 0.02 + Math.sin(T * 2.1 + t.ph * 1.7) * 0.008; }\n", "\n")

replace_func('drawGrading', r'''
function drawGrading() {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.drawImage(OV, 0, 0, SW, SH);
  if (T < 1.6) { ctx.fillStyle = 'rgba(8,8,10,' + (1 - smooth(clamp(T / 1.6, 0, 1))).toFixed(3) + ')'; ctx.fillRect(0, 0, SW, SH); }
}''')

# ---------- render
replace_func('render', r'''
function render(prof) {
  const P_ = prof || (() => {});
  flushDirty();
  LZ = ZOOM * cam.z; LCX = SW / 2; LCY = SH / 2; LCAMX = cam.x + cam.sx; LCAMY = cam.y + cam.sy;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  ctx.fillStyle = '#26352a'; ctx.fillRect(0, 0, SW, SH);
  const k0 = drawFloor(); P_('floor');
  drawFloorShadows();
  drawSittingBirds(k0); P_('birds');
  for (const ch of VIS) if (ch.bushes) for (const b of ch.bushes) drawSwaying(b, 0);
  drawFlyingLeaves(false); P_('bushes+leaves');
  drawPuffs(dust, k0, DUST);
  drawCar(k0); P_('car');
  drawPuffs(smoke, k0, SMOKE); P_('smoke');
  drawSparks(k0);
  for (const ch of VIS) if (ch.ftrees) for (const t of ch.ftrees) drawSwaying(t, 0);
  P_('sparks+ftrees');
  drawWalls(); P_('walls');
  drawPlateau(); P_('plateau');
  drawForest(); P_('activeTrees');
  drawFlyingLeaves(true);
  drawBirdsAir(); P_('high');
  drawAmbience(); P_('ambience');
  drawGrading(); P_('overlay');
  if (DEBUG) {
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = '#fff'; ctx.font = Math.round(12 * PX) + 'px monospace';
    ctx.fillText(fps + ' fps  q ' + QUALITY.toFixed(2) + '  ' + SW + 'x' + SH + '  chunks ' + chunks.size, 8 * PX, 18 * PX);
  }
}''')

# ---------- resize + adaptive quality
replace_func('resize', r'''
function resize() {
  const ww = innerWidth, wh = innerHeight;
  if (ww / wh > 9 / 16) { GH = wh; GW = Math.round(wh * 9 / 16); } else { GW = ww; GH = wh; }
  cv.style.width = GW + 'px'; cv.style.height = GH + 'px';
  cv.style.left = Math.round((ww - GW) / 2) + 'px'; cv.style.top = Math.round((wh - GH) / 2) + 'px';
  applyScale();
}
function applyScale() {
  let sc = Math.min(2, window.devicePixelRatio || 1);
  const pix = GW * GH * sc * sc;
  if (pix > MAX_PIX) sc *= Math.sqrt(MAX_PIX / pix);
  if (!RES) RES = clamp(Math.round(GW * sc / VIEW_W * 4) / 4, 0.75, 1.75);
  sc *= QUALITY;
  SW = Math.max(120, Math.round(GW * sc)); SH = Math.max(200, Math.round(GH * sc));
  cv.width = SW; cv.height = SH;
  PX = SW / GW; DPR = PX;
  ZOOM = SW / VIEW_W;
  if (IMG.canopy) buildOverlay();
}
// If a device can't keep up, drop the render resolution (only while that actually helps).
let qT = 0, qN = 0, qPending = false, qFrozen = false, qLastF = 0, qLastQ = 1;
function adaptQuality(real) {
  if (qFrozen || T < 3) return;
  qT += real; qN++;
  if (qT < 1.5) return;
  const f = qN / qT; qT = 0; qN = 0;
  if (qPending) {
    qPending = false;
    if (f < qLastF * 1.12) { QUALITY = qLastQ; applyScale(); qFrozen = true; }
    return;
  }
  if (f < 46 && QUALITY > 0.5) { qLastF = f; qLastQ = QUALITY; QUALITY = Math.max(0.5, QUALITY * 0.8); applyScale(); qPending = true; }
}''')
sub("""  update(dt);
  render();
  fpsN++; fpsT += real; if (fpsT > 0.5) { fps = Math.round(fpsN / fpsT); fpsN = 0; fpsT = 0; }""",
    """  update(dt);
  render();
  adaptQuality(real);
  fpsN++; fpsT += real; if (fpsT > 0.5) { fps = Math.round(fpsN / fpsT); fpsN = 0; fpsT = 0; }""")
sub("  buildGrading(); buildPatterns();\n  ensureRoad(-4000);", "  buildOverlay();\n  ensureRoad(-4000);")

# car gradient: create once
sub("""  at(car.x - 0.5, car.y - 0.7);
  const gr = ctx.createLinearGradient(-CAR_W / 2, -CAR_L / 2, CAR_W / 2, CAR_L / 2);
  gr.addColorStop(0, '#fbf8f1'); gr.addColorStop(1, '#ddd5c6');
  ctx.fillStyle = gr;""", """  at(car.x - 0.5, car.y - 0.7);
  if (!CARGR) { CARGR = ctx.createLinearGradient(-CAR_W / 2, -CAR_L / 2, CAR_W / 2, CAR_L / 2); CARGR.addColorStop(0, '#fbf8f1'); CARGR.addColorStop(1, '#ddd5c6'); }
  ctx.fillStyle = CARGR;""")
sub("function drawCar(k0) {", "let CARGR = null;\nfunction drawCar(k0) {")

open(p, 'w').write(s)
print("patched; size", len(s))
