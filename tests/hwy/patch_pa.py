# highway parking areas beside the road (off the lanes); tunnels at both ends of the bridge (no merging traffic)
p = '/home/claude/drift/game/index.html'
s = open(p).read()
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, (old[:90], n)
    s = s.replace(old, new)

# ---- settings
rep("""const HWY = { lane: 54, n: 4, shL: 16, shR: 10, med: 16, ramp: 260, shore: 230, stage: 14000, pw: 430, offLot: 44, vTop: 1.3 };""",
    """const HWY = { lane: 54, n: 4, shL: 16, shR: 10, med: 16, ramp: 260, shore: 600, stage: 14000, pw: 430, offLot: 44, vTop: 1.3 };
// a parking area on the highway stands beside it on the left, off the lanes (the traffic goes by it): the lot `gap`
// out from the carriageway's edge, a paved apron between them that runs on `flat` past each end of the lot, then
// tapers back into the carriageway over `taper` (the way in, the way out)
const PA = { gap: 34, flat: 120, taper: 380 };
// the tunnels: at each end of the bridge the highway goes into the hill (both carriageways, side by side); the mountain
// road comes out of it `len` further on. Anything in one is hidden under the hill
const TUN = { len: 300 };""")
rep("""// the highway: a bay bridge at night. Four lanes your way (lane wide each); Japan drives on the left, so the other
// way's four lanes run beside yours on the right, past a wall down the middle (med); the sea far below. shL/shR: the
// shoulders, left and by the wall; the bridge starts `shore` past the lot its stage starts at (the lot is on land) and
// ends as far before the lot it ends at, widening over `ramp`; stage: how long it runs at least; pw: room kept clear
// of it when the road is laid; offLot: the other carriageway moves over this much by a lot, to make room for it;
// vTop: the drivers' top speed there (× the usual)""",
"""// the highway: a bay bridge at night. Four lanes your way (lane wide each); Japan drives on the left, so the other
// way's four lanes run beside yours on the right, past a wall down the middle (med); the sea far below. shL/shR: the
// shoulders, left and by the wall; the bridge starts `shore` past the lot its stage starts at (the lot is on land) and
// ends as far before the lot it ends at, the road widening over `ramp` (under the hill, in the tunnel); stage: how long
// it runs at least; pw: room kept clear of it when the road is laid; offLot: the other carriageway moves over this
// much by a lot astride the road, to make room for it; vTop: the drivers' top speed there (× the usual)""")

# ---- the lots: the PA put beside the road once it's known the stage goes on past it
rep("""  if (gen.sincePad > gen.nextPad && tryFeature(rPad)) { gen.sincePad = 0; gen.nextPad = 4200 + r() * 2800; stageLot(); return; }""",
    """  if (gen.sincePad > gen.nextPad && tryFeature(rPad)) {
    gen.sincePad = 0; gen.nextPad = 4200 + r() * 2800;
    const st = gen.stageType; stageLot();
    if (st === 3 && gen.stageType === 3) padAside(road.pads[road.pads.length - 1]);   // (a lot out on the bridge: a PA beside it)
    return;
  }""")
rep("""    circles: [{ x: c.x - c.tx * off, y: c.y - c.ty * off, r: 88 }, { x: c.x + c.tx * off, y: c.y + c.ty * off, r: 88 }], aiDone: hw || undefined
  });""", """    circles: [{ x: c.x - c.tx * off, y: c.y - c.ty * off, r: 88 }, { x: c.x + c.tx * off, y: c.y + c.ty * off, r: 88 }], off: 0
  });""")
rep("""function rPad() {
  // a mountain parking lot (drifters' spot) beside a short straight climb (on the highway: a parking area, come to
  // round a big gentle bend; no donuts there, with all that traffic going through)""",
"""function rPad() {
  // a mountain parking lot (drifters' spot) beside a short straight climb (on the highway: a parking area, come to
  // round a big gentle bend)""")
