#!/usr/bin/env python3
# AI LAB, take 5: a drifter that has to learn its speed.
# - speed, grip, braking and vision start anywhere (generation 1 crashes and crawls)
# - its drifting instincts stay those of a drifter (outside line, real angle), so what it learns is how fast
#   it can drift, not to stop drifting
# - harsher on touching the walls and on running with no room to them
import sys
P = sys.argv[1]
s = open(P).read()
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt: sys.exit(f"expected {cnt}, found {n}: {old[:90]!r}")
    s = s.replace(old, new)
rep("""  ['SPEED', LABP, 'vTop', 0.7, 1.4],
  ['GRIP', PCTL, 'lat', 0.45, 1.4],
  ['BRAKING', PCTL, 'dec', 70, 380],
  ['VISION', PCTL, 'lead', 0.1, 1.4],
  ['ANGLE', PCTL, 'a0', 0.25, 1.25],
  ['MIN ANGLE', PCTL, 'aMin', 0.2, 1.1],
  ['MAX ANGLE', PCTL, 'aMax', 0.5, 1.4],
  ['BEND ANGLE', PCTL, 'aK', 0, 140],
  ['LINE', AI_K, 'lineMin', 0, 44],
  ['LINE MIX', AI_K, 'lineVar', 0, 24],
  ['THROW', AI_K, 'kStart', 0.0004, 0.0026],
  ['LINK', AI_K, 'kLink', 0.0003, 0.0024],
  ['CARRY', AI_K, 'kCarry', 0.0002, 0.003],
  ['SET UP', PCTL, 'brakeFirst', 0, 120],""", """  ['SPEED', LABP, 'vTop', 0.6, 1.45],            // what it has to learn: how fast it can go...
  ['GRIP', PCTL, 'lat', 0.35, 1.5],
  ['BRAKING', PCTL, 'dec', 50, 420],
  ['VISION', PCTL, 'lead', 0, 1.4],
  ['ANGLE', PCTL, 'a0', 0.45, 1.2],              // ...and how it drifts (always a drifter: real angle, the outside line)
  ['MIN ANGLE', PCTL, 'aMin', 0.4, 1.0],
  ['MAX ANGLE', PCTL, 'aMax', 0.75, 1.35],
  ['BEND ANGLE', PCTL, 'aK', 20, 120],
  ['LINE', AI_K, 'lineMin', 10, 40],
  ['LINE MIX', AI_K, 'lineVar', 0, 20],
  ['THROW', AI_K, 'kStart', 0.0006, 0.002],
  ['LINK', AI_K, 'kLink', 0.0004, 0.0018],
  ['CARRY', AI_K, 'kCarry', 0.0004, 0.0026],
  ['SET UP', PCTL, 'brakeFirst', 0, 110],""")
rep("""const LABW = { wall: 1.0, side: 0.3, near: 12, nearK: 0.6,""", """const LABW = { wall: 1.5, side: 0.3, near: 12, nearK: 1.2,""")
rep("""  E.why = bad ? bad.why.toLowerCase() + ' on test road ' + (E.ghosts.indexOf(bad) + 1) : he > hd ? 'hit the wall more than ' + who : ne > nd * 1.25 + 0.05 ? 'drove too close to the walls'
    : ae < ad * 0.95 ? 'not sideways enough' : ce >= cd ? 'slower than ' + who + ' on the test roads' : '';""",
    """  E.why = bad ? bad.why.toLowerCase() + ' on test road ' + (E.ghosts.indexOf(bad) + 1) : he > hd + 1 ? 'hit the walls more than ' + who : ne > nd * 1.3 + 0.1 ? 'drove too close to the walls'
    : ae < ad * 0.92 ? 'not sideways enough' : ce >= cd ? 'slower than ' + who + ' on the test roads' : '';""")
rep("""// how good a run was (lower is better): finished = the time, +1 s a wall touch,""", """// how good a run was (lower is better): finished = the time, +1.5 s a wall touch,""")
open(P, 'w').write(s); print('ok', len(s))
