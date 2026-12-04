// the city across the bay, off to the left: its shore comes and goes at the edge of the view (D: how far out, from the
// bridge, it is; it swings between D0 and D0 + Dv along the road), the quay lit orange, streets of lamps, the lit
// windows of the blocks behind, the red lights on the tall ones, the cranes of the docks. All on the water's level
const CITY = { D0: 330, Dv: 620, cell: 46, far: 900 };
const cityD = s => CITY.D0 + CITY.Dv * smooth(clamp(vnoise(s, 0, 5200, 31) * 1.5 - 0.25, 0, 1));
function drawCity(k) {
  const P = road.pts, ps = PS.s, s0 = ps - 1500, s1 = ps + 2300;
  const i0 = Math.max((road.trimmed || 0) + 1, idxAtS(s0)), i1 = Math.min(road.fin - 1, idxAtS(s1));
  setLayer(-SEAV.depth);
  // the land: from the shore out
  ctx.beginPath(); let open = false;
  const shore = [];
  for (let i = i0; i <= i1; i += 3) {
    const p = P[i];
    if (!((p.hwy || 0) >= 0.5)) { if (open) break; continue; }
    const D = cityD(p.s), x = p.x - p.nx * (p.wl + D), y = p.y - p.ny * (p.wl + D);
    shore.push([x, y, p]);
    if (!open) { ctx.moveTo(x, y); open = true; } else ctx.lineTo(x, y);
  }
  if (shore.length < 2) return;
  for (let j = shore.length - 1; j >= 0; j--) { const [x, y, p] = shore[j]; ctx.lineTo(x - p.nx * CITY.far, y - p.ny * CITY.far); }
  ctx.closePath(); ctx.globalAlpha = 1; ctx.fillStyle = '#0b0d14'; ctx.fill();
  // the quay's edge
  ctx.beginPath(); shore.forEach(([x, y], j) => j ? ctx.lineTo(x, y) : ctx.moveTo(x, y));
  ctx.lineWidth = 5; ctx.strokeStyle = '#3a3c44'; ctx.stroke();
  // the lights: each cell along the shore, a few of them, the same ones every time (by the cell's number)
  ctx.globalCompositeOperation = 'lighter';
  const c0 = Math.floor(s0 / CITY.cell), c1 = Math.floor(s1 / CITY.cell), on = (T * 0.9) % 1 < 0.5;
  for (let c = c0; c <= c1; c++) {
    const s = c * CITY.cell, q = roadAt(s);
    if (q.hwy < 0.5) continue;
    const D = cityD(s), base = q.wl + D, at = (o, a) => [q.x - q.nx * (base + o) + q.tx * a, q.y - q.ny * (base + o) + q.ty * a];
    // the quay's lamps (every other cell), orange
    if (c % 2 === 0) { const [x, y] = at(10, 0); ctx.globalAlpha = 0.75; ctx.drawImage(SEAV.lamp, x - 22, y - 22, 44, 44); ctx.globalAlpha = 1; ctx.fillStyle = '#ffd9a0'; ctx.fillRect(x - 1.5, y - 1.5, 3, 3); }
    // a street running back from the shore, its lamps
    if (nh(c, 201) < 0.18) for (let m = 1; m < 7; m++) { const [x, y] = at(40 + m * 55, 0); ctx.globalAlpha = 0.5; ctx.drawImage(SEAV.lamp, x - 14, y - 14, 28, 28); }
    // blocks: lit windows (a little grid of them), whiter or warmer
    for (let b = 0; b < 3; b++) {
      if (nh(c * 3 + b, 202) > 0.55) continue;
      const o = 70 + nh(c * 3 + b, 203) * 520, w = 10 + nh(c * 3 + b, 204) * 22, warm = nh(c * 3 + b, 205) < 0.6;
      const [x, y] = at(o, (nh(c * 3 + b, 206) - 0.5) * CITY.cell);
      ctx.fillStyle = warm ? 'rgba(255,196,120,0.85)' : 'rgba(200,222,255,0.8)';
      for (let u = 0; u < 3; u++) for (let v = 0; v < 3; v++) if (nh(c * 31 + b * 7 + u * 3 + v, 207) < 0.62) ctx.fillRect(x + (u - 1) * w * 0.35, y + (v - 1) * w * 0.35, 2.2, 2.2);
      if (nh(c * 3 + b, 208) < 0.12 && on) { ctx.globalAlpha = 0.9; ctx.drawImage(TAIL, x - 7, y - 7, 14, 14); ctx.globalAlpha = 1; }
    }
    // the docks: now and then a gantry crane at the water's edge, picked out by its own lights
    if (nh(c, 209) < 0.05) {
      const [x, y] = at(26, 0), [x2, y2] = at(-34, 0);
      ctx.globalCompositeOperation = 'source-over'; ctx.lineWidth = 5; ctx.strokeStyle = '#2b2e36';
      ctx.beginPath(); ctx.moveTo(x - q.tx * 18, y - q.ty * 18); ctx.lineTo(x2 - q.tx * 18, y2 - q.ty * 18); ctx.moveTo(x + q.tx * 18, y + q.ty * 18); ctx.lineTo(x2 + q.tx * 18, y2 + q.ty * 18); ctx.stroke();
      ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = 'rgba(255,90,70,0.9)'; ctx.fillRect(x2 - 2, y2 - 2, 4, 4);
    }
  }
  ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
  // the city's own light, thrown up into the night along that side (the nearer it is, the more)
  const near = clamp(1 - (cityD(ps) - CITY.D0) / CITY.Dv, 0, 1), gr = ctx.createLinearGradient(0, 0, SW * 0.45, 0);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  gr.addColorStop(0, 'rgba(255,150,90,' + (0.05 + 0.1 * near).toFixed(3) + ')'); gr.addColorStop(1, 'rgba(255,150,90,0)');
  ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = gr; ctx.fillRect(0, 0, SW * 0.45, SH); ctx.globalCompositeOperation = 'source-over';
}
