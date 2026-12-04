#!/usr/bin/env python3
# AI LAB, take 14 (looks): the swarm is drawn over the car in front so you see every brain, each with a short
# light trail of where it has just been; name tags don't sit on top of each other; the board loses the line that
# was empty most of the time; the split from the last road doesn't hang over into the next.
import sys
P = sys.argv[1]
s = open(P).read()
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt: sys.exit(f"expected {cnt}, found {n}: {old[:90]!r}")
    s = s.replace(old, new)
# trails: where each ghost has just been
rep("""cp: 0, t: 0, sPrev: p.s, splits: [], hits: 0,""", """cp: 0, t: 0, sPrev: p.s, splits: [], trail: [], trailT: 0, hits: 0,""")
rep("""  g.t += h; g.sPrev = s1;
  if (g.cp >= cps.length)""", """  g.t += h; g.sPrev = s1;
  if (g.kind !== 'test' && (g.trailT += h) > 0.06) { g.trailT = 0; g.trail.push(car.x, car.y); if (g.trail.length > 28) g.trail.splice(0, 2); }
  if (g.cp >= cps.length)""")
rep("""  LAB.t = 0; LAB.deadline = 30; LAB.lead = null; LAB.leadCp = 0; LAB.splitN = 0; LAB.fx = null; LAB.stageBest = null;""",
    """  LAB.t = 0; LAB.deadline = 30; LAB.lead = null; LAB.leadCp = 0; LAB.splitN = 0; LAB.fx = null; LAB.stageBest = null; LAB.splitT = 0;""")
# draw the car in front first, the swarm over it
rep("""  // the ghosts
  const H = labHolo(), C = CARS[carIdx], Lc = CAR_L, Wd = C.w, px = Lc * k0;""", """  // the one in front: the real car, lights and all
  if (L && !L.out && !L.done) { ghostIn(L); drawCar(k0); ghostOut(); }
  // light trails: where each brain has just driven
  world(); ctx.globalCompositeOperation = 'lighter'; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  for (const g of LAB.pop) {
    const tr = g.trail;
    if (g.out || tr.length < 4) continue;
    const a = g.done ? Math.max(0, 1 - g.endT * 2.5) : 1;
    if (a <= 0.01) continue;
    ctx.strokeStyle = g.kind === 'pro' ? 'rgba(255,200,90,1)' : g.kind ? 'rgba(110,255,170,1)' : 'rgba(80,200,255,1)';
    ctx.globalAlpha = 0.22 * a; ctx.lineWidth = 2.2;
    ctx.beginPath(); ctx.moveTo(tr[0], tr[1]);
    for (let i = 2; i < tr.length; i += 2) ctx.lineTo(tr[i], tr[i + 1]);
    ctx.lineTo(g.car.x, g.car.y); ctx.stroke();
  }
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  // the ghosts
  const H = labHolo(), C = CARS[carIdx], Lc = CAR_L, Wd = C.w, px = Lc * k0;""")
rep("""  for (const g of LAB.pop) {
    if (g === L && !g.out && !g.done) continue;
    let a = g.kind ? 0.62 : 0.42,""", """  for (const g of LAB.pop) {
    let a = g === L && !g.out && !g.done ? 0.3 : g.kind ? 0.62 : 0.45,""")
rep("""  // the one in front: the real car, lights and all, and a name tag on the PRO and on your AI
  if (L && !L.out && !L.done) { ghostIn(L); drawCar(k0); ghostOut(); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);""", """  // name tags on the PRO (above) and on your AI (below)
  ctx.setTransform(1, 0, 0, 1, 0, 0);""")
rep("""    ctx.fillText(g.kind === 'pro' ? 'PRO' : 'YOUR AI', LCX + (g.car.x - LCAMX) * k0, LCY + (g.car.y - LCAMY) * k0 - 38 * k0);""",
    """    ctx.fillText(g.kind === 'pro' ? 'PRO' : 'YOUR AI', LCX + (g.car.x - LCAMX) * k0, LCY + (g.car.y - LCAMY) * k0 + (g.kind === 'pro' ? -38 : 40) * k0);""")
# the board: no more half-empty line
rep("""  text('AI LAB  ·  GENERATION ' + (LAB.gen + 1), cx, 54 * u, 15, '#7fe3ff', 1);
  text('BEST ' + (sb ? labCost(sb).toFixed(2) : '—') + '      PRO ' + (pro && pro.done ? labCost(pro).toFixed(2) : '…'), cx, 74 * u, 12, '#ffd36a', 0.95);
  text('road ' + LAB.stage + '   ' + (L ? 'checkpoint ' + L.cp + '/' + LAB.trk.cps.length + '   ' : '') + LAB.t.toFixed(1) + ' s   ' + alive + ' on track   x' + LAB.speed, cx, 92 * u, 9.5, '#e9edf5', 0.75);""",
    """  text('AI LAB  ·  GENERATION ' + (LAB.gen + 1), cx, 54 * u, 15, '#7fe3ff', 1);
  text('road ' + LAB.stage + '   ' + (L ? 'checkpoint ' + L.cp + '/' + LAB.trk.cps.length + '   ' : '') + LAB.t.toFixed(1) + ' s   ' + alive + ' on track   x' + LAB.speed, cx, 74 * u, 10, '#e9edf5', 0.8);""")
rep("""    text('DRIVING TEST  ' + dots, cx, 108 * u, 9.5, '#ffd36a', 0.95);""", """    text('DRIVING TEST  ' + dots, cx, 92 * u, 9.5, '#ffd36a', 0.95);""")
rep("""    text('FORM  ' + dots + '  beat ' + (LAB.champ ? 'your AI' : 'the PRO') + ' on ' + LAB.streak + ' of ' + LABW.streak + ' roads in a row', cx, 108 * u, 9, '#ffd36a', 0.9);""",
    """    text('FORM  ' + dots + '  beat ' + (LAB.champ ? 'your AI' : 'the PRO') + ' on ' + LAB.streak + ' of ' + LABW.streak + ' roads in a row', cx, 92 * u, 9, '#ffd36a', 0.9);""")
rep("""    text(LAB.msg, cx, 128 * u, LAB.msg.length > 18 ? 17 : 22, LAB.msgCol, a);
    if (LAB.sub) text(LAB.sub, cx, 150 * u, 10, '#e9edf5', a * 0.85);
  }
  if (LAB.splitT > 0) text(LAB.split, cx, 174 * u, 15, LAB.splitCol, LAB.splitT * 2);""",
    """    text(LAB.msg, cx, 118 * u, LAB.msg.length > 18 ? 17 : 22, LAB.msgCol, a);
    if (LAB.sub) text(LAB.sub, cx, 140 * u, 10, '#e9edf5', a * 0.85);
  }
  if (LAB.splitT > 0) text(LAB.split, cx, 164 * u, 15, LAB.splitCol, LAB.splitT * 2);""")
rep("""  const L = LAB.lead, alive = LAB.pop.filter(g => !g.out && !g.done).length, pro = LAB.pro, sb = LAB.stageBest;""",
    """  const L = LAB.lead, alive = LAB.pop.filter(g => !g.out && !g.done).length;""")
open(P, 'w').write(s); print('ok', len(s))
