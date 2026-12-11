#!/usr/bin/env python3
# AI LAB, take 12: a drifter in a safe envelope. Grip it trusts, how late it brakes and how far it looks can only
# go so far, and it always throws it in and holds real angle (it learns HOW to drift fast, not to stop drifting).
# The driving test is decided by the lab's own score over 12 roads (which already counts wall hits, heading for
# walls and room to them), plus a few sanity checks.
import sys
P = sys.argv[1]
s = open(P).read()
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt: sys.exit(f"expected {cnt}, found {n}: {old[:90]!r}")
    s = s.replace(old, new)
rep("""  ['SPEED', LABP, 'vTop', 0.75, 1.35],           // what it has to learn: how fast it can go (inside a safe envelope)...
  ['GRIP', PCTL, 'lat', 0.55, 1.05],
  ['BRAKING', PCTL, 'dec', 90, 250],
  ['VISION', PCTL, 'lead', 0.45, 1.25],
  ['ANGLE', PCTL, 'a0', 0.45, 1.2],              // ...and how it drifts (always a drifter: real angle, the outside line)
  ['MIN ANGLE', PCTL, 'aMin', 0.4, 1.0],
  ['MAX ANGLE', PCTL, 'aMax', 0.75, 1.35],
  ['BEND ANGLE', PCTL, 'aK', 20, 120],
  ['LINE', AI_K, 'lineMin', 10, 40],
  ['LINE MIX', AI_K, 'lineVar', 0, 20],
  ['THROW', AI_K, 'kStart', 0.0006, 0.002],
  ['LINK', AI_K, 'kLink', 0.0004, 0.0018],
  ['CARRY', AI_K, 'kCarry', 0.0004, 0.0026],
  ['SET UP', PCTL, 'brakeFirst', 0, 110],""", """  ['SPEED', LABP, 'vTop', 0.8, 1.3],             // what it has to learn: how fast it can go (inside a safe envelope)...
  ['GRIP', PCTL, 'lat', 0.6, 0.95],
  ['BRAKING', PCTL, 'dec', 100, 230],
  ['VISION', PCTL, 'lead', 0.55, 1.2],
  ['ANGLE', PCTL, 'a0', 0.6, 1.2],               // ...and how it drifts (always a drifter: real angle, the outside line,
  ['MIN ANGLE', PCTL, 'aMin', 0.5, 1.0],         // and it throws it into most bends)
  ['MAX ANGLE', PCTL, 'aMax', 0.85, 1.35],
  ['BEND ANGLE', PCTL, 'aK', 20, 120],
  ['LINE', AI_K, 'lineMin', 14, 38],
  ['LINE MIX', AI_K, 'lineVar', 0, 18],
  ['THROW', AI_K, 'kStart', 0.0006, 0.0015],
  ['LINK', AI_K, 'kLink', 0.0004, 0.0013],
  ['CARRY', AI_K, 'kCarry', 0.0004, 0.0018],
  ['SET UP', PCTL, 'brakeFirst', 0, 90],""")
rep("""streak: 5, exam: 10 };""", """streak: 5, exam: 12 };""")
rep("""  const why = bad ? bad.why.toLowerCase() + ' on a test road' : hc > hp + 1 ? 'hit the walls more than the PRO'
    : rc / mc > Math.max(1.5 * rp / mp, 0.03) + 0.01 || nc / mc > Math.max(1.5 * np / mp, 0.15) + 0.05 ? 'too risky: it heads for the walls'
    : sc > sp + 0.3 ? 'it spins too much' : ac < 0.92 * ap ? 'not sideways enough' : ce >= cd ? 'slower than ' + who + ' over the 10 roads' : '';""",
    """  const why = bad ? bad.why.toLowerCase() + ' on a test road' : hc > hp + 1 ? 'hit the walls more than the PRO'
    : rc / mc > Math.max(2 * rp / mp, 0.04) + 0.02 ? 'too risky: it heads for the walls'
    : ac < 0.92 * ap ? 'not sideways enough' : ce >= cd ? 'not better than ' + who + ' over the ' + LABW.exam + ' roads' : '';""")
rep("""// the driving test: 10 roads it has never seen, raced at the same time by the PRO (and your AI, if it has one)""",
    """// the driving test: 12 roads it has never seen, raced at the same time by the PRO (and your AI, if it has one)""")
rep("""    sub = 'beat ' + (LAB.champ ? 'your AI' : 'the PRO') + ' on 5 roads in a row · now 10 roads it has never seen';""",
    """    sub = 'beat ' + (LAB.champ ? 'your AI' : 'the PRO') + ' on 5 roads in a row · now ' + LABW.exam + ' roads it has never seen';""")
rep("""// in your car on 5 roads in a row sits a driving test on 10 more roads it has never seen; pass it (faster, as
// clean as the PRO, as sideways) and it takes over your car.""", """// in your car on 5 roads in a row sits a driving test on 12 more roads it has never seen; pass it (better score,
// about as clean as the PRO, as sideways) and it takes over your car.""")
open(P, 'w').write(s); print('ok', len(s))
