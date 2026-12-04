# The forest is a race track, so there the car has a race setup: more grip, more power, a higher top speed. The AI
# races it on grip (no drifting down the straights, no sliding through the quick bends) and only throws the tight
# hairpins and square corners sideways. Changes over smoothly at the stage ends, like the dirt does.
import sys
p = sys.argv[1]; s = open(p).read()
def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count: sys.exit(f'pattern found {n}x (want {count}): {old[:90]!r}')
    s = s.replace(old, new)
rep("gen.dirt = []; gen.sak = []; gen.bounds = []; gen.stageType = 0; gen.stageS = 0; gen.fStage = 0;",
    """gen.dirt = []; gen.sak = []; gen.race = [[-1e9, Infinity]]; gen.bounds = []; gen.stageType = 0; gen.stageS = 0; gen.fStage = 0;
// the forest's race setup: grip, power and top speed up by these shares; kDrift: the AI only slides corners tighter
// than this (hairpins, square corners); plan: how much of the extra grip it counts on when it picks its speed
const RACE = { mu: 0.18, pow: 0.35, top: 0.22, plan: 0.9, kDrift: 0.0062 };
const POWER0 = PH_POWER0();
function PH_POWER0() { return 200000; }
const raceAt = s => rangeAt(gen.race, s);""")
rep("  const close = gen.stageType === 1 ? gen.dirt : gen.stageType === 2 ? gen.sak : null;",
    "  const close = gen.stageType === 1 ? gen.dirt : gen.stageType === 2 ? gen.sak : gen.race;")
rep("  const open = gen.stageType === 1 ? gen.dirt : gen.stageType === 2 ? gen.sak : null;",
    "  const open = gen.stageType === 1 ? gen.dirt : gen.stageType === 2 ? gen.sak : gen.race;")
rep("    p.dirt = dirtAt(s); p.sk = sakAt(s);", "    p.dirt = dirtAt(s); p.sk = sakAt(s); p.race = raceAt(s);")
rep("  car.dirt = onPad ? 0 : (ri.p.dirt || 0); PH.mu = 1 - (1 - DIRT.mu) * car.dirt;      // a dirt stage: less grip (the lots are concrete)",
    """  car.dirt = onPad ? 0 : (ri.p.dirt || 0); car.race = LAB.on ? 0 : (ri.p.race || 0);
  PH.mu = (1 - (1 - DIRT.mu) * car.dirt) * (1 + RACE.mu * car.race);      // a dirt stage: less grip (the lots are concrete); the forest: race tyres
  PH.power = POWER0 * (1 + RACE.pow * car.race);""")
rep("  const P = road.pts, last = road.fin - 1, top = CRUISE * car.cruiseMul * lerp(LABP.vTop, Math.min(LABP.vTop, SAFE.vTop), c);",
    "  const P = road.pts, last = road.fin - 1, top = CRUISE * car.cruiseMul * lerp(LABP.vTop, Math.min(LABP.vTop, SAFE.vTop), c) * (1 + RACE.top * (car.race || 0));")
rep("    const dj = P[j].dirt || 0, mj = (1 - (1 - DIRT.mu) * dj) * (1 - (1 - DIRT.plan) * dj),",
    "    const dj = P[j].dirt || 0, rj = LAB.on ? 0 : (P[j].race || 0), mj = (1 - (1 - DIRT.mu) * dj) * (1 - (1 - DIRT.plan) * dj) * (1 + RACE.mu * RACE.plan * rj),")
# the AI on the race track: no manji down the straights, and a slide only for the tight corners
rep("  const open = ALWAYS.on && car.speed > ALWAYS.minV && calm < ALWAYS.calm",
    "  const racing = (car.race || 0) > 0.5;\n  const open = !racing && ALWAYS.on && car.speed > ALWAYS.minV && calm < ALWAYS.calm")
rep("    const kS = Math.abs(kNow) > kStartE ? kNow : (Math.abs(kNext) > kStartE ? kNext : 0);",
    "    const kGo = racing ? Math.max(kStartE, RACE.kDrift) : kStartE;\n    const kS = Math.abs(kNow) > kGo ? kNow : (Math.abs(kNext) > kGo ? kNext : 0);")
open(p, 'w').write(s); print('ok')
