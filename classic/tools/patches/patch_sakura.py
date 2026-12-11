# Sakura night: a third kind of stage (tarmac -> sakura -> offroad -> ...)
import sys
p = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/drift/game/index.html'
s = open(p).read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'pattern found {n}x (want {count}): {old[:90]!r}')
    s = s.replace(old, new)

# ------------------------------------------------------------------ stages
rep("""// stages: the road takes turns, a whole stage of tarmac, then a whole stage of dirt (offroad: mud, ruts, puddles, no
// paint, hardly a lamp), and so on.""", """// stages: the road takes turns, a whole stage of tarmac, then a whole stage of cherry blossom (sakura: pink trees,
// paper lanterns, red torii gates, petals everywhere), then a whole stage of dirt (offroad: mud, ruts, puddles, no
// paint, hardly a lamp), and so on.""")
rep("""gen.dirt = []; gen.bounds = []; gen.stageDirt = false; gen.stageS = 0; gen.fStage = 0;
function dirtAt(s) {
  let d = 0;
  for (let k = gen.dirt.length - 1; k >= 0; k--) {
    const r = gen.dirt[k];
    if (r[1] < s - 400) break;
    d = Math.max(d, smooth(clamp((s - r[0]) / DIRT.ramp, 0, 1)) * smooth(clamp((r[1] - s) / DIRT.ramp, 0, 1)));
  }
  return d;
}
// a lot just went in: if this stage has run long enough, it ends here and the next starts on the other surface
function stageLot() {
  const pd = road.pads[road.pads.length - 1];
  if (!pd || pd.s - gen.stageS < (gen.bounds.length ? DIRT.stage : DIRT.first)) return;
  if (gen.stageDirt) gen.dirt[gen.dirt.length - 1][1] = pd.s;
  else { gen.dirt.push([pd.s, Infinity]); if (gen.dirt.length > 8) gen.dirt.shift(); }
  gen.stageDirt = !gen.stageDirt; gen.stageS = pd.s; gen.bounds.push(pd.s);
}""", """const STAGE_ORDER = [0, 2, 1], STAGE_NAMES = ['TARMAC', 'OFFROAD', 'SAKURA'];
const STAGE_SUBS = ['asphalt · full grip', 'dirt and mud · less grip, more slide', 'cherry blossom night · full grip'];
const STAGE_COLS = [['#cfe3ff', '#e6efff'], ['#e0a45e', '#f1d2a6'], ['#ff9fcb', '#ffd9ea']];
const stageKind = n => STAGE_ORDER[(n - 1) % STAGE_ORDER.length];
gen.dirt = []; gen.sak = []; gen.bounds = []; gen.stageType = 0; gen.stageS = 0; gen.fStage = 0;
function dirtAt(s) { return rangeAt(gen.dirt, s); }
const sakAt = s => rangeAt(gen.sak, s);
function rangeAt(list, s) {
  let d = 0;
  for (let k = list.length - 1; k >= 0; k--) {
    const r = list[k];
    if (r[1] < s - 400) break;
    d = Math.max(d, smooth(clamp((s - r[0]) / DIRT.ramp, 0, 1)) * smooth(clamp((r[1] - s) / DIRT.ramp, 0, 1)));
  }
  return d;
}
// a lot just went in: if this stage has run long enough, it ends here and the next kind of stage starts
function stageLot() {
  const pd = road.pads[road.pads.length - 1];
  if (!pd || pd.s - gen.stageS < (gen.bounds.length ? DIRT.stage : DIRT.first)) return;
  const close = gen.stageType === 1 ? gen.dirt : gen.stageType === 2 ? gen.sak : null;
  if (close && close.length) close[close.length - 1][1] = pd.s;
  gen.bounds.push(pd.s); gen.stageS = pd.s;
  gen.stageType = stageKind(gen.bounds.length + 1);
  const open = gen.stageType === 1 ? gen.dirt : gen.stageType === 2 ? gen.sak : null;
  if (open) { open.push([pd.s, Infinity]); if (open.length > 8) open.shift(); }
}""")
rep("""    p.dirt = dirtAt(s);
    while (gen.fStage < gen.bounds.length && gen.bounds[gen.fStage] <= s) gen.fStage++;
    p.stage = gen.fStage + 1;                // which stage this bit of road is in (odd: tarmac, even: dirt)""",
"""    p.dirt = dirtAt(s); p.sk = sakAt(s);
    while (gen.fStage < gen.bounds.length && gen.bounds[gen.fStage] <= s) gen.fStage++;
    p.stage = gen.fStage + 1;                // which stage this bit of road is in (its kind: stageKind(p.stage))""")
rep("""  const u = PX, cx = SW / 2, t = DIRT.toastT, a = Math.min(1, t * 1.5, (2.8 - t) * 3), off = DIRT.seen % 2 === 0;""",
    """  const u = PX, cx = SW / 2, t = DIRT.toastT, a = Math.min(1, t * 1.5, (2.8 - t) * 3), kd = stageKind(DIRT.seen);""")
