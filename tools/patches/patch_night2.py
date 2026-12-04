#!/usr/bin/env python3
# Night touge, second pass: moonlit patches in the forest, lit parking lots with vending machines,
# the car lit by the lamps it passes (moonlit blue in the dark, warm under a lamp), longer headlight beams,
# and the leftovers of the old map and the speed test taken out.
import sys
P = sys.argv[1]
s = open(P).read()

def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt:
        sys.exit(f"expected {cnt}, found {n}: {old[:90]!r}")
    s = s.replace(old, new)

# ---------------------------------------------------------------- moonlight, lot lamps, vending machines
rep("""function* bakeNightJob(ch) {""", r"""// moonlight: big soft patches where the moon gets through the clouds; value noise in world space, so chunk edges line up
function vnoise(x, y, sc, k) {
  const fx = x / sc, fy = y / sc, ix = Math.floor(fx), iy = Math.floor(fy), u = fx - ix, v = fy - iy;
  const su = u * u * (3 - 2 * u), sv = v * v * (3 - 2 * v);
  const h = (i, j) => nh(i * 7919 + j * 104729, k);
  const a = h(ix, iy), b = h(ix + 1, iy), c = h(ix, iy + 1), d = h(ix + 1, iy + 1);
  return a + (b - a) * su + (c - a) * sv + (a - b - c + d) * su * sv;
}
const MOONC = document.createElement('canvas'), MOON_G = 64;
function moonMap(X0, Y0, E) {
  const gx0 = Math.floor(X0 / MOON_G) - 1, gy0 = Math.floor(Y0 / MOON_G) - 1, n = Math.ceil(E / MOON_G) + 4;
  MOONC.width = n; MOONC.height = n;
  const c = MOONC.getContext('2d'), id = c.createImageData(n, n), d = id.data;
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const wx = (gx0 + i) * MOON_G, wy = (gy0 + j) * MOON_G;
    let m = 0.62 * vnoise(wx, wy, 560, 1) + 0.38 * vnoise(wx, wy, 210, 2);
    m = m * m * (3 - 2 * m);
    const o = (j * n + i) * 4;
    d[o] = 28 + 58 * m; d[o + 1] = 34 + 66 * m; d[o + 2] = 54 + 92 * m; d[o + 3] = 255;
  }
  c.putImageData(id, 0, 0);
  return [gx0 * MOON_G - MOON_G / 2, gy0 * MOON_G - MOON_G / 2, n * MOON_G];   // each pixel's centre on its grid point
}
// parking lots: four lamps along the long sides, and a pair of glowing vending machines at one edge
function padLights(pads) {
  const L = [], V = [];
  for (const pd of pads) {
    for (const a of [-1, 1]) for (const sd of [-1, 1]) {
      const al = a * 118, bx = pd.x + pd.tx * al, by = pd.y + pd.ty * al;
      L.push({ px: bx + pd.nx * sd * (pd.hw + 8), py: by + pd.ny * sd * (pd.hw + 8), lx: bx + pd.nx * sd * (pd.hw - 20), ly: by + pd.ny * sd * (pd.hw - 20), r: 235 });
    }
    const sd = nh(Math.round(pd.s), 5) < 0.5 ? -1 : 1, off = pd.hw + 11;
    for (const k of [0, 1]) {
      const al = -10 + k * 19;
      V.push({ x: pd.x + pd.tx * al + pd.nx * sd * off, y: pd.y + pd.ty * al + pd.ny * sd * off, ax: pd.tx, ay: pd.ty, fx: -pd.nx * sd, fy: -pd.ny * sd, k });
    }
  }
  return [L, V];
}
function vendBox(g, v, inset) {        // the machine seen from above: 17 wide, 10 deep, front towards the lot
  const hw = 8.5 - inset, hd = 5 - inset;
  g.beginPath();
  g.moveTo(v.x - v.ax * hw - v.fx * hd, v.y - v.ay * hw - v.fy * hd);
  g.lineTo(v.x + v.ax * hw - v.fx * hd, v.y + v.ay * hw - v.fy * hd);
  g.lineTo(v.x + v.ax * hw + v.fx * hd, v.y + v.ay * hw + v.fy * hd);
  g.lineTo(v.x - v.ax * hw + v.fx * hd, v.y - v.ay * hw + v.fy * hd);
  g.closePath();
}
function* bakeNightJob(ch) {""")

