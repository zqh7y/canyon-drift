#!/usr/bin/env python3
# AI LAB, take 11: judge a brain by its whole career, not one lucky road.
# - who survives and who has children goes by each brain's record over every road it has raced (a brain that
#   is fast most of the time but now and then nearly hits a wall drops down the order)
# - the driving test measures risk per minute, with a little room either way so the PRO's own good or bad luck
#   on the test roads doesn't decide it
# - more reward for angle: it must stay a drifter
import sys
P = sys.argv[1]
s = open(P).read()
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt: sys.exit(f"expected {cnt}, found {n}: {old[:90]!r}")
    s = s.replace(old, new)
rep("""const LABW = { wall: 3, side: 0.3,""", """const LABW = { wall: 3, side: 0.45,""")
rep("""  const N = LAB.n, ranked = learners.filter(g => g.cost < 1e8), par = ranked.slice(0, Math.max(3, Math.round(N * 0.35)));
  const pick = () => par[Math.floor(Math.pow(RAND0(), 1.6) * par.length)].x;
  const next = [top.brain];
  const keep = g => { if (g && !next.includes(g.brain)) next.push(g.brain); };
  keep(learners[1]); keep(form);""", """  // its record over every road it has raced against the PRO, pulled toward zero while that record is short
  const career = g => { const R = g.brain.res; let sm = 0; for (const r of R) sm += r.mPro; return sm / (R.length + 1); };
  for (const g of learners) g.score = career(g);
  const ranked = learners.slice().sort((a, b) => b.score - a.score);
  const N = LAB.n, par = ranked.slice(0, Math.max(3, Math.round(N * 0.35)));
  const pick = () => par[Math.floor(Math.pow(RAND0(), 1.6) * par.length)].x;
  const next = [ranked[0].brain];
  const keep = g => { if (g && !next.includes(g.brain)) next.push(g.brain); };
  keep(ranked[1]); keep(top); keep(form);""")
rep("""  const why = bad ? bad.why.toLowerCase() + ' on a test road' : hc > hp + 1 ? 'hit the walls more than the PRO' : rc > rp * 1.5 + 0.02 || nc > np * 1.5 + 0.05 ? 'too risky: it heads for the walls'""",
    """  const mc = S(E.c, g => g.t) / 60, mp = S(E.p, g => g.t) / 60;        // minutes driven
  const why = bad ? bad.why.toLowerCase() + ' on a test road' : hc > hp + 1 ? 'hit the walls more than the PRO'
    : rc / mc > Math.max(1.5 * rp / mp, 0.03) + 0.01 || nc / mc > Math.max(1.5 * np / mp, 0.15) + 0.05 ? 'too risky: it heads for the walls'""")
open(P, 'w').write(s); print('ok', len(s))
