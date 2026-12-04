# police: the traffic brakes for police cars too; the police cars keep off each other (and stop in a line when they
# have you); one WANTED sign at a time
import sys
p = sys.argv[1]; s = open(p).read()
def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count: sys.exit(f'pattern found {n}x (want {count}): {old[:90]!r}')
    s = s.replace(old, new)
rep("""      // whatever is in front in its path: the next car, or you
      for (const o of TRAF.cars) {
        if (o === tc || !o.live || o.state === 'parked') continue;""",
    """      // whatever is in front in its path: the next car (a police car too), or you
      for (const o of COP.cars.length ? TRAF.cars.concat(COP.cars) : TRAF.cars) {
        if (o === tc || !o.live || o.state === 'parked') continue;""")
rep("""      for (const o of TRAF.cars) {
        if (!o.live) continue;
        const d = o.s - c.s, w2 = (o.W + c.W) / 2 + 8;
        if (d < -20 || d > 260) continue;""",
    """      for (const o of COP.cars.length > 1 ? TRAF.cars.concat(COP.cars) : TRAF.cars) {
        if (!o.live || o === c || (o.cop && o.state === 'parked')) continue;
        const d = o.s - c.s, w2 = (o.W + c.W) / 2 + 8;
        if (d < -20 || d > 260 || (o.cop && d < 5)) continue;""")
rep("""  COP.stars++; COP.starT = 0; COP.starPop = 1; COP.spawnT = Math.min(COP.spawnT, 0.8);
  COP.stats.stars = Math.max(COP.stats.stars, COP.stars);
  pop('WANTED  ' + '★'.repeat(COP.stars), '#ffd36a');""",
    """  COP.stars++; COP.starT = 0; COP.starPop = 1; COP.spawnT = Math.min(COP.spawnT, 0.8);
  COP.stats.stars = Math.max(COP.stats.stars, COP.stars);
  for (let i = SCORE.pops.length - 1; i >= 0; i--) if (SCORE.pops[i].text.startsWith('WANTED')) SCORE.pops.splice(i, 1);   // one at a time
  pop('WANTED  ' + '★'.repeat(COP.stars), '#ffd36a');""")
open(p, 'w').write(s); print('ok')
