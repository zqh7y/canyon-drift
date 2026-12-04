# AI lab: much faster (fixed 1/60 s steps, as many per frame as the speed asks and the frame has time for; up to MAX),
# and it learns better: 18 brains a road; a brain on form = beat your AI on 5 of its last 6 roads (not 5 in a row,
# which luck made rare); stragglers stop sooner; the newcomer is mostly a big jump from your AI rather than pure chance
import sys
p = sys.argv[1]; s = open(p).read()
def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count: sys.exit(f'pattern found {n}x (want {count}): {old[:90]!r}')
    s = s.replace(old, new)
rep("const LAB = { on: false, speed: 4, n: 14,", "const LAB = { on: false, speed: 16, n: 18,")
rep("gap: 300, len: 3000, streak: 5,", "gap: 300, len: 3000, streak: 5, form: 6,")
# the step loop
rep("""function labUpdate(dt) {
  const h = Math.min(dt, 1 / 30), t0 = performance.now(), budget = LABW.budget * (LAB.plain ? 1.6 : 1);
  for (let k = 0; k < LAB.speed; k++) {
    if (k > 0 && performance.now() - t0 > budget) break;
    T += h; LAB.t += h;""", """function labUpdate(dt) {
  // always the same small step (as in a 60 fps game), as many of them as the speed asks for and the frame has time for
  const h = 1 / 60, t0 = performance.now(), budget = LAB.plain ? clamp(FRAME_MS * 0.66, 4, 12) : LABW.budget;
  LAB.acc = Math.min((LAB.acc || 0) + dt * LAB.speed, dt * LAB.speed + h);
  let simT = 0;
  while (LAB.acc >= h) {
    if (simT > 0 && performance.now() - t0 > budget) { LAB.acc = Math.min(LAB.acc, h); break; }   // out of time: let the rest go
    LAB.acc -= h; simT += h;
    T += h; LAB.t += h;""")
rep("""      if (g === (LAB.drvG || LAB.pro) && g.done) LAB.deadline = Math.min(LAB.deadline, Math.max(g.t * 1.5, g.t + 3));   // your AI is home: the rest get a little longer""",
    """      if (g === (LAB.drvG || LAB.pro) && g.done) LAB.deadline = Math.min(LAB.deadline, Math.max(g.t * 1.3, g.t + 2.5));   // your AI is home: the rest get a little longer""")
rep("""    if (!alive || LAB.t > LAB.deadline) { labEvolve(); break; }
  }""", """    if (!alive || LAB.t > LAB.deadline) { labEvolve(); LAB.acc = Math.min(LAB.acc, h); break; }
  }""")
rep("""  if (dg && L !== dg && both > LAB.splitN) {
    LAB.splitN = both;""", """  if (dg && L !== dg && both > LAB.splitN) {
    LAB.splitN = both;
    if (LAB.speed < 16)""")
rep("""    LAB.split = (d < 0 ? '−' : '+') + Math.abs(d).toFixed(2) + '  vs YOUR AI'; LAB.splitCol = d < 0 ? '#5dff9a' : '#ff6b6b'; LAB.splitT = 1.3;""",
    """    { LAB.split = (d < 0 ? '−' : '+') + Math.abs(d).toFixed(2) + '  vs YOUR AI'; LAB.splitCol = d < 0 ? '#5dff9a' : '#ff6b6b'; LAB.splitT = 1.3; }""")
rep("""  updateCamera(dt, LAB.snap); LAB.snap = false;
  ghostOut();""", """  updateCamera(Math.max(dt, simT), LAB.snap); LAB.snap = false;   // fast: the camera keeps up with the race
  ghostOut();""")
