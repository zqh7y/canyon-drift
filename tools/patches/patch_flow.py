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

sub("const CRUISE = 360;", "const CRUISE = 390;")
sub("  rpush(); rStraight(START_BACK + 560);", "  rpush(); rStraight(START_BACK + 320);")

# ---------------- flowing touge generator
replace_func('rFeature', r'''
const MAXA = 1.32;                       // max heading from "up" (keeps the road always climbing)
function hairpinLadder(r, n) {           // Irohazaka-style stack of hairpins
  let side = gen.a > 0.05 ? 1 : gen.a < -0.05 ? -1 : (r() < 0.5 ? 1 : -1);
  for (let k = 0; k < n; k++) {
    const leg = side * (1.18 + r() * 0.12);
    if (Math.abs(leg - gen.a) > 0.04) rCurve(160 + r() * 60, leg - gen.a);
    rStraight(90 + r() * 140);
    rCurve(150 + r() * 35, -side * (1.18 + r() * 0.12) - gen.a);
    side = -side;
  }
}
function snake(r) {                      // long flowing S: heading follows a sine wave
  const A = 0.7 + r() * 0.45, L = 950 * A + r() * 300, base = clamp(gen.a, -0.25, 0.25) * 0.5;
  if (Math.abs(gen.a - base) > 0.05) rCurve(230, base - gen.a);
  const n = Math.round((1.5 + r() * 1.5) * L / DS), sgn = r() < 0.5 ? 1 : -1;
  for (let i = 1; i <= n; i++) rstep(clamp(base + sgn * A * Math.sin(TAU * i * DS / L), -MAXA, MAXA) - gen.a);
}
function esses(r, n) {                   // chained left-right bends, no straights
  let dir = gen.a > 0.2 ? -1 : gen.a < -0.2 ? 1 : (r() < 0.5 ? 1 : -1);
  for (let k = 0; k < n; k++) {
    rCurve(165 + r() * 110, clamp(dir * (0.5 + r() * 0.75), -MAXA, MAXA) - gen.a);
    dir = -dir;
  }
}
function sweeperKink(r) {                // long fast sweeper that tightens into a kink the other way
  const dir = r() < 0.5 - gen.a * 0.4 ? 1 : -1;
  rCurve(320 + r() * 160, clamp(gen.a + dir * (0.8 + r() * 0.5), -MAXA, MAXA) - gen.a);
  rCurve(150 + r() * 40, clamp(gen.a - dir * (0.7 + r() * 0.6), -MAXA, MAXA) - gen.a);
}
function chicane(r) {
  const dir = r() < 0.5 ? 1 : -1;
  rCurve(150, clamp(gen.a + dir * 0.55, -MAXA, MAXA) - gen.a);
  rCurve(150, clamp(gen.a - dir * 1.0, -MAXA, MAXA) - gen.a);
  rCurve(170, clamp(gen.a + dir * 0.45, -MAXA, MAXA) - gen.a);
}
function rFeature() {
  const r = gen.rng, s0 = gen.s;
  if (gen.sincePad > gen.nextPad) { rPad(); gen.sincePad = 0; gen.nextPad = 3800 + r() * 2600; return; }
  const roll = gen.first ? 0 : r();
  gen.first = false;
  if (roll < 0.30) hairpinLadder(r, 3 + ((r() * 4) | 0));
  else if (roll < 0.55) snake(r);
  else if (roll < 0.78) esses(r, 3 + ((r() * 4) | 0));
  else if (roll < 0.9) sweeperKink(r);
  else chicane(r);
  gen.sincePad += gen.s - s0;
}''')

# ---------------- per-point curvature, wider asphalt in tight corners
sub("""    p.wl = p.wr = Math.max(EDGE, pw);""", """    // signed curvature here (+ = turning right); tight corners get wider asphalt, like real hairpins
    const a0 = P[Math.max(0, road.fin - 3)].a, a1 = P[Math.min(P.length - 1, road.fin + 3)].a;
    p.ks = (a1 - a0) / (6 * DS); p.k = Math.abs(p.ks);
    const hwT = ROAD_HW + 18 * smooth(clamp((p.k - 0.0035) / 0.003, 0, 1));
    p.hw = prev ? lerp(prev.hw, hwT, 0.18) : hwT;
    p.wl = p.wr = Math.max(p.hw + SHOULDER, pw);""")

