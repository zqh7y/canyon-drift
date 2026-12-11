#!/usr/bin/env python3
# AI LAB, take 10: learn inside a safe envelope, and prove it before it takes your car.
# - the speed instincts (top speed, grip it trusts, braking, how far it looks) can only go so far either way
# - a brain on a 5-road streak sits a DRIVING TEST: 10 more roads it has never seen, raced at the same time by
#   the PRO (and your AI, if it has one). It passes if it never crashed, was faster overall, and was as clean as
#   the PRO (wall hits, heading at walls, room to them, spins) and as sideways
import sys
P = sys.argv[1]
s = open(P).read()
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt: sys.exit(f"expected {cnt}, found {n}: {old[:90]!r}")
    s = s.replace(old, new)
rep("""  ['SPEED', LABP, 'vTop', 0.6, 1.45],            // what it has to learn: how fast it can go...
  ['GRIP', PCTL, 'lat', 0.35, 1.5],
  ['BRAKING', PCTL, 'dec', 50, 420],
  ['VISION', PCTL, 'lead', 0, 1.4],""", """  ['SPEED', LABP, 'vTop', 0.75, 1.35],           // what it has to learn: how fast it can go (inside a safe envelope)...
  ['GRIP', PCTL, 'lat', 0.55, 1.05],
  ['BRAKING', PCTL, 'dec', 90, 250],
  ['VISION', PCTL, 'lead', 0.45, 1.25],""")
rep("""const LABW = { wall: 3, side: 0.3, near: 12, nearK: 10, riskK: 40, spin: 1.2, spinK: 1.5, out: 120, budget: 6, gap: 300, len: 3000, streak: 5 };""",
    """const LABW = { wall: 3, side: 0.3, near: 12, nearK: 10, riskK: 40, spin: 1.2, spinK: 1.5, out: 120, budget: 6, gap: 300, len: 3000, streak: 5, exam: 10 };""")
rep("""// Because every road is new it can't memorise one: it has to learn to drive. A brain takes over your car when
// it has beaten the driver in your car on 5 roads in a row, as cleanly as the PRO and as sideways.""",
    """// Because every road is new it can't memorise one: it has to learn to drive. A brain that has beaten the driver
// in your car on 5 roads in a row sits a driving test on 10 more roads it has never seen; pass it (faster, as
// clean as the PRO, as sideways) and it takes over your car.""")
# the driving test
rep("""function labEvolve() {""", """// the driving test: 10 roads it has never seen, raced at the same time by the PRO (and your AI, if it has one)
const geneKey = x => x.map(v => v.toFixed(5)).join(',');
function labExamStart(x) {
  const trks = [];
  let s0 = LAB.trk.sEnd + 700;
  for (let k = 0; k < LABW.exam; k++) { const tk = makeTrack(s0); trks.push(tk); s0 = tk.sEnd + 700; }
  const run = y => trks.map(tk => newGhost(y.slice(), 'test', tk));
  LAB.exam = { x: x.slice(), c: run(x), p: run(PRO), d: LAB.champ ? run(LAB.champ) : null };
  LAB.tested.add(geneKey(x));
}
function labExamStep(h) {
  const E = LAB.exam;
  let busy = false;
  for (const G of [E.c, E.p, E.d]) if (G) for (const g of G) if (!g.done && !g.out) { labStepGhost(g, h); busy = true; }
  if (!busy) labExamEnd();
}
function labExamEnd() {
  const E = LAB.exam; LAB.exam = null;
  const S = (G, f) => G.reduce((a, g) => a + f(g), 0), who = LAB.champ ? 'your AI' : 'the PRO', bad = E.c.find(g => !g.done);
  const ce = S(E.c, labCost), cp = S(E.p, labCost), cd = E.d ? S(E.d, labCost) : cp;
  const hc = S(E.c, g => g.hits), hp = S(E.p, g => g.hits), rc = S(E.c, g => g.risk), rp = S(E.p, g => g.risk), nc = S(E.c, g => g.near), np = S(E.p, g => g.near);
  const sc = S(E.c, g => g.spin), sp = S(E.p, g => g.spin), ac = S(E.c, g => g.ang) / Math.max(1, S(E.c, g => g.t)), ap = S(E.p, g => g.ang) / Math.max(1, S(E.p, g => g.t));
  const why = bad ? bad.why.toLowerCase() + ' on a test road' : hc > hp + 1 ? 'hit the walls more than the PRO' : rc > rp * 1.5 + 0.02 || nc > np * 1.5 + 0.05 ? 'too risky: it heads for the walls'
    : sc > sp + 0.3 ? 'it spins too much' : ac < 0.92 * ap ? 'not sideways enough' : ce >= cd ? 'slower than ' + who + ' over the 10 roads' : '';
  LAB.lastExam = { ce, cp, cd, hc, hp, rc, rp, nc, np, sc, sp, ac, ap, why };
  if (why) return labMsg('FAILED THE DRIVING TEST', '#ff7a6b', why + ' · it keeps learning', 2.8, 2);
  // passed: this brain drives your car now
  const wasPro = !LAB.champ, gain = (cd - ce) / cd;
  LAB.champ = E.x.slice(); LAB.base = LAB.champ.slice(); LAB.adoptAt = LAB.stage; LAB.streak = 0; LAB.flash = 1;
  if (LAB.hist.length) LAB.hist[LAB.hist.length - 1].adopt = true;
  for (const g of LAB.pop) if (g.kind === 'rival') g.kind = '';
  for (const g of LAB.pop) if (!g.kind && sameX(g.x, LAB.champ)) g.kind = 'rival';
  labSave();
  labMsg(wasPro ? 'AI BEAT THE PRO!' : 'SMARTER BRAIN!', '#ffd36a', 'passed the driving test, ' + (gain * 100).toFixed(1) + '% better · it drives your car now', 3.4, 3);
}
function labEvolve() {""")
rep("""const LAB = { on: false, speed: 4, n: 14, gen: 0, stage: 0,""", """const LAB = { on: false, speed: 4, n: 14, gen: 0, stage: 0, exam: null, tested: new Set(),""")
rep("""  if (cand) {
    const wasPro = !LAB.champ;
    LAB.champ = cand.g.x.slice(); LAB.base = LAB.champ.slice(); LAB.adoptAt = LAB.stage; LAB.streak = 0; LAB.flash = 1;
    LAB.hist[LAB.hist.length - 1].adopt = true;
    m = wasPro ? 'AI BEAT THE PRO!' : 'SMARTER BRAIN!'; col = '#ffd36a'; t = 3.4; pri = 3;
    sub = (wasPro ? 'faster than the PRO on 5 roads in a row' : 'beat your AI on 5 roads in a row') + ' · it drives your car now';
  }""", """  if (cand && !LAB.exam) {                             // on form: now prove it
    labExamStart(cand.g.x);
    m = 'DRIVING TEST'; col = '#ffd36a'; t = 2.8; pri = 2;
    sub = 'beat ' + (LAB.champ ? 'your AI' : 'the PRO') + ' on 5 roads in a row · now 10 roads it has never seen';
  }""")
