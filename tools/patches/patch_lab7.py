#!/usr/bin/env python3
# AI LAB, take 7: cleaner. Touching a wall costs 3 s, spinning costs time, and to take over your car a brain has
# to be faster than the driver in your car on 5 roads in a row with no more wall hits, no more spinning, as much
# room to the walls and as much angle. In your game the learned brain hands back to the PRO's manners from
# further out when there is traffic about. The learning curve shows the whole generation (line) and its best (dots).
import sys
P = sys.argv[1]
s = open(P).read()
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt: sys.exit(f"expected {cnt}, found {n}: {old[:90]!r}")
    s = s.replace(old, new)
rep("""const LABW = { wall: 1.5, side: 0.3, near: 12, nearK: 1.2, out: 120, budget: 6, gap: 300, len: 3000, streak: 5 };""",
    """const LABW = { wall: 3, side: 0.3, near: 12, nearK: 1.2, spin: 1.2, spinK: 1.5, out: 120, budget: 6, gap: 300, len: 3000, streak: 5 };""")
rep("""// the slide across). The best runs (time, +1.5 s a wall touch, a cost for no room to the wall, a bonus for the
// angle held) breed the next generation,""", """// the slide across). The best runs (time, +3 s a wall touch, a cost for spinning and for no room to the wall, a
// bonus for the angle held) breed the next generation,""")
rep("""cp: 0, t: 0, sPrev: p.s, splits: [], hits: 0, big: 0, side: 0, ang: 0, near: 0, stuck: 0,""",
    """cp: 0, t: 0, sPrev: p.s, splits: [], hits: 0, big: 0, side: 0, ang: 0, near: 0, spin: 0, stuck: 0,""")
rep("""  if (car.speed > 110 && Math.abs(car.slip) > 0.2) { g.side += h; g.ang += Math.abs(car.slip) * h; }
  const room""", """  if (car.speed > 110 && Math.abs(car.slip) > 0.2) { g.side += h; g.ang += Math.abs(car.slip) * h; }
  if (car.speed > 60 && Math.abs(car.slip) > LABW.spin) g.spin += h;
  const room""")
rep("""// how good a run was (lower is better): finished = the time, +1.5 s a wall touch, + a cost for running with no
// room to the wall, minus a bonus for the angle it held; didn't finish = how far it got
function labCost(g) {
  if (!g.done) return 100 + 100 * (1 - clamp((g.maxS - g.trk.s0) / (g.trk.sEnd - g.trk.s0), 0, 1));
  return g.t + LABW.wall * g.hits + LABW.nearK * g.near - LABW.side * g.ang;
}""", """// how good a run was (lower is better): finished = the time, +3 s a wall touch, + a cost for spinning and for
// running with no room to the wall, minus a bonus for the angle it held; didn't finish = how far it got
function labCost(g) {
  if (!g.done) return 100 + 100 * (1 - clamp((g.maxS - g.trk.s0) / (g.trk.sEnd - g.trk.s0), 0, 1));
  return g.t + LABW.wall * g.hits + LABW.spinK * g.spin + LABW.nearK * g.near - LABW.side * g.ang;
}""")
rep("""function cleanOver(R) {
  let h = 0, dh = 0, ne = 0, dn = 0, an = 0, dan = 0, t = 0, dt2 = 0;
  for (const r of R) { h += r.hits; dh += r.dHits; ne += r.near; dn += r.dNear; an += r.ang; dan += r.dAng; t += r.t; dt2 += r.dT; }
  return h <= dh + 1 && ne <= dn * 1.3 + 0.1 && an / Math.max(1, t) >= 0.92 * dan / Math.max(1, dt2);
}""", """function cleanOver(R) {
  let h = 0, dh = 0, ne = 0, dn = 0, an = 0, dan = 0, t = 0, dt2 = 0, sp = 0, dsp = 0;
  for (const r of R) { h += r.hits; dh += r.dHits; ne += r.near; dn += r.dNear; an += r.ang; dan += r.dAng; t += r.t; dt2 += r.dT; sp += r.spin; dsp += r.dSpin; }
  return h <= dh && sp <= dsp + 0.3 && ne <= dn * 1.25 + 0.1 && an / Math.max(1, t) >= 0.92 * dan / Math.max(1, dt2);
}""")
rep("""    g.brain.res.push({ st: LAB.stage, done: g.done, hits: g.hits, near: g.near, ang: g.ang, t: g.t, mPro: marg(pro, pc, g), mDrv: marg(drv, dc, g),
      dHits: drv.hits, dNear: drv.near, dAng: drv.ang, dT: drv.t });""",
    """    g.brain.res.push({ st: LAB.stage, done: g.done, hits: g.hits, near: g.near, ang: g.ang, t: g.t, spin: g.spin, mPro: marg(pro, pc, g), mDrv: marg(drv, dc, g),
      dHits: drv.hits, dNear: drv.near, dAng: drv.ang, dT: drv.t, dSpin: drv.spin });""")
