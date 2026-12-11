import sys
p = sys.argv[1]
s = open(p).read()
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, (n, old[:100])
    s = s.replace(old, new)

# ---- 1. stages in turn: tarmac, night harbor, offroad
rep("gen.dirt = []; gen.bounds = []; gen.stageDirt = false; gen.stageS = 0; gen.fStage = 0;\nfunction dirtAt(s) {\n  let d = 0;\n  for (let k = gen.dirt.length - 1; k >= 0; k--) {\n    const r = gen.dirt[k];",
"""// the kinds of stage, in the order they come round: tarmac (the forest touge), the night harbor (docks, container
// stacks, cranes, the water), offroad (dirt)
const STAGE_ORDER = [0, 2, 1], STAGE_NAMES = ['TARMAC', 'OFFROAD', 'NIGHT HARBOR'];
const STAGE_SUBS = ['asphalt · full grip', 'dirt and mud · less grip, more slide', 'docks, containers and cranes · full grip'];
const STAGE_COLS = [['#cfe3ff', '#e6efff'], ['#e0a45e', '#f1d2a6'], ['#6fe3ff', '#c9f4ff']];
const stageKind = n => STAGE_ORDER[(n - 1) % STAGE_ORDER.length];
gen.dirt = []; gen.harb = []; gen.bounds = []; gen.stageType = 0; gen.stageS = 0; gen.fStage = 0;
const harbAt = s => rangeAt(gen.harb, s);
function dirtAt(s) { return rangeAt(gen.dirt, s); }
function rangeAt(list, s) {
  let d = 0;
  for (let k = list.length - 1; k >= 0; k--) {
    const r = list[k];""")
rep("""  if (gen.stageDirt) gen.dirt[gen.dirt.length - 1][1] = pd.s;
  else { gen.dirt.push([pd.s, Infinity]); if (gen.dirt.length > 8) gen.dirt.shift(); }
  gen.stageDirt = !gen.stageDirt; gen.stageS = pd.s; gen.bounds.push(pd.s);""",
"""  const close = gen.stageType === 1 ? gen.dirt : gen.stageType === 2 ? gen.harb : null;
  if (close && close.length) close[close.length - 1][1] = pd.s;
  gen.bounds.push(pd.s); gen.stageS = pd.s;
  gen.stageType = stageKind(gen.bounds.length + 1);
  const open = gen.stageType === 1 ? gen.dirt : gen.stageType === 2 ? gen.harb : null;
  if (open) { open.push([pd.s, Infinity]); if (open.length > 8) open.shift(); }""")
rep("// a lot just went in: if this stage has run long enough, it ends here and the next starts on the other surface",
    "// a lot just went in: if this stage has run long enough, it ends here and the next kind of stage starts")

# ---- 2. the harbor's streets: straight runs between the container blocks, sharp corners, a chicane
rep("const FEAT = {};\n",
"""const FEAT = {};
function hStreet(r) { rStraight(300 + r() * 380); }
function hCorner(r, sd) {                       // a sharp corner into the next street, then (mostly) back up the hill
  rCurve(115 + r() * 45, sd * (0.95 + r() * 0.3) - gen.a);
  rStraight(180 + r() * 260);
  rCurve(115 + r() * 45, (r() < 0.55 ? 0 : -sd * (0.5 + r() * 0.5)) - gen.a);
  rStraight(120 + r() * 160);
}
function hChicane(r, sd) { rCurve(160, sd * 0.5 - gen.a); rStraight(80); rCurve(160, -sd * 0.5 - gen.a); rStraight(80); rCurve(160, -gen.a); rStraight(120); }
""")
rep("""  const first = gen.first; gen.first = false;
  let ok = false;
""", """  const first = gen.first; gen.first = false;
  let ok = false;
  if (gen.stageType === 2) for (let attempt = 0; attempt < 10 && !ok; attempt++) {     // the harbor
    const roll = r(), sd = pickSide(r), f = roll < 0.3 ? hStreet : roll < 0.82 ? hCorner : hChicane;
    ok = tryFeature(() => f(r, sd)) || (f !== hStreet && tryFeature(() => f(r, -sd)));
  }
""")
rep("    let tl = up < 0 ? 1 : 0, tr = up > 0 ? 1 : 0;\n", "    const hb = harbAt(s);\n    let tl = up < 0 ? 1 : 0, tr = up > 0 ? 1 : 0;\n")
rep("    if (pw > 0 || noise1(s / 900, SEED + 51) > 0.6) { tl = 0; tr = 0; }", "    if (pw > 0 || noise1(s / 900, SEED + 51) > 0.6 || hb > 0.3) { tl = 0; tr = 0; }")
rep("    const hwT = ROAD_HW + 18 * smooth(clamp((p.k - 0.0035) / 0.003, 0, 1));",
    "    const hwT = lerp(ROAD_HW + 18 * smooth(clamp((p.k - 0.0035) / 0.003, 0, 1)), HARB.hw + 12 * smooth(clamp((p.k - 0.004) / 0.004, 0, 1)), hb);   // the harbor's streets are wider")