rep("""    if (k >= LABW.streak && cleanOver(R.slice(-LABW.streak))) {""", """    if (k >= LABW.streak && cleanOver(R.slice(-LABW.streak)) && !LAB.tested.has(geneKey(g.x))) {""")
rep("""    if (!alive || LAB.t > LAB.deadline) { labEvolve(); break; }
  }
  // the camera goes with whoever is in front""", """    if (LAB.exam) labExamStep(h);
    if (!alive || LAB.t > LAB.deadline) { labEvolve(); break; }
  }
  // the camera goes with whoever is in front""")
rep("""  LAB.on = true; LAB.T0 = T; LAB.hist = []; LAB.stage = 0; LAB.adoptAt = 0; LAB.streak = 0;""",
    """  LAB.on = true; LAB.T0 = T; LAB.hist = []; LAB.stage = 0; LAB.adoptAt = 0; LAB.streak = 0; LAB.exam = null; LAB.tested.clear();""")
rep("""  LAB.on = false; LAB.pop = []; LAB.pro = null; LAB.lead = null;""", """  LAB.on = false; LAB.pop = []; LAB.pro = null; LAB.lead = null; LAB.exam = null;""")
rep("""    LAB.brains = Array.from({ length: LAB.n }, () => brain(randomBrain())); LAB.sigma = 0.25; LAB.hist = []; LAB.adoptAt = LAB.stage; LAB.streak = 0;""",
    """    LAB.brains = Array.from({ length: LAB.n }, () => brain(randomBrain())); LAB.sigma = 0.25; LAB.hist = []; LAB.adoptAt = LAB.stage; LAB.streak = 0; LAB.exam = null; LAB.tested.clear();""")
# the board: the test's progress
rep("""  if (LAB.streak > 0) {""", """  if (LAB.exam) {
    let dots = ''; for (const g of LAB.exam.c) dots += g.done ? '●' : g.out ? '✕' : '○';
    text('DRIVING TEST  ' + dots, cx, 108 * u, 9.5, '#ffd36a', 0.95);
  } else if (LAB.streak > 0) {""")
open(P, 'w').write(s); print('ok', len(s))
