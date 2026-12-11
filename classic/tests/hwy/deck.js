// ---------------------------------------------------------------- the bay and the bridge (the highway)
// Sea or land: each point of the map goes with the nearer road (sea round the bridge, land round any other road), the
// shore line between them roughened away from the roads, so it crosses the road just where the bridge starts. The
// field: distance to the nearest land road − distance to the nearest bit of bridge, on a small grid; > 0 is sea.
// R: how far round a map piece roads are looked for; n: the grid; m: the mask's pixels; noise / calm: how rough the
// shore gets, and how far from a road it takes to get that rough; beach: the rocks along it
const SEA = { R: 1600, n: 34, m: 112, noise: 90, calm: 260, beach: 26 };
function seaField(X0, Y0, E) {
  const P = road.pts, R = SEA.R, L = [], B = [];
  for (const [i0, i1] of roadRuns(X0 - R, Y0 - R, X0 + E + R, Y0 + E + R)) for (let i = i0 - (i0 % 3); i <= i1; i += 3) {
    if (i < 0 || i >= road.fin) continue;
    const q = P[i];
    ((q.hwy || 0) >= 0.5 ? B : L).push(q.x, q.y);
  }
  if (!B.length) return null;
  const n = SEA.n, cell = E / (n - 1), F = new Float32Array(n * n);
  let pos = 0, neg = 0;
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const x = X0 + i * cell, y = Y0 + j * cell;
    let dl = 1e12, db = 1e12;
    for (let k = 0; k < L.length; k += 2) { const d = (L[k] - x) ** 2 + (L[k + 1] - y) ** 2; if (d < dl) dl = d; }
    for (let k = 0; k < B.length; k += 2) { const d = (B[k] - x) ** 2 + (B[k + 1] - y) ** 2; if (d < db) db = d; }
    dl = Math.sqrt(dl); db = Math.sqrt(db);
    const rough = clamp((Math.min(dl, db) - 120) / SEA.calm, 0, 1);
    const f = dl - db + (vnoise(x, y, 300, 9) - 0.5) * 2 * SEA.noise * rough;
    F[j * n + i] = f; if (f > 0) pos++; else neg++;
  }
  if (!pos) return null;
  return { F, n, cell, X0, Y0, E, all: neg === 0 ? 1 : 2 };
}
function seaAt(fd, x, y) {                    // the field at a point (> 0: sea)
  const n = fd.n, gx = clamp((x - fd.X0) / fd.cell, 0, n - 1.001), gy = clamp((y - fd.Y0) / fd.cell, 0, n - 1.001), ix = gx | 0, iy = gy | 0, fx = gx - ix, fy = gy - iy, F = fd.F;
  return (F[iy * n + ix] * (1 - fx) + F[iy * n + ix + 1] * fx) * (1 - fy) + (F[(iy + 1) * n + ix] * (1 - fx) + F[(iy + 1) * n + ix + 1] * fx) * fy;
}
// the land (a mask) and the shore round it (rock, wet and darker toward the water, a line of foam at the edge)
const SEAMC = [document.createElement('canvas'), document.createElement('canvas')];
function seaMasks(fd) {
  const m = SEA.m, px = fd.E / m, [lc, sc] = SEAMC;
  lc.width = lc.height = sc.width = sc.height = m;
  const lg = lc.getContext('2d'), sg = sc.getContext('2d'), ld = lg.createImageData(m, m), sd = sg.createImageData(m, m);
  for (let j = 0; j < m; j++) for (let i = 0; i < m; i++) {
    const x = fd.X0 + (i + 0.5) * px, y = fd.Y0 + (j + 0.5) * px, f = seaAt(fd, x, y), o = (j * m + i) * 4;
    const land = smooth(clamp(0.5 - f / (px * 1.2), 0, 1)), wide = smooth(clamp(0.5 - (f - SEA.beach) / (px * 1.2), 0, 1));
    ld.data[o] = ld.data[o + 1] = ld.data[o + 2] = 255; ld.data[o + 3] = Math.round(255 * land);
    const t = clamp(f / SEA.beach, 0, 1), grit = (nh(Math.floor(x / 5) * 7919 + Math.floor(y / 5), 41) - 0.5) * 16;
    let r = lerp(66, 34, t) + grit, gr = lerp(64, 38, t) + grit, b = lerp(60, 46, t) + grit;
    const foam = smooth(clamp(1 - Math.abs(f - SEA.beach + 3) / 5, 0, 1)) * 0.55;
    r += (176 - r) * foam; gr += (192 - gr) * foam; b += (206 - b) * foam;
    sd.data[o] = r; sd.data[o + 1] = gr; sd.data[o + 2] = b; sd.data[o + 3] = Math.round(255 * wide);
  }
  lg.putImageData(ld, 0, 0); sg.putImageData(sd, 0, 0);
  return SEAMC;
}
// the road split into land (as before) and bridge (each run cut where it goes out over the sea, a point of overlap)
function splitRuns(runs) {
  const P = road.pts, land = [], bridge = [];
  for (const [i0, i1] of runs) {
    let st = i0, cur = (P[i0].hwy || 0) >= 0.5;
    for (let i = i0 + 1; i <= i1 + 1; i++) {
      const h = i <= i1 && (P[i].hwy || 0) >= 0.5;
      if (i <= i1 && h === cur) continue;
      (cur ? bridge : land).push([Math.max(i0, st - 1), Math.min(i1, i)]);
      st = i; cur = h;
    }
  }
  return [land, bridge];
}
// across the bridge (offsets from the middle of your carriageway, + to the right): the other carriageway's two edges
const oncIn = p => (p.onc || HWY.off) - HWY.hw - HWY.shR, oncOut = p => (p.onc || HWY.off) + HWY.hw + HWY.shL;
// DECK: the colours; lampGap: the lamp posts on the wall down the middle, how far apart; arm: how far each arm reaches;
// dash / gap: the lane lines; joint: the expansion joints; mark: how often a speed limit is painted in a lane
const DECK = { slab: '#3a3d44', lip: '#1d1f24', para: '#bdbab2', paraTop: '#e4e1d8', line: 'rgba(236,236,230,0.9)', lampGap: 230, arm: 60, dash: 40, gap: 60, joint: 640, mark: 1900,
  lampCol: 'rgba(255,178,96,', lampR: 215 };