# lamp posts for the lots too, and the vending machines' bodies (before the lighting, so they get lit)
rep("""  const lamps = lampsIn(runs);
  for (const L of lamps) {                      // lamp posts and the arm reaching over the road""",
    """  const [padLamps, vends] = padLights(pads), lamps = lampsIn(runs).concat(padLamps);
  for (const v of vends) {
    vendBox(g, v, -1.5); g.fillStyle = 'rgba(0,0,0,0.55)'; g.fill();
    vendBox(g, v, 0); g.fillStyle = v.k ? '#c8312b' : '#e9edf2'; g.fill();
    vendBox(g, v, 2.2); g.fillStyle = v.k ? '#a3241f' : '#c9d1db'; g.fill();
  }
  for (const L of lamps) {                      // lamp posts and the arm reaching over the road""")

# the lighting: moonlit patches instead of one flat blue, then the lamps, then the machines' cold glow
rep("""  lg.setTransform(1, 0, 0, 1, 0, 0); lg.fillStyle = NIGHT.ambient; lg.fillRect(0, 0, S, S);
  worldXf(lg, ch); lg.globalCompositeOperation = 'lighter';""", """  lg.setTransform(1, 0, 0, 1, 0, 0); lg.fillStyle = NIGHT.ambient; lg.fillRect(0, 0, S, S);
  worldXf(lg, ch); lg.imageSmoothingEnabled = true;
  { const [mx, my, mw] = moonMap(X0, Y0, E); lg.drawImage(MOONC, mx, my, mw, mw); }
  lg.globalCompositeOperation = 'lighter';""")
rep("""    lg.fillStyle = gr; lg.fillRect(L.lx - L.r, L.ly - L.r, L.r * 2, L.r * 2);
  }
  lg.globalCompositeOperation = 'source-over';""", """    lg.fillStyle = gr; lg.fillRect(L.lx - L.r, L.ly - L.r, L.r * 2, L.r * 2);
  }
  for (const v of vends) {
    const cx = v.x + v.fx * 24, cy = v.y + v.fy * 24, r = 90, gr = lg.createRadialGradient(cx, cy, 0, cx, cy, r);
    gr.addColorStop(0, 'rgba(150,215,255,0.75)'); gr.addColorStop(0.45, 'rgba(130,200,255,0.3)'); gr.addColorStop(1, 'rgba(120,190,255,0)');
    lg.fillStyle = gr; lg.fillRect(cx - r, cy - r, r * 2, r * 2);
  }
  lg.globalCompositeOperation = 'source-over';""")
# glowing fronts of the machines
rep("""  for (const L of lamps) {
    g.globalAlpha = 0.85; g.drawImage(GLOW, L.lx - 13, L.ly - 13, 26, 26);""", """  for (const v of vends) {
    g.lineCap = 'round'; g.lineWidth = 2.6; g.strokeStyle = 'rgba(225,248,255,0.95)';
    g.beginPath(); g.moveTo(v.x + v.fx * 5 - v.ax * 7, v.y + v.fy * 5 - v.ay * 7); g.lineTo(v.x + v.fx * 5 + v.ax * 7, v.y + v.fy * 5 + v.ay * 7); g.stroke();
    g.lineWidth = 7; g.strokeStyle = 'rgba(150,215,255,0.22)'; g.stroke();
  }
  g.lineCap = 'butt';
  for (const L of lamps) {
    g.globalAlpha = 0.85; g.drawImage(GLOW, L.lx - 13, L.ly - 13, 26, 26);""")
rep("""  ch.comp = comp; ch.cg = g; ch.fg = g; ch.topDone = true;""", """  ch.comp = comp; ch.cg = g; ch.fg = g; ch.topDone = true; ch.lamps = lamps;""")