rep("""  line('STAGE ' + DIRT.seen + ' · ' + (off ? 'OFFROAD' : 'TARMAC'), 150 * u, 22, off ? '#e0a45e' : '#cfe3ff');
  line(off ? 'dirt and mud · less grip, more slide' : 'asphalt · full grip', 174 * u, 10, off ? '#f1d2a6' : '#e6efff');""",
    """  line('STAGE ' + DIRT.seen + ' · ' + STAGE_NAMES[kd], 150 * u, 22, STAGE_COLS[kd][0]);
  line(STAGE_SUBS[kd], 174 * u, 10, STAGE_COLS[kd][1]);""")

# ------------------------------------------------------------------ assets
rep("""for (let i = 0; i < 6; i++) NAMES.push('offroad_' + i);
""", """for (let i = 0; i < 6; i++) NAMES.push('offroad_' + i);
for (let i = 0; i < 6; i++) NAMES.push('sakura_' + i);
NAMES.push('sakura_canopy');
""")
rep("""const MAP_ART = /^(canopy|gravel|asphalt|concrete|pine_\\d|tree_\\d|bush_\\d|rock_\\d|bld_\\d)$/;""",
    """const MAP_ART = /^(canopy|gravel|asphalt|concrete|pine_\\d|tree_\\d|bush_\\d|rock_\\d|bld_\\d|sakura_\\d|sakura_canopy)$/;""")
rep("""let PINES, TREES, BUSHES, ROCKS, BLDS, LEAVES, CARS, SMOKE, SMOKE_WARM, DUST, FOG, GLOW, BEAM, TAIL;""",
    """let PINES, TREES, BUSHES, ROCKS, BLDS, LEAVES, CARS, SMOKE, SMOKE_WARM, DUST, FOG, GLOW, BEAM, TAIL;
let SAKURA = null, SAK_TEX = null, PETALS = null, PETAL_PILES = null, PINK_GLOW = null;""")
rep("""  for (const s of BLDS) SIL.set(s, silhouette(s, '#05070c', 0));
""", """  for (const s of BLDS) SIL.set(s, silhouette(s, '#05070c', 0));
  SAKURA = [0, 1, 2, 3, 4, 5].map(i => scaled(IMG['sakura_' + i], 200));
  for (const s of SAKURA) SIL.set(s, silhouette(s, '#05070c', 3));
  SAK_TEX = scaled(IMG.sakura_canopy, 640);
  makePetals();
  PINK_GLOW = radial(64, [[0, 'rgba(255,176,212,1)'], [0.45, 'rgba(255,150,196,0.42)'], [1, 'rgba(255,140,190,0)']]);
""")

