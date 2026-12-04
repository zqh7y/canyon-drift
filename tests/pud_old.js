// ---------------------------------------------------------------- puddles on the dirt
// Where they lie: in a rut, now and then, well inside a stretch of dirt (one road point in seven can have one). The map
// piece paints each one's hollow (wet mud round it, darker mud down in it); the water in it is drawn on top every frame,
// coloured as the map piece's light has it there (the moon's light wobbling on it, a ring now and then). Wheels splash
// through it (drops thrown out and up, rings on the water), and each splash takes some of the water with it: a puddle
// you drive through goes down, what's left drawing in to the deepest part with the wet mud showing round it, till there's
// only mud. Where the drops come down the ground is wet (darker), and wheels out of the water leave wet tracks a little
// way. How much each has left is kept by where it is (lv), so it stays down.
const PUD = { cache: new Map(), vis: [], rings: [], drops: [], cand: [], lv: new Map(), pruneT: 0 };
const pudLevel = q => { const v = PUD.lv.get(q.i); return v === undefined ? 1 : v; };
const pudK = v => v < 0.03 ? 0 : Math.pow(v, 0.65);        // the water's size (to the hollow's) for how much is left
function pudDrain(q, d) { PUD.lv.set(q.i, Math.max(0, pudLevel(q) - d)); }
// painting onto the map pieces under a box (after their light, so as dark as it's painted), never onto a tree's crown
function groundPaint(x0, y0, x1, y1, cx, cy, fn) {
  forChunksInRect(x0 - 2, y0 - 2, x1 + 2, y1 + 2, ch => {
    if (!ch.fg) return;
    if (ch.crowns) for (const [x, y, r] of ch.crowns) if ((x - cx) * (x - cx) + (y - cy) * (y - cy) < r * r) return;
    const g = ch.fg; g.setTransform(ch.res, 0, 0, ch.res, -ch.ox * ch.res, -ch.oy * ch.res);
    fn(g); markDirty(ch, x0 - 3, y0 - 3, x1 + 3, y1 + 3);
  });
}
function wetSpot(x, y, r, mud) {          // a drop come down: the ground wet there (a speck of mud, if it was mud)
  groundPaint(x - r, y - r, x + r, y + r, x, y, g => { g.fillStyle = mud ? 'rgba(46,33,19,0.55)' : 'rgba(10,8,6,0.3)'; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill(); });
}
function wetMark(x1, y1, x2, y2, a) {     // a wet tyre's track
  groundPaint(Math.min(x1, x2), Math.min(y1, y2), Math.max(x1, x2), Math.max(y1, y2), x2, y2, g => {
    g.lineCap = 'butt'; g.lineWidth = 4.5; g.strokeStyle = 'rgba(12,9,6,' + a.toFixed(3) + ')';
    g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.stroke();
  });
}
function puddleAt(i) {
  if (i < 4 || i % 7 || i + 4 >= road.fin || nh(i, 211) > 0.3) return null;
  let q = PUD.cache.get(i);
  if (q !== undefined) return q;
  const P = road.pts;
  q = null;
  let dirt = true;
  for (let j = i - 4; j <= i + 4; j++) if (!((P[j].dirt || 0) > 0.5)) { dirt = false; break; }
  if (dirt) {
    const p = P[i], f = [-0.71, -0.29, 0.29, 0.71][(nh(i, 212) * 4) | 0], lat = f * p.hw + (nh(i, 213) - 0.5) * 8;
    q = { i, x: p.x + p.nx * lat, y: p.y + p.ny * lat, rx: 13 + nh(i, 214) * 20, ry: 6.5 + nh(i, 215) * 7, rot: Math.atan2(p.ty, p.tx), ph: nh(i, 216) * 10, stir: 0 };
    q.c = Math.cos(q.rot); q.s = Math.sin(q.rot);
  }
  if (PUD.cache.size > 600) PUD.cache.clear();
  PUD.cache.set(i, q);
  return q;
}
// how far inside a puddle a point is: 0 at the middle, 1 at the edge (more: outside)
function inPuddle(q, x, y) { const dx = x - q.x, dy = y - q.y, u = (dx * q.c + dy * q.s) / q.rx, v = (-dx * q.s + dy * q.c) / q.ry; return Math.sqrt(u * u + v * v); }
// the puddles a few road points either side of road point i
function puddlesBy(i, n) {
  const out = PUD.cand; out.length = 0;
  for (let j = Math.max(0, i - n); j <= i + n; j++) { if (j % 7) { j += 6 - (j % 7); continue; } const q = puddleAt(j); if (q) out.push(q); }
  return out;
}
// a wheel through the water (x, y where it is, vx, vy how it's moving; s: how hard, 0..1): a ring on the water from
// where it went in, and drops thrown out to the sides (a little forward, mostly sideways and up), some of them mud
function splash(q, x, y, vx, vy, s) {
  const sp = Math.hypot(vx, vy) || 1, ux = vx / sp, uy = vy / sp, lit = lampLight(x, y), wk = pudK(pudLevel(q));
  if (PUD.rings.length < 40) PUD.rings.push({ q, x, y, t: 0, max: 0.5 + 0.4 * s, s, d: inPuddle(q, x, y) });
  q.stir = Math.min(1, q.stir + 0.5 * s + 0.15);
  for (let k = 0, n = Math.round((2 + 8 * s) * (0.35 + 0.65 * wk)); k < n && PUD.drops.length < 140; k++) {
    const side = rand() < 0.5 ? -1 : 1, out = (30 + rand() * 80) * (0.6 + s), fw = sp * (0.12 + rand() * 0.22);
    PUD.drops.push({ x: x + (rand() - 0.5) * 6, y: y + (rand() - 0.5) * 6, z: 1, vx: ux * fw - uy * side * out + (rand() - 0.5) * 30, vy: uy * fw + ux * side * out + (rand() - 0.5) * 30,
      vz: (60 + rand() * 120) * (0.5 + 0.7 * s), r: 2.6 + rand() * 2.6, mud: rand() < 0.3, lit });
  }
}
// a wheel through the wet mud where a puddle has gone: a fleck or two of mud thrown up
function mudFlick(x, y, vx, vy, s) {
  const sp = Math.hypot(vx, vy) || 1, ux = vx / sp, uy = vy / sp, lit = lampLight(x, y);
  for (let k = 0, n = 1 + Math.round(2 * s); k < n && PUD.drops.length < 140; k++) {
    const side = rand() < 0.5 ? -1 : 1, out = (20 + rand() * 50) * (0.6 + s);
    PUD.drops.push({ x, y, z: 1, vx: ux * sp * 0.15 - uy * side * out, vy: uy * sp * 0.15 + ux * side * out, vz: (40 + rand() * 80) * (0.5 + 0.5 * s), r: 1.8 + rand() * 1.8, mud: true, lit });
  }
}
// every frame: wheels in the water (yours, and the traffic's and the police's, roughly), the drops, the rings, the
// water going down, the wet tracks
function updatePuddles(dt) {
  for (let k = PUD.drops.length - 1; k >= 0; k--) {
    const d = PUD.drops[k], kd = Math.exp(-1.2 * dt);
    d.vz -= 640 * dt; d.vx *= kd; d.vy *= kd; d.x += d.vx * dt; d.y += d.vy * dt; d.z += d.vz * dt;
    if (d.z <= 0) { if (rand() < 0.7) wetSpot(d.x, d.y, d.r * (d.mud ? 0.6 : 0.8), d.mud); PUD.drops[k] = PUD.drops[PUD.drops.length - 1]; PUD.drops.pop(); }
  }
  for (let k = PUD.rings.length - 1; k >= 0; k--) { const r = PUD.rings[k]; r.t += dt; if (r.t >= r.max) { PUD.rings[k] = PUD.rings[PUD.rings.length - 1]; PUD.rings.pop(); } }
  for (const q of PUD.vis) {           // (what's drawn follows the water down, not in jumps)
    q.stir = Math.max(0, q.stir - dt * 0.9);
    const v = pudLevel(q); q.show = q.show === undefined ? v : q.show + (v - q.show) * Math.min(1, dt * 5);
  }
  if ((PUD.pruneT += dt) > 3) { PUD.pruneT = 0; const lo = road.trimmed || 0; for (const i of PUD.lv.keys()) if (i < lo) PUD.lv.delete(i); }
  if (LAB.on) return;
  // your wheels: each splashes as it goes in, and keeps throwing a little while it runs through; each splash takes some
  // of the water (more, the faster you go). Through the mud where the water's gone: a fleck of mud now and then
  const W = wheels(), F = frontWheels(), pts = [F[0], F[1], F[2], F[3], W[0], W[1], W[2], W[3]];
  car.wet = car.wet || [0, 0, 0, 0]; car.wetT = car.wetT || [-9, -9, -9, -9]; car.mudT = car.mudT || [0, 0, 0, 0]; car.wetP = car.wetP || pts.slice();
  if (car.speed > 35) {
    const L = puddlesBy(car.hint, 14);
    if (L.length) {
      const s = clamp((car.speed - 35) / 300, 0.15, 1);
      for (let w = 0; w < 4; w++) {
        const x = pts[w * 2], y = pts[w * 2 + 1];
        let hit = null, hollow = null;
        for (const q of L) { const d = inPuddle(q, x, y); if (d < pudK(pudLevel(q))) { hit = q; break; } if (d < 1) hollow = q; }
        if (!hit) {
          car.wet[w] = 0;
          if (hollow && T - car.mudT[w] > 0.09 && rand() < 0.6) { mudFlick(x, y, car.vx, car.vy, s); car.mudT[w] = T; }
          continue;
        }
        if (!car.wet[w] || T - car.wet[w] > 0.07) { splash(hit, x, y, car.vx, car.vy, car.wet[w] ? s * 0.55 : s); pudDrain(hit, 0.2 * s); car.wet[w] = car.wetT[w] = T; }
      }
    }
  }
  // the wet tracks: each wheel that has just been in the water leaves it on the ground a little way, fading (under the
  // water too: they show once it's gone)
  for (let w = 0; w < 4; w++) {
    const x = pts[w * 2], y = pts[w * 2 + 1], age = T - car.wetT[w], dx = x - car.wetP[w * 2], dy = y - car.wetP[w * 2 + 1], d2 = dx * dx + dy * dy;
    if (age < 0.9) { if (d2 < 9) continue; if (d2 < 900) wetMark(car.wetP[w * 2], car.wetP[w * 2 + 1], x, y, 0.34 * (1 - age / 0.9)); }
    car.wetP[w * 2] = x; car.wetP[w * 2 + 1] = y;
  }
  // the traffic and the police: their back wheels (or a bike's one), now and then (taking a little of the water too),
  // and their wet tracks out of it
  for (const list of [TRAF.cars, COP.cars]) for (const tc of list) {
    if (!(tc.live || tc.cop)) continue;
    const fx = Math.sin(tc.a), fy = -Math.cos(tc.a), bx = tc.x - fx * tc.L * 0.3, by = tc.y - fy * tc.L * 0.3, wd = isBike(tc.kind) ? 0 : tc.W * 0.38;
    const age = T - (tc.wetT || -9);
    if (age < 0.7) {
      const P0 = tc.wetP || (tc.wetP = [bx, by]), d2 = (bx - P0[0]) ** 2 + (by - P0[1]) ** 2;
      if (d2 > 16) {
        if (d2 < 900) for (const sd of wd ? [-1, 1] : [0]) wetMark(P0[0] - fy * wd * sd, P0[1] + fx * wd * sd, bx - fy * wd * sd, by + fx * wd * sd, 0.28 * (1 - age / 0.7));
        P0[0] = bx; P0[1] = by;
      }
    } else tc.wetP = null;
    if (tc.v < 40 || T - (tc.splT || 0) < 0.12) continue;
    const L = puddlesBy(tc.i, 8);
    if (!L.length) continue;
    for (const sd of wd ? [-1, 1] : [0]) {
      const x = bx - fy * wd * sd, y = by + fx * wd * sd;
      for (const q of L) if (inPuddle(q, x, y) < pudK(pudLevel(q))) { const s = clamp(tc.v / 400, 0.15, 0.6); splash(q, x, y, fx * tc.v, fy * tc.v, s); pudDrain(q, 0.08 * s); tc.splT = tc.wetT = T; break; }
    }
  }
}
// the water in a puddle takes the map piece's light there (the moonlight and the lamps of its light map), as the map
// piece's own paint does, so it sits in it as if painted there; and the crowns of trees leaning over it, to keep it under
function pudLight(q) {
  const ch = getChunk(Math.floor(q.x / CS), Math.floor(q.y / CS), false), m = moonAt(q.x, q.y), I = lampLight(q.x, q.y);
  const L = [Math.min(1, (28 + 58 * m + 255 * I) / 255), Math.min(1, (34 + 66 * m + 186 * I) / 255), Math.min(1, (54 + 92 * m + 105 * I) / 255)];
  const col = (r, g, b) => 'rgb(' + Math.round(r * L[0]) + ',' + Math.round(g * L[1]) + ',' + Math.round(b * L[2]) + ')';
  q.wc = col(30, 38, 54); q.mc = col(196, 214, 248); q.lit = !!(ch && ch.lamps);
  q.crowns = ch && ch.crowns ? ch.crowns.filter(([x, y, r]) => Math.hypot(x - q.x, y - q.y) < r + q.rx + 4) : [];
}
// on the map, under the cars: the water left in each puddle in view (moving), and the rings
function drawPuddles() {
  const [x0, y0, x1, y1] = visibleRange(40);
  PUD.vis.length = 0;
  for (const [i0, i1] of roadRuns(x0, y0, x1, y1)) for (let i = i0 + ((7 - (i0 % 7)) % 7); i <= i1; i += 7) {
    const q = puddleAt(i);
    if (q && q.x > x0 - q.rx && q.x < x1 + q.rx && q.y > y0 - q.rx && q.y < y1 + q.rx) PUD.vis.push(q);
  }
  if (!PUD.vis.length) return;
  setLayer(0); ctx.lineCap = 'round';
  for (const q of PUD.vis) {
    if (q.show === undefined) q.show = pudLevel(q);
    const k = pudK(q.show);
    if (k <= 0) continue;
    if (!q.lit) pudLight(q);
    const cut = q.crowns.length > 0, rx = q.rx * k, ry = q.ry * k, t = T + q.ph, st = q.stir;
    if (cut) { ctx.save(); ctx.beginPath(); ctx.rect(q.x - q.rx - 8, q.y - q.rx - 8, 2 * q.rx + 16, 2 * q.rx + 16); for (const [cx, cy, r] of q.crowns) { ctx.moveTo(cx + r, cy); ctx.arc(cx, cy, r, 0, TAU, true); } ctx.clip(); }
    // the water, the moon caught along one edge of it
    ctx.globalCompositeOperation = 'source-over';
    ctx.globalAlpha = 0.95; ctx.fillStyle = q.wc; ctx.beginPath(); ctx.ellipse(q.x, q.y, rx, ry, q.rot, 0, TAU); ctx.fill();
    ctx.globalAlpha = 0.5; ctx.lineWidth = 1.8; ctx.strokeStyle = q.mc; ctx.beginPath(); ctx.ellipse(q.x, q.y, Math.max(0.5, rx - 1.5), Math.max(0.5, ry - 1.2), q.rot, 3.6, 5.6); ctx.stroke();
    // on it: the moon's edge wobbling about (more when it has just been stirred up), a fainter glint across it
    ctx.globalCompositeOperation = 'lighter'; ctx.strokeStyle = '#8fa6d6';
    const a0 = 3.5 + 0.35 * Math.sin(t * 1.5) + st * 0.6 * Math.sin(t * 9), a1 = a0 + 1.4 + 0.35 * Math.sin(t * 2.1 + 1.3);
    ctx.globalAlpha = 0.26 + 0.1 * Math.sin(t * 2.7) + 0.25 * st; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.ellipse(q.x, q.y, Math.max(1, rx - 2.4 - st * 1.5 * Math.sin(t * 11)), Math.max(1, ry - 1.9), q.rot, a0, a1); ctx.stroke();
    ctx.globalAlpha = 0.12 + 0.06 * Math.sin(t * 3.3 + 2); ctx.lineWidth = 1;
    ctx.beginPath(); ctx.ellipse(q.x, q.y, Math.max(1, rx * 0.55), Math.max(1, ry * 0.5), q.rot, a0 + 0.5, a0 + 1.3); ctx.stroke();
    // now and then a ring spreads over it (a drip from the trees, the wind)
    const u = (t * 0.27) % 1;
    if (u < 0.75) {
      const f = u / 0.75;
      ctx.globalAlpha = 0.2 * (1 - f) * Math.min(1, f * 8);
      ctx.beginPath(); ctx.ellipse(q.x + q.c * rx * 0.2 * Math.sin(q.ph), q.y + q.s * rx * 0.2 * Math.sin(q.ph), Math.max(0.5, rx * 0.7 * f), Math.max(0.5, ry * 0.7 * f), q.rot, 0, TAU); ctx.stroke();
    }
    if (cut) ctx.restore();
  }
  // the rings where a wheel went through (kept inside the water: they spread as far as its edge from where it went in)
  ctx.globalCompositeOperation = 'lighter'; ctx.strokeStyle = '#8fa6d6';
  for (const r of PUD.rings) {
    const q = r.q, k = pudK(q.show === undefined ? pudLevel(q) : q.show);
    if (k <= 0) continue;
    const f = r.t / r.max, room = Math.max(0.3 * k, 1.25 * k - r.d), e = 1 - (1 - f) * (1 - f);
    for (const [kk, w] of [[1, 1.6], [0.6, 1]]) {
      const g = e * kk;
      ctx.globalAlpha = (0.55 * r.s + 0.15) * (1 - f) * (kk < 1 ? 0.7 : 1); ctx.lineWidth = w;
      ctx.beginPath(); ctx.ellipse(r.x, r.y, Math.max(0.5, q.rx * room * g), Math.max(0.5, q.ry * room * g), q.rot, 0, TAU); ctx.stroke();
    }
  }
  ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1; ctx.lineCap = 'butt';
}
// the drops in the air, over the cars: water (lit a little more by a lamp) and specks of mud
function drawSplash() {
  if (!PUD.drops.length) return;
  ctx.lineCap = 'round';
  for (const d of PUD.drops) {
    const k = kAir(d.z), sx = LCX + (d.x - LCAMX) * k, sy = LCY + (d.y - LCAMY) * k, r = d.r * k;
    if (sx < -10 || sy < -10 || sx > SW + 10 || sy > SH + 10) continue;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = d.mud ? 0.8 : 0.55 + 0.4 * Math.min(1, d.lit);
    ctx.strokeStyle = d.mud ? '#3c2d1e' : d.lit > 0.3 ? '#dbe6f6' : '#9fb3d2';
    const vl = Math.hypot(d.vx, d.vy) || 1, ln = Math.min(3.2, vl * 0.012) * r;     // a streak along the way it flies
    ctx.lineWidth = Math.max(1, r * 1.4);
    ctx.beginPath(); ctx.moveTo(sx - d.vx / vl * ln, sy - d.vy / vl * ln); ctx.lineTo(sx, sy); ctx.stroke();
  }
  ctx.globalAlpha = 1; ctx.lineCap = 'butt';
}