rep("""function padHalfWidth(s) {
  let w = 0;
  for (let k = road.pads.length - 1; k >= 0; k--) {
    const pd = road.pads[k];
    if (pd.s - s > 700) continue;
    if (s - pd.s > 700) break;
    const u = Math.abs(s - pd.s), R = pd.hw + 20, a = pd.hl - pd.hw;
    if (u <= a) w = Math.max(w, R);
    else if (u < a + R) { const q = u - a; w = Math.max(w, Math.sqrt(R * R - q * q)); }
  }
  return w;
}""",
"""// how far out the lots reach at s, each side of the road's middle: [left, right] (a lot astride the road: as far both
// ways; a PA beside the highway: its far edge, on the left only, its apron tapering away past its ends)
const PW = [0, 0];
function padWidths(s) {
  PW[0] = PW[1] = 0;
  for (let k = road.pads.length - 1; k >= 0; k--) {
    const pd = road.pads[k];
    if (pd.s - s > 1300) continue;
    if (s - pd.s > 1300) break;
    const u = Math.abs(s - pd.s);
    if (pd.off) {
      const e = pd.hl + PA.flat, f = u <= e ? 1 : smooth(clamp(1 - (u - e) / PA.taper, 0, 1));
      if (f > 0) PW[0] = Math.max(PW[0], (pd.hw + 20 - pd.off) * f);
      continue;
    }
    const R = pd.hw + 20, a = pd.hl - pd.hw;
    let w = 0;
    if (u <= a) w = R; else if (u < a + R) { const q = u - a; w = Math.sqrt(R * R - q * q); }
    if (w > PW[0]) PW[0] = w; if (w > PW[1]) PW[1] = w;
  }
  return PW;
}
function padHalfWidth(s) { const w = padWidths(s); return Math.max(w[0], w[1]); }
// a lot out on the bridge, moved off the road to its left (its circles, its bays with it: they're all its own)
function padAside(pd) {
  const off = -(HWY.hw + HWY.shL + PA.gap + pd.hw);
  pd.off = off; pd.x += pd.nx * off; pd.y += pd.ny * off;
  for (const c of pd.circles) { c.x += pd.nx * off; c.y += pd.ny * off; }
}
// the tunnels' stretches of road: [from, to] (s), from the highway's stretches
function tunnelAt(s) {
  for (let k = gen.hwy.length - 1; k >= 0; k--) {
    const r = gen.hwy[k], a = r[0] + HWY.ramp / 2, b = r[1] - HWY.ramp / 2;
    if (s > a - TUN.len && s < a) return true;
    if (isFinite(b) && s > b && s < b + TUN.len) return true;
  }
  return false;
}
function tunnelKind(s) {             // 0: not in one; -1: the one into the bridge's start; 1: the one off its end
  for (let k = gen.hwy.length - 1; k >= 0; k--) {
    const r = gen.hwy[k], a = r[0] + HWY.ramp / 2, b = r[1] - HWY.ramp / 2;
    if (s > a - TUN.len && s < a) return -1;
    if (isFinite(b) && s > b && s < b + TUN.len) return 1;
  }
  return 0;
}
function tunnelsNear(s0, s1) {
  const out = [];
  for (const r of gen.hwy) {
    const a = r[0] + HWY.ramp / 2, b = r[1] - HWY.ramp / 2;
    if (a > s0 - TUN.len && a - TUN.len < s1) out.push([a - TUN.len, a, -1]);           // (land below it: the way in)
    if (isFinite(b) && b + TUN.len > s0 && b < s1) out.push([b, b + TUN.len, 1]);     // (land above it: the way out)
  }
  return out;
}""")
rep("""    const pw = padHalfWidth(s);
    let tl = up < 0 ? 1 : 0, tr = up > 0 ? 1 : 0;""",
    """    const PWs = padWidths(s), pwl = PWs[0], pwr = PWs[1], pw = Math.max(pwl, pwr);
    let tl = up < 0 ? 1 : 0, tr = up > 0 ? 1 : 0;""")
