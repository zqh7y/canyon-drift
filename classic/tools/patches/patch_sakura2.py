# sakura tweaks: gates only on the straights, a little further apart, lanterns at the gates; softer tree light; pinker petals
import sys
p = sys.argv[1]; s = open(p).read()
def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count: sys.exit(f'pattern found {n}x (want {count}): {old[:90]!r}')
    s = s.replace(old, new)
rep("const TORII = { block: 64, tunnelP: 0.32, singleP: 0.5, from: 10, to: 54, gap: 3, H: 64, nuki: 46, post: 7, cam: 1100 };",
    "const TORII = { block: 64, tunnelP: 0.32, singleP: 0.55, from: 12, to: 52, gap: 4, H: 64, nuki: 46, post: 7.5, cam: 1500, kMax: 0.0018 };")
rep("  if (i < 3 || i >= road.fin || !(p.sk > 0.97) || p.k > 0.0045) return null;",
    "  if (i < 3 || i >= road.fin || !(p.sk > 0.97) || p.k > TORII.kMax) return null;")
# beams: a little past the posts, not far out over the trees
rep("""  const L = p.wl - 3, R = p.wr - 3;
  return [[-L - 4, R + 4, TORII.nuki, 4.6, 1], [-L - 10, R + 10, TORII.H - 5, 6.4, 0], [-L - 16, R + 16, TORII.H, 8.2, 2]];""",
    """  const L = p.wl - 3, R = p.wr - 3;
  return [[-L - 2, R + 2, TORII.nuki, 4.4, 1], [-L - 7, R + 7, TORII.H - 5, 6.2, 0], [-L - 12, R + 12, TORII.H, 8, 2]];""")
# lanterns at the gates: both posts of a single gate, every other gate of a tunnel (sides taking turns)
rep("""function toriiIn(runs) {""", """function toriiLights(gates) {
  const out = [];
  for (const p of gates) {
    const j = road.pts.indexOf(p) % TORII.block, single = j === 32 && nh(Math.floor(road.pts.indexOf(p) / TORII.block), 521) >= TORII.tunnelP;
    for (const side of [-1, 1]) {
      if (!single && ((j - TORII.from) / TORII.gap + (side > 0 ? 1 : 0)) % 2) continue;
      const d = side * ((side < 0 ? p.wl : p.wr) + 7), x = p.x + p.nx * d - p.tx * 12, y = p.y + p.ny * d - p.ty * 12;
      out.push({ px: x, py: y, lx: x, ly: y, r: 110, k: 0.72, col: SAK.col, bon: true });
    }
  }
  return out;
}
function toriiIn(runs) {""")
rep("""  const [padLamps, vends] = padLights(pads), lamps = lampsIn(runs).concat(padLamps, sakM ? bonboriIn(runs) : []);""",
    """  const [padLamps, vends] = padLights(pads), lamps = lampsIn(runs).concat(padLamps, sakM ? bonboriIn(runs) : [], toriiLights(gates));""")
# the trees lit from below: softer, fewer
rep("const SAK = { tile: 640, tint: [16, 6, 12], gap: 110, r: 125, k: 0.62, col: 'rgba(255,204,158,', up: 0.34 };",
    "const SAK = { tile: 640, tint: [16, 6, 12], gap: 110, r: 125, k: 0.55, col: 'rgba(255,204,158,', up: 0.26 };")
rep("""    gr.addColorStop(0, 'rgba(255,226,240,0.62)'); gr.addColorStop(0.6, 'rgba(255,214,232,0.3)'); gr.addColorStop(1, 'rgba(255,205,228,0)');""",
    """    gr.addColorStop(0, 'rgba(255,220,238,0.44)'); gr.addColorStop(0.6, 'rgba(255,208,230,0.2)'); gr.addColorStop(1, 'rgba(255,200,226,0)');""")
rep("""  for (const t of uplit) { const r = t.size * 0.6; g.globalAlpha = 0.2; g.drawImage(PINK_GLOW, t.x - r, t.y - r, r * 2, r * 2); }""",
    """  for (const t of uplit) { const r = t.size * 0.6; g.globalAlpha = 0.12; g.drawImage(PINK_GLOW, t.x - r, t.y - r, r * 2, r * 2); }""")
# petals on the ground: pinker, a bit bigger, fewer to a pile
rep("""  PETAL_PILES = [];
  for (let k = 0; k < 5; k++) {
    const N = 96, c = mk(N, N), g = c.getContext('2d'), rnd = mulberry32(911 + k * 7), n = 12 + k * 6;
    for (let j = 0; j < n; j++) {
      const a = rnd() * TAU, rr = Math.sqrt(rnd()) * N * 0.4, x = N / 2 + Math.cos(a) * rr, y = N / 2 + Math.sin(a) * rr, sz = 7 + rnd() * 5, ro = rnd() * TAU;
      g.setTransform(Math.cos(ro), Math.sin(ro), -Math.sin(ro), Math.cos(ro), x, y);
      g.globalAlpha = 0.7 + rnd() * 0.3; g.drawImage(PETALS[(rnd() * PETALS.length) | 0], -sz / 2, -sz / 2, sz, sz);
    }
    PETAL_PILES.push(c);
  }""", """  const ground = tintAll('#f2b3cc');                  // on the ground: a deeper pink
  PETAL_PILES = [];
  for (let k = 0; k < 5; k++) {
    const N = 96, c = mk(N, N), g = c.getContext('2d'), rnd = mulberry32(911 + k * 7), n = 9 + k * 5;
    for (let j = 0; j < n; j++) {
      const a = rnd() * TAU, rr = Math.sqrt(rnd()) * N * 0.4, x = N / 2 + Math.cos(a) * rr, y = N / 2 + Math.sin(a) * rr, sz = 9 + rnd() * 6, ro = rnd() * TAU;
      g.setTransform(Math.cos(ro), Math.sin(ro), -Math.sin(ro), Math.cos(ro), x, y);
      g.globalAlpha = 0.75 + rnd() * 0.25; g.drawImage((rnd() < 0.7 ? ground : PETALS)[(rnd() * PETALS.length) | 0], -sz / 2, -sz / 2, sz, sz);
    }
    PETAL_PILES.push(c);
  }""")
open(p, 'w').write(s); print('ok')