# ------------------------------------------------------------------ the sakura pieces (data, ground, lights, gates)
rep("""// the stretches of these runs that are dirt road
function dirtRuns(runs) {""", r"""// ---------------------------------------------------------------- sakura
// tile: world px one tile of the blossom-canopy picture covers; tint: what the light map adds there (a pinker night);
// gap/r/k: the paper lanterns (bonbori) along both edges, how far apart, how far their light reaches, how bright
const SAK = { tile: 640, tint: [16, 6, 12], gap: 110, r: 125, k: 0.62, col: 'rgba(255,204,158,', up: 0.34 };
// petals, drawn here: a few pinks, each a rounded petal with the little notch at its tip; and piles of them
function makePetals() {
  PETALS = [];
  const cols = [[255, 214, 228], [255, 192, 214], [247, 170, 200], [255, 236, 243]];
  for (const [r, gr, b] of cols) {
    const c = mk(24, 24), g = c.getContext('2d');
    g.translate(12, 12);
    g.fillStyle = 'rgb(' + r + ',' + gr + ',' + b + ')';
    g.beginPath(); g.moveTo(-9, 0); g.bezierCurveTo(-9, -6.5, 2, -8, 8.5, -3.4); g.lineTo(5.8, 0); g.lineTo(8.5, 3.4); g.bezierCurveTo(2, 8, -9, 6.5, -9, 0); g.fill();
    g.fillStyle = 'rgba(' + (r - 50) + ',' + (gr - 80) + ',' + (b - 60) + ',0.4)';
    g.beginPath(); g.ellipse(-6.2, 0, 3, 1.7, 0, 0, TAU); g.fill();
    PETALS.push(c);
  }
  // the same petals in the dark, half in the dark, and lit by a lantern (for the ones in the air)
  const tintAll = col => PETALS.map(q => { const c = mk(24, 24), g = c.getContext('2d'); g.drawImage(q, 0, 0); g.globalCompositeOperation = 'multiply'; g.fillStyle = col; g.fillRect(0, 0, 24, 24); g.globalCompositeOperation = 'destination-in'; g.drawImage(q, 0, 0); return c; });
  PETALS.dark = tintAll('#7d6a92'); PETALS.mid = tintAll('#b8a2bd'); PETALS.lit = tintAll('#fff0e2');
  PETAL_PILES = [];
  for (let k = 0; k < 5; k++) {
    const N = 96, c = mk(N, N), g = c.getContext('2d'), rnd = mulberry32(911 + k * 7), n = 12 + k * 6;
    for (let j = 0; j < n; j++) {
      const a = rnd() * TAU, rr = Math.sqrt(rnd()) * N * 0.4, x = N / 2 + Math.cos(a) * rr, y = N / 2 + Math.sin(a) * rr, sz = 7 + rnd() * 5, ro = rnd() * TAU;
      g.setTransform(Math.cos(ro), Math.sin(ro), -Math.sin(ro), Math.cos(ro), x, y);
      g.globalAlpha = 0.7 + rnd() * 0.3; g.drawImage(PETALS[(rnd() * PETALS.length) | 0], -sz / 2, -sz / 2, sz, sz);
    }
    PETAL_PILES.push(c);
  }
}
// how much of a map piece is sakura: from the stage of the road around it (a small grid, smoothed when drawn).
// 0: none of it, 1: all of it, 2: some (SAKM holds the mask, SAKT what the light map adds there)
const SAKM = document.createElement('canvas'), SAKT = document.createElement('canvas'), SAKM_N = 18;
function sakuraMask(X0, Y0, E) {
  const P = road.pts, R = 900, xs = [], ys = [], ks = [];
  let any = false, all = true;
  for (const [i0, i1] of roadRuns(X0 - R, Y0 - R, X0 + E + R, Y0 + E + R)) for (let i = i0 - (i0 % 3); i <= i1; i += 3) {
    if (i < 0) continue;
    const q = P[i], v = q.sk || 0;
    xs.push(q.x); ys.push(q.y); ks.push(v);
    if (v > 0.003) any = true; if (v < 0.997) all = false;
  }
  if (!any) return 0;
  if (all) return 1;
  const n = SAKM_N, cell = E / (n - 2), gx = X0 - cell, gy = Y0 - cell;
  SAKM.width = SAKM.height = SAKT.width = SAKT.height = n;
  const mc = SAKM.getContext('2d'), tc = SAKT.getContext('2d'), md = mc.createImageData(n, n), td = tc.createImageData(n, n);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const cx = gx + (i + 0.5) * cell, cy = gy + (j + 0.5) * cell;
    let ws = 0, vs = 0;
    for (let m = 0; m < xs.length; m++) { const d2 = (xs[m] - cx) ** 2 + (ys[m] - cy) ** 2 + 3600, w = 1 / (d2 * d2); ws += w; vs += w * ks[m]; }
    const v = ws > 0 ? vs / ws : 0, o = (j * n + i) * 4;
    md.data[o] = md.data[o + 1] = md.data[o + 2] = 255; md.data[o + 3] = Math.round(255 * v);
    td.data[o] = SAK.tint[0] * v; td.data[o + 1] = SAK.tint[1] * v; td.data[o + 2] = SAK.tint[2] * v; td.data[o + 3] = 255;
  }
  mc.putImageData(md, 0, 0); tc.putImageData(td, 0, 0);
  SAKM.geo = [gx, gy, n * cell];
  return 2;
}
// the forest roof turns into blossom: tiles of the canopy picture (a hair overlapped, so no seams), masked where it's sakura
function drawSakuraGround(g, ch, X0, Y0, E, S, mode) {
  const T = SAK.tile, tmp = mode === 2 ? acquire(S, false) : null, tg = tmp ? tmp.getContext('2d') : g;
  worldXf(tg, ch);
  for (let y = Math.floor(Y0 / T) * T; y < Y0 + E; y += T) for (let x = Math.floor(X0 / T) * T; x < X0 + E; x += T) tg.drawImage(SAK_TEX, x - 0.75, y - 0.75, T + 1.5, T + 1.5);
  if (tmp) {
    tg.globalCompositeOperation = 'destination-in'; tg.imageSmoothingEnabled = true;
    const [mx, my, mw] = SAKM.geo; tg.drawImage(SAKM, mx, my, mw, mw);
    tg.globalCompositeOperation = 'source-over';
    g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(tmp, 0, 0); releaseCanvas(tmp);
  }
  worldXf(g, ch);
}
// paper lanterns on both edges, staggered
function bonboriIn(runs) {
  const P = road.pts, out = [];
  for (const [i0, i1] of runs) for (let i = Math.max(1, i0); i <= i1; i++) {
    const p = P[i];
    if (!(p.sk > 0.5) || padAt(p.x, p.y, 30)) continue;
    for (const side of [-1, 1]) {
      const o = side > 0 ? SAK.gap / 2 : 0;
      if (Math.floor((P[i - 1].s + o) / SAK.gap) === Math.floor((p.s + o) / SAK.gap)) continue;
      const d = side * ((side < 0 ? p.wl : p.wr) + 7), x = p.x + p.nx * d, y = p.y + p.ny * d;
      out.push({ px: x, py: y, lx: x, ly: y, r: SAK.r, k: SAK.k, col: SAK.col, bon: true });
    }
  }
  return out;
}
// torii: now and then one red gate over the road, and in some stretches a whole tunnel of them (senbon torii).
// Each stands on one road point (only where the road is gentle), so the map piece that draws its shadow and the
// frame that draws it overhead always agree. block: road points per stretch; H: height of the top beam
const TORII = { block: 64, tunnelP: 0.32, singleP: 0.5, from: 10, to: 54, gap: 3, H: 64, nuki: 46, post: 7, cam: 1100 };
function toriiAt(i) {
  const P = road.pts, p = P[i];
  if (i < 3 || i >= road.fin || !(p.sk > 0.97) || p.k > 0.0045) return null;
  const blk = Math.floor(i / TORII.block), j = i - blk * TORII.block;
  const on = nh(blk, 521) < TORII.tunnelP ? j >= TORII.from && j <= TORII.to && (j - TORII.from) % TORII.gap === 0 : nh(blk, 522) < TORII.singleP && j === 32;
  if (!on || padHalfWidth(p.s) || padAt(p.x, p.y, 40)) return null;
  return p;
}
function toriiIn(runs) {
  const out = [];
  for (const [i0, i1] of runs) for (let i = Math.max(0, i0); i <= i1; i++) { const p = toriiAt(i); if (p) out.push(p); }
  return out;
}
// the parts of a gate: [lat from, lat to, height, depth (along the road), colour key]
function toriiParts(p) {
  const L = p.wl - 3, R = p.wr - 3;
  return [[-L - 4, R + 4, TORII.nuki, 4.6, 1], [-L - 10, R + 10, TORII.H - 5, 6.4, 0], [-L - 16, R + 16, TORII.H, 8.2, 2]];
}
// its shadow on the road (soft, short: the moon is high)
function drawToriiShadows(g, gates) {
  g.fillStyle = 'rgba(0,0,0,0.3)'; g.strokeStyle = 'rgba(0,0,0,0.3)'; g.lineCap = 'round';
  const sk = 0.42;
  for (const p of gates) {
    for (const side of [-1, 1]) {
      const d = side * ((side < 0 ? p.wl : p.wr) - 3), bx = p.x + p.nx * d, by = p.y + p.ny * d, h = TORII.H * sk;
      g.lineWidth = TORII.post; g.beginPath(); g.moveTo(bx, by); g.lineTo(bx + SUN_X * h, by + SUN_Y * h); g.stroke();
    }
    for (const [a, b, h, dep, key] of toriiParts(p)) {
      if (key === 0) continue;
      const ox = SUN_X * h * sk, oy = SUN_Y * h * sk, ht = dep / 2;
      g.beginPath();
      g.moveTo(p.x + p.nx * a - p.tx * ht + ox, p.y + p.ny * a - p.ty * ht + oy); g.lineTo(p.x + p.nx * b - p.tx * ht + ox, p.y + p.ny * b - p.ty * ht + oy);
      g.lineTo(p.x + p.nx * b + p.tx * ht + ox, p.y + p.ny * b + p.ty * ht + oy); g.lineTo(p.x + p.nx * a + p.tx * ht + ox, p.y + p.ny * a + p.ty * ht + oy);
      g.closePath(); g.fill();
    }
  }
  g.lineCap = 'butt';
}

// the stretches of these runs that are dirt road
function dirtRuns(runs) {""")