rep("    p.wl = p.wr = Math.max(p.hw + SHOULDER, pw);", "    p.wl = p.wr = Math.max(p.hw + lerp(SHOULDER, HARB.shoulder, hb), pw);")
rep("    p.dirt = dirtAt(s);\n", "    p.dirt = dirtAt(s); p.hb = hb;\n")
rep(" RP.dirt = p.dirt || 0;", " RP.dirt = p.dirt || 0; RP.hb = p.hb || 0;")

# ---- 3. the banner: the stage's own name
rep("  const u = PX, cx = SW / 2, t = DIRT.toastT, a = Math.min(1, t * 1.5, (2.8 - t) * 3), off = DIRT.seen % 2 === 0;",
    "  const u = PX, cx = SW / 2, t = DIRT.toastT, a = Math.min(1, t * 1.5, (2.8 - t) * 3), kd = stageKind(DIRT.seen);")
rep("""  line('STAGE ' + DIRT.seen + ' · ' + (off ? 'OFFROAD' : 'TARMAC'), 150 * u, 22, off ? '#e0a45e' : '#cfe3ff');
  line(off ? 'dirt and mud · less grip, more slide' : 'asphalt · full grip', 174 * u, 10, off ? '#f1d2a6' : '#e6efff');""",
"""  line('STAGE ' + DIRT.seen + ' · ' + STAGE_NAMES[kd], 150 * u, 22, STAGE_COLS[kd][0]);
  line(STAGE_SUBS[kd], 174 * u, 10, STAGE_COLS[kd][1]);""")

# ---- 4. pictures
rep("for (let i = 0; i < 6; i++) NAMES.push('offroad_' + i);\n",
    "for (let i = 0; i < 6; i++) NAMES.push('offroad_' + i);\nfor (let i = 0; i < 9; i++) NAMES.push('cont_' + i);\nNAMES.push('ship_0', 'crane_0', 'tug_0', 'truck_0', 'straddle_0');\n")
rep("const MAP_ART = /^(canopy|gravel|asphalt|concrete|pine_\\d|tree_\\d|bush_\\d|rock_\\d|bld_\\d)$/;",
    "const MAP_ART = /^(canopy|gravel|asphalt|concrete|pine_\\d|tree_\\d|bush_\\d|rock_\\d|bld_\\d|cont_\\d|ship_\\d|crane_\\d|tug_\\d)$/;")
rep("let PINES, TREES, BUSHES, ROCKS, BLDS, LEAVES, CARS,", "let PINES, TREES, BUSHES, ROCKS, BLDS, CONTS, SHIP, CRANE, TUG, LEAVES, CARS,")
rep("  for (const s of BLDS) SIL.set(s, silhouette(s, '#05070c', 0));\n",
    "  for (const s of BLDS) SIL.set(s, silhouette(s, '#05070c', 0));\n  CONTS = [0, 1, 2, 3, 4, 5, 6, 7, 8].map(i => scaled(IMG['cont_' + i], 200));\n  SHIP = scaled(IMG.ship_0, 900); CRANE = scaled(IMG.crane_0, 420); TUG = scaled(IMG.tug_0, 200);\n  for (const s of [...CONTS, SHIP, CRANE, TUG]) SIL.set(s, silhouette(s, '#05070c', 0));\n")

