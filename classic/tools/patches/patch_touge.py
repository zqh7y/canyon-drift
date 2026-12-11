import re
p = '/home/claude/drift/game/index.html'
s = open(p).read()

def replace_func(name, new_body):
    global s
    m = re.search(r'\nfunction\*? ' + re.escape(name) + r'\(', s)
    assert m, name
    start = m.start() + 1
    end = s.index('\n}\n', start) + 3
    s = s[:start] + new_body.strip('\n') + '\n' + s[end:]

def sub(old, new):
    global s
    assert old in s, old[:100]
    s = s.replace(old, new, 1)

# ---------------- constants
sub("const CURB_W = 9;\n", "const CURB_W = 9;\nconst SHOULDER = 22;\nconst EDGE = ROAD_HW + SHOULDER;   // road centre to guardrail / foot of the cut slope\n")
sub("sincePad: 0, nextPad: 900 };", "sincePad: 0, nextPad: 2400, first: true };")

# ---------------- touge road generator
replace_func('rPad', r'''
function rPad() {
  // a mountain parking lot (drifters' spot) beside a short straight climb
  if (Math.abs(gen.a) > 0.06) rCurve(340, -gen.a * 0.9);
  rStraight(150);
  const HL = 250, HW = 140;
  rStraight(HL);
  const c = road.pts[road.pts.length - 1], off = 112;
  road.pads.push({
    s: c.s, x: c.x, y: c.y, tx: c.tx, ty: c.ty, nx: c.nx, ny: c.ny, hl: HL, hw: HW,
    circles: [{ x: c.x - c.tx * off, y: c.y - c.ty * off, r: 88 }, { x: c.x + c.tx * off, y: c.y + c.ty * off, r: 88 }]
  });
  rStraight(HL + 150);
}''')
replace_func('rFeature', r'''
function rFeature() {
  const r = gen.rng, s0 = gen.s, LEG = 1.22, MAXA = 1.32;
  if (gen.sincePad > gen.nextPad) { rPad(); gen.sincePad = 0; gen.nextPad = 3200 + r() * 2200; return; }
  const roll = gen.first ? 0 : r();
  gen.first = false;
  if (roll < 0.42) {
    // touge switchbacks: legs across the slope joined by tight hairpins
    let side = gen.a > 0.05 ? 1 : gen.a < -0.05 ? -1 : (r() < 0.5 ? 1 : -1);
    const n = 2 + ((r() * 3) | 0);
    for (let k = 0; k < n; k++) {
      const leg = side * (LEG + r() * 0.1);
      if (Math.abs(leg - gen.a) > 0.04) rCurve(170 + r() * 80, leg - gen.a);
      rStraight(160 + r() * 300);
      rCurve(155 + r() * 35, -side * (LEG + r() * 0.1) - gen.a);     // hairpin
      side = -side;
    }
    rStraight(80 + r() * 160);
  } else if (roll < 0.72) {
    // S-bends
    const n = 2 + ((r() * 3) | 0);
    let dir = gen.a > 0 ? -1 : 1;
    for (let k = 0; k < n; k++) {
      const tgt = clamp(dir * (0.45 + r() * 0.6), -MAXA, MAXA);
      rCurve(190 + r() * 110, tgt - gen.a);
      if (r() < 0.4) rStraight(40 + r() * 90);
      dir = -dir;
    }
  } else if (roll < 0.88) {
    // long sweeper
    const dir = r() < 0.5 - gen.a * 0.5 ? 1 : -1;
    rCurve(300 + r() * 220, clamp(gen.a + dir * (0.7 + r() * 0.7), -MAXA, MAXA) - gen.a);
  } else rStraight(150 + r() * 250);
  gen.sincePad += gen.s - s0;
}''')
sub("const u = Math.abs(s - pd.s), R = pd.hw + 44, a = pd.hl - pd.hw;", "const u = Math.abs(s - pd.s), R = pd.hw + 20, a = pd.hl - pd.hw;")
replace_func('finalizeWidths', r'''
function finalizeWidths() {
  const P = road.pts, head = gen.s - 760;
  while (road.fin < P.length && P[road.fin].s < head) {
    const p = P[road.fin], s = p.s, prev = road.fin > 0 ? P[road.fin - 1] : null;
    // the road climbs up the screen: the side facing north is the hillside (cut slope + gutter),
    // the other side drops away to the valley (guardrail)
    let up = prev ? prev.up : 1;
    if (p.ny < -0.25) up = 1; else if (p.ny > 0.25) up = -1;
    const pw = padHalfWidth(s);
    let tl = up < 0 ? 1 : 0, tr = up > 0 ? 1 : 0;
    if (pw > 0 || noise1(s / 900, SEED + 51) > 0.6) { tl = 0; tr = 0; }
    p.up = up;
    p.cl = prev ? lerp(prev.cl, tl, 0.09) : tl;
    p.cr = prev ? lerp(prev.cr, tr, 0.09) : tr;
    p.wl = p.wr = Math.max(EDGE, pw);
    p.rl = (30 + noise1(s / 140, SEED + 31) * 9) * p.cl;
    p.rr = (30 + noise1(s / 150, SEED + 41) * 9) * p.cr;
    p.conc = noise1(s / 650, SEED + 61) > 0.05;
    rgAdd(road.fin, p);
    road.fin++;
  }
}''')

