# Roads per stage, second go (after Artem's feedback): the forest keeps its old roads exactly (same mix, same odds,
# so the first stage is the very same road as before); the sakura stage is the drift road (long flowing bends one
# into the next); the dirt is zig-zag switchbacks up the hill. No jumps, no city, no race setup.
import sys
p = sys.argv[1]; s = open(p).read()
def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count: sys.exit(f'pattern found {n}x (want {count}): {old[:90]!r}')
    s = s.replace(old, new)
rep("""const FEAT = {};
function straightRun(r) { rStraight(260 + r() * 360); }""", """const FEAT = {};
function straightRun(r) { rStraight(260 + r() * 360); }
// ---- the drift road (sakura): one bend straight into the next, the other way, again and again
function esses(r) {
  let dir = gen.a > 0.25 ? -1 : gen.a < -0.25 ? 1 : pickSide(r);
  const n = 3 + ((r() * 3) | 0);
  for (let k = 0; k < n; k++) { rCurve(215 + r() * 150, dir * (0.6 + r() * 0.55) - gen.a); dir = -dir; }
  rCurve(280, -gen.a * 0.6);
}
function driftSweep(r) {                 // a long, fast bend (one way and back), held in one drift
  const dir = gen.a > 0.3 ? -1 : gen.a < -0.3 ? 1 : pickSide(r);
  rCurve(330 + r() * 200, dir * (0.9 + r() * 0.45) - gen.a);
  rCurve(330 + r() * 200, -dir * (0.5 + r() * 0.4) - gen.a);
  if (Math.abs(gen.a) > 0.3) rCurve(320, -gen.a * 0.7);
}
function bigHook(r, sd) {                // a big round U-turn back down the hill, and another back up
  const side = sd || pickSide(r);
  if (Math.abs(gen.a) > 0.1) rCurve(260, -gen.a);
  rStraight(120 + r() * 140);
  rCurve(215 + r() * 70, side * (Math.PI - 0.08) - gen.a);
  rStraight(20 + r() * 100);
  rCurve(215 + r() * 70, (r() - 0.5) * 0.3 - gen.a);
  rStraight(60 + r() * 120);
}
// which roads each kind of stage is made of, and how often (tarmac, dirt, sakura). The tarmac's is the old mix.
const ROAD_MIX = [
  [[switchbacks, 0.26], [hook, 0.18], [steps, 0.16], [kinks, 0.16], [straightRun, 0.08], [sweeper, 0.16]],     // tarmac: as it always was
  [[switchbacks, 0.42], [kinks, 0.2], [hook, 0.12], [straightRun, 0.12], [steps, 0.14]],                       // dirt: zig-zag switchbacks
  [[esses, 0.38], [driftSweep, 0.27], [bigHook, 0.2], [sweeper, 0.15]],                                       // sakura: drift road
];
const SIDED = [hook, switchbacks, steps, bigHook];
function pickFeature(roll) {
  const mix = ROAD_MIX[gen.stageType] || ROAD_MIX[0];
  for (const [f, w] of mix) { if (roll < w) return f; roll -= w; }
  return mix[mix.length - 1][0];
}""")
rep("""    const roll = first && attempt === 0 ? 0.99 : r();
    const f = roll < 0.26 ? switchbacks : roll < 0.44 ? hook : roll < 0.60 ? steps : roll < 0.76 ? kinks : roll < 0.84 ? straightRun : sweeper;
    const sd = pickSide(r);
    ok = tryFeature(() => f(r, sd)) || ((f === hook || f === switchbacks || f === steps) && tryFeature(() => f(r, -sd)));""",
    """    const f = first && attempt === 0 ? sweeper : pickFeature(r());
    const sd = pickSide(r);
    ok = tryFeature(() => f(r, sd)) || (SIDED.includes(f) && tryFeature(() => f(r, -sd)));""")
open(p, 'w').write(s); print('ok')