# ---- 5. harbor traffic: container trucks and straddle carriers among the cars
rep("  TRAFFIC_ART = TRAF_LEN.map((len, i) => carArt(i < CAR_KINDS.length ? IMG['traffic_' + i] : IMG['offroad_' + (i - CAR_KINDS.length)], len));",
    "  TRAFFIC_ART = TRAF_LEN.map((len, i) => carArt(IMG[KIND_ART[i]], len));")
rep("const OFF_WSUM = OFF_ART.reduce((t, a) => t + a[2], 0);",
"""const OFF_WSUM = OFF_ART.reduce((t, a) => t + a[2], 0);
// in the harbor: container trucks and straddle carriers among the cars
const PORT_KINDS = [[118, 110 / 390], [80, 158 / 390]].map(a => { TRAF_LEN.push(a[0]); TRAF_W.push(a[0] * a[1]); return TRAF_LEN.length - 1; });
const KIND_ART = [0, 1, 2, 3, 4].map(i => 'traffic_' + i).concat([0, 1, 2, 3, 4, 5].map(i => 'offroad_' + i), ['truck_0', 'straddle_0']);""")
rep("  if ((roadAt(s).dirt || 0) > 0.5) { let r = rand() * OFF_WSUM, j = 0; while (j < OFF_ART.length - 1 && r >= OFF_ART[j][2]) { r -= OFF_ART[j][2]; j++; } k = OFF_KINDS[j]; }",
    "  const rs = roadAt(s);\n  if ((rs.dirt || 0) > 0.5) { let r = rand() * OFF_WSUM, j = 0; while (j < OFF_ART.length - 1 && r >= OFF_ART[j][2]) { r -= OFF_ART[j][2]; j++; } k = OFF_KINDS[j]; }\n  else if ((rs.hb || 0) > 0.5 && rand() < 0.45) k = rand() < 0.7 ? PORT_KINDS[0] : PORT_KINDS[1];")