# ---------------------------------------------------------------- the car in the dark: moonlit, warm under the lamps
rep("""    return { mips, sh, w: CAR_L * src.width / src.height, kx: sh.width / s64.width, ky: sh.height / s64.height };""",
    """    const tint = (q, col) => { const c = mk(q.width, q.height), g = c.getContext('2d'); g.drawImage(q, 0, 0); g.globalCompositeOperation = 'multiply'; g.fillStyle = col; g.fillRect(0, 0, c.width, c.height); g.globalCompositeOperation = 'destination-in'; g.drawImage(q, 0, 0); return c; };
    return { mips, dark: mips.map(q => tint(q, '#8c96bc')), lit: mips.map(q => tint(q, '#fff1de')), sh, w: CAR_L * src.width / src.height, kx: sh.width / s64.width, ky: sh.height / s64.height };""")
rep("""function drawCar(k0) {""", """// how much street-lamp light falls on a point (the same falloff the map was lit with)
function lampLight(x, y) {
  const ch = getChunk(Math.floor(x / CS), Math.floor(y / CS), false);
  if (!ch || !ch.lamps) return 0;
  let I = 0;
  for (const L of ch.lamps) {
    const dx = x - L.lx, dy = y - L.ly, d2 = dx * dx + dy * dy;
    if (d2 >= L.r * L.r) continue;
    const t = Math.sqrt(d2) / L.r;
    I += t < 0.35 ? 0.95 - t / 0.35 * 0.4 : t < 0.7 ? 0.55 - (t - 0.35) / 0.35 * 0.39 : 0.16 * (1 - t) / 0.3;
  }
  return Math.min(1, I);
}
function drawCar(k0) {""")
rep("""  const sl = CAR_H * SHADOW_K * 0.9;""", """  const sl = CAR_H * SHADOW_K * 0.35;          // night: the shadow sits under the car""")
rep("""  at(car.x, car.y); ctx.globalAlpha = 0.5;
  ctx.drawImage(BEAM, -46, -L / 2 - 150, 92, 168);""", """  at(car.x, car.y); ctx.globalAlpha = 0.6;
  ctx.drawImage(BEAM, -58, -L / 2 - 200, 116, 222);""")
rep("""  let m = C.mips[0];
  for (const q of C.mips) if (q.height >= px) m = q;
  ctx.drawImage(m, -Wd / 2, -L / 2, Wd, L);""", """  let mi = 0;
  for (let i = 0; i < C.mips.length; i++) if (C.mips[i].height >= px) mi = i;
  ctx.drawImage(C.dark[mi], -Wd / 2, -L / 2, Wd, L);
  const lit = lampLight(car.x, car.y);
  if (lit > 0.02) { ctx.globalAlpha = lit; ctx.drawImage(C.lit[mi], -Wd / 2, -L / 2, Wd, L); ctx.globalAlpha = 1; }""")

# ---------------------------------------------------------------- leftovers out
rep("""  drawFloorShadows();
""", "")
rep("""  if (DIAG.skipWorld) { k0 = layerK(0); ctx.fillStyle = '#26352a'; ctx.fillRect(0, 0, SW, SH); } else k0 = drawWorld();""",
    """  k0 = drawWorld();""")
a = s.index("// ---------------------------------------------------------------- speed test (temporary)")
b = s.index("function render(prof) {")
s = s[:a] + s[b:]
rep("""  ZOOM = RES * QUALITY;
  buildOverlay();""", """  ZOOM = RES * QUALITY;""")
rep("""  if (!full) { ctx.fillStyle = '#26352a'; ctx.fillRect(0, 0, SW, SH); }""", """  if (!full) { ctx.fillStyle = '#0b1210'; ctx.fillRect(0, 0, SW, SH); }""")
rep("""    if (!FAILED) { ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = '#1f2d23'; ctx.fillRect(0, 0, SW, SH); }""",
    """    if (!FAILED) { ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = '#0b1210'; ctx.fillRect(0, 0, SW, SH); }""")

open(P, 'w').write(s)
print('ok', len(s))
