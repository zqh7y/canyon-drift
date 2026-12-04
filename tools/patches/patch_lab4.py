#!/usr/bin/env python3
# AI LAB, take 4 (on top of take 3): learn to be fast AND clean AND sideways.
# - the score: time, +1.0 s a wall touch, + a cost for driving with no room to the wall, - 0.3 s per
#   radian-second of angle held
# - the driving test is six roads it has never seen (about a minute of driving), against the driver in your
#   car on the same six: no crash, faster overall, no more wall hits, no closer to the walls, as much angle
# - in your game, near traffic the learned brain hands back to the PRO's manners (all 14 instincts)
import sys
P = sys.argv[1]
s = open(P).read()

def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt:
        sys.exit(f"expected {cnt}, found {n}: {old[:90]!r}")
    s = s.replace(old, new)

rep("""const LABW = { wall: 0.6, side: 0.2, out: 120, budget: 6, gap: 300, len: 3000, stall: 12 };""",
    """const LABW = { wall: 1.0, side: 0.3, near: 12, nearK: 0.6, out: 120, budget: 6, gap: 300, len: 3000, stall: 12, tests: 6 };""")
rep("""// random mutations and one newcomer. Generation 1 knows nothing. A brain that beats the driver in your car must
// also pass a driving test on two roads it has never seen before it takes over.""",
    """// random mutations and one newcomer. Generation 1 knows nothing. A brain that beats the driver in your car must
// also pass a driving test on six roads it has never seen (faster, as clean, as sideways) before it takes over.""")
# the room it leaves to the walls
rep("""    cp: 0, t: 0, sPrev: p.s, splits: [], hits: 0, big: 0, side: 0, ang: 0, stuck: 0, done: false, out: false, why: '', maxS: p.s, cost: 1e9, endT: 0 };""",
    """    cp: 0, t: 0, sPrev: p.s, splits: [], hits: 0, big: 0, side: 0, ang: 0, near: 0, stuck: 0, done: false, out: false, why: '', maxS: p.s, cost: 1e9, endT: 0 };""")
rep("""  if (car.speed > 110 && Math.abs(car.slip) > 0.2) { g.side += h; g.ang += Math.abs(car.slip) * h; }
  while (g.cp < cps.length && s1 >= cps[g.cp]) {""", """  if (car.speed > 110 && Math.abs(car.slip) > 0.2) { g.side += h; g.ang += Math.abs(car.slip) * h; }
  const room = Math.min(p.wr - ri.lat, p.wl + ri.lat) - CAR_R;
  if (room < LABW.near) g.near += (LABW.near - Math.max(0, room)) / LABW.near * h;
  while (g.cp < cps.length && s1 >= cps[g.cp]) {""")
rep("""// how good a run was (lower is better): finished = the time, +0.6 s a wall touch, minus a bonus for the angle
// it held; didn't finish = how far it got
function labCost(g) {
  if (!g.done) return 100 + 100 * (1 - clamp((g.maxS - g.trk.s0) / (g.trk.sEnd - g.trk.s0), 0, 1));
  return g.t + LABW.wall * g.hits - LABW.side * g.ang;
}""", """// how good a run was (lower is better): finished = the time, +1 s a wall touch, + a cost for running with no
// room to the wall, minus a bonus for the angle it held; didn't finish = how far it got
function labCost(g) {
  if (!g.done) return 100 + 100 * (1 - clamp((g.maxS - g.trk.s0) / (g.trk.sEnd - g.trk.s0), 0, 1));
  return g.t + LABW.wall * g.hits + LABW.nearK * g.near - LABW.side * g.ang;
}""")
# six test roads
rep("""  LAB.tests = [makeTrack(LAB.trk.sEnd + 700)]; LAB.tests.push(makeTrack(LAB.tests[0].sEnd + 700));""",
    """  LAB.tests = [];
  for (let k = 0; k < LABW.tests; k++) LAB.tests.push(makeTrack((k ? LAB.tests[k - 1] : LAB.trk).sEnd + 700));""")
rep("""  LAB.trk = LAB.tests[0]; LAB.tests = [LAB.tests[1], makeTrack(LAB.tests[1].sEnd + 700)];""",
    """  LAB.trk = LAB.tests[0]; LAB.tests = LAB.tests.slice(1); LAB.tests.push(makeTrack(LAB.tests[LAB.tests.length - 1].sEnd + 700));""")
