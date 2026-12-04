# the live parts of the bay: sea under the map, towers over it, the other way's traffic
p = '/home/claude/drift/game/index.html'
s = open(p).read()
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, (old[:80], n)
    s = s.replace(old, new)

bay = open('/tmp/phys/hwy/bay.js').read()
rep("""function drawWorld() {""", bay + """function drawWorld() {""")
rep("""  ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (!full) { ctx.fillStyle = '#0b1210'; ctx.fillRect(0, 0, SW, SH); }
  const exact = Math.abs(k0 - RES) < 1e-7;     // chunk pixels == screen pixels: plain copies, no resampling""",
"""  ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (!full) { ctx.fillStyle = '#0b1210'; ctx.fillRect(0, 0, SW, SH); }
  SEAV.vis = SEAV.on || VIS.some(ch => ch.sea);
  if (SEAV.vis) { drawSea(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; }
  const exact = Math.abs(k0 - RES) < 1e-7;     // chunk pixels == screen pixels: plain copies, no resampling""")
rep("""  for (const tc of TRAF.cars) if (tc.live) drawTrafficCar(tc, k0, blinkOn);
}""", """  for (const tc of TRAF.cars) if (tc.live) drawTrafficCar(tc, k0, blinkOn);
  for (const o of ONC.cars) if (o.fade > 0.01) drawTrafficCar(o, k0, blinkOn);
}""")
# a fade (the other way's cars going into the tunnel)
rep("""    const A = TRAFFIC_ART[tc.kind], L = tc.L, Wd = A.w, on = tc.state !== 'parked', off = OFF_KINDS.includes(tc.kind), bike = isBike(tc.kind);""",
    """    const A = TRAFFIC_ART[tc.kind], L = tc.L, Wd = A.w, on = tc.state !== 'parked', off = OFF_KINDS.includes(tc.kind), bike = isBike(tc.kind), F = tc.fade === undefined ? 1 : tc.fade;""")
rep("""    at(tc.x + 2.5, tc.y + 3.5); ctx.globalAlpha = 0.5;
    ctx.drawImage(A.sh,""", """    at(tc.x + 2.5, tc.y + 3.5); ctx.globalAlpha = 0.5 * F;
    ctx.drawImage(A.sh,""")
rep("""      ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = fl ? 0.85 : 0.4;
      if (bike)""", """      ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = (fl ? 0.85 : 0.4) * F;
      if (bike)""")
rep("""      ctx.globalCompositeOperation = 'source-over';
    }
    ctx.globalAlpha = 1;
    // the front wheels, turned the way it is steering (they peek out at the sides)""",
    """      ctx.globalCompositeOperation = 'source-over';
    }
    ctx.globalAlpha = F;
    // the front wheels, turned the way it is steering (they peek out at the sides)""")
rep("""    if (lit > 0.02) { ctx.globalAlpha = lit; ctx.drawImage(A.lit[mi], -Wd / 2, -L / 2, Wd, L); }""",
    """    if (lit > 0.02) { ctx.globalAlpha = lit * F; ctx.drawImage(A.lit[mi], -Wd / 2, -L / 2, Wd, L); }""")
rep("""    if (on) { ctx.globalAlpha = 0.75; if (bike) ctx.drawImage(GLOW, -5,""", """    if (on) { ctx.globalAlpha = 0.75 * F; if (bike) ctx.drawImage(GLOW, -5,""")
rep("""    ctx.globalAlpha = on ? 0.45 + 0.55 * tc.brake : 0.12;             // brake lights""",
    """    ctx.globalAlpha = (on ? 0.45 + 0.55 * tc.brake : 0.12) * F;       // brake lights""")
rep("""    if (blinkOn && !bike && (tc.blink || tc.hazard > 0)) {             // indicators / hazard lights
      ctx.globalAlpha = 0.95;""", """    if (blinkOn && !bike && (tc.blink || tc.hazard > 0)) {             // indicators / hazard lights
      ctx.globalAlpha = 0.95 * F;""")
# towers over everything that is on the road
rep("""    drawSparks(k0);
    drawSplash();
  }""", """    drawSparks(k0);
    drawSplash();
    if (SEAV.vis) drawTowers();
  }""")
# keep it all going
rep("""  updateTraffic(dt);
  updateCops(dt);""", """  updateTraffic(dt);
  SEAV.on = roadAt(PS.s).hwy > 0.3; updateOnc(dt); updateShips(dt);
  updateCops(dt);""")
open(p, 'w').write(s)
print('bay ok')
