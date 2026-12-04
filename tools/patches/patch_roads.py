# each kind of stage gets its own kind of road (Artem's sketch): the forest (tarmac) is a race track — straights,
# square corners, chicanes; the sakura stage (Japan) is a drift road — long flowing bends one into the next, hardly a
# straight; the dirt is a rally road — zig-zag switchbacks up the hill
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
// ---- the race track (forest)
function longStraight(r) { if (Math.abs(gen.a) > 0.08) rCurve(260, -gen.a); rStraight(480 + r() * 520); }
function chicane(r, sd) {                // a quick flick one way and back (sometimes a "bus stop": one way, the other, back)
  const dir = sd || pickSide(r);
  if (Math.abs(gen.a) > 0.08) rCurve(240, -gen.a);
  rStraight(120 + r() * 200);
  const ang = 0.5 + r() * 0.35, R = 72 + r() * 34;
  if (r() < 0.5) { rCurve(R, dir * ang); rStraight(25 + r() * 55); rCurve(R, -dir * ang); }
  else { rCurve(R, dir * ang); rStraight(10 + r() * 30); rCurve(R, -2 * dir * ang); rStraight(10 + r() * 30); rCurve(R, dir * ang); }
  rStraight(120 + r() * 180);
}
function trackHairpin(r, sd) {           // the end of a straight: a tight hairpin, then out the other way
  const side = sd || pickSide(r);
  if (Math.abs(gen.a) > 0.08) rCurve(240, -gen.a);
  rStraight(300 + r() * 300);
  rCurve(118 + r() * 26, side * (Math.PI / 2 + 0.05) - gen.a);   // round to flat
  rStraight(150 + r() * 200);
  rCurve(105 + r() * 40, -gen.a);                                // and back up: a square corner
  rStraight(120 + r() * 200);
}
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
// which roads each kind of stage is made of, and how often (tarmac, dirt, sakura)
const ROAD_MIX = [
  [[longStraight, 0.2], [steps, 0.26], [chicane, 0.24], [trackHairpin, 0.12], [kinks, 0.08], [sweeper, 0.1]],   // forest: race track
  [[switchbacks, 0.42], [kinks, 0.2], [hook, 0.12], [straightRun, 0.12], [steps, 0.14]],                           // dirt: rally
  [[esses, 0.38], [driftSweep, 0.27], [bigHook, 0.2], [sweeper, 0.15]],                                           // sakura: drift
];
const SIDED = [hook, switchbacks, steps, chicane, trackHairpin, bigHook];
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
