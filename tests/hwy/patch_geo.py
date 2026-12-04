# the highway stage: its road (long straights, big gentle bends), its widths, where the bridge begins and ends
p = '/home/claude/drift/game/index.html'
s = open(p).read()
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, (old[:80], n)
    s = s.replace(old, new)

rep("""const STAGE_ORDER = [0, 2, 1], STAGE_NAMES = ['Tarmac', 'Offroad', 'Sakura'];
const STAGE_SUBS = ['Asphalt, full grip', 'Dirt and mud: less grip, more slide', 'Cherry blossom night, full grip'];
const STAGE_COLS = ['#cfe3ff', '#e0a45e', '#ff9fcb'];          // (the stage banner's title)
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
}""",
"""const STAGE_ORDER = [0, 3, 2, 1], STAGE_NAMES = ['Tarmac', 'Offroad', 'Sakura', 'Highway'];
const STAGE_SUBS = ['Asphalt, full grip', 'Dirt and mud: less grip, more slide', 'Cherry blossom night, full grip', 'Bay bridge, four lanes, heavy traffic'];
const STAGE_COLS = ['#cfe3ff', '#e0a45e', '#ff9fcb', '#a8dcff'];          // (the stage banner's title)
const stageKind = n => STAGE_ORDER[(n - 1) % STAGE_ORDER.length];
// the highway: a bay bridge at night. Four lanes your way (lane wide each); Japan drives on the left, so the other
// way's four lanes run beside yours on the right, past a wall down the middle (med); the sea far below. shL/shR: the
// shoulders, left and by the wall; the bridge starts `shore` past the lot its stage starts at (the lot is on land) and
// ends as far before the lot it ends at, widening over `ramp`; stage: how long it runs at least; pw: room kept clear
// of it when the road is laid; offLot: the other carriageway moves over this much by a lot, to make room for it;
// vTop: the drivers' top speed there (× the usual)
const HWY = { lane: 54, n: 4, shL: 16, shR: 10, med: 16, ramp: 260, shore: 230, stage: 14000, pw: 430, offLot: 44, vTop: 1.3 };
HWY.hw = HWY.lane * HWY.n / 2;                                       // its half width (108)
HWY.off = HWY.hw + HWY.shR + HWY.med + HWY.shR + HWY.hw;              // the middle of the other carriageway, from yours
gen.dirt = []; gen.sak = []; gen.hwy = []; gen.bounds = []; gen.stageType = 0; gen.stageS = 0; gen.fStage = 0;
function dirtAt(s) { return rangeAt(gen.dirt, s); }
const sakAt = s => rangeAt(gen.sak, s);
const hwyAt = s => rangeAt(gen.hwy, s, HWY.ramp);
function rangeAt(list, s, ramp = DIRT.ramp) {
  let d = 0;
  for (let k = list.length - 1; k >= 0; k--) {
    const r = list[k];
    if (r[1] < s - 400) break;
    d = Math.max(d, smooth(clamp((s - r[0]) / ramp, 0, 1)) * smooth(clamp((r[1] - s) / ramp, 0, 1)));
  }
  return d;
}""")