# ---- 6. drawing the harbor: the yard and the water (before the trees), the stacks, cranes and ships (after the road)
rep("// the stretches of these runs that are dirt road\nfunction dirtRuns(runs) {",
"""// the night harbor. hw / shoulder: the streets' half width and the room to the barrier; quay: from the barrier to the
// water's edge; slot: one 40-foot container's place along the street; cw: a container's width; gap: share of empty slots
const HARB = { hw: 74, shoulder: 14, quay: 120, slot: 160, cw: 40, gap: 0.12 };
function harborRuns(runs) {
  const P = road.pts, out = [];
  for (const [i0, i1] of runs) {
    let a = -1;
    for (let i = i0; i <= i1; i++) {
      const d = (P[i].hb || 0) > 0.5;
      if (d && a < 0) a = i;
      if ((!d || i === i1) && a >= 0) { out.push([a, d ? i : i - 1]); a = -1; }
    }
  }
  return out;
}
const waterSide = p => nh(p.stage || 0, 411) < 0.5 ? -1 : 1;
// the ground: concrete yard as far as you can see, worn lane paint, and on one side the quay and the dark water
function drawHarborGround(g, ch, hr) {
  const P = road.pts;
  const side = (runs, sd, a, b) => {            // a band on one side, from a to b out from the street's edge
    g.beginPath();
    for (const [i0, i1] of runs) {
      for (let i = i0; i <= i1; i++) { const p = P[i], w = sd < 0 ? p.wl : p.wr, o = sd * (w + a(p)); if (i === i0) g.moveTo(p.x + p.nx * o, p.y + p.ny * o); else g.lineTo(p.x + p.nx * o, p.y + p.ny * o); }
      for (let i = i1; i >= i0; i--) { const p = P[i], w = sd < 0 ? p.wl : p.wr, o = sd * (w + b(p)); g.lineTo(p.x + p.nx * o, p.y + p.ny * o); }
      g.closePath();
    }
  };
  g.fillStyle = '#2e3138';
  for (const sd of [-1, 1]) { side(hr, sd, () => -40, () => 560); g.fill(); }
  g.lineWidth = 3; g.strokeStyle = 'rgba(214,182,72,0.26)';
  for (const f of [150, 330, 500]) for (const sd of [-1, 1]) { pathRunsM(g, hr, p => sd * ((sd < 0 ? p.wl : p.wr) + f), () => true); g.stroke(); }
  // the water where it has room (no other street in it)
  const segs = [];
  for (const [i0, i1] of hr) {
    let a = -1;
    for (let i = i0; i <= i1; i++) {
      const p = P[i], ws = waterSide(p), q = (ws < 0 ? p.wl : p.wr) + HARB.quay;
      const ok = offRoad(p.x + p.nx * ws * (q + 90), p.y + p.ny * ws * (q + 90), 30) && offRoad(p.x + p.nx * ws * (q + 460), p.y + p.ny * ws * (q + 460), 30);
      if (ok && a < 0) a = i;
      if ((!ok || i === i1) && a >= 0) { const b = ok ? i : i - 1; if (b - a > 5) segs.push([a, b]); a = -1; }
    }
  }
  for (const sd of [-1, 1]) {
    const mine = segs.filter(([a]) => waterSide(P[a]) === sd);
    if (!mine.length) continue;
    side(mine, sd, () => HARB.quay, () => HARB.quay + 1700); g.fillStyle = '#0f2131'; g.fill();
    // the quay's edge: a concrete lip, the yellow line, bollards, old tyres hanging on the wall
    pathRunsM(g, mine, p => sd * ((sd < 0 ? p.wl : p.wr) + HARB.quay), () => true); g.lineWidth = 7; g.strokeStyle = '#80848c'; g.stroke();
    pathRunsM(g, mine, p => sd * ((sd < 0 ? p.wl : p.wr) + HARB.quay - 9), () => true); g.lineWidth = 2.2; g.strokeStyle = 'rgba(222,186,60,0.85)'; g.stroke();
    const bol = new Path2D(), tyre = new Path2D();
    for (const [i0, i1] of mine) for (let i = i0 - (i0 % 7); i <= i1; i += 7) {
      if (i < i0) continue;
      const p = P[i], w = (sd < 0 ? p.wl : p.wr) + HARB.quay, bx = p.x + p.nx * sd * (w - 3), by = p.y + p.ny * sd * (w - 3);
      bol.moveTo(bx + 2.6, by); bol.arc(bx, by, 2.6, 0, TAU);
      if (i % 21 === 0) { const tx = p.x + p.nx * sd * (w + 5), ty = p.y + p.ny * sd * (w + 5); tyre.moveTo(tx + 4, ty); tyre.arc(tx, ty, 4, 0, TAU); }
    }
    g.fillStyle = '#1d1f23'; g.fill(bol); g.lineWidth = 2; g.strokeStyle = '#121316'; g.stroke(tyre);
    // a few ripples on the water
    g.lineCap = 'round'; g.lineWidth = 1.6; g.strokeStyle = 'rgba(120,150,190,0.2)'; g.beginPath();
    for (const [i0, i1] of mine) for (let i = i0 - (i0 % 3); i <= i1; i += 3) {
      if (i < i0 || nh(i, 441) > 0.5) continue;
      const p = P[i], w = (sd < 0 ? p.wl : p.wr) + HARB.quay + 30 + nh(i, 442) * 600, x = p.x + p.nx * sd * w, y = p.y + p.ny * sd * w, l = 6 + nh(i, 443) * 14;
      g.moveTo(x - p.tx * l, y - p.ty * l); g.lineTo(x + p.tx * l, y + p.ty * l);
    }
    g.stroke(); g.lineCap = 'butt';
  }
  return segs;
}
// is this rectangle (centre, angle, length, width) clear of every street and lot?
function clearRect(x, y, rot, L, W, gap) {
  const c = Math.cos(rot), s = Math.sin(rot);
  for (const [u, v] of [[0, 0], [1, 1], [1, -1], [-1, 1], [-1, -1]]) {
    const hx = u * L / 2, hy = v * W / 2;
    if (!offRoad(x + c * hx - s * hy, y + s * hx + c * hy, gap)) return false;
  }
  return true;
}
// standing things: container stacks along the streets (one row on the water side), cranes over the blocks, ships and tugs
function drawHarborProps(g, ch, hr, segs) {
  const P = road.pts;
  const put = (img, x, y, rot, L, h, a) => { const sh = SIL.get(img); drawSpriteWorld(g, ch, sh, x + 3 * h, y + 4 * h, L * sh.k, rot, 0.55); drawSpriteWorld(g, ch, img, x, y, L, rot, a || 1); };
  for (const [i0, i1] of hr) {
    const ws = waterSide(P[i0]);
    for (const sd of [-1, 1]) {
      const j0 = Math.floor(P[i0].s / HARB.slot), j1 = Math.ceil(P[i1].s / HARB.slot);
      for (let j = j0; j <= j1; j++) {
        const ic = i0 + Math.round(((j + 0.5) * HARB.slot - P[i0].s) / DS);
        if (ic < i0 || ic > i1) continue;
        const p = P[ic], id = j * 2 + (sd > 0 ? 1 : 0);
        if (Math.abs(p.ks || 0) > 0.003 || nh(id, 401) < HARB.gap) continue;     // not in the tight corners; now and then an empty slot
        const rows = sd === ws ? 1 : 1 + ((nh(id, 402) * 3) | 0), w = sd < 0 ? p.wl : p.wr, rot = Math.atan2(p.ty, p.tx);
        for (let k = 0; k < rows; k++) {
          const lat = sd * (w + 8 + HARB.cw / 2 + k * (HARB.cw + 3)), x = p.x + p.nx * lat, y = p.y + p.ny * lat;
          if (!clearRect(x, y, rot, HARB.slot - 8, HARB.cw, 2)) continue;
          const q = id * 4 + k, h = 1 + ((nh(q, 404) * 3) | 0);           // stacked 1 to 3 high: the taller, the longer its shadow
          if (nh(q, 403) < 0.2) for (const u of [-0.25, 0.25]) put(CONTS[7 + ((nh(q * 2 + (u > 0), 406) * 2) | 0)], x + p.tx * u * HARB.slot, y + p.ty * u * HARB.slot, rot, HARB.slot / 2 - 6, h);
          else put(CONTS[(nh(q, 405) * 7) | 0], x, y, rot, HARB.slot - 10, h);
        }
      }
      // a gantry crane over the stacks now and then (on the land side)
      if (sd === ws) continue;
      const m0 = Math.floor(P[i0].s / 900), m1 = Math.ceil(P[i1].s / 900);
      for (let m = m0; m <= m1; m++) {
        if (nh(m * 2 + (sd > 0), 431) > 0.5) continue;
        const ic = i0 + Math.round(((m + 0.5) * 900 - P[i0].s) / DS);
        if (ic - 20 < i0 || ic + 20 > i1 || Math.abs(P[ic - 20].a - P[ic + 20].a) > 0.12) continue;
        const p = P[ic], w = sd < 0 ? p.wl : p.wr, L = 300, D = L * CRANE.height / CRANE.width, lat = sd * (w + 14 + D / 2);
        const x = p.x + p.nx * lat, y = p.y + p.ny * lat, rot = Math.atan2(p.ty, p.tx);
        if (!clearRect(x, y, rot, L, D, 2)) continue;
        const sh = SIL.get(CRANE); drawSpriteWorld(g, ch, sh, x + 16, y + 21, L * sh.k, rot, 0.45); drawSpriteWorld(g, ch, CRANE, x, y, L, rot, 1);
      }
    }
  }
  // ships along the quays, and tugs
  for (const [a, b] of segs) {
    const ws = waterSide(P[a]);
    for (let m = Math.floor(P[a].s / 1500); m <= Math.ceil(P[b].s / 1500); m++) {
      const ic = a + Math.round(((m + 0.5) * 1500 - P[a].s) / DS);
      if (ic < a || ic > b) continue;
      const p = P[ic], w = (ws < 0 ? p.wl : p.wr) + HARB.quay, rot = Math.atan2(p.ty, p.tx);
      if (nh(m, 421) < 0.65) {                 // a ship moored along the quay
        const L = 760, D = L * SHIP.height / SHIP.width, lat = ws * (w + 14 + D / 2), x = p.x + p.nx * lat, y = p.y + p.ny * lat;
        if (clearRect(x, y, rot, L, D, 40)) { const sh = SIL.get(SHIP); drawSpriteWorld(g, ch, sh, x + 9, y + 12, L * sh.k, rot + (nh(m, 422) < 0.5 ? Math.PI : 0), 0.45); drawSpriteWorld(g, ch, SHIP, x, y, L, rot + (nh(m, 422) < 0.5 ? Math.PI : 0), 1); continue; }
      }
      const L = 120, D = L * TUG.height / TUG.width, lat = ws * (w + 40 + D / 2), x = p.x + p.nx * lat, y = p.y + p.ny * lat, r2 = rot + Math.PI / 2 + (nh(m, 423) - 0.5) * 0.6;
      if (clearRect(x, y, r2, L, D, 30)) { const sh = SIL.get(TUG); drawSpriteWorld(g, ch, sh, x + 4, y + 5, L * sh.k, r2, 0.45); drawSpriteWorld(g, ch, TUG, x, y, L, r2, 1); }
    }
  }
  worldXf(g, ch);
}
// the stretches of these runs that are dirt road
function dirtRuns(runs) {""")

