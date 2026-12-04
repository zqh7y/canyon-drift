# races over five areas (whole stages) instead of five short floors in one
p = '/home/claude/drift/game/index.html'
s = open(p).read()
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, (old[:80], n)
    s = s.replace(old, new)

rep("""// floors: fMin..fMax long, ending on a straight-ish bit (k under kFlat) after a bend (k over kBend); wait: how long the
// one behind has to reach a floor's line once the other is over it; line: the start line past the end of the lot;
// lat: each car's lane off the middle; roll: how fast they roll out to it
const RACEK = { floors: 5, wins: 3, fMin: 1150, fMax: 2300, kBend: 0.0012, kFlat: 0.0006, wait: 8, line: 70, lat: 24, roll: 125, cnt: 3, bye: 22 };""",
"""// areas: the race runs over five of them (whole stages: the first from the start line to the end of the stage it's in,
// at least minLen of it), first to three wins; each ends on a line just past the lot its stage ends at. wait: how long
// the one behind has to reach an area's line once the other is over it; line: the start line (and each area's) past the
// end of the lot; lat: each car's lane off the middle; roll: how fast they roll out to it
const RACEK = { areas: 5, wins: 3, minLen: 1200, wait: 8, line: 70, lat: 24, roll: 125, cnt: 3, bye: 22 };""")
rep("""const RACE = { state: '', t: 0, pd: null, e: null, i: -1, bet: 0, opp: null, sMe: null, sOp: null, s0: 0, ends: null, done: 0, wins: [0, 0], res: [], bnr: null,""",
    """const RACE = { state: '', t: 0, pd: null, e: null, i: -1, bet: 0, opp: null, sMe: null, sOp: null, s0: 0, st0: 1, ends: null, done: 0, wins: [0, 0], res: [], bnr: null,""")

# the area ends, found as the road is built
rep("""// the floors: from the start line, each ends on a straight-ish bit after a bend (fMin..fMax long), clear of the lots
function floorEnds(s0) {
  const P = road.pts, ends = [];
  let last = s0, bend = false;
  for (let i = idxAtS(s0); i < road.fin - 1 && ends.length < RACEK.floors; i++) {
    const p = P[i], d = p.s - last, k = p.k || 0;
    if (k > RACEK.kBend) bend = true;
    if (d >= RACEK.fMax || (d >= RACEK.fMin && bend && k < RACEK.kFlat && !padAt(p.x, p.y, 140))) { ends.push(p.s); last = p.s; bend = false; }
  }
  while (ends.length < RACEK.floors) ends.push(last += RACEK.fMax);
  return ends;
}""",
"""// the areas' lines, as the road ahead gets built: just past each lot a stage ends at (gen.bounds: those lots' middles).
// The lots on the way get no stop and no donuts; the road is built well ahead of whichever car leads
function raceAreas() {
  const E = RACE.ends;
  for (const b of gen.bounds) {
    if (E.length >= RACEK.areas) break;
    const pd = road.pads.find(q => q.s === b), e = b + (pd ? pd.hl : 250) + RACEK.line;
    if (e > (E.length ? E[E.length - 1] : RACE.s0) + RACEK.minLen) E.push(e);
  }
  const sEnd = E.length >= RACEK.areas ? E[RACEK.areas - 1] + 700 : Infinity;
  for (const q of road.pads) if (q.s > RACE.pd.s - 10 && q.s < sEnd && !q.aiDone) { q.aiDone = true; q.cpDone = true; q.raceMark = true; }
}
const areaKind = j => stageKind(RACE.st0 + j);                    // what the j-th area is (0: the first)
const areaName = j => STAGE_NAMES[areaKind(j)];""")

rep("""  RACE.s0 = pd.s + pd.hl + RACEK.line;
  ensureRoadTo(RACE.s0 + RACEK.floors * RACEK.fMax + 900); finalizeWidths();
  RACE.ends = floorEnds(RACE.s0);
  const sEnd = RACE.ends[RACE.ends.length - 1];
  for (const q of road.pads) if (q.s > pd.s - 10 && q.s < sEnd + 700) { q.aiDone = true; q.cpDone = true; }   // (no donuts, no stops on the way)""",
"""  RACE.s0 = pd.s + pd.hl + RACEK.line;
  ensureRoadTo(RACE.s0 + 2600); finalizeWidths();
  RACE.pd = pd; RACE.ends = []; RACE.st0 = road.pts[idxAtS(RACE.s0)].stage || 1; raceAreas();""")
