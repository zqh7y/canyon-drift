// ---------------------------------------------------------------- the bay, live: the sea, the bridge's towers, the other way
// The sea is drawn first (it shows where the map is see-through), `depth` below the road, so it slides by slower: the
// height of the bridge. On it: a dark swell (a picture made here, repeating), a sheen of moonlight that glitters, the
// bridge's lamps on the water along it, the towers' feet going down into it, now and then a ship
const SEAV = { depth: 640, tex: null, glint: null, ships: [], shipT: 4, on: false };
function makeSeaTex() {
  const N = 256, c = mk(N, N), g = c.getContext('2d'), id = g.createImageData(N, N), d = id.data;
  const gl = mk(N, N), gg = gl.getContext('2d'), gd = gg.createImageData(N, N), q = gd.data;
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const u = x / N * TAU, v = y / N * TAU;     // (whole waves across the picture: it repeats without a seam)
    const w = (Math.sin(u * 3 + v + 0.7) * 0.5 + Math.sin(u - v * 4 + 2.1) * 0.35 + Math.sin(u * 7 + v * 5 + 4) * 0.2 + Math.sin(u * 11 - v * 9 + 1.3) * 0.12 + Math.sin(-u * 5 + v * 13 + 0.4) * 0.09) / 1.26;
    const crest = Math.max(0, w) ** 3, t = w * 0.5 + 0.5, o = (y * N + x) * 4;
    d[o] = 9 + 9 * t + 26 * crest; d[o + 1] = 17 + 13 * t + 34 * crest; d[o + 2] = 30 + 20 * t + 46 * crest; d[o + 3] = 255;
    const sp = Math.max(0, Math.sin(u * 13 + v * 2 + 1.1) * Math.sin(u * 5 - v * 17 + 0.3) * Math.sin(u * 23 + v * 7));   // little bright ripples
    const a = sp > 0.42 ? (sp - 0.42) / 0.58 : 0;
    q[o] = 205; q[o + 1] = 222; q[o + 2] = 255; q[o + 3] = Math.round(255 * Math.min(1, a * 1.6) * (0.4 + crest));
  }
  g.putImageData(id, 0, 0); gg.putImageData(gd, 0, 0);
  SEAV.tex = c; SEAV.glint = gl;
}
// the towers: each stands on a straight, well clear of the lots, every `gap` along the bridge: two legs just outside the
// slab (down into the sea, up to H), a beam across the top over both carriageways, `cab` stay cables a side each way
const TWR = { gap: 2700, H: 790, beam: [0.79, 0.85], cab: 8, foot: [24, 30], top: [13, 17] };
function towersNear(s0, s1) {
  const P = road.pts, out = [];
  for (let i = Math.max((road.trimmed || 0) + 1, idxAtS(s0)), e = Math.min(road.fin - 1, idxAtS(s1)); i <= e; i++) {
    const p = P[i];
    if (Math.floor(P[i - 1].s / TWR.gap) === Math.floor(p.s / TWR.gap)) continue;
    if (hwyAt(p.s - 900) < 0.99 || hwyAt(p.s + 900) < 0.99 || lotNear(p.s - 500) > 0 || lotNear(p.s + 500) > 0 || Math.abs(p.ks || 0) > 0.0007) continue;
    out.push(p);
  }
  return out;
}
const P3 = (x, y, z) => { const k = layerK(z); return [LCX + (x - LCAMX) * k, LCY + (y - LCAMY) * k]; };
// a tapering box standing on the road's frame at p: centre `lat` across, from z0 to z1; `along`/`across`: half sizes at
// the foot and at the top. The sides that face the camera, then the top. Light: the moon's, and floodlights from below
function drawLeg(p, lat, z0, z1, foot, top, lit) {
  const cx = p.x + p.nx * lat, cy = p.y + p.ny * lat, f = z => { const t = (z - z0) / (z1 - z0); return [lerp(foot[0], top[0], t), lerp(foot[1], top[1], t)]; };
  const corner = (z, a, b) => { const [h0, h1] = f(z); return P3(cx + p.tx * a * h1 + p.nx * b * h0, cy + p.ty * a * h1 + p.ny * b * h0, z); };
  const C = [[-1, -1], [1, -1], [1, 1], [-1, 1]], B = C.map(([a, b]) => corner(z0, a, b)), U = C.map(([a, b]) => corner(z1, a, b));
  const camX = LCAMX, camY = LCAMY;
  for (let k = 0; k < 4; k++) {
    const k2 = (k + 1) % 4, [a0, b0] = C[k], [a1, b1] = C[k2];
    const mx = (a0 + a1) / 2, my = (b0 + b1) / 2, nxw = p.tx * mx + p.nx * my, nyw = p.ty * mx + p.ny * my;      // the face's outward normal
    const [h0, h1] = f(z0), fx = cx + p.tx * mx * h1 + p.nx * my * h0, fy = cy + p.ty * mx * h1 + p.ny * my * h0;
    if ((camX - fx) * nxw + (camY - fy) * nyw <= 0) continue;                 // facing away
    const moon = clamp(0.5 - 0.5 * (nxw * SUN_X + nyw * SUN_Y), 0, 1);
    const gm = ctx.createLinearGradient((B[k][0] + B[k2][0]) / 2, (B[k][1] + B[k2][1]) / 2, (U[k][0] + U[k2][0]) / 2, (U[k][1] + U[k2][1]) / 2);
    const lo = lit ? [168, 174, 184] : [44, 52, 66], hi = [70, 76, 90];
    const c0 = lo.map(v => Math.round(v * (0.75 + 0.35 * moon))), c1 = hi.map(v => Math.round(v * (0.75 + 0.45 * moon)));
    gm.addColorStop(0, 'rgb(' + c0 + ')'); gm.addColorStop(1, 'rgb(' + c1 + ')');
    ctx.fillStyle = gm; ctx.beginPath(); ctx.moveTo(...B[k]); ctx.lineTo(...B[k2]); ctx.lineTo(...U[k2]); ctx.lineTo(...U[k]); ctx.closePath(); ctx.fill();
  }
  ctx.fillStyle = lit ? '#7d8493' : '#2b3240'; ctx.beginPath(); U.forEach((q, k) => k ? ctx.lineTo(...q) : ctx.moveTo(...q)); ctx.closePath(); ctx.fill();
  return U;
}
const legLats = p => [-(p.wl + 34), oncOut(p) + 34];
// under the road (before the map): the sea, the lamps' light on it, the towers' feet, the ships
function drawSea() {
  if (!SEAV.tex) makeSeaTex();
  const k = setLayer(-SEAV.depth), x0 = LCAMX - LCX / k, y0 = LCAMY - LCY / k, w = SW / k, h = SH / k;
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  ctx.fillStyle = pattern(ctx, SEAV.tex, 2.2); ctx.fillRect(x0, y0, w, h);
  // the moonlight's sheen: two layers of ripples drifting apart, brightest in a broad patch (the moon's reflection)
  ctx.globalCompositeOperation = 'lighter';
  for (const [sc, vx, vy, a] of [[1.7, 7, 3, 0.32], [2.6, -5, 4, 0.22]]) {
    const pt = pattern(ctx, SEAV.glint, sc); pt.setTransform(new DOMMatrix([sc, 0, 0, sc, T * vx, T * vy]));
    ctx.globalAlpha = a; ctx.fillStyle = pt; ctx.fillRect(x0, y0, w, h);
  }
  {                                           // (the moon is far off: its patch stays put on the screen as the road goes by)
    const mx = SW * 0.2, my = SH * 0.3, R = Math.max(SW, SH) * 0.55;
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1;
    const gr = ctx.createRadialGradient(mx, my, 0, mx, my, R);
    gr.addColorStop(0, 'rgba(70,92,130,0.3)'); gr.addColorStop(0.5, 'rgba(50,70,110,0.11)'); gr.addColorStop(1, 'rgba(40,60,100,0)');
    ctx.fillStyle = gr; ctx.fillRect(0, 0, SW, SH);
    setLayer(-SEAV.depth);
    const pt = pattern(ctx, SEAV.glint, 1.7); pt.setTransform(new DOMMatrix([1.7, 0, 0, 1.7, T * 7, T * 3]));
    const cx = LCAMX + (mx - LCX) / k, cy = LCAMY + (my - LCY) / k;
    for (const f of [0.75, 0.5, 0.28]) { ctx.save(); ctx.beginPath(); ctx.ellipse(cx, cy, R * f / k, R * f * 0.8 / k, 0, 0, TAU); ctx.clip(); ctx.globalAlpha = 0.16; ctx.fillStyle = pt; ctx.fillRect(x0, y0, w, h); ctx.restore(); }
  }
  // the bridge's lamps, on the water each side of it
  const ps = PS.s, s0 = ps - 1300 / k, s1 = ps + 1800 / k;
  setLayer(-SEAV.depth);
  const P = road.pts;
  for (let i = Math.max((road.trimmed || 0) + 1, idxAtS(s0)), e = Math.min(road.fin - 1, idxAtS(s1)); i <= e; i++) {
    const p = P[i];
    if (Math.floor(P[i - 1].s / DECK.lampGap) === Math.floor(p.s / DECK.lampGap) || !((p.hwy || 0) >= 0.5)) continue;
    for (const [o, a] of [[-(p.wl + 120), 0.3], [oncOut(p) + 120, 0.24]]) {
      const x = p.x + p.nx * o, y = p.y + p.ny * o, fl = 0.85 + 0.15 * Math.sin(T * 2.3 + i);
      ctx.globalAlpha = a * fl; drawRotated(GLOW, x, y, 150, 70, p.a + Math.PI / 2, k);
      ctx.globalAlpha = a * 0.6 * fl; drawRotated(GLOW, x + p.nx * Math.sign(o) * 40, y + p.ny * Math.sign(o) * 40, 40, 150, p.a + Math.PI / 2, k);
    }
  }
  ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
  drawShips(k);
  // the towers' feet: from the water up to the road (the road hides what's under it), a ring of foam round each
  for (const p of towersNear(ps - 1500, ps + 2200)) for (const lat of legLats(p)) {
    const cx = p.x + p.nx * lat, cy = p.y + p.ny * lat, [fx, fy] = P3(cx, cy, -SEAV.depth);
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 0.45; ctx.fillStyle = '#c9d6e6';
    ctx.beginPath(); ctx.ellipse(fx, fy, 34 * k, 40 * k, p.a, 0, TAU); ctx.fill(); ctx.globalAlpha = 1;
    drawLeg(p, lat, -SEAV.depth, 0, TWR.foot.map(v => v * 1.15), TWR.foot, false);
  }
}
// ships: a container ship, a tanker, a little boat; they come into view ahead, out on the water beside the bridge, and
// cross under it or run along it, slowly (their wake behind them, their lights on)
const SHIP_K = [{ L: 300, W: 46, hull: '#2a2f3a', deck: 'box' }, { L: 250, W: 42, hull: '#3a2a2a', deck: 'pipe' }, { L: 60, W: 16, hull: '#d9dde3', deck: 'cab' }];
function updateShips(dt) {
  const S = SEAV.ships;
  for (let k = S.length - 1; k >= 0; k--) {
    const sh = S[k]; sh.x += Math.sin(sh.a) * sh.v * dt; sh.y -= Math.cos(sh.a) * sh.v * dt;
    if (Math.hypot(sh.x - cam.x, sh.y - cam.y) > 3200) S.splice(k, 1);
  }
  if (!SEAV.on || (SEAV.shipT -= dt) > 0 || S.length >= 3) return;
  SEAV.shipT = 7 + rand() * 9;
  const s = PS.s + 1900 + rand() * 700, q = roadAt(s);
  if (q.hwy < 0.99 || hwyAt(s + 800) < 0.99 || hwyAt(s - 800) < 0.99) return;
  const side = rand() < 0.78 ? -1 : 1, lat = side * (520 + rand() * 520), kind = rand() < 0.45 ? 0 : rand() < 0.6 ? 1 : 2, cross = rand() < 0.4;
  const a = cross ? q.a + side * Math.PI / 2 + (rand() - 0.5) * 0.5 : q.a + (rand() < 0.5 ? 0 : Math.PI) + (rand() - 0.5) * 0.3;
  S.push({ x: q.x + q.nx * lat, y: q.y + q.ny * lat, a, v: kind === 2 ? 55 + rand() * 30 : 22 + rand() * 16, kind, seed: (rand() * 1e6) | 0 });
}
function drawShips(k) {
  for (const sh of SEAV.ships) {
    const D = SHIP_K[sh.kind], L = D.L, W = D.W;
    if (!onScreen(sh.x, sh.y, L * 1.6, k)) continue;
    const c = Math.cos(sh.a) * k, s = Math.sin(sh.a) * k;
    ctx.setTransform(c, s, -s, c, LCX + (sh.x - LCAMX) * k, LCY + (sh.y - LCAMY) * k);
    // the wake: two arms of foam spreading back, and the churn right behind
    ctx.globalAlpha = 0.28; ctx.strokeStyle = '#c7d4e4'; ctx.lineWidth = 3; ctx.lineCap = 'round';
    for (const sd of [-1, 1]) { ctx.beginPath(); ctx.moveTo(sd * W * 0.45, -L * 0.42); ctx.quadraticCurveTo(sd * W * 1.2, L * 0.4, sd * W * 3.2, L * 1.5); ctx.stroke(); }
    ctx.globalAlpha = 0.22; ctx.fillStyle = '#c7d4e4'; ctx.beginPath(); ctx.ellipse(0, L * 0.62, W * 0.42, L * 0.2, 0, 0, TAU); ctx.fill();
    ctx.globalAlpha = 1;
    // the hull: pointed at the bow (up), square at the stern
    ctx.fillStyle = D.hull; ctx.beginPath();
    ctx.moveTo(0, -L / 2); ctx.quadraticCurveTo(W / 2, -L * 0.36, W / 2, -L * 0.18); ctx.lineTo(W / 2, L / 2 - 4); ctx.lineTo(-W / 2, L / 2 - 4); ctx.lineTo(-W / 2, -L * 0.18); ctx.quadraticCurveTo(-W / 2, -L * 0.36, 0, -L / 2); ctx.fill();
    ctx.strokeStyle = 'rgba(0,0,0,0.5)'; ctx.lineWidth = 1.5; ctx.stroke();
    const rnd = mulberry32(sh.seed);
    if (D.deck === 'box') {                       // rows of containers, the bridge at the stern
      const cols = ['#a8352c', '#2f5f8a', '#c48a2a', '#3d7a4a', '#8b8f96', '#6a3a7a'];
      for (let r = 0; r < 9; r++) for (let j = 0; j < 3; j++) { ctx.fillStyle = cols[(rnd() * cols.length) | 0]; ctx.fillRect(-W / 2 + 4 + j * (W - 8) / 3, -L * 0.28 + r * L * 0.064, (W - 8) / 3 - 1.5, L * 0.058); }
      ctx.fillStyle = '#e8e8e2'; ctx.fillRect(-W / 2 + 3, L * 0.32, W - 6, L * 0.1);
    } else if (D.deck === 'pipe') {               // a tanker: a pipe down the middle, the bridge at the stern
      ctx.strokeStyle = '#7a7f88'; ctx.lineWidth = 2.5; ctx.beginPath(); ctx.moveTo(0, -L * 0.36); ctx.lineTo(0, L * 0.28); ctx.stroke();
      for (let r = 0; r < 6; r++) { ctx.fillStyle = '#4a4f58'; ctx.beginPath(); ctx.arc(0, -L * 0.25 + r * L * 0.09, 5, 0, TAU); ctx.fill(); }
      ctx.fillStyle = '#e8e8e2'; ctx.fillRect(-W / 2 + 3, L * 0.3, W - 6, L * 0.12);
    } else { ctx.fillStyle = '#7f8a99'; ctx.fillRect(-W * 0.3, -L * 0.05, W * 0.6, L * 0.32); }
    // lights: the masthead's white, red to port, green to starboard, the deck lit warm
    ctx.globalCompositeOperation = 'lighter';
    const glow = (x, y, r, a) => { ctx.globalAlpha = a; ctx.drawImage(GLOW, x - r, y - r, r * 2, r * 2); };
    glow(0, -L * 0.4, 9, 0.9); glow(0, L * 0.36, 9, 0.9);
    ctx.globalAlpha = 0.95; ctx.drawImage(TAIL, -W / 2 - 4, -L * 0.12, 9, 9);
    ctx.fillStyle = 'rgba(80,255,140,0.9)'; ctx.beginPath(); ctx.arc(W / 2, -L * 0.12 + 4, 2.6, 0, TAU); ctx.fill();
    if (sh.kind < 2) for (let r = 0; r < 4; r++) glow((rnd() - 0.5) * W * 0.5, -L * 0.3 + r * L * 0.2, 18, 0.22);
    ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
  }
}
// over everything (they stand up high): the towers, their cables, the red lights on top
function drawTowers() {
  const ps = PS.s;
  for (const p of towersNear(ps - 1500, ps + 2200)) {
    const [L1, L2] = legLats(p), H = TWR.H;
    // the cables first: from high on each leg down to the edge of the slab, both ways along it (fanned)
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.lineCap = 'round';
    for (const [lat, sd] of [[L1, -1], [L2, 1]]) for (const dir of [-1, 1]) for (let c = 0; c < TWR.cab; c++) {
      const q = roadAt(p.s + dir * (170 + c * 122)), o = sd < 0 ? -(q.wl + 5) : oncOut(q) + 5;
      const [ax, ay] = P3(p.x + p.nx * lat + p.tx * dir * 8, p.y + p.ny * lat + p.ty * dir * 8, H * (0.56 + 0.045 * c)), [bx, by] = P3(q.x + q.nx * o, q.y + q.ny * o, 4);
      ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(bx, by);
      ctx.globalAlpha = 0.16; ctx.lineWidth = 3.4 * PX; ctx.strokeStyle = '#9ec3ff'; ctx.stroke();
      ctx.globalAlpha = 0.75; ctx.lineWidth = 1.1 * PX; ctx.strokeStyle = '#dfe9fb'; ctx.stroke();
    }
    ctx.globalAlpha = 1;
    const tops = [L1, L2].map(lat => drawLeg(p, lat, 0, H, TWR.foot, TWR.top, true));
    // the beam across the top (a box from one leg to the other)
    const bl = [L1 - 6, L2 + 6], [b0, b1] = TWR.beam.map(v => v * H), hd = 15, mid = (bl[0] + bl[1]) / 2, half = (bl[1] - bl[0]) / 2;
    drawLeg(p, mid, b0, b1, [half, hd], [half, hd], true);
    // the aviation lights
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalCompositeOperation = 'lighter';
    const on = (T * 0.8) % 1 < 0.5;
    for (const U of tops) {
      const x = (U[0][0] + U[2][0]) / 2, y = (U[0][1] + U[2][1]) / 2, r = 16 * layerK(H);
      ctx.globalAlpha = on ? 0.95 : 0.25; ctx.drawImage(TAIL, x - r, y - r, r * 2, r * 2);
    }
    ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
  }
}
// the other way's traffic, over the wall: four lanes coming down at you, headlights on (they only pass by; the wall is
// between you). Each lane keeps its own pace, so nobody catches anybody up
const ONC = { n: 20, cars: [], v: [300, 276, 252, 230], gap: 240, t: 0 };
function updateOnc(dt) {
  const ps = PS.s, here = roadAt(ps).hwy > 0.5 || roadAt(ps + 1200).hwy > 0.5;
  const C = ONC.cars;
  for (let k = C.length - 1; k >= 0; k--) {
    const o = C[k]; o.s -= o.v * dt;
    const r = roadAt(o.s), lat = r.onc - HWY.hw + HWY.lane * (o.lane + 0.5);
    o.x = r.x + r.nx * lat; o.y = r.y + r.ny * lat; o.a = r.a + Math.PI;
    o.fade = clamp((r.hwy - 0.5) / 0.2, 0, 1);
    if (o.s < ps - 1400 || r.hwy < 0.5) C.splice(k, 1);
  }
  if (!here || C.length >= ONC.n || (ONC.t -= dt) > 0) return;
  ONC.t = 0.15;
  const s = ps + 1000 + rand() * 1500, r = roadAt(s), lane = (rand() * HWY.n) | 0;
  if (r.hwy < 0.9 || C.some(o => o.lane === lane && Math.abs(o.s - s) < ONC.gap)) return;
  const lat = r.onc - HWY.hw + HWY.lane * (lane + 0.5);
  if (!offScreen(r.x + r.nx * lat, r.y + r.ny * lat)) return;
  const kind = CAR_KINDS[(rand() * CAR_KINDS.length) | 0];
  C.push({ s, lane, v: ONC.v[lane], kind, L: TRAF_LEN[kind], W: TRAF_W[kind], wb: TRAF_LEN[kind] * 0.6, x: 0, y: 0, a: 0, steer: 0, state: 'drive', brake: 0, blink: 0, hazard: 0, flash: 0, fade: 1 });
}
