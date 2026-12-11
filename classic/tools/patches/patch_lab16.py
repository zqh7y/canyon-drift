#!/usr/bin/env python3
# AI LAB, take 16: the brain trained in the cloud ships with the game.
# - SHIPPED: the best brain from ~300 generations x 24 brains x 12 roads (about 280 hours of driving), checked in
#   the real game against v1: as clean (wall hits, traffic), fewer spins, faster, more drift and links
# - on first load after the update it becomes your AI (next version), the lab carries on from its family, and a
#   one-time message says so. RESET BRAIN is remembered (the shipped brain doesn't come back after a reset)
# - the lab now scores runs like the cloud trainer (mistakes cost a lot more) and starts every road flying
import sys, json
P = sys.argv[1]
SH = json.load(open('/tmp/phys/shipped.json'))
s = open(P).read()
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt: sys.exit(f"expected {cnt}, found {n}: {old[:90]!r}")
    s = s.replace(old, new)
rep("""const LABW = { wall: 3, side: 0.45, near: 12, nearK: 10, riskK: 40, spin: 1.2, spinK: 1.5,""",
    """const LABW = { wall: 15, side: 0.45, near: 12, nearK: 25, riskK: 120, spin: 1.2, spinK: 3,""")
rep("""// the slide across). Generation 1's are random: it knows nothing. Each run is scored (time, +3 s a wall touch,""",
    """// the slide across). Generation 1's are random: it knows nothing. Each run is scored (time, +15 s a wall touch,""")
rep("""function labCost(g) {
  if (!g.done) return 100 + 100 * (1 - clamp((g.maxS - g.trk.s0) / (g.trk.sEnd - g.trk.s0), 0, 1));""", """function labCost(g) {
  if (!g.done) return 100 + 100 * (1 - clamp((g.maxS - g.trk.s0) / (g.trk.sEnd - g.trk.s0), 0, 1));   // (heavy, like the cloud trainer)""")
rep("""function newGhost(x, kind, trk, b) {
  const p = road.pts[trk.i0], v0 = 170;""", """function newGhost(x, kind, trk, b) {
  const p = road.pts[trk.i0], v0 = 230;                // a flying start, like arriving in normal driving""")
# the shipped brain
rep("""LAB.base = (LAB.champ || PRO).slice();                  // the brain driving your car""",
    """// the brain trained in the cloud: about 300 generations of 24 brains, each driving 12 roads every generation
// (some 280 hours of driving), then checked in the real game against v1: as clean, fewer spins, faster, more
// drift and links. The first time this version of the game runs it becomes your AI (unless you reset after).
const SHIPPED = { id: 'cloud-1', gens: 300, hours: 280,
  x: """ + json.dumps(SH['x']) + """,
  seeds: """ + json.dumps(SH['seeds']) + """ };
if (LAB.shipped !== SHIPPED.id && labOk(SHIPPED.x)) {
  LAB.champ = SHIPPED.x.slice(); geneSet(LAB.champ); LAB.ver = Math.max(LAB.ver + 1, 2); LAB.gen += SHIPPED.gens;
  LAB.seeds = SHIPPED.seeds.filter(labOk).map(x => x.slice()); LAB.shipped = SHIPPED.id; LAB.cloudNews = true;
}
LAB.base = (LAB.champ || PRO).slice();                  // the brain driving your car""")
rep("""    LAB.ver = Math.max(sv.ver | 0, LAB.champ ? 2 : 1);""", """    LAB.ver = Math.max(sv.ver | 0, LAB.champ ? 2 : 1); LAB.shipped = sv.shipped || null;""")
rep("""JSON.stringify({ v: 3, gen: LAB.gen, ver: LAB.ver, pop:""", """JSON.stringify({ v: 3, gen: LAB.gen, ver: LAB.ver, shipped: LAB.shipped, pop:""")
# reset is remembered
rep("""function labReset() {                                   // forget everything and start from nothing
  labForget();
  LAB.gen = 0; LAB.ver = 1; LAB.seeds = null; LAB.champ = null; LAB.base = PRO.slice(); geneSet(PRO); LAB.blendC = -1;""",
    """function labReset() {                                   // forget everything and start from nothing
  LAB.gen = 0; LAB.ver = 1; LAB.seeds = null; LAB.champ = null; LAB.base = PRO.slice(); geneSet(PRO); LAB.blendC = -1;
  labSave();                                            // (remembered, so the cloud brain doesn't come back on reload)""")
# the news, once
rep("""  if (LAB.champ) labBlend(dt);""", """  if (LAB.champ) labBlend(dt);
  if (LAB.cloudNews && T > 2.5) { LAB.cloudNews = false; labSave(); pop('AI UPGRADED TO v' + LAB.ver, '#ffd36a', true); pop('trained in the cloud · ' + SHIPPED.hours + ' hours of driving', '#ffe9b0'); }""")
open(P, 'w').write(s); print('ok', len(s))