# hook it into the night bake
rep("  const blds = buildingsIn(runs, X0, Y0, E);\n  if (blds.length) drawBuildings(g, ch, blds);\n",
    "  const hr = harborRuns(runs), segs = hr.length ? drawHarborGround(g, ch, hr) : [];\n  const blds = buildingsIn(runs, X0, Y0, E);\n  if (blds.length) drawBuildings(g, ch, blds);\n")
rep("    const p = P[i];\n    for (const side of [-1, 1]) {\n      const r1 = nh(i, side + 11), r2 = nh(i, side + 23), r3 = nh(i, side + 37);",
    "    const p = P[i];\n    if (p.hb > 0.5) continue;                   // no forest in the harbor\n    for (const side of [-1, 1]) {\n      const r1 = nh(i, side + 11), r2 = nh(i, side + 23), r3 = nh(i, side + 37);")
rep("  if (!b || !p || p.stage === undefined) return null;", "  if (!b || !p || p.stage === undefined || p.hb > 0.3) return null;")
rep("      if (i < 0 || nh(i, 71) > 0.09) continue;", "      if (i < 0 || nh(i, 71) > 0.09 || P[i].hb > 0.5) continue;")
# paint: white dashes down the middle in the harbor, no orange line, no kerbs or chevrons there; concrete barriers
rep("  pathRunsM(g, runs, () => 0, paved); g.lineWidth = 3.2; g.strokeStyle = 'rgba(244,168,48,0.95)'; g.stroke();",
    "  pathRunsM(g, runs, () => 0, p => paved(p) && !(p.hb > 0.5)); g.lineWidth = 3.2; g.strokeStyle = 'rgba(244,168,48,0.95)'; g.stroke();\n  pathRunsM(g, runs, () => 0, p => p.hb > 0.5); g.setLineDash([16, 18]); g.lineWidth = 3; g.strokeStyle = 'rgba(240,240,236,0.85)'; g.stroke(); g.setLineDash([]);")
