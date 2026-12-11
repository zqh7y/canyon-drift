#!/usr/bin/env python3
# Night touge, third pass: calmer parking-lot lighting (darker concrete, weaker lot lamps), stronger vending-machine
# glow, and smoke that takes the light where it was made: warm under a lamp, dim moonlit grey in the dark.
import sys
P = sys.argv[1]
s = open(P).read()
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt: sys.exit(f"expected {cnt}, found {n}: {old[:90]!r}")
    s = s.replace(old, new)
rep("""    out.push({ px: p.x + p.nx * side * (w + 4), py: p.y + p.ny * side * (w + 4), lx: p.x + p.nx * side * (w - 22), ly: p.y + p.ny * side * (w - 22), r: NIGHT.lampR * (0.9 + nh(b, 3) * 0.25) });""",
    """    out.push({ px: p.x + p.nx * side * (w + 4), py: p.y + p.ny * side * (w + 4), lx: p.x + p.nx * side * (w - 22), ly: p.y + p.ny * side * (w - 22), r: NIGHT.lampR * (0.9 + nh(b, 3) * 0.25), k: 1 });""")
rep("""      L.push({ px: bx + pd.nx * sd * (pd.hw + 8), py: by + pd.ny * sd * (pd.hw + 8), lx: bx + pd.nx * sd * (pd.hw - 20), ly: by + pd.ny * sd * (pd.hw - 20), r: 235 });""",
    """      L.push({ px: bx + pd.nx * sd * (pd.hw + 8), py: by + pd.ny * sd * (pd.hw + 8), lx: bx + pd.nx * sd * (pd.hw - 20), ly: by + pd.ny * sd * (pd.hw - 20), r: 200, k: 0.62 });""")
rep("""    gr.addColorStop(0, NIGHT.lampCol + '0.95)'); gr.addColorStop(0.35, NIGHT.lampCol + '0.55)'); gr.addColorStop(0.7, NIGHT.lampCol + '0.16)'); gr.addColorStop(1, NIGHT.lampCol + '0)');""",
    """    gr.addColorStop(0, NIGHT.lampCol + 0.95 * L.k + ')'); gr.addColorStop(0.35, NIGHT.lampCol + 0.55 * L.k + ')'); gr.addColorStop(0.7, NIGHT.lampCol + 0.16 * L.k + ')'); gr.addColorStop(1, NIGHT.lampCol + '0)');""")
rep("""    I += t < 0.35 ? 0.95 - t / 0.35 * 0.4 : t < 0.7 ? 0.55 - (t - 0.35) / 0.35 * 0.39 : 0.16 * (1 - t) / 0.3;""",
    """    I += L.k * (t < 0.35 ? 0.95 - t / 0.35 * 0.4 : t < 0.7 ? 0.55 - (t - 0.35) / 0.35 * 0.39 : 0.16 * (1 - t) / 0.3);""")
rep("""  for (const pd of pads) { stadium(g, pd, 0); g.fillStyle = pattern(g, IMG.concrete, 0.6); g.fill(); }""",
    """  for (const pd of pads) { stadium(g, pd, 0); g.fillStyle = pattern(g, IMG.concrete, 0.6); g.fill(); g.fillStyle = 'rgba(18,18,22,0.34)'; g.fill(); }""")
rep("""    const cx = v.x + v.fx * 24, cy = v.y + v.fy * 24, r = 90, gr = lg.createRadialGradient(cx, cy, 0, cx, cy, r);
    gr.addColorStop(0, 'rgba(150,215,255,0.75)');""", """    const cx = v.x + v.fx * 26, cy = v.y + v.fy * 26, r = 110, gr = lg.createRadialGradient(cx, cy, 0, cx, cy, r);
    gr.addColorStop(0, 'rgba(150,215,255,0.9)');""")
# smoke lit by where it was made
rep("""  SMOKE_WARM = radial(64,""", """  SMOKE_NIGHT = radial(64, [[0, 'rgba(206,215,238,1)'], [0.45, 'rgba(196,206,232,0.55)'], [1, 'rgba(188,200,228,0)']]);
  SMOKE_WARM = radial(64,""")
rep("""let PINES, TREES, BUSHES, ROCKS, LEAVES, CARS, SMOKE, SMOKE_WARM,""", """let SMOKE_NIGHT;
let PINES, TREES, BUSHES, ROCKS, LEAVES, CARS, SMOKE, SMOKE_WARM,""")
rep("""    a: 0.2 + c * 0.2, warm: c > 0.65 && rand() < (c - 0.6) * 1.6 });""", """    a: 0.2 + c * 0.2, warm: c > 0.65 && rand() < (c - 0.6) * 1.6, lit: lampLight(x, y) });""")
rep("""    ctx.globalAlpha = a;
    ctx.drawImage(q.warm ? SMOKE_WARM : sprite, q.x - q.r, q.y - q.r, q.r * 2, q.r * 2);""", """    if (q.lit !== undefined) {         // smoke: warm where a lamp lights it, dim moonlit grey in the dark
      ctx.globalAlpha = a * (0.6 + 0.4 * q.lit);
      ctx.drawImage(q.warm || q.lit > 0.42 ? SMOKE_WARM : SMOKE_NIGHT, q.x - q.r, q.y - q.r, q.r * 2, q.r * 2);
      continue;
    }
    ctx.globalAlpha = a;
    ctx.drawImage(q.warm ? SMOKE_WARM : sprite, q.x - q.r, q.y - q.r, q.r * 2, q.r * 2);""")
open(P, 'w').write(s); print('ok', len(s))
