# police: no stars from one scrape counted over and over; the head-on car turns round once you are past it, not into you;
# the AI breaks off a donut when the police come; lot ambushes a bit further ahead too
import sys
p = sys.argv[1]; s = open(p).read()
def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count: sys.exit(f'pattern found {n}x (want {count}): {old[:90]!r}')
    s = s.replace(old, new)
rep("function copHit() { if (!COP.chase) offence(); else { addStar(); COP.bust = Math.min(1, COP.bust + 0.25); } }",
    """function copHit() {                         // ramming the police: a star (once for one scrape), and nearer busted
  if (T - (COP.hitT || -9) < 3) return; COP.hitT = T;
  if (!COP.chase) offence(); else { addStar(); COP.bust = Math.min(0.9, COP.bust + 0.2); }
}""")
rep("      if (gap > 10 && !c.quit) { c.state = 'turn'; c.tT = 0; c.turnDir = (c.lat < 0 ? 1 : -1); }",
    "      if (!c.quit && gap > 10 && (gap > c.L || Math.hypot(c.x - car.x, c.y - car.y) > 140)) { c.state = 'turn'; c.tT = 0; c.turnDir = (c.lat < 0 ? 1 : -1); }   // (once you are clear of it)")
rep("        if (d < 500 || d > 2300 || pd.s > sEnd || COP.cars.some(c => c.pad === pd)) continue;",
    "        if (d < 500 || d > 2900 || pd.s > sEnd || COP.cars.some(c => c.pad === pd)) continue;")
# the AI: no donut with the police about (and one already going gets wrapped up)
rep("    if (toC < -R * 0.6) { endDonut(); return false; }                   // missed the spot: just drive on",
    "    if (toC < -R * 0.6 || COP.chase) { endDonut(); return false; }      // missed the spot (or the police are coming): just drive on")
rep("  if ((AI.swept > AI.padTurns * TAU && facing) || AI.padT > 9 || d > R * 3 || (trafficInLot(pd) && AI.padT > 0.4)) {",
    "  if ((AI.swept > AI.padTurns * TAU && facing) || AI.padT > 9 || d > R * 3 || (trafficInLot(pd) && AI.padT > 0.4) || (COP.chase && facing)) {")
open(p, 'w').write(s); print('ok')