rep("    const keep = p => p.k > 0.0042 && side === Math.sign(p.ks) && !(p.dirt > 0.5);", "    const keep = p => p.k > 0.0042 && side === Math.sign(p.ks) && !(p.dirt > 0.5) && !(p.hb > 0.5);")
rep("    const keep = p => p.k > 0.0055 && side === -Math.sign(p.ks);", "    const keep = p => p.k > 0.0055 && side === -Math.sign(p.ks) && !(p.hb > 0.5);")
rep("    const keep = p => !padHalfWidth(p.s), metal = p => keep(p) && !(p.dirt > 0.5), wood = p => keep(p) && p.dirt > 0.5;",
    "    const keep = p => !padHalfWidth(p.s), metal = p => keep(p) && !(p.dirt > 0.5) && !(p.hb > 0.5), wood = p => keep(p) && p.dirt > 0.5, conc = p => keep(p) && p.hb > 0.5;")
rep("    pathRunsM(g, runs, off, wood); g.lineWidth = 3.4; g.strokeStyle = '#7a5a3c'; g.stroke();          // out on the dirt: an old wooden fence",
    "    pathRunsM(g, runs, off, conc); g.lineWidth = 6; g.strokeStyle = '#8b8f97'; g.stroke();            // in the harbor: concrete barriers\n    g.setLineDash([1.6, 22]); g.lineWidth = 6.4; g.strokeStyle = 'rgba(28,30,34,0.85)'; g.stroke(); g.setLineDash([]);\n    pathRunsM(g, runs, off, wood); g.lineWidth = 3.4; g.strokeStyle = '#7a5a3c'; g.stroke();          // out on the dirt: an old wooden fence")