rep("""function stageLot() {
  const pd = road.pads[road.pads.length - 1];
  if (!pd || pd.s - gen.stageS < (gen.bounds.length ? DIRT.stage : DIRT.first)) return;
  const close = gen.stageType === 1 ? gen.dirt : gen.stageType === 2 ? gen.sak : null;
  if (close && close.length) close[close.length - 1][1] = pd.s;
  gen.bounds.push(pd.s); gen.stageS = pd.s;
  gen.stageType = stageKind(gen.bounds.length + 1);
  const open = gen.stageType === 1 ? gen.dirt : gen.stageType === 2 ? gen.sak : null;
  if (open) { open.push([pd.s, Infinity]); if (open.length > 8) open.shift(); }
}""",
"""function stageLot() {
  const pd = road.pads[road.pads.length - 1];
  if (!pd || pd.s - gen.stageS < (!gen.bounds.length ? DIRT.first : gen.stageType === 3 ? HWY.stage : DIRT.stage)) return;
  const close = gen.stageType === 1 ? gen.dirt : gen.stageType === 2 ? gen.sak : null;
  if (close && close.length) close[close.length - 1][1] = pd.s;
  if (gen.stageType === 3 && gen.hwy.length) gen.hwy[gen.hwy.length - 1][1] = pd.s - pd.hl - HWY.shore;   // (the bridge ends before the lot)
  gen.bounds.push(pd.s); gen.stageS = pd.s;
  gen.stageType = stageKind(gen.bounds.length + 1);
  const open = gen.stageType === 1 ? gen.dirt : gen.stageType === 2 ? gen.sak : null;
  if (open) { open.push([pd.s, Infinity]); if (open.length > 8) open.shift(); }
  if (gen.stageType === 3) { gen.hwy.push([pd.s + pd.hl + HWY.shore, Infinity]); if (gen.hwy.length > 8) gen.hwy.shift(); }
}""")

rep("""  road.pts.push({ x: gen.x, y: gen.y, s: gen.s, a, tx: Math.sin(a), ty: -Math.cos(a), nx: Math.cos(a), ny: Math.sin(a), wl: 0, wr: 0, rl: 0, rr: 0 });""",
    """  road.pts.push({ x: gen.x, y: gen.y, s: gen.s, a, tx: Math.sin(a), ty: -Math.cos(a), nx: Math.cos(a), ny: Math.sin(a), wl: 0, wr: 0, rl: 0, rr: 0, hg: gen.stageType === 3 ? 1 : 0 });""")
rep("""function rPad() {
  // a mountain parking lot (drifters' spot) beside a short straight climb
  if (Math.abs(gen.a) > 0.06) rCurve(340, -gen.a * 0.9);""",
"""function rPad() {
  // a mountain parking lot (drifters' spot) beside a short straight climb (on the highway: a parking area, come to
  // round a big gentle bend; no donuts there, with all that traffic going through)
  const hw = gen.stageType === 3;
  if (Math.abs(gen.a) > 0.06) rCurve(hw ? 1500 : 340, -gen.a * 0.9);""")
rep("""    circles: [{ x: c.x - c.tx * off, y: c.y - c.ty * off, r: 88 }, { x: c.x + c.tx * off, y: c.y + c.ty * off, r: 88 }]
  });""",
"""    circles: [{ x: c.x - c.tx * off, y: c.y - c.ty * off, r: 88 }, { x: c.x + c.tx * off, y: c.y + c.ty * off, r: 88 }], aiDone: hw || undefined
  });""")
rep("""      const extra = Math.max(p.pw || 0, q.pw || 0), sep = extra > 0 ? MIN_SEP + extra - 70 : MIN_SEP;""",
    """      const extra = Math.max(p.pw || 0, q.pw || 0), sep = extra > 0 ? MIN_SEP + extra - 70 : MIN_SEP;
      if ((p.hg || q.hg) && p.s - q.s < SEP_ARC + HWY.pw) continue;          // (the highway's wide berth: not against the road just behind)""")
rep("""  for (let i = n0; i < P.length; i++) P[i].pw = padHalfWidth(P[i].s);""",
    """  for (let i = n0; i < P.length; i++) P[i].pw = Math.max(padHalfWidth(P[i].s), P[i].hg ? HWY.pw : 0);""")