# lamps: none of the tall street lamps in the sakura (the lanterns light it)
rep("""    if (padAt(p.x, p.y, 20) || (p.dirt > 0.3 && b % 3)) continue;   // out on the dirt only every third lamp""",
    """    if (padAt(p.x, p.y, 20) || (p.dirt > 0.3 && b % 3) || p.sk > 0.5) continue;   // out on the dirt only every third lamp; none in the sakura""")

# buildings: in the sakura mostly shrines, and some houses
rep("""  let r = nh(i, 304) * BLD_W, k = 0;
  while (k < BLD_ART.length - 1 && r >= BLD_ART[k].w) { r -= BLD_ART[k].w; k++; }""",
    """  let r = nh(i, 304) * BLD_W, k = 0;
  if (road.pts[i] && road.pts[i].sk > 0.5) { r = nh(i, 304); k = r < 0.5 ? 7 : r < 0.67 ? 0 : r < 0.84 ? 1 : 5; }   // the sakura: shrines, and houses
  else while (k < BLD_ART.length - 1 && r >= BLD_ART[k].w) { r -= BLD_ART[k].w; k++; }""")

# ------------------------------------------------------------------ the bake
rep("""  const pads = padsNear(ch.x0 + CS / 2, ch.y0 + CS / 2, CS + 500);
  world();
  g.fillStyle = pattern(g, IMG.canopy, 0.62); g.fillRect(X0, Y0, E, E);""",
    """  const pads = padsNear(ch.x0 + CS / 2, ch.y0 + CS / 2, CS + 500);
  world();
  const sakM = SAK_TEX ? sakuraMask(X0, Y0, E) : 0;          // how much of this piece is sakura
  if (sakM !== 1) { g.fillStyle = pattern(g, IMG.canopy, 0.62); g.fillRect(X0, Y0, E, E); }
  if (sakM) { yield; drawSakuraGround(g, ch, X0, Y0, E, S, sakM); }""")
rep("""      if (r1 > 0.62) continue;
      const w = side < 0 ? p.wl : p.wr, rock = r3 < 0.12, off = w + (rock ? 4 + r2 * 8 : 16 + r2 * 46), x = p.x + p.nx * side * off, y = p.y + p.ny * side * off;""",
    """      const sak = p.sk > 0.5 && SAKURA;
      if (r1 > (sak ? 0.85 : 0.62)) continue;
      const w = side < 0 ? p.wl : p.wr, rock = r3 < 0.12, off = w + (rock ? 4 + r2 * 8 : 16 + r2 * 46), x = p.x + p.nx * side * off, y = p.y + p.ny * side * off;""")