rep("""// the driving test: two roads it has never seen, against the driver in your car on the same two roads
function labExamCheck() {
  const E = LAB.exam, D = LAB.drv;
  if (!E || !D || E.ghosts.concat(D.ghosts).some(g => !g.done && !g.out)) return;
  LAB.exam = null;
  const ce = E.ghosts.reduce((a, g) => a + labCost(g), 0), cd = D.ghosts.reduce((a, g) => a + labCost(g), 0);
  const he = E.ghosts.reduce((a, g) => a + g.hits, 0), hd = D.ghosts.reduce((a, g) => a + g.hits, 0), bad = E.ghosts.find(g => !g.done);
  const who = LAB.champ ? 'your AI' : 'the PRO';
  if (bad) return labMsg('FAILED THE DRIVING TEST', '#ff7a6b', bad.why.toLowerCase() + ' on test road ' + (E.ghosts.indexOf(bad) + 1) + ' · keeps learning', 2.6, 2);
  if (he > hd + 1) return labMsg('FAILED THE DRIVING TEST', '#ff7a6b', 'too many wall hits on the test roads · keeps learning', 2.6, 2);
  if (ce >= cd) return labMsg('FAILED THE DRIVING TEST', '#ff7a6b', 'slower than ' + who + ' on the test roads · keeps learning', 2.6, 2);""",
    """// the driving test: six roads it has never seen, against the driver in your car on the same six
const examSum = (G, f) => G.reduce((a, g) => a + f(g), 0);
function labExamCheck() {
  const E = LAB.exam, D = LAB.drv;
  if (!E || !D || E.ghosts.concat(D.ghosts).some(g => !g.done && !g.out)) return;
  LAB.exam = null;
  const ce = examSum(E.ghosts, labCost), cd = examSum(D.ghosts, labCost), bad = E.ghosts.find(g => !g.done);
  const he = examSum(E.ghosts, g => g.hits), hd = examSum(D.ghosts, g => g.hits);
  const ne = examSum(E.ghosts, g => g.near), nd = examSum(D.ghosts, g => g.near);
  const ae = examSum(E.ghosts, g => g.ang) / Math.max(1, examSum(E.ghosts, g => g.t)), ad = examSum(D.ghosts, g => g.ang) / Math.max(1, examSum(D.ghosts, g => g.t));
  const who = LAB.champ ? 'your AI' : 'the PRO', fail = why => labMsg('FAILED THE DRIVING TEST', '#ff7a6b', why + ' · keeps learning', 2.6, 2);
  E.why = bad ? bad.why.toLowerCase() + ' on test road ' + (E.ghosts.indexOf(bad) + 1) : he > hd ? 'hit the wall more than ' + who : ne > nd * 1.25 + 0.05 ? 'drove too close to the walls'
    : ae < ad * 0.95 ? 'not sideways enough' : ce >= cd ? 'slower than ' + who + ' on the test roads' : '';
  LAB.lastExam = { ce, cd, he, hd, ne, nd, ae, ad, why: E.why };
  if (E.why) return fail(E.why);""")
# in your game: near traffic, the PRO's manners
rep("""  if (TEST.trace && (STATS.t * 60 | 0) % 2 === 0) TRACE.push([+car.x.toFixed(1), +car.y.toFixed(1), car.hold ? car.dir : 0, Math.round(car.speed), +car.a.toFixed(3)]);
  aiDrive(dt);""", """  if (TEST.trace && (STATS.t * 60 | 0) % 2 === 0) TRACE.push([+car.x.toFixed(1), +car.y.toFixed(1), car.hold ? car.dir : 0, Math.round(car.speed), +car.a.toFixed(3)]);
  if (LAB.champ) labBlend();
  aiDrive(dt);""")
rep("""function labStop() {""", """// your car with a learned brain: near traffic it hands back to the PRO's manners, all 14 instincts
function labBlend() {
  const c = Math.round((AI.calm || 0) * 50) / 50;
  if (c === LAB.blendC) return;
  LAB.blendC = c;
  for (let i = 0; i < GENES.length; i++) { const G = GENES[i], v = LAB.base[i] + (PRO[i] - LAB.base[i]) * c; G[1][G[2]] = G[3] + (G[4] - G[3]) * v; }
}
function labStop() {""")
rep("""  geneSet(LAB.base);                                    // the best brain that passed its test drives your car""",
    """  geneSet(LAB.base); LAB.blendC = -1;                  // the best brain that passed its test drives your car""")
rep("""  LAB.gen = 0; LAB.tracks = 0; LAB.seeds = null; LAB.champ = null; LAB.base = PRO.slice(); geneSet(PRO);""",
    """  LAB.gen = 0; LAB.tracks = 0; LAB.seeds = null; LAB.champ = null; LAB.base = PRO.slice(); geneSet(PRO); LAB.blendC = -1;""")
rep("""  const fin = learners.filter(g => g.done).length, crashed = learners.filter(g => g.out).length;""",
    """  const fin = learners.filter(g => g.done).length, crashed = learners.filter(g => g.out).length;
  LAB.genStats = { fin, crashed, n: learners.length };""")
# the board: six roads now
rep("""    const st = LAB.exam.ghosts.map((g, i) => 'road ' + (i + 1) + ' ' + (g.done ? '✓' : g.out ? '✗' : Math.round(100 * clamp((g.maxS - g.trk.s0) / (g.trk.sEnd - g.trk.s0), 0, 1)) + '%'));
    text('DRIVING TEST   ' + st.join('   '), cx, 108 * u, 9.5, '#ffd36a', 0.9);""",
    """    const st = LAB.exam.ghosts.map(g => (g.done ? '✓' : g.out ? '✗' : '·'));
    text('DRIVING TEST   ' + st.join(' '), cx, 108 * u, 9.5, '#ffd36a', 0.9);""")
rep("""    sub = 'now the driving test: 2 roads it has never seen';""", """    sub = 'now the driving test: 6 roads it has never seen';""")
open(P, 'w').write(s)
print('ok', len(s))
