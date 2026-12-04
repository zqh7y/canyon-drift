// ---------------------------------------------------------------- the city's blocks
// Downtown is a grid: a street every CITY.grid, a block between, a ring of sidewalk round it and buildings packed
// in (taller ones rarer). Seen from above at night: flat roofs with their parapets, stair and lift huts, the AC units,
// the old wooden water tanks, a few gardens and a helipad on the tallest; their shadows thrown on the street. Each
// block is decided once (from its place on the grid), and pulled back off the main road wherever that cuts through.
const CITYB = new Map();
const ROOFS = ['#6b6e78', '#5f626c', '#77736c', '#585c64', '#6a645a', '#7e8189', '#646a70', '#726c64', '#5a5650'];
function cityPtsNear(X0, Y0, E, R) {
  const P = road.pts, out = [];
  for (const [i0, i1] of roadRuns(X0 - R, Y0 - R, X0 + E + R, Y0 + E + R)) for (let i = i0 - (i0 % 3); i <= i1; i += 3) if (i >= 0 && P[i].city > 0.5) out.push(P[i]);
  return out;
}
function cityBlocksIn(X0, Y0, E) {
  const pts = cityPtsNear(X0, Y0, E, 900);
  if (!pts.length) return [];
  const G = CITY.grid, out = [];
  for (let by = Math.floor(Y0 / G) - 1; by <= Math.floor((Y0 + E) / G); by++) for (let bx = Math.floor(X0 / G) - 1; bx <= Math.floor((X0 + E) / G); bx++) {
    const cx = (bx + 0.5) * G, cy = (by + 0.5) * G;
    if (cx + G < X0 || cy + G < Y0 || cx - G > X0 + E || cy - G > Y0 + E) continue;
    let near = false;
    for (const q of pts) if ((q.x - cx) ** 2 + (q.y - cy) ** 2 < 760 * 760) { near = true; break; }
    if (near) out.push(gridBlock(bx, by));
  }
  return out;
}
// a lot, pulled back where the main road cuts it: keep the biggest strip (whole columns or whole rows) that's clear
function trimToRoad(L) {
  const n = 9, xs = [], ys = [];
  for (let i = 0; i < n; i++) { xs.push(L.x0 + (L.x1 - L.x0) * i / (n - 1)); ys.push(L.y0 + (L.y1 - L.y0) * i / (n - 1)); }
  const quick = [[0, 0], [n - 1, 0], [0, n - 1], [n - 1, n - 1], [4, 4], [4, 0], [4, n - 1], [0, 4], [n - 1, 4]];
  if (quick.every(([i, j]) => offRoad(xs[i], ys[j], 12))) return L;
  const badC = new Array(n).fill(false), badR = new Array(n).fill(false);
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) if (!offRoad(xs[i], ys[j], 12)) { badC[i] = true; badR[j] = true; }
  const run = bad => { let b0 = -1, b1 = -2, st = -1; for (let i = 0; i < n; i++) { if (bad[i]) { st = -1; continue; } if (st < 0) st = i; if (i - st > b1 - b0) { b0 = st; b1 = i; } } return [b0, b1]; };
  const [c0, c1] = run(badC), [r0, r1] = run(badR);
  const aC = c1 > c0 ? (xs[c1] - xs[c0]) * (L.y1 - L.y0) : 0, aR = r1 > r0 ? (ys[r1] - ys[r0]) * (L.x1 - L.x0) : 0;
  if (!aC && !aR) return null;
  return aC >= aR ? { x0: xs[c0], y0: L.y0, x1: xs[c1], y1: L.y1 } : { x0: L.x0, y0: ys[r0], x1: L.x1, y1: ys[r1] };
}
function gridBlock(bx, by) {
  const key = bx * 100003 + by;
  let b = CITYB.get(key);
  if (b) return b;
  const G = CITY.grid, h = CITY.street / 2, rnd = mulberry32(hash2(bx, by, SEED + 913));
  b = { bx, by, x0: bx * G + h, y0: by * G + h, x1: (bx + 1) * G - h, y1: (by + 1) * G - h, blds: [] };
  const lots = [];
  const split = (ax, ay, cx, cy, d) => {
    const w = cx - ax, hh = cy - ay;
    if ((w < 118 && hh < 118) || d > 4 || (d > 1 && rnd() < 0.2)) { lots.push([ax, ay, cx, cy]); return; }
    if (w >= hh) { const m = ax + w * (0.36 + rnd() * 0.28); split(ax, ay, m, cy, d + 1); split(m, ay, cx, cy, d + 1); }
    else { const m = ay + hh * (0.36 + rnd() * 0.28); split(ax, ay, cx, m, d + 1); split(ax, m, cx, cy, d + 1); }
  };
  split(b.x0 + 11, b.y0 + 11, b.x1 - 11, b.y1 - 11, 0);
  for (const [ax, ay, cx, cy] of lots) {
    const gp = 2 + rnd() * 3, L = trimToRoad({ x0: ax + gp, y0: ay + gp, x1: cx - gp, y1: cy - gp });
    const hgt = 0.22 + Math.pow(rnd(), 1.7) * 0.95, roof = ROOFS[(rnd() * ROOFS.length) | 0], seed = (rnd() * 1e9) | 0;
    if (!L || L.x1 - L.x0 < 24 || L.y1 - L.y0 < 24) continue;
    b.blds.push(Object.assign(L, { h: hgt, roof, seed }));
  }
  // which sides face the main road (shop fronts, signs): an edge whose outside, a little way out, is the road
  for (const B of b.blds) {
    const mx = (B.x0 + B.x1) / 2, my = (B.y0 + B.y1) / 2;
    B.front = [[B.x0 - 26, my, 0], [B.x1 + 26, my, 1], [mx, B.y0 - 26, 2], [mx, B.y1 + 26, 3]].filter(([x, y]) => !offRoad(x, y, 0)).map(e => e[2]);
  }
  CITYB.set(key, b);
  if (CITYB.size > 600) CITYB.delete(CITYB.keys().next().value);
  return b;
}
function drawCityGround(g, blocks) {
  const G = CITY.grid, h = CITY.street / 2;
  g.fillStyle = '#34363c';                                     // the streets
  for (const b of blocks) g.fillRect(b.bx * G, b.by * G, G, G);
  g.lineWidth = 1.6; g.strokeStyle = 'rgba(236,232,220,0.55)'; g.setLineDash([10, 12]);   // their centre lines
  for (const b of blocks) { g.beginPath(); g.moveTo(b.bx * G, b.by * G); g.lineTo((b.bx + 1) * G, b.by * G); g.moveTo(b.bx * G, b.by * G); g.lineTo(b.bx * G, (b.by + 1) * G); g.stroke(); }
  g.setLineDash([]);
  for (const b of blocks) {                                    // the sidewalk round the block, its kerb
    g.fillStyle = '#5c5e64'; g.fillRect(b.x0, b.y0, b.x1 - b.x0, b.y1 - b.y0);
    g.lineWidth = 1.5; g.strokeStyle = 'rgba(176,178,186,0.55)'; g.strokeRect(b.x0 + 0.75, b.y0 + 0.75, b.x1 - b.x0 - 1.5, b.y1 - b.y0 - 1.5);
  }
  for (const b of blocks) for (const B of b.blds) {            // the shadows, longer from the taller ones
    const ox = 4 + 15 * B.h, oy = 6 + 19 * B.h;
    g.fillStyle = 'rgba(0,0,0,0.5)'; g.fillRect(B.x0 + ox, B.y0 + oy, B.x1 - B.x0, B.y1 - B.y0);
  }
  for (const b of blocks) for (const B of b.blds) drawRoof(g, B);
}
function drawRoof(g, B) {
  const r = mulberry32(B.seed), w = B.x1 - B.x0, hh = B.y1 - B.y0;
  g.fillStyle = B.roof; g.fillRect(B.x0, B.y0, w, hh);
  g.lineWidth = 2.4; g.strokeStyle = 'rgba(255,255,255,0.13)'; g.strokeRect(B.x0 + 1.6, B.y0 + 1.6, w - 3.2, hh - 3.2);   // the parapet
  g.lineWidth = 1; g.strokeStyle = 'rgba(0,0,0,0.45)'; g.strokeRect(B.x0 + 0.5, B.y0 + 0.5, w - 1, hh - 1);
  const at = (u, v) => [B.x0 + 6 + u * (w - 12), B.y0 + 6 + v * (hh - 12)];
  if (B.h > 0.86 && w > 50 && hh > 50) {                       // a tower: a setback top, sometimes a helipad
    const k = 0.16 + r() * 0.08;
    g.fillStyle = 'rgba(255,255,255,0.08)'; g.fillRect(B.x0 + w * k, B.y0 + hh * k, w * (1 - 2 * k), hh * (1 - 2 * k));
    g.strokeStyle = 'rgba(0,0,0,0.35)'; g.lineWidth = 1.2; g.strokeRect(B.x0 + w * k, B.y0 + hh * k, w * (1 - 2 * k), hh * (1 - 2 * k));
    if (r() < 0.45) {
      const cx = B.x0 + w / 2, cy = B.y0 + hh / 2, R = Math.min(w, hh) * 0.26;
      g.fillStyle = '#2c2f36'; g.beginPath(); g.arc(cx, cy, R, 0, TAU); g.fill();
      g.strokeStyle = '#d9b94a'; g.lineWidth = 1.6; g.beginPath(); g.arc(cx, cy, R - 2, 0, TAU); g.stroke();
      g.strokeStyle = '#e8e6dc'; g.lineWidth = 2; g.beginPath();
      g.moveTo(cx - R * 0.35, cy - R * 0.45); g.lineTo(cx - R * 0.35, cy + R * 0.45); g.moveTo(cx + R * 0.35, cy - R * 0.45); g.lineTo(cx + R * 0.35, cy + R * 0.45);
      g.moveTo(cx - R * 0.35, cy); g.lineTo(cx + R * 0.35, cy); g.stroke();
      B.pad = true;
    }
    B.beacon = [B.x0 + w * (0.2 + r() * 0.6), B.y0 + hh * (0.2 + r() * 0.6)];
  }
  if (r() < 0.07 && w > 46 && hh > 46) {                       // a roof garden
    g.fillStyle = '#3d5a3a'; g.fillRect(B.x0 + 7, B.y0 + 7, w - 14, hh - 14);
    for (let k = 0, n = 3 + ((r() * 5) | 0); k < n; k++) { const [x, y] = at(0.1 + r() * 0.8, 0.1 + r() * 0.8); g.fillStyle = '#2d4a2c'; g.beginPath(); g.arc(x, y, 3 + r() * 4, 0, TAU); g.fill(); }
  }
  for (let k = 0, n = 1 + ((r() * 2) | 0); k < n; k++) {      // stair and lift huts
    const bw = 10 + r() * 12, bh = 8 + r() * 9, [x, y] = at(r(), r());
    g.fillStyle = 'rgba(0,0,0,0.35)'; g.fillRect(x - bw / 2 + 2, y - bh / 2 + 3, bw, bh);
    g.fillStyle = 'rgba(30,30,34,0.55)'; g.fillRect(x - bw / 2, y - bh / 2, bw, bh);
    g.fillStyle = 'rgba(255,255,255,0.12)'; g.fillRect(x - bw / 2, y - bh / 2, bw, 1.6);
  }
  for (let k = 0, n = (r() * 6) | 0; k < n; k++) {            // AC units
    const [x, y] = at(r(), r());
    g.fillStyle = '#9ca0a8'; g.fillRect(x - 3.5, y - 3, 7, 6);
    g.fillStyle = '#4a4d54'; g.beginPath(); g.arc(x, y, 1.6, 0, TAU); g.fill();
  }
  if (B.h > 0.3 && B.h < 0.85 && r() < 0.42 && w * hh > 1800) { // the wooden water tank, on its legs
    const [x, y] = at(0.15 + r() * 0.7, 0.15 + r() * 0.7), R = 6.5 + r() * 2.5;
    g.fillStyle = 'rgba(0,0,0,0.4)'; g.beginPath(); g.arc(x + 3, y + 4, R, 0, TAU); g.fill();
    g.fillStyle = '#7b5537'; g.beginPath(); g.arc(x, y, R, 0, TAU); g.fill();
    g.strokeStyle = '#4e3220'; g.lineWidth = 1; g.beginPath(); g.arc(x, y, R - 1.6, 0, TAU); g.stroke();
    g.fillStyle = '#9a7452'; g.beginPath(); g.arc(x, y, R * 0.42, 0, TAU); g.fill();
  }
  B.sky = [];
  for (let k = 0, n = (r() * 3.2) | 0; k < n; k++) { const [x, y] = at(r(), r()); g.fillStyle = '#26303c'; g.fillRect(x - 4, y - 2.5, 8, 5); B.sky.push([x, y, r() < 0.55]); }   // skylights
}
// at night: the shops along the main road light the sidewalk; neon on the fronts; lit skylights; the towers' red lights
function cityLightMap(lg, blocks) {
  for (const b of blocks) for (const B of b.blds) for (const e of B.front) {
    const r = mulberry32(B.seed + e * 7), n = Math.max(1, Math.round(((e < 2 ? B.y1 - B.y0 : B.x1 - B.x0)) / 60));
    for (let k = 0; k < n; k++) {
      if (r() < 0.25) continue;
      const u = (k + 0.5) / n, x = e === 0 ? B.x0 - 10 : e === 1 ? B.x1 + 10 : B.x0 + (B.x1 - B.x0) * u, y = e === 2 ? B.y0 - 10 : e === 3 ? B.y1 + 10 : B.y0 + (B.y1 - B.y0) * u;
      const col = r() < 0.6 ? '255,206,140' : r() < 0.5 ? '170,220,255' : '255,150,210', R = 46 + r() * 34, gr = lg.createRadialGradient(x, y, 0, x, y, R);
      gr.addColorStop(0, 'rgba(' + col + ',0.75)'); gr.addColorStop(0.5, 'rgba(' + col + ',0.25)'); gr.addColorStop(1, 'rgba(' + col + ',0)');
      lg.fillStyle = gr; lg.fillRect(x - R, y - R, R * 2, R * 2);
    }
  }
}
const NEON = ['255,79,163', '63,240,255', '164,107,255', '255,154,60', '120,255,140'];
function cityGlow(g, blocks) {
  g.lineCap = 'round';
  for (const b of blocks) for (const B of b.blds) {
    for (const [x, y, on] of B.sky || []) if (on) { g.globalAlpha = 0.9; g.fillStyle = '#ffd99a'; g.fillRect(x - 3.4, y - 2, 6.8, 4); }
    if (B.beacon) { g.globalAlpha = 0.9; g.drawImage(TAIL, B.beacon[0] - 6, B.beacon[1] - 6, 12, 12); }
    for (const e of B.front) {
      const r = mulberry32(B.seed + e * 13);
      if (r() < 0.45) continue;
      const len = e < 2 ? B.y1 - B.y0 : B.x1 - B.x0, a = len * (0.1 + r() * 0.3), l = Math.min(len * 0.6, 22 + r() * 40), col = NEON[(r() * NEON.length) | 0];
      const p0 = e === 0 ? [B.x0 - 1.5, B.y0 + a] : e === 1 ? [B.x1 + 1.5, B.y0 + a] : e === 2 ? [B.x0 + a, B.y0 - 1.5] : [B.x0 + a, B.y1 + 1.5];
      const p1 = e < 2 ? [p0[0], Math.min(B.y1 - 4, p0[1] + l)] : [Math.min(B.x1 - 4, p0[0] + l), p0[1]];
      g.globalAlpha = 1; g.lineWidth = 7; g.strokeStyle = 'rgba(' + col + ',0.25)'; g.beginPath(); g.moveTo(p0[0], p0[1]); g.lineTo(p1[0], p1[1]); g.stroke();
      g.lineWidth = 2.2; g.strokeStyle = 'rgba(' + col + ',0.95)'; g.stroke();
    }
  }
  g.globalAlpha = 1; g.lineCap = 'butt';
}
function cityRuns(runs) {
  const P = road.pts, out = [];
  for (const [i0, i1] of runs) {
    let a = -1;
    for (let i = i0; i <= i1; i++) {
      const d = (P[i].city || 0) > 0.5;
      if (d && a < 0) a = i;
      if ((!d || i === i1) && a >= 0) { out.push([a, d ? i : i - 1]); a = -1; }
    }
  }
  return out;
}
