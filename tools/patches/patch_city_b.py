# The city, part B: how it looks. Blocks of buildings on a grid round the main road (see city_block.js), the main
# road's sidewalks, four-lane paint (double yellow down the middle, dashed lanes, white edges), kerbs instead of
# guardrails, street lamps both sides, shop light on the sidewalks, neon on the fronts. No forest trees, no country houses.
import sys
p = sys.argv[1]; s = open(p).read()
def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count: sys.exit(f'pattern found {n}x (want {count}): {old[:90]!r}')
    s = s.replace(old, new)
block = open('/home/claude/drift/tools/city_block.js').read()
rep("function* bakeNightJob(ch) {", block + "function* bakeNightJob(ch) {")
rep("  if (sakM !== 1) { g.fillStyle = pattern(g, IMG.canopy, 0.62); g.fillRect(X0, Y0, E, E); }",
    "  if (sakM !== 1) { g.fillStyle = pattern(g, IMG.canopy, 0.62); g.fillRect(X0, Y0, E, E); }\n  const cityBl = cityBlocksIn(X0, Y0, E);\n  if (cityBl.length) { yield; world(); drawCityGround(g, cityBl); yield; world(); }")
rep("  for (const side of [-1, 1]) { pathOffsetM(g, runs, p => side * ((side < 0 ? p.wl : p.wr) + 12)); g.lineWidth = 26; g.strokeStyle = 'rgba(4,8,6,0.45)'; g.stroke(); }",
    "  for (const side of [-1, 1]) { pathRunsM(g, runs, p => side * ((side < 0 ? p.wl : p.wr) + 12), p => !(p.city > 0.5)); g.lineWidth = 26; g.strokeStyle = 'rgba(4,8,6,0.45)'; g.stroke(); }")
rep("  ribbon(p => p.wl + 10, p => p.wr + 10); g.fillStyle = pattern(g, IMG.gravel, 0.42); g.fill();",
    """  ribbon(p => p.wl + 10, p => p.wr + 10); g.fillStyle = pattern(g, IMG.gravel, 0.42); g.fill();
  const cruns = cityRuns(runs);
  if (cruns.length) {                            // the city: sidewalks, right up to the buildings
    g.beginPath();
    for (const [i0, i1] of cruns) {
      for (let i = i0; i <= i1; i++) { const q = P[i], o = -(q.wl + 11); if (i === i0) g.moveTo(q.x + q.nx * o, q.y + q.ny * o); else g.lineTo(q.x + q.nx * o, q.y + q.ny * o); }
      for (let i = i1; i >= i0; i--) { const q = P[i], o = q.wr + 11; g.lineTo(q.x + q.nx * o, q.y + q.ny * o); }
      g.closePath();
    }
    g.fillStyle = '#5c5e64'; g.fill();
    g.lineWidth = 1; g.strokeStyle = 'rgba(0,0,0,0.18)';        // the joints in the paving
    g.beginPath();
    for (const [i0, i1] of cruns) for (let i = i0 - (i0 % 4); i <= i1; i += 4) { if (i < i0) continue; const q = P[i]; for (const sd of [-1, 1]) { const a = sd * (q.hw + 2), b = sd * (q.wl + 10); g.moveTo(q.x + q.nx * a, q.y + q.ny * a); g.lineTo(q.x + q.nx * b, q.y + q.ny * b); } }
    g.stroke();
  }""")
rep("      const sak = p.sk > 0.5 && SAKURA;", "      if (p.city > 0.5) continue;                 // (the city: no forest)\n      const sak = p.sk > 0.5 && SAKURA;")
rep("  if (!b || !p || p.stage === undefined) return null;", "  if (!b || !p || p.stage === undefined || p.city > 0.3) return null;")
rep("  const paved = p => !(p.dirt > 0.5);", "  const paved = p => !(p.dirt > 0.5) && !(p.city > 0.5);")
rep("    const keep = p => p.k > 0.0042 && side === Math.sign(p.ks) && !(p.dirt > 0.5);",
    "    const keep = p => p.k > 0.0042 && side === Math.sign(p.ks) && !(p.dirt > 0.5) && !(p.city > 0.5);")