# the road at full width right to the shore (it narrows in the tunnel)
rep("""    const hwT = lerp(ROAD_HW + 18 * smooth(clamp((p.k - 0.0035) / 0.003, 0, 1)), HWY.hw, hy);
    p.hw = prev ? lerp(prev.hw, hwT, 0.18) : hwT;
    p.wl = Math.max(p.hw + lerp(SHOULDER, HWY.shL, hy), pw); p.wr = Math.max(p.hw + lerp(SHOULDER, HWY.shR, hy), pw);""",
"""    const hyW = clamp(hy * 2, 0, 1);                       // (full width by the shore: it narrows in the tunnel)
    const hwT = lerp(ROAD_HW + 18 * smooth(clamp((p.k - 0.0035) / 0.003, 0, 1)), HWY.hw, hyW);
    p.hw = prev && hyW < 0.999 ? lerp(prev.hw, hwT, 0.18) : hwT;
    p.wl = Math.max(p.hw + lerp(SHOULDER, HWY.shL, hyW), pwl); p.wr = Math.max(p.hw + lerp(SHOULDER, HWY.shR, hyW), pwr);""")
rep("""    const pd = road.pads[k];
    if (pd.s - s > 1200) continue;
    if (s - pd.s > 1200) break;
    m = Math.max(m, smooth(clamp(1 - (Math.abs(s - pd.s) - pd.hl - 80) / 420, 0, 1)));""",
    """    const pd = road.pads[k];
    if (pd.s - s > 1200) continue;
    if (s - pd.s > 1200) break;
    if (pd.off) continue;                                  // (a PA beside the road: nothing to make room for)
    m = Math.max(m, smooth(clamp(1 - (Math.abs(s - pd.s) - pd.hl - 80) / 420, 0, 1)));""")
# towers: well clear of any lot
rep("""    if (hwyAt(p.s - 900) < 0.99 || hwyAt(p.s + 900) < 0.99 || lotNear(p.s - 500) > 0 || lotNear(p.s + 500) > 0 || Math.abs(p.ks || 0) > 0.0007) continue;""",
    """    if (hwyAt(p.s - 900) < 0.99 || hwyAt(p.s + 900) < 0.99 || road.pads.some(pd => Math.abs(pd.s - p.s) < 1300) || Math.abs(p.ks || 0) > 0.0007) continue;""")

# ---- the bake: the land road stops at the tunnels (the hill over them), portals at their mouths
rep("""  const runs = sea ? splitRuns(allRuns)[0] : allRuns, hruns = sea ? splitRuns(roadRuns(X0 - 440, Y0 - 440, X0 + E + 440, Y0 + E + 440))[1] : [];""",
    """  const runs = cutTunnels(sea ? splitRuns(allRuns)[0] : allRuns), hruns = sea ? splitRuns(roadRuns(X0 - 440, Y0 - 440, X0 + E + 440, Y0 + E + 440))[1] : [];""")
rep("""// the road split into land (as before) and bridge (each run cut where it goes out over the sea, a point of overlap)""",
    """// the land road without the bits in the tunnels (only the hill shows there)
function cutTunnels(runs) {
  if (!gen.hwy.length) return runs;
  const P = road.pts, out = [];
  for (const [i0, i1] of runs) {
    let st = -1;
    for (let i = i0; i <= i1 + 1; i++) {
      const inT = i <= i1 && tunnelAt(P[i].s);
      if (i <= i1 && !inT) { if (st < 0) st = i; continue; }
      if (st >= 0) { out.push([st, i - 1]); st = -1; }
    }
  }
  return out;
}
// the road split into land (as before) and bridge (each run cut where it goes out over the sea, a point of overlap)""")
# the mountain road's tunnel mouths (where it goes into the hill and comes out of it)
rep("""  const deckL = hruns.length ? deckLamps(hruns) : [];""",
    """  for (const [a, b, land] of tunnelsNear(-1e12, 1e12)) {                              // the mountain road's tunnel mouth
    const sm = land < 0 ? a : b;
    if (sm > road.pts[road.fin - 1].s - 20 || sm < road.pts[road.trimmed || 0].s + 20) continue;
    const q = roadAt(sm);
    if (q.x < X0 - 300 || q.y < Y0 - 300 || q.x > X0 + E + 300 || q.y > Y0 + E + 300) continue;
    drawPortal(g, q, -(q.wl + 14), q.wr + 14, -land);
  }
  const deckL = hruns.length ? deckLamps(hruns) : [];""")
