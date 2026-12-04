#!/usr/bin/env python3
# AI LAB, take 9: risk counts. Heading for a wall (how soon it would touch it at its sideways speed) and running
# with no room to it cost a lot of time, and to take over your car a brain must be as clean as the PRO, always
# the PRO (so it can't get a little riskier with every new brain): no more wall hits, about as little risk.
import sys
P = sys.argv[1]
s = open(P).read()
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt: sys.exit(f"expected {cnt}, found {n}: {old[:90]!r}")
    s = s.replace(old, new)
rep("""const LABW = { wall: 3, side: 0.3, near: 12, nearK: 1.2, spin: 1.2, spinK: 1.5,""",
    """const LABW = { wall: 3, side: 0.3, near: 12, nearK: 10, riskK: 40, spin: 1.2, spinK: 1.5,""")
rep("""// the slide across). The best runs (time, +3 s a wall touch, a cost for spinning and for no room to the wall, a
// bonus for the angle held) breed the next generation,""", """// the slide across). The best runs (time, +3 s a wall touch, a cost for spinning, for heading at a wall and for
// no room to it, a bonus for the angle held) breed the next generation,""")
rep("""// it has beaten the driver in your car on 5 roads in a row, as cleanly and as sideways.""",
    """// it has beaten the driver in your car on 5 roads in a row, as cleanly as the PRO and as sideways.""")
rep("""// how good a run was (lower is better): finished = the time, +3 s a wall touch, + a cost for spinning and for
// running with no room to the wall, minus a bonus for the angle it held; didn't finish = how far it got
function labCost(g) {
  if (!g.done) return 100 + 100 * (1 - clamp((g.maxS - g.trk.s0) / (g.trk.sEnd - g.trk.s0), 0, 1));
  return g.t + LABW.wall * g.hits + LABW.spinK * g.spin + LABW.nearK * g.near - LABW.side * g.ang;
}""", """// how good a run was (lower is better): finished = the time, +3 s a wall touch, + a cost for spinning, for
// heading at a wall and for running with no room to it, minus a bonus for the angle it held; didn't finish =
// how far it got
function labCost(g) {
  if (!g.done) return 100 + 100 * (1 - clamp((g.maxS - g.trk.s0) / (g.trk.sEnd - g.trk.s0), 0, 1));
  return g.t + LABW.wall * g.hits + LABW.spinK * g.spin + LABW.nearK * g.near + LABW.riskK * g.risk - LABW.side * g.ang;
}""")
rep("""// ...and on those roads, was it as clean and as sideways as the driver?
function cleanOver(R) {
  let h = 0, dh = 0, ne = 0, dn = 0, an = 0, dan = 0, t = 0, dt2 = 0, sp = 0, dsp = 0;
  for (const r of R) { h += r.hits; dh += r.dHits; ne += r.near; dn += r.dNear; an += r.ang; dan += r.dAng; t += r.t; dt2 += r.dT; sp += r.spin; dsp += r.dSpin; }
  return h <= dh && sp <= dsp + 0.3 && ne <= dn * 1.25 + 0.1 && an / Math.max(1, t) >= 0.92 * dan / Math.max(1, dt2);
}""", """// ...and on those roads, was it as clean as the PRO (always the PRO, so it can't creep riskier brain by brain)
// and as sideways?
function cleanOver(R) {
  let h = 0, ph = 0, ne = 0, pn = 0, rk = 0, pr = 0, an = 0, pa = 0, t = 0, pt = 0, sp = 0, ps = 0;
  for (const r of R) { h += r.hits; ph += r.pHits; ne += r.near; pn += r.pNear; rk += r.risk; pr += r.pRisk; an += r.ang; pa += r.pAng; t += r.t; pt += r.pT; sp += r.spin; ps += r.pSpin; }
  return h <= ph && sp <= ps + 0.2 && rk <= pr * 1.5 + 0.012 && ne <= pn * 1.5 + 0.03 && an / Math.max(1, t) >= 0.92 * pa / Math.max(1, pt);
}""")
rep("""    g.brain.res.push({ st: LAB.stage, done: g.done, hits: g.hits, near: g.near, ang: g.ang, t: g.t, spin: g.spin, mPro: marg(pro, pc, g), mDrv: marg(drv, dc, g),
      dHits: drv.hits, dNear: drv.near, dAng: drv.ang, dT: drv.t, dSpin: drv.spin });""",
    """    g.brain.res.push({ st: LAB.stage, done: g.done, hits: g.hits, near: g.near, risk: g.risk, ang: g.ang, t: g.t, spin: g.spin, mPro: marg(pro, pc, g), mDrv: marg(drv, dc, g),
      pHits: pro.hits, pNear: pro.near, pRisk: pro.risk, pAng: pro.ang, pT: pro.t, pSpin: pro.spin });""")
open(P, 'w').write(s); print('ok', len(s))