# form: 5 of the last 6 roads
rep("""function streakOf(R) {""", """// its form: how it did against your AI on its last few roads (only roads since your AI last changed)
function formOf(R) {
  const rs = R.filter(r => r.st > LAB.adoptAt).slice(-LABW.form);
  return { wins: rs.reduce((a, r) => a + (r.done && r.mDrv > 0 ? 1 : 0), 0), rs };
}
function streakOf(R) {""")
rep("""    const R = g.brain.res, k = streakOf(R);
    if (k > bestK || (k === bestK && k && form && g.cost < form.cost)) { bestK = k; form = g; }
    if (k >= LABW.streak && cleanOver(R.slice(-LABW.streak)) && !LAB.tested.has(geneKey(g.x))) {
      const avg = R.slice(-LABW.streak).reduce((a, r) => a + r.mDrv, 0);""", """    const F = formOf(g.brain.res), k = F.wins;
    if (k > bestK || (k === bestK && k && form && g.cost < form.cost)) { bestK = k; form = g; }
    if (k >= LABW.streak && cleanOver(F.rs) && !LAB.tested.has(geneKey(g.x))) {
      const avg = F.rs.reduce((a, r) => a + r.mDrv, 0);""")
rep("""  LAB.streak = bestK;""", """  LAB.streak = bestK; LAB.formB = form ? form.brain : null;""")
rep("""    sub = 'beat your AI on 5 roads in a row · now ' + LABW.exam + ' roads it has never seen';""",
    """    sub = 'beat your AI on ' + LABW.streak + ' of its last ' + LABW.form + ' roads · now ' + LABW.exam + ' roads it has never seen';""")
rep("""    let dots = ''; for (let i = 0; i < LABW.streak; i++) dots += i < LAB.streak ? '●' : '○';
    text('FORM  ' + dots + '  beat your AI on ' + LAB.streak + ' of ' + LABW.streak + ' roads in a row', cx, 92 * u, 9, '#ffd36a', 0.9);""",
    """    let dots = ''; if (LAB.formB) for (const r of formOf(LAB.formB.res).rs) dots += r.done && r.mDrv > 0 ? '●' : '○';
    text('FORM  ' + dots + '  beat your AI on ' + LAB.streak + ' of its last ' + LABW.form + ' roads (needs ' + LABW.streak + ')', cx, 92 * u, 9, '#ffd36a', 0.9);""")
# the newcomer: mostly a big jump from your AI, now and then a brain from pure chance
rep("""  next.push(brain(randomBrain()));
  if (LAB.champ && !next.some(b => sameX(b.x, LAB.champ))) next[next.length - 1] = brain(LAB.champ.slice());""",
    """  next.push(brain(LAB.champ && LAB.gen % 4 ? mutate(LAB.champ, 0.25) : randomBrain()));
  if (LAB.champ && !next.some(b => sameX(b.x, LAB.champ))) next[next.length - 1] = brain(LAB.champ.slice());""")
# quiet at high speed: only the big news (the per-road verdicts would flicker)
rep("""  LAB.brains = next; LAB.seeds = next.map(b => b.x); labSave();
  labMsg(m, col, sub, t, pri);""", """  LAB.brains = next; LAB.seeds = next.map(b => b.x); labSave();
  if (pri || LAB.speed < 16) labMsg(m, col, sub, t, pri);""")
# speeds: x1 x2 x4 x8 x16 x32 MAX
rep("""function labSpeed() { LAB.speed = LAB.speed === 1 ? 2 : LAB.speed === 2 ? 4 : LAB.speed === 4 ? 8 : 1; labUI(); }""",
    """const LAB_SPEEDS = [1, 2, 4, 8, 16, 32, 999], spdName = v => v >= 999 ? 'MAX' : 'x' + v;
function labSpeed() { LAB.speed = LAB_SPEEDS[(LAB_SPEEDS.indexOf(LAB.speed) + 1) % LAB_SPEEDS.length]; labUI(); }""")
rep("""  labSpd.textContent = 'SPEED x' + LAB.speed;""", """  labSpd.textContent = 'SPEED ' + spdName(LAB.speed);""")
rep("""' s   ' + alive + ' on track   x' + LAB.speed, cx, 74 * u, 10, '#e9edf5', 0.8);""",
    """' s   ' + alive + ' on track   ' + spdName(LAB.speed), cx, 74 * u, 10, '#e9edf5', 0.8);""")
open(p, 'w').write(s); print('ok')