rep("""// the bridge's shore ends: where the other carriageway goes into the hill (a tunnel), from the highway's stretches
function deckPortals(X0, Y0, E) {
  const out = [];
  for (const r of gen.hwy) for (const [sh, land] of [[r[0] + HWY.ramp / 2, -1], [r[1] - HWY.ramp / 2, 1]]) {
    if (!isFinite(sh) || sh > road.pts[road.fin - 1].s - 20 || sh < road.pts[road.trimmed || 0].s + 20) continue;
    const q = roadAt(sh), o = q.onc, x = q.x + q.nx * o, y = q.y + q.ny * o;
    if (x < X0 - 300 || y < Y0 - 300 || x > X0 + E + 300 || y > Y0 + E + 300) continue;
    out.push({ x: q.x, y: q.y, tx: q.tx, ty: q.ty, nx: q.nx, ny: q.ny, o, land });
  }
  return out;
}""",
"""// the bridge's shore ends: where both carriageways go into the hill (the tunnels), from the highway's stretches
function deckPortals(X0, Y0, E) {
  const out = [];
  for (const r of gen.hwy) for (const [sh, land] of [[r[0] + HWY.ramp / 2, -1], [r[1] - HWY.ramp / 2, 1]]) {
    if (!isFinite(sh) || sh > road.pts[road.fin - 1].s - 20 || sh < road.pts[road.trimmed || 0].s + 20) continue;
    const q = roadAt(sh);
    if (q.x < X0 - 500 || q.y < Y0 - 500 || q.x > X0 + E + 500 || q.y > Y0 + E + 500) continue;
    out.push({ x: q.x, y: q.y, tx: q.tx, ty: q.ty, nx: q.nx, ny: q.ny, a: -(q.wl + 14), b: q.wr + 14, land });                         // yours
    out.push({ x: q.x, y: q.y, tx: q.tx, ty: q.ty, nx: q.nx, ny: q.ny, a: q.onc - HWY.hw - HWY.shR - 14, b: q.onc + HWY.hw + HWY.shL + 14, land });   // theirs
  }
  return out;
}
// a tunnel's mouth, from across a to b at road point q: the concrete portal (on the hill's side: `into` +1 = further up
// the road), the dark going in
function drawPortal(g, q, a, b, into) {
  const at = (u, v) => [q.x + q.nx * u + q.tx * v, q.y + q.ny * u + q.ty * v];
  const quad = (v0, v1) => { g.beginPath(); for (const [u, v] of [[a, v0], [b, v0], [b, v1], [a, v1]]) { const [x, y] = at(u, v); g.lineTo(x, y); } g.closePath(); };
  const [gx0, gy0] = at(0, 0), [gx1, gy1] = at(0, -into * 70), gr = g.createLinearGradient(gx0, gy0, gx1, gy1);
  gr.addColorStop(0, 'rgba(4,4,6,0.8)'); gr.addColorStop(1, 'rgba(4,4,6,0)');
  quad(0, -into * 70); g.fillStyle = gr; g.fill();
  quad(0, into * 24); g.fillStyle = '#6d6c69'; g.fill();
  quad(into * 3, into * 24); g.fillStyle = '#8b8984'; g.fill();
  quad(0, into * 2.5); g.fillStyle = '#2a2a2c'; g.fill();
}""")
rep("""  // where the other carriageway goes into the hill: the tunnel's mouth (the concrete portal, the dark going in)
  for (const t of deckPortals(X0, Y0, E)) {
    const at = (u, v) => [t.x + t.nx * u + t.tx * v, t.y + t.ny * u + t.ty * v], a = t.o - HWY.hw - HWY.shR - 14, b = t.o + HWY.hw + HWY.shL + 14;
    const quad = (v0, v1) => { g.beginPath(); for (const [u, v] of [[a, v0], [b, v0], [b, v1], [a, v1]]) { const [x, y] = at(u, v); g.lineTo(x, y); } g.closePath(); };
    const [gx0, gy0] = at(0, 0), [gx1, gy1] = at(0, -t.land * 70), gr = g.createLinearGradient(gx0, gy0, gx1, gy1);
    gr.addColorStop(0, 'rgba(4,4,6,0.8)'); gr.addColorStop(1, 'rgba(4,4,6,0)');
    quad(0, -t.land * 70); g.fillStyle = gr; g.fill();
    quad(0, t.land * 24); g.fillStyle = '#6d6c69'; g.fill();
    quad(t.land * 3, t.land * 24); g.fillStyle = '#8b8984'; g.fill();
    quad(0, t.land * 2.5); g.fillStyle = '#2a2a2c'; g.fill();
  }""",
"""  // where both carriageways go into the hill: the tunnels' mouths (the concrete portals, the dark going in)
  for (const t of deckPortals(X0, Y0, E)) drawPortal(g, t, t.a, t.b, t.land);""")

