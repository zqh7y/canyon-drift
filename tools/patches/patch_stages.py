import sys
p = sys.argv[1]
s = open(p).read()
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, (n, old[:90])
    s = s.replace(old, new)

# stages instead of patches: the road alternates whole stages of tarmac and of dirt, changing over in a parking lot
i0 = s.index("// dirt: now and then the asphalt runs out")
i1 = s.index("const dirtNear = (s0, s1) => gen.dirt.some(r => r[0] < s1 && r[1] > s0);\n")
s = s[:i0] + """// stages: the road takes turns, a whole stage of tarmac, then a whole stage of dirt (offroad: mud, ruts, puddles, no
// paint, hardly a lamp), and so on. A stage ends in a parking lot once it's at least `stage` px long (the first one sooner,
// `first`), and the next stage starts there on the other surface. On the dirt the tyres get less grip (mu), so everything
// slides more; ang: the drift angle there (less: with so little grip a big angle is hard to catch); ramp: the change-over
const DIRT = { mu: 0.72, ang: 0.8, first: 2000, stage: 8000, ramp: 150, toastT: 0, seen: 0 };
gen.dirt = []; gen.bounds = []; gen.stageDirt = false; gen.stageS = 0; gen.fStage = 0;
function dirtAt(s) {
  let d = 0;
  for (let k = gen.dirt.length - 1; k >= 0; k--) {
    const r = gen.dirt[k];
    if (r[1] < s - 400) break;
    d = Math.max(d, smooth(clamp((s - r[0]) / DIRT.ramp, 0, 1)) * smooth(clamp((r[1] - s) / DIRT.ramp, 0, 1)));
  }
  return d;
}
// a lot just went in: if this stage has run long enough, it ends here and the next starts on the other surface
function stageLot() {
  const pd = road.pads[road.pads.length - 1];
  if (!pd || pd.s - gen.stageS < (gen.bounds.length ? DIRT.stage : DIRT.first)) return;
  if (gen.stageDirt) gen.dirt[gen.dirt.length - 1][1] = pd.s;
  else { gen.dirt.push([pd.s, Infinity]); if (gen.dirt.length > 8) gen.dirt.shift(); }
  gen.stageDirt = !gen.stageDirt; gen.stageS = pd.s; gen.bounds.push(pd.s);
}
""" + s[i1 + len("const dirtNear = (s0, s1) => gen.dirt.some(r => r[0] < s1 && r[1] > s0);\n"):]
rep("""  if (gen.s > gen.nextDirt && gen.sincePad < gen.nextPad - 400) {          // the asphalt runs out for a while (not right by a lot)
    const dr = gen.drng, len = DIRT.lenMin + dr() * DIRT.lenVar;
    gen.dirt.push([gen.s + 60, gen.s + 60 + len]); if (gen.dirt.length > 8) gen.dirt.shift();
    gen.nextDirt = gen.s + len + DIRT.gapMin + dr() * DIRT.gapVar;
  }
  if (gen.sincePad > gen.nextPad && !dirtNear(gen.s - 400, gen.s + 1000) && tryFeature(rPad)) { gen.sincePad = 0; gen.nextPad = 4200 + r() * 2800; return; }""",
"""  if (gen.sincePad > gen.nextPad && tryFeature(rPad)) { gen.sincePad = 0; gen.nextPad = 4200 + r() * 2800; stageLot(); return; }""")
rep("    p.dirt = dirtAt(s);\n", "    p.dirt = dirtAt(s);\n    while (gen.fStage < gen.bounds.length && gen.bounds[gen.fStage] <= s) gen.fStage++;\n    p.stage = gen.fStage + 1;                // which stage this bit of road is in (odd: tarmac, even: dirt)\n")
# grip: on a lot it's concrete, whatever stage
rep("  car.onAsphalt = Math.abs(ri.lat) <= ri.p.hw + 4 || !!padAt(car.x, car.y, 0);\n  car.dirt = ri.p.dirt || 0; PH.mu = 1 - (1 - DIRT.mu) * car.dirt;      // dirt road: less grip\n",
    "  const onPad = !!padAt(car.x, car.y, 0);\n  car.onAsphalt = Math.abs(ri.lat) <= ri.p.hw + 4 || onPad;\n  car.dirt = onPad ? 0 : (ri.p.dirt || 0); PH.mu = 1 - (1 - DIRT.mu) * car.dirt;      // a dirt stage: less grip (the lots are concrete)\n")
# lamps: a few out on the dirt, not none (a whole stage in the dark is too much)
rep("    if (padAt(p.x, p.y, 20) || p.dirt > 0.3) continue;            // no street lamps out on the dirt",
    "    if (padAt(p.x, p.y, 20) || (p.dirt > 0.3 && b % 3)) continue;   // out on the dirt only every third lamp")
# the banner: each new stage, once the car is out of the lot
rep("  { const on = car.dirt > 0.5; if (on && !DIRT.on) DIRT.toastT = 2.4; DIRT.on = on; if (DIRT.toastT > 0) DIRT.toastT -= dt; }\n",
    "  { const st = (road.pts[car.hint] && road.pts[car.hint].stage) || 1;\n    if (st > DIRT.seen && !car.orbit && !padAt(car.x, car.y, 30)) { if (DIRT.seen) DIRT.toastT = 2.8; DIRT.seen = st; }\n    if (DIRT.toastT > 0) DIRT.toastT -= dt; }\n")
rep("""  const u = PX, cx = SW / 2, t = DIRT.toastT, a = Math.min(1, t * 1.5, (2.4 - t) * 3);""",
    """  const u = PX, cx = SW / 2, t = DIRT.toastT, a = Math.min(1, t * 1.5, (2.8 - t) * 3), off = DIRT.seen % 2 === 0;""")
rep("""  line('DIRT ROAD', 150 * u, 22, '#e0a45e');
  line('less grip · more slide', 174 * u, 10, '#f1d2a6');""",
    """  line('STAGE ' + DIRT.seen + ' · ' + (off ? 'OFFROAD' : 'TARMAC'), 150 * u, 22, off ? '#e0a45e' : '#cfe3ff');
  line(off ? 'dirt and mud · less grip, more slide' : 'asphalt · full grip', 174 * u, 10, off ? '#f1d2a6' : '#e6efff');""")
open(p, 'w').write(s)
print('ok')
