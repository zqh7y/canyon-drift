// ---------------------------------------------------------------- puddles on the dirt
// Where they lie: in a rut, now and then, well inside a stretch of dirt (one road point in seven can have one), never in
// a parking lot. Each has an uneven edge of its own (an ellipse with a few bumps round it). The map piece paints its
// hollow (wet mud round it, darker mud down in it, rings of silt); the water in it is drawn on top every frame: shallow
// and muddy at the edge, dark and deep in the middle, the night sky shining in it (brighter where the moon is out), a
// lamp's light on the side nearest it, the odd glint, a leaf or two afloat, rings spreading over it. All of it takes the
// map piece's light there, so it sits in it as if painted there. Wheels splash through it (a sheet of spray fanned out
// from the tyre, drops thrown out and up, rings on the water), and each splash takes some of the water with it: a
// puddle you drive through goes down, what's left drawing in to the deepest part with the wet mud showing round it,
// till there's only mud. Where the drops come down the ground is wet (darker), and wheels out of the water leave wet
// tracks a little way. How much each has left is kept by where it is (lv), so it stays down.
const PUD = { cache: new Map(), vis: [], rings: [], drops: [], sheets: [], cand: [], lv: new Map(), pruneT: 0 };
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
const PUD_N = 36;                          // points round a puddle's edge
function puddleAt(i) {
  if (i < 4 || i % 7 || i + 4 >= road.fin || nh(i, 211) > 0.3) return null;
  let q = PUD.cache.get(i);
  if (q !== undefined) return q;
  const P = road.pts;
  q = null;
  let dirt = true;
  for (let j = i - 4; j <= i + 4; j++) if (!((P[j].dirt || 0) > 0.5)) { dirt = false; break; }
  if (dirt && (padHalfWidth(P[i].s) || padHalfWidth(P[i].s - 50) || padHalfWidth(P[i].s + 50))) dirt = false;   // (not in a parking lot)
  if (dirt) {
    const p = P[i], f = [-0.71, -0.29, 0.29, 0.71][(nh(i, 212) * 4) | 0], lat = f * p.hw + (nh(i, 213) - 0.5) * 8;
    q = { i, x: p.x + p.nx * lat, y: p.y + p.ny * lat, rx: 13 + nh(i, 214) * 20, ry: 6.5 + nh(i, 215) * 7, rot: Math.atan2(p.ty, p.tx), ph: nh(i, 216) * 10, stir: 0 };
    q.c = Math.cos(q.rot); q.s = Math.sin(q.rot);
    // its edge: the ellipse made uneven (a few bumps of its own round it), as a fraction of the ellipse every so far round
    const a = [nh(i, 231), nh(i, 232), nh(i, 233), nh(i, 234)].map(v => v * TAU);
    q.shR = []; q.shP = [];
    for (let k = 0; k < PUD_N; k++) {
      const th = k / PUD_N * TAU, r = Math.min(0.98, 0.86 + 0.07 * Math.sin(2 * th + a[0]) + 0.05 * Math.sin(3 * th + a[1]) + 0.035 * Math.sin(5 * th + a[2]) + 0.02 * Math.sin(7 * th + a[3]));
      q.shR.push(r); q.shP.push([Math.cos(th) * r, Math.sin(th) * r]);
    }
  }
  if (PUD.cache.size > 600) PUD.cache.clear();
  PUD.cache.set(i, q);
  return q;
}
// its edge as a path, k of its full size, in its own frame (x along the road, y across, the middle at 0, 0)
function pudOutline(g, q, k) {
  const S = q.shP, n = S.length, rx = q.rx * k, ry = q.ry * k;
  g.beginPath(); g.moveTo((S[n - 1][0] + S[0][0]) / 2 * rx, (S[n - 1][1] + S[0][1]) / 2 * ry);
  for (let j = 0; j < n; j++) { const c = S[j], d = S[(j + 1) % n]; g.quadraticCurveTo(c[0] * rx, c[1] * ry, (c[0] + d[0]) / 2 * rx, (c[1] + d[1]) / 2 * ry); }
  g.closePath();
}
// how far in a point is, as a fraction of the way out to the edge of the water (at k of the full size) that way: below 1
// it is in the water
function inWater(q, x, y, k) {
  if (!(k > 0)) return 9;
  const dx = x - q.x, dy = y - q.y, u = (dx * q.c + dy * q.s) / q.rx, v = (-dx * q.s + dy * q.c) / q.ry;
  const f = ((Math.atan2(v, u) / TAU) % 1 + 1) % 1 * PUD_N, j = Math.floor(f) % PUD_N, t = f - Math.floor(f);
  return Math.hypot(u, v) / (k * (q.shR[j] + (q.shR[(j + 1) % PUD_N] - q.shR[j]) * t));
}
// the puddles a few road points either side of road point i
function puddlesBy(i, n) {
  const out = PUD.cand; out.length = 0;
  for (let j = Math.max(0, i - n); j <= i + n; j++) { if (j % 7) { j += 6 - (j % 7); continue; } const q = puddleAt(j); if (q) out.push(q); }
  return out;
}
// a wheel through the water (x, y where it is, vx, vy how it's moving; s: how hard, 0..1): a sheet of spray fanned out
// from the tyre, a ring on the water from where it went in, and drops thrown out to the sides (a little forward, mostly
// sideways and up), some of them mud. The less water there is, the less of all that
function splash(q, x, y, vx, vy, s) {
  const sp = Math.hypot(vx, vy) || 1, ux = vx / sp, uy = vy / sp, lit = lampLight(x, y), wk = pudK(pudLevel(q));
  if (PUD.rings.length < 40) PUD.rings.push({ q, t: 0, max: 0.55 + 0.45 * s, s, d: inWater(q, x, y, 1), lx: (x - q.x) * q.c + (y - q.y) * q.s, ly: -(x - q.x) * q.s + (y - q.y) * q.c });
  if (PUD.sheets.length < 24 && s > 0.2) PUD.sheets.push({ x, y, ux, uy, t: 0, s: s * (0.45 + 0.55 * wk), lit });
  q.stir = Math.min(1, q.stir + 0.5 * s + 0.15);
  for (let k = 0, n = Math.round((3 + 11 * s) * (0.35 + 0.65 * wk)); k < n && PUD.drops.length < 160; k++) {
    const side = rand() < 0.5 ? -1 : 1, out = (30 + rand() * 90) * (0.6 + s), fw = sp * (0.12 + rand() * 0.24);
    PUD.drops.push({ x: x + (rand() - 0.5) * 6, y: y + (rand() - 0.5) * 6, z: 1, vx: ux * fw - uy * side * out + (rand() - 0.5) * 30, vy: uy * fw + ux * side * out + (rand() - 0.5) * 30,
      vz: (60 + rand() * 130) * (0.5 + 0.7 * s), r: 1.6 + rand() * 2.4, mud: rand() < 0.22, lit });
  }
}
// a wheel through the wet mud where a puddle has gone: a fleck or two of mud thrown up
function mudFlick(x, y, vx, vy, s) {
  const sp = Math.hypot(vx, vy) || 1, ux = vx / sp, uy = vy / sp, lit = lampLight(x, y);
  for (let k = 0, n = 1 + Math.round(2 * s); k < n && PUD.drops.length < 160; k++) {
    const side = rand() < 0.5 ? -1 : 1, out = (20 + rand() * 50) * (0.6 + s);
    PUD.drops.push({ x, y, z: 1, vx: ux * sp * 0.15 - uy * side * out, vy: uy * sp * 0.15 + ux * side * out, vz: (40 + rand() * 80) * (0.5 + 0.5 * s), r: 1.8 + rand() * 1.8, mud: true, lit });
  }
}
// every frame: wheels in the water (yours, and the traffic's and the police's, roughly), the spray, the drops, the
// rings, the water going down, the wet tracks
function updatePuddles(dt) {
  for (let k = PUD.drops.length - 1; k >= 0; k--) {
    const d = PUD.drops[k], kd = Math.exp(-1.2 * dt);
    d.vz -= 640 * dt; d.vx *= kd; d.vy *= kd; d.x += d.vx * dt; d.y += d.vy * dt; d.z += d.vz * dt;
    if (d.z <= 0) { if (rand() < 0.7) wetSpot(d.x, d.y, d.r * (d.mud ? 0.6 : 0.8), d.mud); PUD.drops[k] = PUD.drops[PUD.drops.length - 1]; PUD.drops.pop(); }
  }
  for (let k = PUD.sheets.length - 1; k >= 0; k--) { const h = PUD.sheets[k]; h.t += dt; if (h.t >= 0.3) { PUD.sheets[k] = PUD.sheets[PUD.sheets.length - 1]; PUD.sheets.pop(); } }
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
        for (const q of L) { if (inWater(q, x, y, pudK(pudLevel(q))) < 1) { hit = q; break; } if (inWater(q, x, y, 1) < 1) hollow = q; }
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
      for (const q of L) if (inWater(q, x, y, pudK(pudLevel(q))) < 1) { const s = clamp(tc.v / 400, 0.15, 0.6); splash(q, x, y, fx * tc.v, fy * tc.v, s); pudDrain(q, 0.08 * s); tc.splT = tc.wetT = T; break; }
    }
  }
}
// The light the map piece has at the puddle (its light map: the moonlight there and its lamps), which everything in the
// water is lit by as the map piece's own paint is; the nearest lamp (its light shows on the water); the crowns of trees
// leaning over it (the water stays under them)
function pudLight(q) {
  const ch = getChunk(Math.floor(q.x / CS), Math.floor(q.y / CS), false), m = moonAt(q.x, q.y), I = lampLight(q.x, q.y);
  q.L = [Math.min(1, (28 + 58 * m + 255 * I) / 255), Math.min(1, (34 + 66 * m + 186 * I) / 255), Math.min(1, (54 + 92 * m + 105 * I) / 255)];
  q.m = m; q.I = I; q.lit = !!(ch && ch.lamps); q.spr = null;
  let best = null, bd = 1e18;
  if (ch && ch.lamps) for (const Lp of ch.lamps) { const d = (Lp.lx - q.x) ** 2 + (Lp.ly - q.y) ** 2; if (d < bd) { bd = d; best = Lp; } }
  if (best) { const dx = best.lx - q.x, dy = best.ly - q.y, d = Math.hypot(dx, dy) || 1; q.lampU = [(dx * q.c + dy * q.s) / d, (-dx * q.s + dy * q.c) / d]; } else q.lampU = null;
  q.crowns = ch && ch.crowns ? ch.crowns.filter(([x, y, r]) => Math.hypot(x - q.x, y - q.y) < r + q.rx + 4) : [];
}
// The still part of the water, painted once (into a little canvas, in the puddle's own frame): dark and deep in the
// middle, shallow and muddy toward the edge (the mud showing through), mud hanging in it here and there, the bank's
// shadow just inside the edge, a leaf or two afloat; then the map piece's light laid over it
function pudSprite(q) {
  const res = Math.max(0.75, Math.round(LZ * 4) / 4);
  if (q.spr && q.sprRes === res) return q.spr;
  const pad = 2, W = Math.ceil((2 * q.rx + 2 * pad) * res), H = Math.ceil((2 * q.ry + 2 * pad) * res);
  const c = document.createElement('canvas'); c.width = W; c.height = H;
  const g = c.getContext('2d'), rx = q.rx, ry = q.ry;
  g.setTransform(res, 0, 0, res, W / 2, H / 2);
  g.save(); pudOutline(g, q, 1); g.clip();
  g.save(); g.scale(1, ry / rx);                    // (round gradients stretched to the puddle)
  const gr = g.createRadialGradient(0, 0, 0, 0, 0, rx);
  gr.addColorStop(0, '#0e1219'); gr.addColorStop(0.5, '#141a22'); gr.addColorStop(0.78, '#262624'); gr.addColorStop(1, '#3f3426');
  g.fillStyle = gr; g.fillRect(-rx - 2, -rx - 2, 2 * rx + 4, 2 * rx + 4);
  for (let k = 0; k < 3; k++) {                     // mud hanging in it
    const u = (nh(q.i, 251 + k) - 0.5) * 1.1 * rx, v = (nh(q.i, 254 + k) - 0.5) * 1.1 * rx, r = (0.25 + 0.25 * nh(q.i, 257 + k)) * rx;
    const mg = g.createRadialGradient(u, v, 0, u, v, r); mg.addColorStop(0, 'rgba(96,74,48,0.2)'); mg.addColorStop(1, 'rgba(96,74,48,0)');
    g.fillStyle = mg; g.fillRect(u - r, v - r, 2 * r, 2 * r);
  }
  g.restore();
  g.lineJoin = 'round';                             // toward the edge it's shallow: the mud shows through
  for (const [w, a] of [[1.5, 0.14], [0.95, 0.18], [0.5, 0.24], [0.2, 0.3]]) { g.lineWidth = w * ry; g.strokeStyle = 'rgba(92,72,48,' + a + ')'; pudOutline(g, q, 1); g.stroke(); }
  g.lineWidth = 1.1; g.strokeStyle = 'rgba(14,10,6,0.35)'; pudOutline(g, q, 0.985); g.stroke();   // the bank's shadow
  if (LEAVES.length && nh(q.i, 261) < 0.55) {      // a leaf or two afloat
    for (let k = 0, n = nh(q.i, 262) < 0.4 ? 2 : 1; k < n; k++) {
      const img = LEAVES[ROAD_LEAVES[(nh(q.i, 263 + k) * ROAD_LEAVES.length) | 0] % LEAVES.length], sz = 7 + nh(q.i, 265 + k) * 3;
      const u = (nh(q.i, 267 + k) - 0.5) * 0.9 * rx, v = (nh(q.i, 269 + k) - 0.5) * 0.8 * ry;
      g.save(); g.translate(u, v); g.rotate(nh(q.i, 271 + k) * TAU); g.globalAlpha = 0.92; g.drawImage(img, -sz / 2, -sz / 2, sz, sz); g.restore();
    }
  }
  g.restore();
  // the map piece's light over all of it (and nothing outside the edge)
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'multiply';
  g.fillStyle = 'rgb(' + Math.round(q.L[0] * 255) + ',' + Math.round(q.L[1] * 255) + ',' + Math.round(q.L[2] * 255) + ')'; g.fillRect(0, 0, W, H);
  g.globalCompositeOperation = 'destination-in'; g.setTransform(res, 0, 0, res, W / 2, H / 2); g.fillStyle = '#000'; pudOutline(g, q, 1); g.fill();
  g.globalCompositeOperation = 'source-over';
  q.spr = c; q.sprRes = res; q.sprW = W / res; q.sprH = H / res;
  return c;
}
// on the map, under the cars: the water left in each puddle in view (it moves, and takes the light), and its rings
function drawPuddles() {
  const [x0, y0, x1, y1] = visibleRange(40);
  PUD.vis.length = 0;
  for (const [i0, i1] of roadRuns(x0, y0, x1, y1)) for (let i = i0 + ((7 - (i0 % 7)) % 7); i <= i1; i += 7) {
    const q = puddleAt(i);
    if (q && q.x > x0 - q.rx && q.x < x1 + q.rx && q.y > y0 - q.rx && q.y < y1 + q.rx) PUD.vis.push(q);
  }
  if (!PUD.vis.length) return;
  setLayer(0);
  const mx = -0.55, my = -0.83;          // the way the moon's light comes from, on the screen
  for (const q of PUD.vis) {
    if (q.show === undefined) q.show = pudLevel(q);
    const k = pudK(q.show);
    if (k <= 0) continue;
    if (!q.lit) pudLight(q);
    const spr = pudSprite(q), t = T + q.ph, st = q.stir, rx = q.rx * k, ry = q.ry * k;
    ctx.save();
    if (q.crowns.length) { ctx.beginPath(); ctx.rect(q.x - q.rx - 8, q.y - q.rx - 8, 2 * q.rx + 16, 2 * q.rx + 16); for (const [cx, cy, r] of q.crowns) { ctx.moveTo(cx + r, cy); ctx.arc(cx, cy, r, 0, TAU, true); } ctx.clip(); }
    ctx.translate(q.x, q.y); ctx.rotate(q.rot);
    // the water: still, deep and shallow (the shallower it gets as it goes down, the more of the mud shows through)
    ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
    ctx.drawImage(spr, -q.sprW / 2 * k, -q.sprH / 2 * k, q.sprW * k, q.sprH * k);
    pudOutline(ctx, q, k);
    if (q.show < 0.95) { ctx.globalAlpha = 0.32 * Math.pow(1 - q.show, 0.8); ctx.fillStyle = 'rgb(' + Math.round(70 * q.L[0]) + ',' + Math.round(54 * q.L[1]) + ',' + Math.round(37 * q.L[2]) + ')'; ctx.fill(); }
    ctx.clip();
    // what shines in it: the night sky (brighter where the moon is out), toward the moon's side
    ctx.globalCompositeOperation = 'lighter';
    const lu = mx * q.c + my * q.s, lv = -mx * q.s + my * q.c, sx = lu * rx * 0.5, sy = lv * ry * 0.5, sr = rx * 1.05;
    const sk = ctx.createRadialGradient(sx, sy, 0, sx, sy, sr), sa = 0.16 + 0.26 * q.m;
    sk.addColorStop(0, 'rgba(118,140,196,' + sa.toFixed(3) + ')'); sk.addColorStop(0.55, 'rgba(84,104,156,' + (sa * 0.45).toFixed(3) + ')'); sk.addColorStop(1, 'rgba(60,80,130,0)');
    ctx.globalAlpha = 1; ctx.fillStyle = sk; ctx.fillRect(-rx - 2, -ry - 2, 2 * rx + 4, 2 * ry + 4);
    // the nearest lamp's light, on the side toward it
    if (q.lampU && q.I > 0.04) {
      const px = q.lampU[0] * rx * 0.55, py = q.lampU[1] * ry * 0.55, pr = rx * 0.8, la = Math.min(0.6, 0.75 * q.I);
      const lg = ctx.createRadialGradient(px, py, 0, px, py, pr);
      lg.addColorStop(0, 'rgba(255,178,100,' + la.toFixed(3) + ')'); lg.addColorStop(0.5, 'rgba(240,150,80,' + (la * 0.35).toFixed(3) + ')'); lg.addColorStop(1, 'rgba(220,130,60,0)');
      ctx.fillStyle = lg; ctx.fillRect(-rx - 2, -ry - 2, 2 * rx + 4, 2 * ry + 4);
    }
    // the moon caught along the far edge, wobbling (more when it has just been stirred), and a fainter glint across
    ctx.lineCap = 'round'; ctx.strokeStyle = '#a9bde6';
    const a0 = 3.5 + 0.35 * Math.sin(t * 1.5) + st * 0.6 * Math.sin(t * 9), a1 = a0 + 1.3 + 0.3 * Math.sin(t * 2.1 + 1.3);
    for (const [w, a] of [[3.2, 0.07], [1.2, 0.3]]) {
      ctx.globalAlpha = a * (1 + 0.35 * Math.sin(t * 2.7)) + 0.2 * st; ctx.lineWidth = w;
      ctx.beginPath(); ctx.ellipse(0, 0, Math.max(1, rx * 0.8 - st * 1.5 * Math.sin(t * 11)), Math.max(1, ry * 0.72), 0, a0, a1); ctx.stroke();
    }
    ctx.globalAlpha = 0.1 + 0.05 * Math.sin(t * 3.3 + 2); ctx.lineWidth = 1;
    ctx.beginPath(); ctx.ellipse(0, 0, Math.max(1, rx * 0.5), Math.max(1, ry * 0.42), 0, a0 + 0.6, a0 + 1.3); ctx.stroke();
    // a glint or two, coming and going
    ctx.fillStyle = '#e8f0ff';
    for (let j = 0; j < 3; j++) {
      const w = Math.pow(Math.max(0, Math.sin(t * (0.9 + 0.5 * nh(q.i, 281 + j)) + nh(q.i, 284 + j) * TAU)), 8);
      if (w < 0.02) continue;
      ctx.globalAlpha = 0.75 * w; ctx.beginPath(); ctx.arc((nh(q.i, 287 + j) - 0.5) * 1.1 * rx, (nh(q.i, 290 + j) - 0.5) * 1.0 * ry, 0.7 + 0.5 * w, 0, TAU); ctx.fill();
    }
    // now and then a ring spreads over it (a drip from the trees, the wind), and the rings where a wheel went through:
    // a light crest and the dark of the trough just inside it, out to the edge (and no further)
    const u = (t * 0.27) % 1;
    if (u < 0.75) pudRing(q.c * 0 + rx * 0.2 * Math.sin(q.ph), ry * 0.15 * Math.cos(q.ph), Math.max(0.5, rx * 0.75 * u / 0.75), 0.16 * (1 - u / 0.75) * Math.min(1, u * 10), 1);
    for (const r of PUD.rings) {
      if (r.q !== q) continue;
      const f = r.t / r.max, e = 1 - (1 - f) * (1 - f), R = Math.max(1, q.rx * k * Math.max(0.4, 1.3 - r.d / Math.max(0.3, k)) * e), a = (0.55 * r.s + 0.2) * (1 - f);
      pudRing(r.lx, r.ly, R, a, 1.4); if (f > 0.15) pudRing(r.lx, r.ly, R * 0.62, a * 0.6, 1);
    }
    ctx.restore();
  }
  ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1; ctx.lineCap = 'butt';
}
function pudRing(x, y, R, a, w) {         // (in the puddle's frame, its edge already clipping)
  if (!(a > 0.004)) return;
  ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = a; ctx.strokeStyle = '#b4c6ea'; ctx.lineWidth = w;
  ctx.beginPath(); ctx.arc(x, y, R, 0, TAU); ctx.stroke();
  ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = a * 0.5; ctx.strokeStyle = '#05070a'; ctx.lineWidth = w * 0.9;
  ctx.beginPath(); ctx.arc(x, y, Math.max(0.3, R - w * 1.3), 0, TAU); ctx.stroke();
}
// over the cars: the spray (a sheet of water fanned out to each side of the tyre and back, thinning as it flies, a little
// mist where it came off), then the drops in the air (water, catching a lamp's light, and specks of mud)
function drawSplash() {
  if (!PUD.drops.length && !PUD.sheets.length) return;
  if (PUD.sheets.length) {
    setLayer(0);
    for (const h of PUD.sheets) {
      const f = h.t / 0.3, e = 1 - (1 - f) * (1 - f), S = 0.6 + 0.9 * h.s, nx = -h.uy, ny = h.ux, fade = (1 - f) * (1 - f), lit = 0.6 + 0.4 * Math.min(1, h.lit);
      for (const sd of [-1, 1]) {
        const tx = h.x + nx * sd * (5 + 24 * e) * S - h.ux * (3 + 14 * e) * S, ty = h.y + ny * sd * (5 + 24 * e) * S - h.uy * (3 + 14 * e) * S;
        const bx = h.x + nx * sd * 2, by = h.y + ny * sd * 2;
        ctx.globalAlpha = 0.3 * fade * lit; ctx.fillStyle = '#d5e2f6';
        ctx.beginPath(); ctx.moveTo(bx + h.ux * 2, by + h.uy * 2);
        ctx.quadraticCurveTo(h.x + nx * sd * 12 * e * S + h.ux * 4, h.y + ny * sd * 12 * e * S + h.uy * 4, tx + h.ux * 3, ty + h.uy * 3);
        ctx.lineTo(tx - h.ux * (4 + 6 * e) * S, ty - h.uy * (4 + 6 * e) * S);
        ctx.quadraticCurveTo(h.x + nx * sd * 6 * S - h.ux * 8 * e * S, h.y + ny * sd * 6 * S - h.uy * 8 * e * S, bx - h.ux * 2, by - h.uy * 2);
        ctx.closePath(); ctx.fill();
        ctx.globalAlpha = 0.35 * fade * lit; ctx.strokeStyle = '#eef4ff'; ctx.lineWidth = 0.9; ctx.stroke();      // its leading edge
      }
      ctx.globalAlpha = 0.1 * fade; ctx.fillStyle = '#c9d6ea';
      ctx.beginPath(); ctx.arc(h.x - h.ux * 10 * e, h.y - h.uy * 10 * e, (4 + 12 * e) * S, 0, TAU); ctx.fill();
    }
  }
  ctx.lineCap = 'round';
  for (const d of PUD.drops) {
    const k = kAir(d.z), sx = LCX + (d.x - LCAMX) * k, sy = LCY + (d.y - LCAMY) * k, r = d.r * k;
    if (sx < -10 || sy < -10 || sx > SW + 10 || sy > SH + 10) continue;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    const vl = Math.hypot(d.vx, d.vy) || 1, ln = Math.min(3.4, vl * 0.013) * r, x0 = sx - d.vx / vl * ln, y0 = sy - d.vy / vl * ln;     // a streak along the way it flies
    if (d.mud) { ctx.globalAlpha = 0.85; ctx.strokeStyle = '#3a2b1c'; ctx.lineWidth = Math.max(1, r * 1.3); ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(sx, sy); ctx.stroke(); continue; }
    const li = Math.min(1, d.lit);
    ctx.globalAlpha = 0.4 + 0.2 * li; ctx.strokeStyle = li > 0.3 ? '#b9c9e4' : '#7f95bb'; ctx.lineWidth = Math.max(1, r * 1.5);
    ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(sx, sy); ctx.stroke();
    ctx.globalAlpha = 0.6 + 0.35 * li; ctx.strokeStyle = li > 0.3 ? '#ffffff' : '#dfe8f8'; ctx.lineWidth = Math.max(0.7, r * 0.55);
    ctx.beginPath(); ctx.moveTo((x0 + sx) / 2, (y0 + sy) / 2); ctx.lineTo(sx, sy); ctx.stroke();
  }
  ctx.globalAlpha = 1; ctx.lineCap = 'butt';
}