rep("""      const kind = rock ? ROCKS : r3 < 0.62 ? PINES : r3 < 0.86 ? TREES : BUSHES;
      const size = rock ? 16 + r2 * 14 : kind === BUSHES ? 30 + r1 * 30 : 52 + r1 * 60;
      edge.push({ x, y, img: kind[(nh(i, side + 51) * 4) | 0], size, rot: kind === PINES ? 0 : (nh(i, side + 61) - 0.5) * (rock ? 2 : 0.8) });""",
    """      const kind = rock ? ROCKS : sak ? (r3 < 0.82 ? SAKURA : r3 < 0.93 ? PINES : BUSHES) : r3 < 0.62 ? PINES : r3 < 0.86 ? TREES : BUSHES;
      const size = rock ? 16 + r2 * 14 : kind === BUSHES ? 30 + r1 * 30 : kind === SAKURA ? 62 + r2 * 54 : 52 + r1 * 60;
      edge.push({ x, y, img: kind[(nh(i, side + 51) * kind.length) | 0], size, rot: kind === PINES ? 0 : kind === SAKURA ? nh(i, side + 61) * TAU : (nh(i, side + 61) - 0.5) * (rock ? 2 : 0.8),
        up: kind === SAKURA && nh(i, side + 71) < SAK.up });""")
# petals on the road, after the fallen leaves
rep("""  // guardrails at the walls (the car really stops there): shadow, rail, posts
  world();""", """  // sakura: petals everywhere, drifted up against the edges of the road, thinner out in the lanes
  if (PETAL_PILES) {
    let np = 0;
    for (const [i0, i1] of runs) for (let i = i0 - (i0 % 2); i <= i1; i += 2) {
      if (i < 0 || !(P[i].sk > 0.05)) continue;
      const p = P[i];
      for (let k = 0; k < 5; k++) {
        const j = i * 11 + k;
        if (nh(j, 81) > p.sk) continue;                    // fewer where the stage fades out
        const side = nh(j, 82) < 0.5 ? -1 : 1, w = side < 0 ? p.wl : p.wr, v = nh(j, 83), al = (nh(j, 84) - 0.5) * 16;
        const lat = k < 3 ? side * (p.hw - 12 + v * (w - p.hw + 14)) : (v * 2 - 1) * (p.hw - 8);
        const x = p.x + p.nx * lat + p.tx * al, y = p.y + p.ny * lat + p.ty * al;
        if (x < X0 - 40 || y < Y0 - 40 || x > X0 + E + 40 || y > Y0 + E + 40) continue;
        drawSpriteWorld(g, ch, PETAL_PILES[(nh(j, 85) * PETAL_PILES.length) | 0], x, y, (k < 3 ? 36 : 28) + nh(j, 86) * 14, nh(j, 87) * TAU, k < 3 ? 0.95 : 0.75);
        if (++np % 80 === 0) yield;
      }
    }
  }
  const gates = toriiIn(runs);
  world();
  if (gates.length) drawToriiShadows(g, gates);
  // guardrails at the walls (the car really stops there): shadow, rail, posts
  world();""")
rep("""    const keep = p => !padHalfWidth(p.s), metal = p => keep(p) && !(p.dirt > 0.5), wood = p => keep(p) && p.dirt > 0.5;""",
    """    const keep = p => !padHalfWidth(p.s), metal = p => keep(p) && !(p.dirt > 0.5) && !(p.sk > 0.5), wood = p => keep(p) && p.dirt > 0.5, lacq = p => keep(p) && p.sk > 0.5;""")
rep("""    g.setLineDash([3.2, 14]); g.lineWidth = 5.2; g.strokeStyle = '#4a3424'; g.stroke(); g.setLineDash([]);
  }""", """    g.setLineDash([3.2, 14]); g.lineWidth = 5.2; g.strokeStyle = '#4a3424'; g.stroke(); g.setLineDash([]);
    pathRunsM(g, runs, off, lacq); g.lineWidth = 3.2; g.strokeStyle = '#b8432c'; g.stroke();          // in the sakura: a red lacquered rail
    g.setLineDash([3.4, 16]); g.lineWidth = 5.4; g.strokeStyle = '#3a1d17'; g.stroke(); g.setLineDash([]);
  }""")
rep("""  const [padLamps, vends] = padLights(pads), lamps = lampsIn(runs).concat(padLamps);""",
    """  const [padLamps, vends] = padLights(pads), lamps = lampsIn(runs).concat(padLamps, sakM ? bonboriIn(runs) : []);""")
rep("""  for (const L of lamps) {                      // lamp posts and the arm reaching over the road
    g.lineCap = 'round';""", """  for (const L of lamps) {                      // lamp posts and the arm reaching over the road (a lantern: its little roof)
    if (L.bon) {
      g.fillStyle = 'rgba(0,0,0,0.5)'; g.beginPath(); g.arc(L.px + 2, L.py + 2.6, 5.2, 0, TAU); g.fill();
      g.fillStyle = '#2a1714'; g.beginPath(); g.arc(L.px, L.py, 5, 0, TAU); g.fill();
      g.fillStyle = '#efe2c8'; g.beginPath(); g.arc(L.px, L.py, 3.6, 0, TAU); g.fill();
      continue;
    }
    g.lineCap = 'round';""")