# ---------------- nearest-road queries: spatial grid (roads now fold back on themselves)
replace_func('nearestIdx', r'''
const RG = new Map(), RGS = 96;
const rgk = (bx, by) => bx * 100003 + by;
function rgAdd(i, p) {
  const k = rgk(Math.floor(p.x / RGS), Math.floor(p.y / RGS));
  let b = RG.get(k);
  if (!b) { b = []; RG.set(k, b); }
  b.push(i);
}
function nearestGrid(x, y) {
  const P = road.pts, bx = Math.floor(x / RGS), by = Math.floor(y / RGS);
  let best = -1, bd = 1e18;
  for (let yy = by - 2; yy <= by + 2; yy++) for (let xx = bx - 2; xx <= bx + 2; xx++) {
    const b = RG.get(rgk(xx, yy));
    if (!b) continue;
    for (let k = 0; k < b.length; k++) { const q = P[b[k]], d = (q.x - x) ** 2 + (q.y - y) ** 2; if (d < bd) { bd = d; best = b[k]; } }
  }
  return best;
}''')
replace_func('roadInfo', r'''
function roadInfo(x, y, hint) {
  const P = road.pts;
  let i = -1;
  if (hint !== undefined) {           // the car: search around where it was (never jumps to another leg)
    const last = road.fin - 1, a = Math.max(0, hint - 40), b = Math.min(last, hint + 40);
    let bd = 1e18;
    for (let j = a; j <= b; j++) { const d = (P[j].x - x) ** 2 + (P[j].y - y) ** 2; if (d < bd) { bd = d; i = j; } }
    if ((i === a && a > 0) || (i === b && b < last)) { const g = nearestGrid(x, y); if (g >= 0) i = g; }
  } else i = nearestGrid(x, y);
  if (i < 0) { i = idxForY(y); RI.i = i; RI.p = P[i]; RI.lat = 1e5; RI.far = true; return RI; }
  const p = P[i];
  RI.i = i; RI.p = p; RI.lat = (x - p.x) * p.nx + (y - p.y) * p.ny; RI.far = false;
  return RI;
}''')
sub("const RI = { i: 0, lat: 0, p: null };", "const RI = { i: 0, lat: 0, p: null, far: false };")
sub("""function jag(s, side, layer) {""", """function cutOf(p, side) { return side < 0 ? p.cl : p.cr; }
function jag(s, side, layer) {""")