# ---- the deck round a PA: the apron (paved), the edge line dashed along it, the wall round it all
rep("""  rib(p => -(p.hw + HWY.shL), p => p.hw + HWY.shR); g.fillStyle = asp; g.fill(); g.fillStyle = 'rgba(8,8,12,0.16)'; g.fill();""",
    """  rib(p => -(p.hw + HWY.shL), p => p.hw + HWY.shR); g.fillStyle = asp; g.fill(); g.fillStyle = 'rgba(8,8,12,0.16)'; g.fill();
  rib(p => -(p.wl - 0.5), p => -Math.min(p.wl - 0.5, p.hw + HWY.shL)); g.fillStyle = asp; g.fill(); g.fillStyle = 'rgba(8,8,12,0.2)'; g.fill();   // (a PA's apron)""")
rep("""  g.lineWidth = 2.6; g.strokeStyle = DECK.line;
  for (const off of [p => -p.hw, p => p.hw, p => oncIn(p) + HWY.shR, p => oncOut(p) - HWY.shL]) { line(off); g.stroke(); }""",
"""  g.lineWidth = 2.6; g.strokeStyle = DECK.line;
  const apron = p => p.wl > p.hw + HWY.shL + 6;
  line(p => -p.hw, p => !apron(p)); g.stroke();
  for (const off of [p => p.hw, p => oncIn(p) + HWY.shR, p => oncOut(p) - HWY.shL]) { line(off); g.stroke(); }
  g.lineWidth = 4.2; g.beginPath();                          // by a PA: a broad broken line (the lane you can leave by)
  for (const [i0, i1] of runs) {
    let open = false;
    for (let i = i0; i <= i1; i++) {
      const p = P[i];
      if (!apron(p) || (p.s % 36 + 36) % 36 > 20) { open = false; continue; }
      const x = p.x - p.nx * p.hw, y = p.y - p.ny * p.hw;
      if (!open) { g.moveTo(x, y); open = true; } else g.lineTo(x, y);
    }
  }
  g.stroke();""")
rep("""  const open = p => padHalfWidth(p.s) < p.hw + HWY.shL;
  wall(p => -(p.wl + 3), open, 1);""", """  wall(p => -(p.wl + 3), () => true, 1);                    // (round a PA too: it's inside the wall)""")
rep("""  if (pads.length) {
    g.save(); g.beginPath(); g.rect(X0 - 10, Y0 - 10, E + 20, E + 20);
    for (const [i0, i1] of runs) {                       // (not across the carriageway, where the road runs through)
      for (let i = i0; i <= i1; i++) { const p = P[i], o = -(p.hw + HWY.shL + 2); if (i === i0) g.moveTo(p.x + p.nx * o, p.y + p.ny * o); else g.lineTo(p.x + p.nx * o, p.y + p.ny * o); }
      for (let i = i1; i >= i0; i--) { const p = P[i], o = p.hw + HWY.shR + 2; g.lineTo(p.x + p.nx * o, p.y + p.ny * o); }
      g.closePath();
    }
    g.clip('evenodd');
    for (const pd of pads) {
      stadium(g, pd, 18); g.lineWidth = 6; g.strokeStyle = DECK.para; g.stroke();
      stadium(g, pd, 16.8); g.lineWidth = 2; g.strokeStyle = DECK.paraTop; g.stroke();
    }
    g.restore();
  }
  for (const pd of pads) drawPadMarks(g, pd);""", """  for (const pd of pads) drawPadMarks(g, pd);""")