# light map: a pinker night where it's sakura; the lantern light; trees lit from below
rep("""  { const [mx, my, mw] = moonMap(X0, Y0, E); lg.drawImage(MOONC, mx, my, mw, mw); }
  yield;
  lg.globalCompositeOperation = 'lighter';
  for (const L of lamps) {
    const gr = lg.createRadialGradient(L.lx, L.ly, 0, L.lx, L.ly, L.r);
    gr.addColorStop(0, NIGHT.lampCol + 0.95 * L.k + ')'); gr.addColorStop(0.35, NIGHT.lampCol + 0.55 * L.k + ')'); gr.addColorStop(0.7, NIGHT.lampCol + 0.16 * L.k + ')'); gr.addColorStop(1, NIGHT.lampCol + '0)');
    lg.fillStyle = gr; lg.fillRect(L.lx - L.r, L.ly - L.r, L.r * 2, L.r * 2);
  }""", """  { const [mx, my, mw] = moonMap(X0, Y0, E); lg.drawImage(MOONC, mx, my, mw, mw); }
  yield;
  lg.globalCompositeOperation = 'lighter';
  if (sakM === 1) { lg.fillStyle = 'rgb(' + SAK.tint + ')'; lg.fillRect(X0, Y0, E, E); }
  else if (sakM === 2) { const [mx, my, mw] = SAKM.geo; lg.drawImage(SAKT, mx, my, mw, mw); }
  for (const L of lamps) {
    const col = L.col || NIGHT.lampCol, gr = lg.createRadialGradient(L.lx, L.ly, 0, L.lx, L.ly, L.r);
    gr.addColorStop(0, col + 0.95 * L.k + ')'); gr.addColorStop(0.35, col + 0.55 * L.k + ')'); gr.addColorStop(0.7, col + 0.16 * L.k + ')'); gr.addColorStop(1, col + '0)');
    lg.fillStyle = gr; lg.fillRect(L.lx - L.r, L.ly - L.r, L.r * 2, L.r * 2);
  }
  const uplit = edge.filter(t => t.up);
  for (const t of uplit) {
    const r = t.size * 0.62, gr = lg.createRadialGradient(t.x, t.y, 0, t.x, t.y, r);
    gr.addColorStop(0, 'rgba(255,226,240,0.62)'); gr.addColorStop(0.6, 'rgba(255,214,232,0.3)'); gr.addColorStop(1, 'rgba(255,205,228,0)');
    lg.fillStyle = gr; lg.fillRect(t.x - r, t.y - r, r * 2, r * 2);
  }""")
# things that shine by themselves: no reflectors on the lacquered rail; the lanterns glow; the lit trees bloom a little
rep("""    pathRunsM(g, runs, p => side * ((side < 0 ? p.wl : p.wr) - 3), p => !padHalfWidth(p.s));""",
    """    pathRunsM(g, runs, p => side * ((side < 0 ? p.wl : p.wr) - 3), p => !padHalfWidth(p.s) && !(p.sk > 0.5));""")
rep("""  for (const L of lamps) {
    g.globalAlpha = 0.85; g.drawImage(GLOW, L.lx - 13, L.ly - 13, 26, 26);
    g.globalAlpha = 1; g.fillStyle = '#fff3d6'; g.beginPath(); g.arc(L.lx, L.ly, 2.6, 0, TAU); g.fill();
  }""", """  for (const t of uplit) { const r = t.size * 0.6; g.globalAlpha = 0.2; g.drawImage(PINK_GLOW, t.x - r, t.y - r, r * 2, r * 2); }
  for (const L of lamps) {
    if (L.bon) {
      g.globalAlpha = 0.8; g.drawImage(GLOW, L.lx - 15, L.ly - 15, 30, 30);
      g.globalAlpha = 0.95; g.fillStyle = '#ffe9c6'; g.beginPath(); g.arc(L.lx, L.ly, 3.2, 0, TAU); g.fill();
      continue;
    }
    g.globalAlpha = 0.85; g.drawImage(GLOW, L.lx - 13, L.ly - 13, 26, 26);
    g.globalAlpha = 1; g.fillStyle = '#fff3d6'; g.beginPath(); g.arc(L.lx, L.ly, 2.6, 0, TAU); g.fill();
  }""")

