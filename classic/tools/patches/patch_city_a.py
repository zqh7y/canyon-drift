# The city (New York), part A: the stage itself and its road. A fourth kind of stage after the dirt: a grid of
# straight avenues with square corners onto the cross streets, four lanes wide with sidewalks you can mount, the
# stretches kept far enough apart for whole blocks of buildings between them; twice the traffic, two lanes each way.
import sys
p = sys.argv[1]; s = open(p).read()
def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count: sys.exit(f'pattern found {n}x (want {count}): {old[:90]!r}')
    s = s.replace(old, new)
rep("const STAGE_ORDER = [0, 2, 1], STAGE_NAMES = ['FOREST', 'OFFROAD', 'SAKURA'];",
    "const STAGE_ORDER = [0, 2, 1, 3], STAGE_NAMES = ['FOREST', 'OFFROAD', 'SAKURA', 'CITY'];")
rep("const STAGE_SUBS = ['race track · race setup: more grip, more speed', 'rally · dirt, crests to jump, less grip', 'drift road · one bend into the next'];",
    "const STAGE_SUBS = ['race track · race setup: more grip, more speed', 'rally · dirt, crests to jump, less grip', 'drift road · one bend into the next', 'downtown · four lanes, traffic, red lights, cops'];")
rep("const STAGE_COLS = [['#cfe3ff', '#e6efff'], ['#e0a45e', '#f1d2a6'], ['#ff9fcb', '#ffd9ea']];",
    "const STAGE_COLS = [['#cfe3ff', '#e6efff'], ['#e0a45e', '#f1d2a6'], ['#ff9fcb', '#ffd9ea'], ['#ffd84a', '#fff0b8']];")
rep("gen.dirt = []; gen.sak = []; gen.race = [[-1e9, Infinity]];",
    """// the city: road half width (four lanes), the sidewalks, how far apart two stretches of it stay (room for the
// buildings between), the street grid (cross streets every so far), how many cars, where the two lanes are
const CITY = { hw: 96, walk: 26, sep: 440, grid: 330, street: 34, n: 11, lanes: [0.27, 0.74] };
gen.dirt = []; gen.sak = []; gen.city = []; gen.race = [[-1e9, Infinity]];""")
rep("const raceAt = s => rangeAt(gen.race, s);", "const raceAt = s => rangeAt(gen.race, s), cityAt = s => rangeAt(gen.city, s);")
rep("  const close = gen.stageType === 1 ? gen.dirt : gen.stageType === 2 ? gen.sak : gen.race;",
    "  const close = gen.stageType === 1 ? gen.dirt : gen.stageType === 2 ? gen.sak : gen.stageType === 3 ? gen.city : gen.race;")
rep("  const open = gen.stageType === 1 ? gen.dirt : gen.stageType === 2 ? gen.sak : gen.race;",
    "  const open = gen.stageType === 1 ? gen.dirt : gen.stageType === 2 ? gen.sak : gen.stageType === 3 ? gen.city : gen.race;")
# the road: the grid
rep("// which roads each kind of stage is made of, and how often (tarmac, dirt, sakura)",
    """// ---- the city: a grid. Long straight avenues, square corners across a block (or two) and back up
function avenue(r) { if (Math.abs(gen.a) > 0.02) rCurve(175, -gen.a); rStraight(650 + r() * 650); }
function cityBlock(r, sd) {
  const side = sd || pickSide(r);
  if (Math.abs(gen.a) > 0.02) rCurve(175, -gen.a);
  rStraight(260 + r() * 360);
  rCurve(165 + r() * 30, side * Math.PI / 2 - gen.a);
  rStraight(380 + r() * 420);
  rCurve(165 + r() * 30, -gen.a);
  rStraight(240 + r() * 300);
}
function cityZig(r, sd) {
  const side = sd || pickSide(r);
  if (Math.abs(gen.a) > 0.02) rCurve(175, -gen.a);
  for (let k = 0; k < 2; k++) {
    rStraight(220 + r() * 220);
    rCurve(165 + r() * 30, side * Math.PI / 2 - gen.a);
    rStraight(330 + r() * 260);
    rCurve(165 + r() * 30, -gen.a);
  }
  rStraight(200 + r() * 200);
}
// which roads each kind of stage is made of, and how often (tarmac, dirt, sakura, city)""")
rep("  [[esses, 0.38], [driftSweep, 0.27], [bigHook, 0.2], [sweeper, 0.15]],                                           // sakura: drift\n];",
    "  [[esses, 0.38], [driftSweep, 0.27], [bigHook, 0.2], [sweeper, 0.15]],                                           // sakura: drift\n  [[avenue, 0.3], [cityBlock, 0.5], [cityZig, 0.2]],                                                              // city: the grid\n];")