rep("  const [padLamps, vends] = padLights(pads), lamps = lampsIn(runs).concat(padLamps);",
    "  if (hr.length) drawHarborProps(g, ch, hr, segs);\n  const [padLamps, vends] = padLights(pads), lamps = lampsIn(runs).concat(padLamps);")
# floodlight masts in the harbor
rep("    if (padAt(p.x, p.y, 20) || (p.dirt > 0.3 && b % 3)) continue;   // out on the dirt only every third lamp\n",
    "    if (padAt(p.x, p.y, 20) || (p.dirt > 0.3 && b % 3)) continue;   // out on the dirt only every third lamp\n    if (p.hb > 0.5) {                          // the harbor: tall floodlight masts, sodium orange and cold white\n      const o = side * (w + 26);\n      out.push({ px: p.x + p.nx * o, py: p.y + p.ny * o, lx: p.x + p.nx * o, ly: p.y + p.ny * o, r: 340, k: 1, mast: true, col: b % 2 ? 'rgba(255,176,96,' : 'rgba(214,228,255,' });\n      continue;\n    }\n")
rep("  for (const L of lamps) {                      // lamp posts and the arm reaching over the road\n    g.lineCap = 'round';",
    "  for (const L of lamps) {                      // lamp posts and the arm reaching over the road\n    if (L.mast) { g.fillStyle = 'rgba(0,0,0,0.55)'; g.fillRect(L.px - 2, L.py - 1, 12, 9); g.fillStyle = '#3a3d45'; g.fillRect(L.px - 4.5, L.py - 4.5, 9, 9); continue; }\n    g.lineCap = 'round';")
rep("    gr.addColorStop(0, NIGHT.lampCol + 0.95 * L.k + ')'); gr.addColorStop(0.35, NIGHT.lampCol + 0.55 * L.k + ')'); gr.addColorStop(0.7, NIGHT.lampCol + 0.16 * L.k + ')'); gr.addColorStop(1, NIGHT.lampCol + '0)');",
    "    const lc = L.col || NIGHT.lampCol;\n    gr.addColorStop(0, lc + 0.95 * L.k + ')'); gr.addColorStop(0.35, lc + 0.55 * L.k + ')'); gr.addColorStop(0.7, lc + 0.16 * L.k + ')'); gr.addColorStop(1, lc + '0)');")
rep("  for (const L of lamps) {\n    g.globalAlpha = 0.85; g.drawImage(GLOW, L.lx - 13, L.ly - 13, 26, 26);",
    "  for (const L of lamps) {\n    if (L.mast) { g.globalAlpha = 0.9; g.drawImage(GLOW, L.px - 22, L.py - 22, 44, 44); g.globalAlpha = 1; g.fillStyle = '#fffbe8'; g.fillRect(L.px - 3, L.py - 3, 6, 6); continue; }\n    g.globalAlpha = 0.85; g.drawImage(GLOW, L.lx - 13, L.ly - 13, 26, 26);")
open(p, 'w').write(s)
print('ok')