# ---------------- chunk contents
sub("""  let minX = 1e9, maxX = -1e9;
  for (let i = iA; i <= iB; i++) {
    const p = P[i];
    minX = Math.min(minX, p.x - (p.wl + p.rl + 40));
    maxX = Math.max(maxX, p.x + (p.wr + p.rr + 40));
  }
  ch.canyon = maxX > ch.x0 && minX < ch.x0 + CS;""", """  let near = false;
  for (let i = iA; i <= iB && !near; i++) {
    const p = P[i], m = Math.max(p.wl, p.wr) + 90;
    if (p.x > ch.x0 - m && p.x < ch.x0 + CS + m && p.y > ch.y0 - m && p.y < ch.y0 + CS + m) near = true;
  }
  ch.canyon = near;                 // "canyon" = the road corridor passes through this chunk""")
start = s.index("  for (let k = 0; k < 20; k++) {               // rocks at the cliff feet")
end = s.index("  for (let f = 0; f < 2; f++) {                // little flocks of birds resting on the road")
s = s[:start] + """  for (let k = 0; k < 14; k++) {               // rocks at the foot of natural rock cuts
    const p = pick(), side = rnd() < 0.5 ? -1 : 1;
    if (cutOf(p, side) < 0.6 || p.conc) continue;
    const w = side < 0 ? p.wl : p.wr, lat = side * (w - 4 - rnd() * 8), x = p.x + p.nx * lat, y = p.y + p.ny * lat;
    if (!inChunk(ch, x, y) || padAt(x, y, 30)) continue;
    ch.rocks.push({ x, y, img: ROCKS[(rnd() * 4) | 0], size: 18 + rnd() * 16, rot: (rnd() - 0.5) * 0.6 });
  }
""" + s[end:]
start = s.index("  // fallen leaves covering the canyon floor")
end = s.index("\n}\n", start)
s = s[:start] + """  // a light scatter of fallen leaves, mostly along the road edges
  ch.grid = []; for (let i = 0; i < GN * GN; i++) ch.grid.push([]);
  const iA2 = idxForY(ch.y0 + CS + 20), iB2 = idxForY(ch.y0 - 20);
  for (let i = iA2; i <= iB2; i++) {
    const p = P[i];
    if (p.x < ch.x0 - EDGE || p.x > ch.x0 + CS + EDGE) continue;
    const patch = 0.3 + noise2(p.x / 110, p.y / 110, SEED + 7) * 1.15;
    for (let m = 0; m < 2; m++) {
      if (rnd() > 0.42 * patch) continue;
      const side = rnd() < 0.5 ? -1 : 1, w = side < 0 ? p.wl : p.wr;
      const lat = rnd() < 0.68 ? side * (ROAD_HW - 22 + rnd() * (w - ROAD_HW + 18)) : (rnd() * 2 - 1) * (ROAD_HW - 6);
      const along = (rnd() - 0.5) * DS, x = p.x + p.nx * lat + p.tx * along, y = p.y + p.ny * lat + p.ty * along;
      if (!inChunk(ch, x, y)) continue;
      addLeaf(ch, x, y, rnd() * TAU, 18 + rnd() * 9, ROAD_LEAVES[(rnd() * ROAD_LEAVES.length) | 0]);
    }
  }
  for (const pd of padsNear(ch.x0 + CS / 2, ch.y0 + CS / 2, CS)) {
    for (let k = 0; k < 40; k++) {
      const u = (rnd() * 2 - 1) * pd.hl, v = (rnd() * 2 - 1) * pd.hw;
      const x = pd.x + pd.tx * u + pd.nx * v, y = pd.y + pd.ty * u + pd.ny * v;
      if (!inChunk(ch, x, y) || !padAt(x, y, -4)) continue;
      addLeaf(ch, x, y, rnd() * TAU, 18 + rnd() * 9, ROAD_LEAVES[(rnd() * ROAD_LEAVES.length) | 0]);
    }
  }""" + s[end:]