rep("""  raceBanner(R.name, 'Five floors, first to three takes it', INK.paper, R.kan, 2.4);""",
    """  raceBanner(R.name, 'Five areas, first to three takes it', INK.paper, R.kan, 2.4);""")
rep("""  // the police stand off; the traffic out of sight goes, no more comes till it's over
  copClear(); for (const tc of TRAF.cars) if (tc.live && offScreen(tc.x, tc.y)) dropTraffic(tc);""",
    """  // the police stand off; the traffic out of sight goes, and no more comes till it's over (but on the highway)
  copClear(); for (const tc of TRAF.cars) if (tc.live && offScreen(tc.x, tc.y) && !tc.hwy) dropTraffic(tc);""")
rep("""// the drift points a car scores on the floor it's on (much as your points are counted: speed, angle, combo); a hard
// knock loses the drift it was in""",
    """// the drift points a car scores in the area it's in (much as your points are counted: speed, angle, combo); a hard
// knock loses the drift it was in""")
rep("""    const v = dt * (c.speed / 2) * (c.speed / 300) * (Math.abs(c.slip) * 57.3 / 10) * S.combo * S.k, f = S.fi;   // (speed counts twice: on a floor of
    // fixed length the time on it cancels one, so a faster car still scores more)
    if (f < RACEK.floors && f >= RACE.done)""",
    """    const v = dt * (c.speed / 2) * (c.speed / 300) * (Math.abs(c.slip) * 57.3 / 10) * S.combo * S.k, f = S.fi;   // (speed counts twice: in an area of
    // fixed length the time in it cancels one, so a faster car still scores more)
    if (f < RACEK.areas && f >= RACE.done)""")
rep("""  if (S.cf >= RACE.done && S.cf < RACEK.floors) S.pts[S.cf]""", """  if (S.cf >= RACE.done && S.cf < RACEK.areas) S.pts[S.cf]""")

# the race goes on: the lines ahead, the road ahead, a rival left far behind
rep("""  // racing (and after: they drive on a while, then they're gone)
  rivalDrive(o, dt);
  raceTouch(car, oc);""",
"""  // racing (and after: they drive on a while, then they're gone)
  if (!o.lost && oc.hint < (road.trimmed || 0) + 400) o.lost = true;        // left so far behind the road there is gone
  if (RACE.state === 'go') { raceAreas(); ensureRoadTo(Math.max(carS(car), o.lost ? -1e9 : carS(oc)) + 2600); }
  if (!o.lost) { rivalDrive(o, dt); raceTouch(car, oc); }""")
rep("""    const far = Math.hypot(oc.x - car.x, oc.y - car.y) > 900 && offScreen(oc.x, oc.y);""",
    """    const far = o.lost || (Math.hypot(oc.x - car.x, oc.y - car.y) > 900 && offScreen(oc.x, oc.y));""")
rep("""  for (const [S, c, w] of [[RACE.sMe, car, 0], [RACE.sOp, oc, 1]]) {
    S.maxS = Math.max(S.maxS, carS(c));
    while (S.fi < RACEK.floors && S.maxS >= RACE.ends[S.fi]) { RACE.cross[w][S.fi] = T; S.fi++; }
    raceScore(S, c, dt);
  }
  // a floor is decided once both are over its line (or the one behind took too long)
  const f = RACE.done, a = RACE.cross[0][f], b = RACE.cross[1][f];
  if (f < RACEK.floors && ((a !== undefined && b !== undefined) || (a !== undefined && T - a > RACEK.wait) || (b !== undefined && T - b > RACEK.wait))) raceFloor(f);
}
function raceFloor(f) {""",
"""  for (const [S, c, w] of [[RACE.sMe, car, 0], [RACE.sOp, oc, 1]]) {
    if (w && o.lost) continue;
    S.maxS = Math.max(S.maxS, carS(c));
    while (S.fi < RACEK.areas && S.fi < RACE.ends.length && S.maxS >= RACE.ends[S.fi]) { RACE.cross[w][S.fi] = T; S.fi++; }
    raceScore(S, c, dt);
  }
  // an area is decided once both are over its line (or the one behind took too long)
  const f = RACE.done, a = RACE.cross[0][f], b = RACE.cross[1][f];
  if (f < RACEK.areas && ((a !== undefined && b !== undefined) || (a !== undefined && T - a > RACEK.wait) || (b !== undefined && T - b > RACEK.wait))) raceArea(f);
}
function raceArea(f) {""")
rep("""  const end = RACE.wins[0] >= RACEK.wins || RACE.wins[1] >= RACEK.wins || RACE.done >= RACEK.floors;
  if (!end) {
    raceBanner('Floor ' + (f + 1), w === 0""",
    """  const end = RACE.wins[0] >= RACEK.wins || RACE.wins[1] >= RACEK.wins || RACE.done >= RACEK.areas;
  if (!end) {
    raceBanner(areaName(f), w === 0""")