rep("""      if (Math.floor((P[i - 1].s + ph) / 50) === Math.floor((p.s + ph) / 50) || padHalfWidth(p.s) > p.hw + HWY.shL) continue;""",
    """      if (Math.floor((P[i - 1].s + ph) / 50) === Math.floor((p.s + ph) / 50)) continue;""")
rep("""    const sd = nh(Math.round(pd.s), 5) < 0.5 ? -1 : 1, off = pd.hw + 11;""",
    """    const sd = pd.off ? -1 : nh(Math.round(pd.s), 5) < 0.5 ? -1 : 1, off = pd.hw + 11;     // (a PA's: on its far side)""")

# ---- bays as offsets across the road (the police waiting in one), lots with cars in them
rep("""        const ss = pd.s + sp.u, lat = spotLat(pd, sp), r = roadAt(ss);
        if (!offScreen(r.x + r.nx * lat, r.y + r.ny * lat)) continue;
        const c = copNew('parked', ss, lat, 1, 0, true);""",
    """        const ss = pd.s + sp.u, lat = (pd.off || 0) + spotLat(pd, sp), r = roadAt(ss);
        if (!offScreen(r.x + r.nx * lat, r.y + r.ny * lat)) continue;
        const c = copNew('parked', ss, lat, 1, 0, true);""")
rep("""function trafficInLot(pd) {         // a car moving about in this lot, or parked in it
  for (const tc of TRAF.cars) if (tc.live && Math.abs(tc.s - pd.s) < pd.hl + 30) return true;
  return false;
}""",
"""function trafficInLot(pd) {         // a car moving about in this lot, or parked in it (a PA: not the traffic going by)
  for (const tc of TRAF.cars) if (tc.live && Math.abs(tc.s - pd.s) < pd.hl + 30 && (!pd.off || tc.lat < pd.off + pd.hw + 20)) return true;
  return false;
}""")
# ---- your stop: the near bays; on a PA nothing to wait for (the pull-out stays in it); the lane next to it clear
rep("""  const S = padSpots(pd), side = roadInfo(car.x, car.y, car.hint).lat >= 0 ? 1 : -1;""",
    """  const S = padSpots(pd), side = roadInfo(car.x, car.y, car.hint).lat - (pd.off || 0) >= 0 ? 1 : -1;""")
rep("""  for (const tc of TRAF.cars) { if (!tc.live || tc.v <= 5) continue; const dd = tc.s - (pd.s + sp.u); if ((hw ? dd > -120 && dd < 160 : Math.abs(dd) < 220) && tc.lat * sp.side > edge) return false; }""",
    """  for (const tc of TRAF.cars) { if (!tc.live || tc.v <= 5) continue; const dd = tc.s - (pd.s + sp.u); if ((hw ? dd > -160 && dd < 120 : Math.abs(dd) < 220) && (pd.off ? tc.lat < -HWY.lane : tc.lat * sp.side > edge)) return false; }""")
rep("""function cpClear() {                // the road it pulls out onto: nothing coming down at it, nothing coming up behind it
  const s0 = CP.pd.s + CP.sp.u;""",
    """function cpClear() {                // the road it pulls out onto: nothing coming down at it, nothing coming up behind it
  if (CP.pd.off) return true;        // (a PA: it pulls out across its own apron)
  const s0 = CP.pd.s + CP.sp.u;""")
# ---- donuts in a PA: over to it in good time
rep("""    if (toC < 560) { AI.latT = -AI.padDir * R; car.cruiseMul = ORBIT.speed; }""",
    """    if (toC < (pd.off ? 1000 : 560)) { AI.latT = (pd.off || 0) - AI.padDir * R; car.cruiseMul = ORBIT.speed; }""")