# ---------------- floor painting: Japanese mountain road markings, gutters, parking lots
replace_func('drawPadMarks', r'''
function drawPadMarks(g, pd) {
  // parking lot: white border, parking bays along both sides, old donut marks from local drifters
  stadium(g, pd, -6); g.lineWidth = 2.4; g.strokeStyle = 'rgba(236,232,222,0.7)'; g.stroke();
  const a = pd.hl - pd.hw;
  g.lineWidth = 2.2; g.strokeStyle = 'rgba(236,232,222,0.65)';
  g.beginPath();
  for (const side of [-1, 1]) for (let u = -a + 10; u <= a - 10; u += 30) {
    const x0 = pd.x + pd.tx * u + pd.nx * side * (pd.hw - 8), y0 = pd.y + pd.ty * u + pd.ny * side * (pd.hw - 8);
    g.moveTo(x0, y0); g.lineTo(x0 - pd.nx * side * 38, y0 - pd.ny * side * 38);
  }
  g.stroke();
  for (const c of pd.circles) {
    for (let k = 0; k < 4; k++) {
      g.beginPath();
      g.ellipse(c.x + (k - 1.5) * 5, c.y + (k % 2 ? 4 : -3), c.r * (0.62 + k * 0.07), c.r * (0.58 + k * 0.08), k * 0.7, 0, TAU);
      g.lineWidth = 4.5; g.strokeStyle = 'rgba(18,16,20,0.09)'; g.stroke();
    }
  }
}''')
replace_func('drawWallShadows', r'''
function drawWallShadows(g, i0, i1) {
  const P = road.pts, sx = SUN_X * WALL_H * SHADOW_K, sy = SUN_Y * WALL_H * SHADOW_K;
  for (const side of [-1, 1]) {
    for (const [k, a] of [[1.0, 0.15], [0.84, 0.14], [0.68, 0.12]]) {
      g.beginPath();
      for (let i = i0; i <= i1; i++) {
        const p = P[i], w = (side < 0 ? p.wl : p.wr) * side;
        if (i === i0) g.moveTo(p.x + p.nx * w, p.y + p.ny * w); else g.lineTo(p.x + p.nx * w, p.y + p.ny * w);
      }
      for (let i = i1; i >= i0; i--) {
        const p = P[i], w = (side < 0 ? p.wl + p.rl : p.wr + p.rr) * side, c = cutOf(p, side);
        g.lineTo(p.x + p.nx * w + sx * k * c, p.y + p.ny * w + sy * k * c);
      }
      g.closePath(); g.fillStyle = 'rgba(30,18,52,' + a + ')'; g.fill();
    }
  }
}''')
# runs helper (used for gutters and guardrails)
sub("""function pathOffset(g, i0, i1, f) {""", """// a polyline at a lateral offset, only where keep(p) is true (several runs)
function pathRuns(g, i0, i1, off, keep) {
  const P = road.pts;
  g.beginPath();
  let open = false;
  for (let i = i0; i <= i1; i++) {
    const p = P[i];
    if (!keep(p)) { open = false; continue; }
    const o = off(p), x = p.x + p.nx * o, y = p.y + p.ny * o;
    if (!open) { g.moveTo(x, y); open = true; } else g.lineTo(x, y);
  }
}
function pathOffset(g, i0, i1, f) {""")
sub("""  drawCurbs(g, i0, i1);
  g.lineWidth = 1.8;
  for (const side of [-1, 1]) { pathOffset(g, i0, i1, () => side * (ROAD_HW - 5)); g.strokeStyle = 'rgba(236,230,218,0.42)'; g.stroke(); }
  pathOffset(g, i0, i1, () => 0);
  g.setLineDash([22, 26]); g.lineDashOffset = P[i0].s % 48;
  g.lineWidth = 2.6; g.strokeStyle = 'rgba(240,228,205,0.55)'; g.stroke(); g.setLineDash([]);
  g.restore();""", """  // Japanese mountain road paint: solid white edge lines, solid yellow centre line (no overtaking)
  g.lineWidth = 2.6;
  for (const side of [-1, 1]) { pathOffset(g, i0, i1, () => side * (ROAD_HW - 4)); g.strokeStyle = 'rgba(238,234,226,0.78)'; g.stroke(); }
  pathOffset(g, i0, i1, () => 0);
  g.lineWidth = 3; g.strokeStyle = 'rgba(226,170,52,0.88)'; g.stroke();
  g.restore();
  // concrete drain gutter at the foot of cut slopes
  for (const side of [-1, 1]) {
    pathRuns(g, i0, i1, p => side * ((side < 0 ? p.wl : p.wr) - 6), p => cutOf(p, side) > 0.5);
    g.lineWidth = 8; g.strokeStyle = '#9c9d96'; g.stroke();
    g.lineWidth = 1.8; g.strokeStyle = 'rgba(60,60,56,0.8)'; g.stroke();
  }""")