rep("""function raceEnd() {                    // over: their car goes, the road fills up again
  RACE.opp = null; RACE.state = ''; RACE.ends = null; RACE.pd = null; RACE.e = null;
}""",
"""function raceEnd() {                    // over: their car goes, the road fills up again, the lots still ahead are open again
  const s = carS(car);
  for (const q of road.pads) if (q.raceMark && q.s - q.hl > s + 300) { q.aiDone = false; q.cpDone = false; q.aiWant = undefined; q.raceMark = false; }
  RACE.opp = null; RACE.state = ''; RACE.ends = null; RACE.pd = null; RACE.e = null;
}""")

# the lines on the road
rep("""// the lines painted across the road: the start, the end of each floor (the last one in checks), the floor's number
// painted big on the road just before its line""",
    """// the lines painted across the road: the start, the end of each area (the last one in checks), the area's number
// painted big on the road just before its line""")
rep("""    if (j === S.length - 1) {                      // the last line: in checks""",
    """    if (j === RACEK.areas) {                       // the last line: in checks""")
rep("""    if (j > 0) {                                   // the floor's number, painted on the road before its line""",
    """    if (j > 0) {                                   // the area's number, painted on the road before its line""")

# the corner
rep("""// ---- while you race: the corner where the police show (they don't, while you race): five seals for the floors (to
// come: an outline with its number; taken: gold 勝, lost: vermilion 負), the floor you're on as a tug of war (gold out to
// the right as you lead, vermilion out to the left as they do), the margin under it""",
    """// ---- while you race: the corner where the police show (they don't, while you race): five seals for the areas (to
// come: an outline with the area's own seal character; taken: gold 勝, lost: vermilion 負), the area you're in as a tug
// of war (gold out to the right as you lead, vermilion out to the left as they do), the margin under it""")
rep("""  const u = PX, n = RACEK.floors, R = 10.5,""", """  const u = PX, n = RACEK.areas, R = 10.5,""")
rep("""      rotT(x, y, ROT[i], 1); ctx.globalAlpha = a * (now ? 0.9 : 0.4); ctx.strokeStyle = INK.paper; ctx.lineWidth = 1.1 * u; ctx.strokeRect(-R * 0.85 * u, -R * 0.85 * u, 1.7 * R * u, 1.7 * R * u);
      ctx.font = Math.round(10 * u) + 'px ' + HUDF.dela; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = INK.paper; ctx.fillText(String(i + 1), 0, 0.5 * u);""",
    """      rotT(x, y, ROT[i], 1); ctx.globalAlpha = a * (now ? 0.9 : 0.4); ctx.strokeStyle = INK.paper; ctx.lineWidth = 1.1 * u; ctx.strokeRect(-R * 0.85 * u, -R * 0.85 * u, 1.7 * R * u, 1.7 * R * u);
      ctx.font = Math.round(11 * u) + 'px ' + HUDF.yuji; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = INK.paper; ctx.fillText(STAGE_KANJI[areaKind(i)], 0, 0.5 * u);""")
rep("""  // the floor you're on: who's ahead on it, and by how much""", """  // the area you're in: who's ahead in it, and by how much""")
rep("""    : !live ? ['vs ' + RIVALS[RACE.i].name, INK.paper] : d < 1 ? ['Floor ' + (f + 1) + ': even', INK.paper] : A > B ? ['Floor ' + (f + 1) + ': you by ' + fmtPts(d), INK.gold] : ['Floor ' + (f + 1) + ': ' + first + ' by ' + fmtPts(d), INK.bad];""",
    """    : !live ? ['vs ' + RIVALS[RACE.i].name, INK.paper] : d < 1 ? [areaName(f) + ': even', INK.paper] : A > B ? [areaName(f) + ': you by ' + fmtPts(d), INK.gold] : [areaName(f) + ': ' + first + ' by ' + fmtPts(d), INK.bad];""")

# the stage banner waits while a race banner is up (it shows after it)
rep("""    if (DIRT.toastT > 0) DIRT.toastT -= dt; }""", """    if (DIRT.toastT > 0 && !RACE.bnr) DIRT.toastT -= dt; }""")

open(p, 'w').write(s)
print('areas ok')