rep("""    g.setLineDash([10, 10]); g.strokeStyle = '#d23a30'; g.stroke(); g.setLineDash([]);
  }
  g.restore();""", """    g.setLineDash([10, 10]); g.strokeStyle = '#d23a30'; g.stroke(); g.setLineDash([]);
  }
  if (cruns.length) {                            // the city: double yellow down the middle, dashed lanes, white edges
    const urban = q => q.city > 0.5;
    g.lineWidth = 1.9; g.strokeStyle = 'rgba(244,196,52,0.95)';
    for (const o of [-2.9, 2.9]) { pathRunsM(g, runs, () => o, urban); g.stroke(); }
    g.setLineDash([16, 18]); g.lineWidth = 2; g.strokeStyle = 'rgba(238,238,232,0.85)';
    for (const sd of [-1, 1]) { pathRunsM(g, runs, q => sd * q.hw * 0.5, urban); g.stroke(); }
    g.setLineDash([]); g.lineWidth = 2.3; g.strokeStyle = 'rgba(238,238,232,0.9)';
    for (const sd of [-1, 1]) { pathRunsM(g, runs, q => sd * (q.hw - 4), urban); g.stroke(); }
  }
  g.restore();""")
rep("    const keep = p => !padHalfWidth(p.s), metal = p => keep(p) && !(p.dirt > 0.5) && !(p.sk > 0.5)",
    "    const keep = p => !padHalfWidth(p.s) && !(p.city > 0.5), metal = p => keep(p) && !(p.dirt > 0.5) && !(p.sk > 0.5)")
rep("    const keep = p => p.k > 0.0055 && side === -Math.sign(p.ks);", "    const keep = p => p.k > 0.0055 && side === -Math.sign(p.ks) && !(p.city > 0.5);")
rep("""  // chevron boards on the outside of the tightest corners""", """  for (const side of [-1, 1]) { pathRunsM(g, runs, p => side * (p.hw + 1.2), p => p.city > 0.5 && !padHalfWidth(p.s)); g.lineWidth = 3; g.strokeStyle = '#8f9198'; g.stroke(); }   // the city's kerbs
  // chevron boards on the outside of the tightest corners""")
# street lamps: both sides in the city, closer together, cool white
rep("""    if (padAt(p.x, p.y, 20) || (p.dirt > 0.3 && b % 3) || p.sk > 0.5) continue;""",
    """    if (p.city > 0.5) {                                                                // the city: both sides, cool white
      if (padAt(p.x, p.y, 20)) continue;
      for (const sd of [-1, 1]) out.push({ px: p.x + p.nx * sd * (p.hw + 10), py: p.y + p.ny * sd * (p.hw + 10), lx: p.x + p.nx * sd * (p.hw - 14), ly: p.y + p.ny * sd * (p.hw - 14), r: NIGHT.lampR * 0.8, k: 0.85, col: 'rgba(214,228,255,' });
      continue;
    }
    if (padAt(p.x, p.y, 20) || (p.dirt > 0.3 && b % 3) || p.sk > 0.5) continue;""")
# the light map and the glow pass
rep("""  for (const v of vends) {
    const cx = v.x + v.fx * 26, cy = v.y + v.fy * 26, r = 110, gr = lg.createRadialGradient(cx, cy, 0, cx, cy, r);""",
    """  if (cityBl.length) cityLightMap(lg, cityBl);
  for (const v of vends) {
    const cx = v.x + v.fx * 26, cy = v.y + v.fy * 26, r = 110, gr = lg.createRadialGradient(cx, cy, 0, cx, cy, r);""")
rep("    pathRunsM(g, runs, p => side * ((side < 0 ? p.wl : p.wr) - 3), p => !padHalfWidth(p.s) && !(p.sk > 0.5));",
    "    pathRunsM(g, runs, p => side * ((side < 0 ? p.wl : p.wr) - 3), p => !padHalfWidth(p.s) && !(p.sk > 0.5) && !(p.city > 0.5));")
rep("  if (blds.length) drawBuildingLights(g, blds);", "  if (blds.length) drawBuildingLights(g, blds);\n  if (cityBl.length) cityGlow(g, cityBl);")
open(p, 'w').write(s); print('ok')