# the road shoulder band: narrower
sub("  g.lineWidth = (ROAD_HW + CURB_W) * 2 + 16; g.strokeStyle = 'rgba(38,32,28,0.34)'; g.stroke();",
    "  g.lineWidth = ROAD_HW * 2 + 14; g.strokeStyle = 'rgba(38,32,28,0.34)'; g.stroke();")

# ---------------- cut slopes: rock or concrete lattice, only where the hillside is
sub("const WALLC = [];", "const WALLC = [], CONCC = [];")
sub("""  WALLC.push('rgb(' + Math.round(lerp(70, 212, b)) + ',' + Math.round(lerp(54, 158, b)) + ',' + Math.round(lerp(80, 106, b)) + ')');""",
    """  WALLC.push('rgb(' + Math.round(lerp(70, 212, b)) + ',' + Math.round(lerp(54, 158, b)) + ',' + Math.round(lerp(80, 106, b)) + ')');
  CONCC.push('rgb(' + Math.round(lerp(88, 206, b)) + ',' + Math.round(lerp(92, 206, b)) + ',' + Math.round(lerp(100, 198, b)) + ')');""")
replace_func('bakeWalls', r'''
function bakeWalls(g, i0, i1) {
  const P = road.pts;
  for (const side of [-1, 1]) {
    const B = [], R = [], F = [], C = [], K = [];
    for (let i = i0; i <= i1; i += 2) {
      const p = P[i], w = side < 0 ? p.wl : p.wr, r = side < 0 ? p.rl : p.rr, c = cutOf(p, side);
      const ob = (w + jag(p.s, side, 0) * c) * side, orr = (w + r + jag(p.s, side, 1) * c) * side;
      B.push(p.x + p.nx * ob, p.y + p.ny * ob); R.push(p.x + p.nx * orr, p.y + p.ny * orr);
      F.push(clamp(0.5 - 0.62 * (-side * p.nx * SUN_X - side * p.ny * SUN_Y), 0, 1)); C.push(c); K.push(p.conc);
    }
    const n = F.length;
    let cur = '';
    g.beginPath();
    for (let q = 0; q < n - 1; q++) {
      if (C[q] + C[q + 1] < 0.04) continue;
      const col = (K[q] ? CONCC : WALLC)[Math.round((F[q] + F[q + 1]) * 12)];
      if (col !== cur) { if (cur) g.fill(); g.fillStyle = col; g.beginPath(); cur = col; }
      g.moveTo(B[q * 2], B[q * 2 + 1]); g.lineTo(B[q * 2 + 2], B[q * 2 + 3]);
      g.lineTo(R[q * 2 + 2], R[q * 2 + 3]); g.lineTo(R[q * 2], R[q * 2 + 1]); g.closePath();
    }
    if (cur) g.fill();
    // detail: rock strata, or the concrete lattice frame typical of Japanese mountain roads
    g.lineWidth = 1.6;
    for (const f of [0.34, 0.66]) {
      g.beginPath(); let open = false;
      for (let q = 0; q < n; q++) {
        if (C[q] < 0.3) { open = false; continue; }
        const ff = K[q] ? f : f + Math.sin(q * 0.7 + f * 9) * 0.05;
        const x = lerp(B[q * 2], R[q * 2], ff), y = lerp(B[q * 2 + 1], R[q * 2 + 1], ff);
        if (!open) { g.moveTo(x, y); open = true; } else g.lineTo(x, y);
      }
      g.strokeStyle = 'rgba(34,20,30,0.26)'; g.stroke();
    }
    g.beginPath();
    for (let q = 0; q < n; q += 1) {
      if (!K[q] || C[q] < 0.3) continue;
      g.moveTo(B[q * 2], B[q * 2 + 1]); g.lineTo(R[q * 2], R[q * 2 + 1]);
    }
    g.strokeStyle = 'rgba(60,62,66,0.35)'; g.stroke();
    g.lineWidth = 3; g.strokeStyle = 'rgba(18,10,22,0.4)';
    g.beginPath(); let open = false;
    for (let q = 0; q < n; q++) {
      if (C[q] < 0.3) { open = false; continue; }
      if (!open) { g.moveTo(B[q * 2], B[q * 2 + 1]); open = true; } else g.lineTo(B[q * 2], B[q * 2 + 1]);
    }
    g.stroke();
  }
}''')
# rim of the cut follows the cut amount; lit lip only on real cuts; guardrails on the open side
sub("    const rimO = (p, side) => side * ((side < 0 ? p.wl + p.rl : p.wr + p.rr) + jag(p.s, side, 1));",
    "    const rimO = (p, side) => side * ((side < 0 ? p.wl + p.rl : p.wr + p.rr) + jag(p.s, side, 1) * cutOf(p, side));")