# ---- a race from a PA: the line in the PA itself (out of the traffic), the cars roll to it from their bays
rep("""  RACE.s0 = pd.s + pd.hl + RACEK.line;
  ensureRoadTo(RACE.s0 + 2600); finalizeWidths();""",
    """  RACE.lat0 = pd.off || 0; RACE.s0 = RACE.lat0 ? pd.s + pd.hl - 40 : pd.s + pd.hl + RACEK.line;
  ensureRoadTo(RACE.s0 + 2600); finalizeWidths();""")
rep("""  const myLat = (car.x - pd.x) * pd.nx + (car.y - pd.y) * pd.ny, side = myLat >= bv ? 1 : -1, r = roadAt(RACE.s0 - 30);
  const lx = r.x, ly = r.y, nx = r.nx, ny = r.ny, tx = r.tx, ty = r.ty;""",
    """  const myLat = (car.x - pd.x) * pd.nx + (car.y - pd.y) * pd.ny, side = myLat >= bv ? 1 : -1, r = roadAt(RACE.s0 - 30);
  const lx = r.x + r.nx * RACE.lat0, ly = r.y + r.ny * RACE.lat0, nx = r.nx, ny = r.ny, tx = r.tx, ty = r.ty;""")
rep("""  for (let j = 0; j < S.length; j++) {
    const r = roadAt(S[j]), x = r.x, y = r.y, nx = r.nx, ny = r.ny, tx = r.tx, ty = r.ty, hw = r.hw - 3;""",
    """  for (let j = 0; j < S.length; j++) {
    const r = roadAt(S[j]), c0 = j ? 0 : RACE.lat0 || 0, x = r.x + r.nx * c0, y = r.y + r.ny * c0, nx = r.nx, ny = r.ny, tx = r.tx, ty = r.ty, hw = c0 ? 70 : r.hw - 3;""")
rep("""const RACE = { state: '', t: 0, pd: null, e: null, i: -1, bet: 0, opp: null, sMe: null, sOp: null, s0: 0, st0: 1,""",
    """const RACE = { state: '', t: 0, pd: null, e: null, i: -1, bet: 0, opp: null, sMe: null, sOp: null, s0: 0, lat0: 0, st0: 1,""")

# ---- traffic and the tunnels: the highway's goes into the hill and is gone (no squeezing four lanes into one); the
# mountain road's too; some come out of the start tunnel onto the bridge
rep("""    // onto the bridge: into a lane of the highway; off it at the far end: back to a one-lane road (out of sight: gone);
    // one coming down the other way toward the bridge: gone before it gets there
    if (!tc.hwy && tc.dir > 0 && hwyAt(tc.s) > 0.97 && hwyAt(tc.s + 400) > 0.97) { tc.hwy = true; tc.lane = clamp(Math.round((tc.lat + HWY.hw) / HWY.lane - 0.5), 0, HWY.n - 1); tc.lcT = TRAFH.lc[0]; tc.blinkT = 0; steerTo(tc, hwyLane(tc.lane), 200); }
    if (tc.hwy && hwyAt(tc.s + 450) < 0.9) {
      if (offScreen(tc.x, tc.y)) { dropTraffic(tc); continue; }
      tc.hwy = false; steerTo(tc, tc.dir * Math.max(TRAF.lane, ROAD_HW * 0.48), 300);
    }
    if (!tc.hwy && tc.dir < 0 && hwyAt(tc.s - 260) > 0.05 && offScreen(tc.x, tc.y)) { dropTraffic(tc); continue; }""",
"""    // into a tunnel (under the hill, out of sight): gone. The highway's goes on under the hill at the bridge's far end;
    // the mountain road's never gets onto the bridge (one coming out of the tunnel at the bridge's start: let be)
    { const kd = tunnelKind(tc.s);
      if (kd && (tc.hwy ? kd > 0 && tunnelKind(tc.s - 50) > 0 : tunnelKind(tc.s - tc.dir * 50) !== 0)) { dropTraffic(tc); continue; } }""")