// the lamps on the wall down the middle: a post, an arm out over each carriageway, a light on the end of each
function deckLamps(runs) {
  const P = road.pts, out = [];
  for (const [i0, i1] of runs) for (let i = Math.max(1, i0); i <= i1; i++) {
    const a = Math.floor(P[i - 1].s / DECK.lampGap), b = Math.floor(P[i].s / DECK.lampGap);
    if (a === b) continue;
    const p = P[i], m = oncIn(p) - 8;
    if (!((p.hwy || 0) >= 0.5)) continue;
    for (const sd of [-1, 1]) {
      const l = m + sd * DECK.arm;
      out.push({ px: p.x + p.nx * m, py: p.y + p.ny * m, lx: p.x + p.nx * l, ly: p.y + p.ny * l, r: DECK.lampR * (0.94 + nh(b, 17) * 0.12), k: 0.82, col: DECK.lampCol, deck: true });
    }
  }
  return out;
}
// the bridge's shore ends: where the other carriageway goes into the hill (a tunnel), from the highway's stretches
function deckPortals(X0, Y0, E) {
  const out = [];
  for (const r of gen.hwy) for (const [sh, land] of [[r[0] + HWY.ramp / 2, -1], [r[1] - HWY.ramp / 2, 1]]) {
    if (!isFinite(sh) || sh > road.pts[road.fin - 1].s - 20 || sh < road.pts[road.trimmed || 0].s + 20) continue;
    const q = roadAt(sh), o = q.onc, x = q.x + q.nx * o, y = q.y + q.ny * o;
    if (x < X0 - 300 || y < Y0 - 300 || x > X0 + E + 300 || y > Y0 + E + 300) continue;
    out.push({ x: q.x, y: q.y, tx: q.tx, ty: q.ty, nx: q.nx, ny: q.ny, o, land });
  }
  return out;
}
// the bridge on the map: the slab (round the lots on it too), the asphalt, the lots' concrete, the paint (kept off the
// lots), the walls (your left one, the two down the middle, the far one; round a lot where it bulges out past them),
// the expansion joints, a speed limit painted now and then, the lamp posts, and where the other carriageway goes into
// the hill: the tunnel's mouth
function drawDeck(g, ch, runs, pads, lamps, X0, Y0, E) {
  const P = road.pts, world = () => worldXf(g, ch);
  world();
  const rib = (lo, hi) => {                           // the strip between two offsets (+ to the right)
    g.beginPath();
    for (const [i0, i1] of runs) {
      for (let i = i0; i <= i1; i++) { const p = P[i], o = lo(p); if (i === i0) g.moveTo(p.x + p.nx * o, p.y + p.ny * o); else g.lineTo(p.x + p.nx * o, p.y + p.ny * o); }
      for (let i = i1; i >= i0; i--) { const p = P[i], o = hi(p); g.lineTo(p.x + p.nx * o, p.y + p.ny * o); }
      g.closePath();
    }
  };
  const line = (off, keep) => pathRunsM(g, runs, off, keep || (() => true));
  // the slab and its lip
  g.lineJoin = 'round';
  rib(p => -(p.wl + 9), p => oncOut(p) + 9); g.fillStyle = DECK.lip; g.fill();
  for (const pd of pads) { stadium(g, pd, 24); g.fill(); }
  rib(p => -(p.wl + 6.5), p => oncOut(p) + 6.5); g.fillStyle = DECK.slab; g.fill();
  for (const pd of pads) { stadium(g, pd, 21.5); g.fill(); }
  // asphalt: yours, then the other way's (a shade darker than the mountain roads: newer, smoother)
  const asp = pattern(g, IMG.asphalt, 0.5);
  rib(p => -(p.hw + HWY.shL), p => p.hw + HWY.shR); g.fillStyle = asp; g.fill(); g.fillStyle = 'rgba(8,8,12,0.16)'; g.fill();
  rib(oncIn, oncOut); g.fillStyle = asp; g.fill(); g.fillStyle = 'rgba(8,8,12,0.16)'; g.fill();
  for (const pd of pads) { stadium(g, pd, 0); g.fillStyle = pattern(g, IMG.concrete, 0.6); g.fill(); g.fillStyle = 'rgba(18,18,22,0.34)'; g.fill(); }
  // expansion joints: a steel strip across each carriageway every so often
  g.lineCap = 'butt';
  for (const [i0, i1] of runs) for (let i = Math.max(1, i0); i <= i1; i++) {
    const p = P[i];
    if (Math.floor(P[i - 1].s / DECK.joint) === Math.floor(p.s / DECK.joint) || padAt(p.x, p.y, 30)) continue;
    for (const [a, b] of [[-(p.hw + HWY.shL), p.hw + HWY.shR], [oncIn(p), oncOut(p)]]) {
      g.beginPath(); g.moveTo(p.x + p.nx * a, p.y + p.ny * a); g.lineTo(p.x + p.nx * b, p.y + p.ny * b);
      g.lineWidth = 5; g.strokeStyle = 'rgba(14,14,16,0.75)'; g.stroke();
      g.lineWidth = 1.2; g.strokeStyle = 'rgba(150,152,158,0.55)'; g.stroke();
    }
  }
  // paint, kept off the lots: solid edge lines, the lane lines dashed (by distance along the road, so the pieces of the
  // map all agree where a dash starts)
  g.save();
  if (pads.length) { g.beginPath(); g.rect(X0 - 10, Y0 - 10, E + 20, E + 20); for (const pd of pads) stadiumSub(g, pd, -2); g.clip('evenodd'); }
  g.lineWidth = 2.6; g.strokeStyle = DECK.line;
  for (const off of [p => -p.hw, p => p.hw, p => oncIn(p) + HWY.shR, p => oncOut(p) - HWY.shL]) { line(off); g.stroke(); }
  g.lineWidth = 2.4;
  g.beginPath();
  for (let k = 1; k < HWY.n; k++) for (const theirs of [0, 1]) {
    const off = theirs ? p => oncIn(p) + HWY.shR + HWY.lane * k : p => -p.hw + p.hw * 2 * k / HWY.n;
    for (const [i0, i1] of runs) {
      let open = false;
      for (let i = i0; i <= i1; i++) {
        const p = P[i], ph = ((p.s + k * 23) % (DECK.dash + DECK.gap) + DECK.dash + DECK.gap) % (DECK.dash + DECK.gap);
        if (ph > DECK.dash + DS) { open = false; continue; }
        const o = off(p), x = p.x + p.nx * o, y = p.y + p.ny * o;
        if (!open) { g.moveTo(x, y); open = true; } else g.lineTo(x, y);
      }
    }
  }
  g.stroke();
  // a speed limit painted in a lane now and then (stretched along the road, to be read from a car)
  g.font = '30px ' + HUDF.dela; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = 'rgba(236,236,230,0.82)';
  for (const [i0, i1] of runs) for (let i = Math.max(1, i0); i <= i1; i++) {
    const p = P[i];
    if (Math.floor(P[i - 1].s / DECK.mark) === Math.floor(p.s / DECK.mark) || (p.hwy || 0) < 0.97) continue;
    const b = Math.floor(p.s / DECK.mark), lane = (nh(b, 33) * HWY.n) | 0, o = -p.hw + p.hw * (2 * lane + 1) / HWY.n;
    g.save(); g.translate(p.x + p.nx * o, p.y + p.ny * o); g.rotate(p.a); g.scale(1, 2.1);
    g.fillText(nh(b, 34) < 0.5 ? '80' : '60', 0, 0); g.restore();
  }
  g.restore();
  // the walls: concrete, a lighter top, a shadow inside. Yours on the left, the two down the middle (yours, then
  // theirs, the strip between them), their far one; round a lot where it bulges past them
  const wall = (off, keep, inner) => {
    pathRunsM(g, runs, p => off(p) + inner * 2.6, keep, 1.5, 2); g.lineWidth = 3; g.strokeStyle = 'rgba(0,0,0,0.42)'; g.stroke();
    pathRunsM(g, runs, off, keep); g.lineWidth = 6; g.strokeStyle = DECK.para; g.stroke();
    pathRunsM(g, runs, p => off(p) - inner * 1.2, keep); g.lineWidth = 2; g.strokeStyle = DECK.paraTop; g.stroke();
  };
  const open = p => padHalfWidth(p.s) < p.hw + HWY.shL;
  wall(p => -(p.wl + 3), open, 1);
  wall(p => p.wr + 3, open, -1);
  wall(p => oncIn(p) - 3, () => true, 1);
  wall(p => oncOut(p) + 3, () => true, -1);
  if (pads.length) {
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
  for (const pd of pads) drawPadMarks(g, pd);
  // where the other carriageway goes into the hill: the tunnel's mouth (the concrete portal, the dark going in)
  for (const t of deckPortals(X0, Y0, E)) {
    const at = (u, v) => [t.x + t.nx * u + t.tx * v, t.y + t.ny * u + t.ty * v], a = t.o - HWY.hw - HWY.shR - 14, b = t.o + HWY.hw + HWY.shL + 14;
    const quad = (v0, v1) => { g.beginPath(); for (const [u, v] of [[a, v0], [b, v0], [b, v1], [a, v1]]) { const [x, y] = at(u, v); g.lineTo(x, y); } g.closePath(); };
    const [gx0, gy0] = at(0, 0), [gx1, gy1] = at(0, -t.land * 70), gr = g.createLinearGradient(gx0, gy0, gx1, gy1);
    gr.addColorStop(0, 'rgba(4,4,6,0.8)'); gr.addColorStop(1, 'rgba(4,4,6,0)');
    quad(0, -t.land * 70); g.fillStyle = gr; g.fill();
    quad(0, t.land * 24); g.fillStyle = '#6d6c69'; g.fill();
    quad(t.land * 3, t.land * 24); g.fillStyle = '#8b8984'; g.fill();
    quad(0, t.land * 2.5); g.fillStyle = '#2a2a2c'; g.fill();
  }
  // the lamp posts and their arms
  g.lineCap = 'round';
  for (const L of lamps) {
    if (!L.deck) continue;
    g.lineWidth = 3; g.strokeStyle = 'rgba(0,0,0,0.55)'; g.beginPath(); g.moveTo(L.px + 2, L.py + 3); g.lineTo(L.lx + 2, L.ly + 3); g.stroke();
    g.lineWidth = 2.2; g.strokeStyle = '#555962'; g.beginPath(); g.moveTo(L.px, L.py); g.lineTo(L.lx, L.ly); g.stroke();
    g.fillStyle = '#2b2d33'; g.beginPath(); g.arc(L.px, L.py, 3.6, 0, TAU); g.fill();
  }
  g.lineCap = 'butt';
}
// what shines on the bridge by itself: the reflectors along the walls (amber on the left, white down the middle)
function drawDeckGlow(g, runs) {
  const P = road.pts;
  for (const [col, off, ph] of [['rgba(255,160,70,0.9)', p => -(p.wl - 1), 0], ['rgba(226,236,255,0.85)', p => p.wr - 1, 25], ['rgba(226,236,255,0.8)', p => oncIn(p) + 1, 0], ['rgba(255,160,70,0.85)', p => oncOut(p) - 1, 25]]) {
    g.fillStyle = col;
    for (const [i0, i1] of runs) for (let i = Math.max(1, i0); i <= i1; i++) {
      const p = P[i];
      if (Math.floor((P[i - 1].s + ph) / 50) === Math.floor((p.s + ph) / 50) || padHalfWidth(p.s) > p.hw + HWY.shL) continue;
      const o = off(p); g.beginPath(); g.arc(p.x + p.nx * o, p.y + p.ny * o, 1.5, 0, TAU); g.fill();
    }
  }
}