# the highway's own roads
rep("""// which roads each kind of stage is made of, and how often (tarmac, dirt, sakura). Tarmac and dirt: the old mix.""",
"""// ---- the highway: long straights and big gentle bends, nothing sharp (it's for top speed)
function hwStraight(r) { if (Math.abs(gen.a) > 0.05) rCurve(2200, -gen.a); rStraight(600 + r() * 900); }
function hwBend(r) {
  const dir = gen.a > 0.25 ? -1 : gen.a < -0.25 ? 1 : pickSide(r);
  rCurve(1700 + r() * 1300, dir * (0.25 + r() * 0.3) - gen.a * 0.5);
  rStraight(200 + r() * 400);
}
function hwEss(r) {
  let dir = gen.a > 0 ? -1 : 1;
  for (let k = 0; k < 2; k++) { rCurve(1800 + r() * 1000, dir * (0.25 + r() * 0.25) - gen.a); dir = -dir; }
  rStraight(150 + r() * 300);
}
// which roads each kind of stage is made of, and how often (tarmac, dirt, sakura, highway). Tarmac and dirt: the old mix.""")
rep("""  [[esses, 0.38], [driftSweep, 0.27], [bigHook, 0.2], [sweeper, 0.15]],                                       // sakura: drift road
];""",
"""  [[esses, 0.38], [driftSweep, 0.27], [bigHook, 0.2], [sweeper, 0.15]],                                       // sakura: drift road
  [[hwStraight, 0.38], [hwBend, 0.36], [hwEss, 0.26]],                                                         // highway
];""")

# widths: four lanes and their shoulders on the bridge; where the other carriageway is
rep("""    let tl = up < 0 ? 1 : 0, tr = up > 0 ? 1 : 0;
    if (pw > 0 || noise1(s / 900, SEED + 51) > 0.6) { tl = 0; tr = 0; }""",
"""    let tl = up < 0 ? 1 : 0, tr = up > 0 ? 1 : 0;
    const hy = hwyAt(s);
    if (pw > 0 || noise1(s / 900, SEED + 51) > 0.6 || hy > 0.2) { tl = 0; tr = 0; }""")
rep("""    const hwT = ROAD_HW + 18 * smooth(clamp((p.k - 0.0035) / 0.003, 0, 1));
    p.hw = prev ? lerp(prev.hw, hwT, 0.18) : hwT;
    p.wl = p.wr = Math.max(p.hw + SHOULDER, pw);""",
"""    const hwT = lerp(ROAD_HW + 18 * smooth(clamp((p.k - 0.0035) / 0.003, 0, 1)), HWY.hw, hy);
    p.hw = prev ? lerp(prev.hw, hwT, 0.18) : hwT;
    p.wl = Math.max(p.hw + lerp(SHOULDER, HWY.shL, hy), pw); p.wr = Math.max(p.hw + lerp(SHOULDER, HWY.shR, hy), pw);
    p.hwy = hy; p.onc = HWY.off + HWY.offLot * lotNear(s);""")
rep("""function finalizeWidths() {""",
"""// how near a lot this is (1 alongside one, 0 well clear): the highway's other carriageway moves over for it
function lotNear(s) {
  let m = 0;
  for (let k = road.pads.length - 1; k >= 0; k--) {
    const pd = road.pads[k];
    if (pd.s - s > 1200) continue;
    if (s - pd.s > 1200) break;
    m = Math.max(m, smooth(clamp(1 - (Math.abs(s - pd.s) - pd.hl - 80) / 420, 0, 1)));
  }
  return m;
}
function finalizeWidths() {""")
rep("""  RP.hw = p.hw + (q.hw - p.hw) * t; RP.wl = p.wl; RP.wr = p.wr; RP.k = p.k || 0; RP.ks = p.ks || 0; RP.dirt = p.dirt || 0;""",
    """  RP.hw = p.hw + (q.hw - p.hw) * t; RP.wl = p.wl; RP.wr = p.wr; RP.k = p.k || 0; RP.ks = p.ks || 0; RP.dirt = p.dirt || 0; RP.hwy = p.hwy || 0; RP.onc = p.onc || HWY.off;""")
rep("""const STAGE_KANJI = ['峠', '泥', '桜'];          // the pass, mud, cherry blossom""",
    """const STAGE_KANJI = ['峠', '泥', '桜', '橋'];    // the pass, mud, cherry blossom, the bridge""")

open(p, 'w').write(s)
print('geo ok')