rep("""function spawnHwy(tc, sP, sEnd) {
  for (let k = 0; k < 6; k++) {
    const ss = sP + 1250 + rand() * Math.max(0, sEnd - sP - 1250), r = roadAt(ss);
    if (r.hwy < 0.97 || hwyAt(ss + 600) < 0.97 || padAt(r.x, r.y, 60)) continue;        // (not by its end, nor in a lot)
    const lane = (rand() * HWY.n) | 0, lat = hwyLane(lane);
    if (!offScreen(r.x + r.nx * lat, r.y + r.ny * lat)) continue;""",
"""function spawnHwy(tc, sP, sEnd) {
  // (now and then, with the bridge's start in view: one coming out of the tunnel there)
  let out = -1;
  for (const [a, b, land] of tunnelsNear(sP - 300, sP + 1500)) if (land < 0 && b > sP + 150 && rand() < 0.35) out = b - 25;
  for (let k = 0; k < 6; k++) {
    const ss = out > 0 ? out : sP + 1250 + rand() * Math.max(0, sEnd - sP - 1250), r = roadAt(ss);
    if ((out < 0 && r.hwy < 0.97) || hwyAt(ss + 600) < 0.97 || padAt(r.x, r.y, 60)) continue;        // (not by its end, nor in a lot)
    const lane = (rand() * HWY.n) | 0, lat = hwyLane(lane);
    if (out < 0 && !offScreen(r.x + r.nx * lat, r.y + r.ny * lat)) continue;""")
rep("""    if (padAt(r.x, r.y, 60) || r.hwy > 0.05 || (tc.dir < 0 && hwyAt(ss - 1400) > 0.05)) continue;   // (never one going the wrong way onto the bridge)""",
    """    if (padAt(r.x, r.y, 60) || r.hwy > 0.05 || tunnelAt(ss)) continue;""")
# no tyre marks on the hill over a tunnel
rep("""function skid(x1, y1, x2, y2, amt, asphalt) {
  SKID_N++;""", """function skid(x1, y1, x2, y2, amt, asphalt) {
  if (gen.hwy.length && tunnelAt(road.pts[car.hint].s)) return;      // (in a tunnel: under the hill)
  SKID_N++;""")

# ---- the hill over the tunnels, put back over whatever is in them (the map's own picture there)
rep("""function drawWorld() {""", """// the hill over the tunnels: the map's own picture there, drawn again over the cars (so they go in under it)
function drawTunnelRoofs(k0) {
  const ps = PS.s, T = tunnelsNear(ps - 1600, ps + 2400);
  if (!T.length) return;
  const P = road.pts, lo = -(HWY.hw + HWY.shL + 70), hi = HWY.off + HWY.hw + HWY.shL + 60;
  ctx.save(); setLayer(0); ctx.beginPath();
  for (const [a, b] of T) {
    const i0 = idxAtS(a), i1 = idxAtS(b);
    if (i1 <= i0) continue;
    for (let i = i0; i <= i1; i++) { const p = P[i]; if (i === i0) ctx.moveTo(p.x + p.nx * lo, p.y + p.ny * lo); else ctx.lineTo(p.x + p.nx * lo, p.y + p.ny * lo); }
    for (let i = i1; i >= i0; i--) { const p = P[i]; ctx.lineTo(p.x + p.nx * hi, p.y + p.ny * hi); }
    ctx.closePath();
  }
  ctx.clip();
  const exact = Math.abs(k0 - RES) < 1e-7;
  if (exact) ctx.setTransform(1, 0, 0, 1, 0, 0);
  for (const ch of VIS) {
    const c = ch.comp;
    if (!c) continue;
    if (exact) ctx.drawImage(c, LCX + Math.round((ch.ox - LCAMX) * k0), LCY + Math.round((ch.oy - LCAMY) * k0));
    else ctx.drawImage(c, ch.ox, ch.oy, ch.ext, ch.ext);
  }
  ctx.restore();
}
function drawWorld() {""")
rep("""    drawSplash();
    if (SEAV.vis) drawTowers();""", """    drawSplash();
    if (gen.hwy.length) drawTunnelRoofs(k0);
    if (SEAV.vis) drawTowers();""")
open(p, 'w').write(s)
print('pa + tunnels ok')