sub("""        const b = clamp(0.5 - 0.62 * (-side * p.nx * SUN_X - side * p.ny * SUN_Y), 0, 1);
        if (b < 0.55) { open = false; continue; }""", """        const b = clamp(0.5 - 0.62 * (-side * p.nx * SUN_X - side * p.ny * SUN_Y), 0, 1);
        if (b < 0.55 || cutOf(p, side) < 0.4) { open = false; continue; }""")
sub("""    for (const t of gather(ch, 'bushes', t => t.size)) drawSpriteWorld(g, ch, t.img, t.x, t.y, t.size, 0, 1);""",
    """    // white guardrails on the valley side (shadow, rail, posts)
    for (const side of [-1, 1]) {
      const keep = p => cutOf(p, side) < 0.5;
      pathRuns(g, i0 + (i0 & 1 ? 0 : 0), i1, p => side * ((side < 0 ? p.wl : p.wr) - 3), keep);
      g.save(); g.translate(SUN_X * 3.5, SUN_Y * 3.5); g.lineWidth = 3.6; g.strokeStyle = 'rgba(18,12,30,0.4)'; g.stroke(); g.restore();
      g.lineWidth = 3; g.strokeStyle = '#efede7'; g.stroke();
      g.setLineDash([2.6, 15]); g.lineWidth = 4.2; g.strokeStyle = '#77736d'; g.stroke(); g.setLineDash([]);
    }
    for (const t of gather(ch, 'bushes', t => t.size)) drawSpriteWorld(g, ch, t.img, t.x, t.y, t.size, 0, 1);""")

# ---------------- driving on a narrow mountain road
sub("  car.onAsphalt = Math.abs(ri.lat) <= ROAD_HW + CURB_W || !!padAt(car.x, car.y, 0);",
    "  car.onAsphalt = Math.abs(ri.lat) <= ROAD_HW + 4 || !!padAt(car.x, car.y, 0);")
sub("  const cruise = car.onAsphalt ? CRUISE : CRUISE * 0.7;",
    "  const cruise = (car.onAsphalt ? CRUISE : CRUISE * 0.7) * (car.hold ? 0.88 : 1);   // a drift scrubs a little speed")

open(p, 'w').write(s)
print('patched', len(s))
