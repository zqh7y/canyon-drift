#!/usr/bin/env python3
# AI LAB, take 13: the driving test against fixed standards (how clean the PRO is on average over many roads),
# not against the PRO's good or bad luck on the test roads, and it has to be clearly better (2%), not by a hair.
import sys
P = sys.argv[1]
s = open(P).read()
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt: sys.exit(f"expected {cnt}, found {n}: {old[:90]!r}")
    s = s.replace(old, new)
rep("""streak: 5, exam: 12 };""", """streak: 5, exam: 12, riskMax: 0.06, nearMax: 0.25, better: 0.02 };   // per minute: the PRO averages 0.024 and 0.1""")
rep("""  const why = bad ? bad.why.toLowerCase() + ' on a test road' : hc > hp + 1 ? 'hit the walls more than the PRO'
    : rc / mc > Math.max(2 * rp / mp, 0.04) + 0.02 ? 'too risky: it heads for the walls'
    : ac < 0.92 * ap ? 'not sideways enough' : ce >= cd ? 'not better than ' + who + ' over the ' + LABW.exam + ' roads' : '';""",
    """  const why = bad ? bad.why.toLowerCase() + ' on a test road' : hc > hp + 1 ? 'hit the walls more than the PRO'
    : rc / mc > LABW.riskMax || nc / mc > LABW.nearMax ? 'too risky: it heads for the walls'
    : ac < 0.92 * ap ? 'not sideways enough' : ce > cd * (1 - LABW.better) ? 'not clearly better than ' + who + ' over the ' + LABW.exam + ' roads' : '';""")
open(P, 'w').write(s); print('ok', len(s))