# ---------------- floor: asphalt as a variable-width ribbon, lines follow it, old drift marks in corners
sub("""  pathOffset(g, i0, i1, () => 0);
  g.lineWidth = ROAD_HW * 2 + 14; g.strokeStyle = 'rgba(38,32,28,0.34)'; g.stroke();""", """  const ribbon = (extra) => {
    g.beginPath();
    for (let i = i0; i <= i1; i++) { const p = P[i], o = -(p.hw + extra); if (i === i0) g.moveTo(p.x + p.nx * o, p.y + p.ny * o); else g.lineTo(p.x + p.nx * o, p.y + p.ny * o); }
    for (let i = i1; i >= i0; i--) { const p = P[i], o = p.hw + extra; g.lineTo(p.x + p.nx * o, p.y + p.ny * o); }
    g.closePath();
  };
  ribbon(7); g.fillStyle = 'rgba(38,32,28,0.34)'; g.fill();""")
sub("""  pathOffset(g, i0, i1, () => 0);
  g.lineWidth = ROAD_HW * 2 + 2; g.strokeStyle = asp; g.stroke();
  g.strokeStyle = 'rgba(22,26,44,0.10)'; g.stroke();""", """  ribbon(1); g.fillStyle = asp; g.fill();
  g.fillStyle = 'rgba(22,26,44,0.10)'; g.fill();
  // old drift marks left by other drifters through the tight corners
  g.lineWidth = 5; g.lineCap = 'round';
  for (const [f, a] of [[0.22, 0.08], [0.4, 0.07], [0.58, 0.05]]) {
    pathRuns(g, i0, i1, p => -Math.sign(p.ks) * p.hw * f, p => p.k > 0.0042);
    g.strokeStyle = 'rgba(16,14,18,' + a + ')'; g.stroke();
  }
  g.lineCap = 'butt';""")
sub("""  for (const side of [-1, 1]) { pathOffset(g, i0, i1, () => side * (ROAD_HW - 4)); g.strokeStyle = 'rgba(238,234,226,0.78)'; g.stroke(); }""",
    """  for (const side of [-1, 1]) { pathOffset(g, i0, i1, p => side * (p.hw - 4)); g.strokeStyle = 'rgba(238,234,226,0.78)'; g.stroke(); }""")

# ---------------- top: red/white chevron boards on the outside of tight corners
sub("""    for (const t of gather(ch, 'bushes', t => t.size)) drawSpriteWorld(g, ch, t.img, t.x, t.y, t.size, 0, 1);""",
    """    // red/white chevron boards along the outside of tight corners
    for (const side of [-1, 1]) {
      const keep = p => p.k > 0.0045 && side === -Math.sign(p.ks);
      pathRuns(g, i0, i1, p => side * ((side < 0 ? p.wl : p.wr) - 7), keep);
      g.lineWidth = 6; g.strokeStyle = '#f1ede4'; g.stroke();
      g.setLineDash([9, 9]); g.strokeStyle = '#cf3f36'; g.stroke(); g.setLineDash([]);
    }
    for (const t of gather(ch, 'bushes', t => t.size)) drawSpriteWorld(g, ch, t.img, t.x, t.y, t.size, 0, 1);""")

# ---------------- leaves & physics use the local road width
sub("      const lat = rnd() < 0.68 ? side * (ROAD_HW - 22 + rnd() * (w - ROAD_HW + 18)) : (rnd() * 2 - 1) * (ROAD_HW - 6);",
    "      const lat = rnd() < 0.68 ? side * (p.hw - 22 + rnd() * (w - p.hw + 18)) : (rnd() * 2 - 1) * (p.hw - 6);")
sub("  car.onAsphalt = Math.abs(ri.lat) <= ROAD_HW + 4 || !!padAt(car.x, car.y, 0);",
    "  car.onAsphalt = Math.abs(ri.lat) <= ri.p.hw + 4 || !!padAt(car.x, car.y, 0);")
sub("  const wT = car.hold ? car.dir * 2.75 * ht * Math.max(0.6, spF) : car.slip * 6.0 * spF;",
    "  const wT = car.hold ? car.dir * 3.0 * ht * Math.max(0.6, spF) : car.slip * 6.0 * spF;")
open(p, 'w').write(s)
print('patched', len(s))