# the learning curve: the whole generation (median against the PRO) and its best
rep("""  const fin = learners.filter(g => g.done).length, crashed = learners.filter(g => g.out).length, mBest = top.done ? marg(pro, pc, top) : null;
  LAB.genStats = { fin, crashed, n: learners.length, m: mBest };
  LAB.hist.push(mBest === null ? null : { m: mBest, adopt: false }); if (LAB.hist.length > 60) LAB.hist.shift();""",
    """  const fin = learners.filter(g => g.done).length, crashed = learners.filter(g => g.out).length, mBest = top.done ? marg(pro, pc, top) : null;
  const ms = learners.map(g => Math.max(-0.3, marg(pro, pc, g))).sort((a, b) => a - b), mMed = ms[ms.length >> 1];
  LAB.genStats = { fin, crashed, n: learners.length, m: mBest, med: mMed };
  LAB.hist.push({ m: mBest === null ? -0.3 : mBest, med: mMed, adopt: false }); if (LAB.hist.length > 60) LAB.hist.shift();""")
rep("""    LAB.hist[LAB.hist.length - 1] = { m: mBest === null ? 0 : mBest, adopt: true };""",
    """    LAB.hist[LAB.hist.length - 1].adopt = true;""")
rep("""  text('LEARNING  ·  vs PRO', gx + 8 * u, gy + 9 * u, 7.5, '#7fe3ff', 0.85, 'left');
  const H = LAB.hist, vals = H.filter(v => v).map(v => v.m * 100);
  if (vals.length) {
    let lo = Math.min(0, ...vals), hi = Math.max(0, ...vals);
    if (hi - lo < 4) { hi = Math.max(hi, lo + 4); }""", """  text('LEARNING  ·  vs PRO', gx + 8 * u, gy + 9 * u, 7.5, '#7fe3ff', 0.85, 'left');
  const H = LAB.hist, vals = [];
  for (const v of H) vals.push(v.m * 100, v.med * 100);
  if (vals.length) {
    let lo = Math.min(0, ...vals), hi = Math.max(0, ...vals);
    if (hi - lo < 8) { hi = Math.max(hi, lo + 8); }""")
rep("""    ctx.globalAlpha = 1; ctx.strokeStyle = '#7fe3ff'; ctx.lineWidth = 1.6 * u; ctx.beginPath();
    let pen = false;
    H.forEach((v, i) => { if (!v) { pen = false; return; } const yy = Y(v.m * 100); if (pen) ctx.lineTo(X(i), yy); else ctx.moveTo(X(i), yy); pen = true; });
    ctx.stroke();
    H.forEach((v, i) => {
      if (!v) return;
      ctx.fillStyle = v.adopt ? '#ffd36a' : v.m > 0 ? '#8dffb8' : '#ff9a7a';
      ctx.beginPath(); ctx.arc(X(i), Y(v.m * 100), (v.adopt ? 3.2 : 1.8) * u, 0, TAU); ctx.fill();
    });""", """    // the line: the generation as a whole (its middle brain), smoothed a little; the dots: its best
    ctx.globalAlpha = 1; ctx.strokeStyle = '#7fe3ff'; ctx.lineWidth = 1.8 * u; ctx.beginPath();
    let sm = null;
    H.forEach((v, i) => { sm = sm === null ? v.med : sm + (v.med - sm) * 0.4; const yy = Y(sm * 100); if (i) ctx.lineTo(X(i), yy); else ctx.moveTo(X(i), yy); });
    ctx.stroke();
    H.forEach((v, i) => {
      ctx.fillStyle = v.adopt ? '#ffd36a' : v.m > 0 ? '#8dffb8' : '#ff9a7a'; ctx.globalAlpha = v.adopt ? 1 : 0.75;
      ctx.beginPath(); ctx.arc(X(i), Y(v.m * 100), (v.adopt ? 3.2 : 1.5) * u, 0, TAU); ctx.fill();
    });
    ctx.globalAlpha = 1;""")
# in your game: hand back to the PRO's manners from further out when there is traffic about
rep("""function labBlend() {
  const c = Math.round((AI.calm || 0) * 50) / 50;""", """function labBlend(dt) {
  let near = false;
  if (!TEST.noTraffic && TRAF.cars.length) {
    const ps = playerRoad();
    for (const tc of TRAF.cars) if (tc.live && tc.s - ps.s > -250 && tc.s - ps.s < 1800) { near = true; break; }
  }
  LAB.calm = (LAB.calm || 0) + ((near ? 1 : 0) - (LAB.calm || 0)) * (1 - Math.exp(-4 * dt));
  const c = Math.round(Math.max(LAB.calm, AI.calm || 0) * 50) / 50;""")
rep("""  if (LAB.champ) labBlend();""", """  if (LAB.champ) labBlend(dt);""")
open(P, 'w').write(s); print('ok', len(s))