# ------------------------------------------------------------------ overhead: the gates, and petals in the air
rep("""// ---------------------------------------------------------------- particles
const flying = [];     // leaves in the air""", r"""// ---------------------------------------------------------------- sakura petals in the air
// air: drifting down out of the trees on the wind; kick: thrown up and swirled about by your tyres
const PET = { air: [], kick: [], f: 0, wx: 26, wy: 12, n: 80, cap: 120 };
function spawnAirPetal(q, init) {
  const [x0, y0, x1, y1] = visibleRange(init ? 0 : 160), [a0, b0, a1, b1] = visibleRange(-10);
  for (let k = 0; k < 8; k++) {           // somewhere out of sight (at the start: anywhere), so it drifts in
    q.x = x0 + rand() * (x1 - x0); q.y = y0 + rand() * (y1 - y0);
    if (init || q.x < a0 || q.x > a1 || q.y < b0 || q.y > b1) break;
  }
  q.z = 40 + rand() * 260; q.vx = PET.wx; q.vy = PET.wy; q.vz = -(14 + rand() * 14); q.w = 0;
  q.r = rand() * TAU; q.vr = (rand() - 0.5) * 5; q.f = rand() * TAU; q.vf = 3 + rand() * 4; q.s = 4 + rand() * 2.4;
  q.c = (rand() * PETALS.length) | 0; q.t = 0; q.land = 0;
  return q;
}
function stepPetal(q, dt, term) {
  if (q.land) { q.land += dt; return; }
  q.t += dt;
  q.vz = Math.max(-term, q.vz - 130 * dt);
  const kd = 1 - Math.exp(-1.7 * dt); q.vx += (PET.wx - q.vx) * kd; q.vy += (PET.wy - q.vy) * kd;
  if (q.w) { const c = Math.cos(q.w * dt), sn = Math.sin(q.w * dt), vx = q.vx; q.vx = vx * c - q.vy * sn; q.vy = vx * sn + q.vy * c; q.w *= Math.exp(-0.9 * dt); }
  q.x += q.vx * dt; q.y += q.vy * dt; q.z += q.vz * dt; q.r += q.vr * dt; q.f += q.vf * dt;
  if (q.z <= 0) { q.z = 0; q.land = 1e-6; }
}
function updatePetals(dt) {
  if (!PETALS) return;
  const p = road.pts[car.hint], want = p && p.sk > 0 ? p.sk : 0;
  PET.f += (want - PET.f) * (1 - Math.exp(-dt / 1.2));
  PET.wx = 26 + Math.sin(T * 0.23) * 10; PET.wy = 12 + Math.cos(T * 0.31) * 8;
  const n = TIER ? 0 : Math.round(PET.n * PET.f);
  while (PET.air.length < n) PET.air.push(spawnAirPetal({}, PET.air.length < n * 0.8 && PET.f > 0.95));
  if (PET.air.length > n) PET.air.length = n;
  const [x0, y0, x1, y1] = visibleRange(200);
  for (const q of PET.air) {
    stepPetal(q, dt, 26);
    if (q.land > 1.4 || q.x < x0 || q.x > x1 || q.y < y0 || q.y > y1) spawnAirPetal(q, false);
  }
  for (let i = PET.kick.length - 1; i >= 0; i--) { const q = PET.kick[i]; stepPetal(q, dt, 34); if (q.land > 1.6) PET.kick.splice(i, 1); }
  // your tyres throw them up: lots in a drift, a few in the wake at speed
  if (!(p && p.sk > 0.3) || !car.onAsphalt || car.orbit) return;
  const drift = car.speed > 90 && Math.abs(car.slip) > 0.18, rate = drift ? 26 + 50 * Math.min(1, car.charge + 0.3) : car.speed > 170 ? 7 : 0;
  PET.acc = (PET.acc || 0) + rate * dt * p.sk;
  const W = wheels();
  while (PET.acc >= 1) {
    PET.acc -= 1;
    if (PET.kick.length >= PET.cap) PET.kick.shift();
    const k = rand() < 0.5 ? 0 : 2, a = rand() * TAU, sp = 30 + rand() * 90;
    PET.kick.push({ x: W[k] + (rand() - 0.5) * 8, y: W[k + 1] + (rand() - 0.5) * 8, z: 1, vx: -car.vx * 0.12 + Math.cos(a) * sp, vy: -car.vy * 0.12 + Math.sin(a) * sp,
      vz: 50 + rand() * (drift ? 120 : 50), w: (rand() < 0.5 ? -1 : 1) * (1.5 + rand() * 3.5), r: rand() * TAU, vr: (rand() - 0.5) * 9, f: rand() * TAU, vf: 4 + rand() * 6,
      s: 3.6 + rand() * 2.2, c: (rand() * PETALS.length) | 0, t: 0, land: 0 });
  }
}
// perspective for things up in the air (stronger than the map's own, so the height shows)
const kAir = h => LZ * TORII.cam / (TORII.cam - Math.min(h, 520));
function drawPetalList(list) {
  for (const q of list) {
    const k = kAir(q.z), sx = LCX + (q.x - LCAMX) * k, sy = LCY + (q.y - LCAMY) * k, sz = q.s * k;
    if (sx < -sz || sy < -sz || sx > SW + sz || sy > SH + sz) continue;
    const L = lampLight(q.x, q.y), set = L > 0.45 ? PETALS.lit : L > 0.15 ? PETALS.mid : PETALS.dark;
    const fade = q.land ? Math.max(0, 1 - q.land / 1.3) : Math.min(1, q.t * 3), flip = 0.25 + 0.75 * Math.abs(Math.cos(q.f));
    const c = Math.cos(q.r), sn = Math.sin(q.r);
    ctx.globalAlpha = 0.92 * fade;
    ctx.setTransform(c * flip, sn * flip, -sn, c, sx, sy);
    ctx.drawImage(set[q.c], -sz / 2, -sz / 2, sz, sz);
  }
  ctx.globalAlpha = 1;
}
// the gates overhead: posts standing up off the road, then the tie beam, the red beam under the top, the black top,
// each at its own height, so they lean away from the middle of the screen like real things you look down on
function drawTorii() {
  if (!PETALS) return;
  const [x0, y0, x1, y1] = visibleRange(260), gates = [];
  for (const [i0, i1] of roadRuns(x0, y0, x1, y1)) for (let i = i0; i <= i1; i++) {
    const j = i % TORII.block;
    if (j < TORII.from || j > TORII.to) continue;
    const p = toriiAt(i);
    if (p) gates.push(p);
  }
  if (!gates.length) return;
  gates.sort((a, b) => Math.hypot(b.x - cam.x, b.y - cam.y) - Math.hypot(a.x - cam.x, a.y - cam.y));   // the far ones first
  const k0 = LZ, sc = (x, y, h) => { const k = kAir(h); return [LCX + (x - LCAMX) * k, LCY + (y - LCAMY) * k, k]; };
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.lineCap = 'round';
  for (const p of gates) {
    const L = clamp(lampLight(p.x, p.y) * 1.3, 0, 1), mix = (a, b) => 'rgb(' + Math.round(lerp(a[0], b[0], L)) + ',' + Math.round(lerp(a[1], b[1], L)) + ',' + Math.round(lerp(a[2], b[2], L)) + ')';
    const red = mix([112, 30, 30], [214, 64, 38]), redD = mix([84, 22, 24], [168, 44, 28]), blk = mix([22, 18, 22], [44, 30, 30]), hi = mix([58, 48, 58], [120, 80, 66]);
    for (const side of [-1, 1]) {            // the posts, black at the foot
      const d = side * ((side < 0 ? p.wl : p.wr) - 3), bx = p.x + p.nx * d, by = p.y + p.ny * d;
      const [ax, ay, ka] = sc(bx, by, 0), [tx, ty] = sc(bx, by, TORII.H - 4), [mx, my] = sc(bx, by, 7);
      ctx.lineWidth = TORII.post * ka; ctx.strokeStyle = red; ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(tx, ty); ctx.stroke();
      ctx.strokeStyle = blk; ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(mx, my); ctx.stroke();
    }
    for (const [a, b, h, dep, key] of toriiParts(p)) {
      const ht = dep / 2, q = [[a, -ht], [b, -ht], [b, ht], [a, ht]].map(([u, v]) => sc(p.x + p.nx * u + p.tx * v, p.y + p.ny * u + p.ty * v, h));
      ctx.beginPath(); ctx.moveTo(q[0][0], q[0][1]); for (let m = 1; m < 4; m++) ctx.lineTo(q[m][0], q[m][1]); ctx.closePath();
      ctx.fillStyle = key === 2 ? blk : key === 1 ? redD : red; ctx.fill();
      if (key === 2) {                         // the top beam: a sheen along it, and its tips swept up
        const [sx0, sy0] = sc(p.x + p.nx * (a + 3), p.y + p.ny * (a + 3), h + 1), [sx1, sy1] = sc(p.x + p.nx * (b - 3), p.y + p.ny * (b - 3), h + 1);
        ctx.lineWidth = 1.6 * k0; ctx.strokeStyle = hi; ctx.beginPath(); ctx.moveTo(sx0, sy0); ctx.lineTo(sx1, sy1); ctx.stroke();
        for (const [u, sg] of [[a, -1], [b, 1]]) {
          const [ex, ey] = sc(p.x + p.nx * (u + sg * 3), p.y + p.ny * (u + sg * 3), h + 6);
          const [fx, fy] = sc(p.x + p.nx * (u - sg * 6) - p.tx * ht, p.y + p.ny * (u - sg * 6) - p.ty * ht, h);
          const [gx2, gy2] = sc(p.x + p.nx * (u - sg * 6) + p.tx * ht, p.y + p.ny * (u - sg * 6) + p.ty * ht, h);
          ctx.fillStyle = blk; ctx.beginPath(); ctx.moveTo(fx, fy); ctx.lineTo(ex, ey); ctx.lineTo(gx2, gy2); ctx.closePath(); ctx.fill();
        }
      }
    }
  }
  ctx.lineCap = 'butt';
}

// ---------------------------------------------------------------- particles
const flying = [];     // leaves in the air""")

# frame: update and draw
rep("""  scoreUpdate(dt); exhaustPops(dt); trailUpdate(); kickLeaves(dt);
}""", """  scoreUpdate(dt); exhaustPops(dt); trailUpdate(); kickLeaves(dt); updatePetals(dt);
}""")
rep("""    drawKick(k0);
    drawSparks(k0);
  }
  P_('live');""", """    drawKick(k0);
    drawSparks(k0);
  }
  if (PETALS) { drawPetalList(PET.kick); drawTorii(); drawPetalList(PET.air); }
  P_('live');""")

open(p, 'w').write(s)
print('patched', p)
