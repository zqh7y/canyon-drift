# AI lab drawn plain: no textures, trees, lights or effects, no map pieces baked; just the road and the cars,
# so training runs smoothly on any machine (and gets a bit more time per frame for the learning itself)
import sys
p = sys.argv[1]; s = open(p).read()
def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count: sys.exit(f'pattern found {n}x (want {count}): {old[:90]!r}')
    s = s.replace(old, new)
rep("  resetT: 0, armed: false, holo: [], base: null, gates: null, blendC: -1 };",
    "  resetT: 0, armed: false, holo: [], base: null, gates: null, blendC: -1, plain: true };   // plain: the lab is drawn without textures/effects")
rep("  k0 = drawWorld();", "  k0 = LAB.on && LAB.plain ? drawLabPlain() : drawWorld();")
rep("  drawPuffs(dust, k0, DUST);\n  if (LAB.on) { drawLab(k0); drawSmoke(k0); drawKick(k0); drawSparks(k0); }",
    "  if (!(LAB.on && LAB.plain)) drawPuffs(dust, k0, DUST);\n  if (LAB.on) { drawLab(k0); if (!LAB.plain) { drawSmoke(k0); drawKick(k0); drawSparks(k0); } }")
rep("  if (PETALS) { drawPetalList(PET.kick); drawTorii(); drawPetalList(PET.air); }",
    "  if (PETALS && !(LAB.on && LAB.plain)) { drawPetalList(PET.kick); drawTorii(); drawPetalList(PET.air); }")
# no map pieces while the plain lab is up (the road still gets built and old road forgotten)
rep("""  ensureRoad(y0 - 2400);
  const cx0 = Math.floor(x0 / CS),""", """  ensureRoad(y0 - 2400);
  if (LAB.on && LAB.plain) { if (frameN % 600 === 0) trimRoad(); return; }   // the plain lab draws the road itself
  const cx0 = Math.floor(x0 / CS),""")
# learning: a bit more time per frame (the drawing is cheap now); no smoke, sparks, leaves or petals
rep("""  const h = Math.min(dt, 1 / 30), t0 = performance.now();
  for (let k = 0; k < LAB.speed; k++) {
    if (k > 0 && performance.now() - t0 > LABW.budget) break;""", """  const h = Math.min(dt, 1 / 30), t0 = performance.now(), budget = LABW.budget * (LAB.plain ? 1.6 : 1);
  for (let k = 0; k < LAB.speed; k++) {
    if (k > 0 && performance.now() - t0 > budget) break;""")
rep("""  if (!L.out && !L.done) emitEffects(dt);
  kickLeaves(dt); updatePetals(dt);""", """  if (!LAB.plain) { if (!L.out && !L.done) emitEffects(dt); kickLeaves(dt); updatePetals(dt); }""")
rep("""  if (road.pts[road.fin - 1].s < LAB.trk.sEnd + (LABW.exam + 2) * (LABW.len + 700)) { rFeature(); finalizeWidths(); }
  manageChunks(); updateParticles(dt);""", """  if (road.pts[road.fin - 1].s < LAB.trk.sEnd + (LABW.exam + 2) * (LABW.len + 700)) { rFeature(); finalizeWidths(); }
  manageChunks(); if (!LAB.plain) updateParticles(dt);""")
rep("""  car.hold = false; car.orbit = null; POPS.length = 0;""", """  car.hold = false; car.orbit = null; POPS.length = 0;
  if (LAB.plain) { smoke.length = 0; dust.length = 0; sparks.length = 0; KICK.length = 0; PET.kick.length = 0; PET.air.length = 0; }""")
# the plain view itself
rep("""function drawLab(k0) {""", r"""// the AI lab, plain: a dark floor with a faint grid (so you can see it move), the strip between the walls, the asphalt,
// the walls, a dashed centre line, the parking lots. Drawn fresh each frame: no textures, no trees, no lights
function drawLabPlain() {
  const k0 = layerK(0), P = road.pts, [x0, y0, x1, y1] = visibleRange(140), runs = roadRuns(x0, y0, x1, y1);
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  ctx.fillStyle = '#0c1117'; ctx.fillRect(0, 0, SW, SH);
  ctx.setTransform(k0, 0, 0, k0, LCX - LCAMX * k0, LCY - LCAMY * k0);
  ctx.lineWidth = 1.2; ctx.strokeStyle = 'rgba(120,150,190,0.09)'; ctx.beginPath();
  for (let x = Math.floor(x0 / 160) * 160; x < x1; x += 160) { ctx.moveTo(x, y0); ctx.lineTo(x, y1); }
  for (let y = Math.floor(y0 / 160) * 160; y < y1; y += 160) { ctx.moveTo(x0, y); ctx.lineTo(x1, y); }
  ctx.stroke();
  const band = (lo, hi) => {
    ctx.beginPath();
    for (const [i0, i1] of runs) {
      for (let i = i0; i <= i1; i++) { const p = P[i], o = -lo(p); if (i === i0) ctx.moveTo(p.x + p.nx * o, p.y + p.ny * o); else ctx.lineTo(p.x + p.nx * o, p.y + p.ny * o); }
      for (let i = i1; i >= i0; i--) { const p = P[i], o = hi(p); ctx.lineTo(p.x + p.nx * o, p.y + p.ny * o); }
      ctx.closePath();
    }
  };
  const pads = padsNear(cam.x, cam.y, 1500);
  ctx.lineJoin = 'round';
  band(p => p.wl, p => p.wr); ctx.fillStyle = '#161d26'; ctx.fill();
  for (const pd of pads) { stadium(ctx, pd, CURB_W + 6); ctx.fill(); }
  band(p => p.hw, p => p.hw); ctx.fillStyle = '#262d37'; ctx.fill();
  for (const pd of pads) { stadium(ctx, pd, 0); ctx.fillStyle = '#232a33'; ctx.fill(); }
  ctx.lineWidth = 2.4; ctx.strokeStyle = '#5f6b7c';
  for (const side of [-1, 1]) { pathRunsM(ctx, runs, p => side * ((side < 0 ? p.wl : p.wr) - 2), p => !padHalfWidth(p.s)); ctx.stroke(); }
  ctx.setLineDash([14, 16]); ctx.lineWidth = 2; ctx.strokeStyle = 'rgba(150,165,185,0.35)';
  pathRunsM(ctx, runs, () => 0, p => !padHalfWidth(p.s)); ctx.stroke(); ctx.setLineDash([]);
  return k0;
}
function drawLab(k0) {""")
open(p, 'w').write(s); print('ok')