rep("const SIDED = [hook, switchbacks, steps, chicane, trackHairpin, bigHook];", "const SIDED = [hook, switchbacks, steps, chicane, trackHairpin, bigHook, cityBlock, cityZig];")
# city stretches stay further apart (whole blocks between them)
rep("  for (let i = n0; i < P.length; i++) P[i].pw = padHalfWidth(P[i].s);",
    "  for (let i = n0; i < P.length; i++) { P[i].pw = padHalfWidth(P[i].s); P[i].ct = gen.stageType === 3 ? 1 : 0; }")
rep("      const extra = Math.max(p.pw || 0, q.pw || 0), sep = extra > 0 ? MIN_SEP + extra - 70 : MIN_SEP;",
    "      const extra = Math.max(p.pw || 0, q.pw || 0), sep0 = extra > 0 ? MIN_SEP + extra - 70 : MIN_SEP, sep = p.ct || q.ct ? Math.max(sep0, CITY.sep) : sep0;")
# widths: four lanes and sidewalks in the city (no cut slopes there)
rep("    const hwT = ROAD_HW + 18 * smooth(clamp((p.k - 0.0035) / 0.003, 0, 1));",
    "    p.city = cityAt(s);\n    const hwT = lerp(ROAD_HW + 18 * smooth(clamp((p.k - 0.0035) / 0.003, 0, 1)), CITY.hw, p.city);")
rep("    p.wl = p.wr = Math.max(p.hw + SHOULDER, pw);", "    p.wl = p.wr = Math.max(p.hw + lerp(SHOULDER, CITY.walk, p.city), pw);")
rep("    p.rl = (30 + noise1(s / 140, SEED + 31) * 9) * p.cl;\n    p.rr = (30 + noise1(s / 150, SEED + 41) * 9) * p.cr;",
    "    p.rl = (30 + noise1(s / 140, SEED + 31) * 9) * p.cl * (1 - p.city);\n    p.rr = (30 + noise1(s / 150, SEED + 41) * 9) * p.cr * (1 - p.city);")
# traffic: two lanes each way in the city, and more of it
rep("const laneLat = (tc, hw) => tc.dir * Math.max(TRAF.lane, hw * 0.48);",
    "const laneLat = (tc, hw, city) => tc.dir * (city > 0.5 ? hw * CITY.lanes[tc.lane || 0] : Math.max(TRAF.lane, hw * 0.48));")
rep("    const r = roadAt(tc.s), hw = r.hw, i0 = r.i, lane = laneLat(tc, hw);",
    "    const r = roadAt(tc.s), hw = r.hw, i0 = r.i, lane = laneLat(tc, hw, r.city);")
rep("  while (TRAF.cars.length < TRAF.n) { const tc = newTraffic(); tc.wait = 0.3 + TRAF.cars.length * 0.6; TRAF.cars.push(tc); }",
    """  const inCity = (road.pts[car.hint] && road.pts[car.hint].city) > 0.5, nWant = inCity && !LAB.on ? CITY.n : TRAF.n;
  while (TRAF.cars.length < nWant) { const tc = newTraffic(); tc.wait = 0.3 + TRAF.cars.length * 0.4; TRAF.cars.push(tc); }
  if (TRAF.cars.length > nWant) { const k = TRAF.cars.findIndex(c => !c.live); if (k >= 0) TRAF.cars.splice(k, 1); }""")
open(p, 'w').write(s); print('ok')
