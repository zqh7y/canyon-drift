# Your decisions: the game slows right down at the moments that matter and you choose, clean or outlaw (see
# dec_block.js): a speed camera, a patrol car waiting, a parking lot (donuts?), the police behind you (pull over or
# run), a hairpin (safe line or max angle). Here: the hooks into the clock, the driver, the scoring, input, the screen.
import sys
p = sys.argv[1]; s = open(p).read()
def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count: sys.exit(f'pattern found {n}x (want {count}): {old[:90]!r}')
    s = s.replace(old, new)
block = open('/home/claude/drift/tools/dec_block.js').read()
# (the buttons don't exist in a test run without a page: leave them alone there)
block = block.replace("function decButtons(d) {\n  decBox.style.display = d ? 'flex' : 'none';\n  if (!d) return;",
                      "function decButtons(d) {\n  decBox.style.display = d ? 'flex' : 'none';\n  if (!d || !decL.querySelector) return;")
block = block.replace("    const bar = (d.def === 'L' ? decL : decR).querySelector('.bar');", "    if (decL.querySelector) { const bar = (d.def === 'L' ? decL : decR).querySelector('.bar');")
block = block.replace("    (d.def === 'L' ? decR : decL).querySelector('.bar').style.width = '0';\n  }", "    (d.def === 'L' ? decR : decL).querySelector('.bar').style.width = '0'; }\n  }")
rep("function onWallHit(x, y, imp, nx, ny) {", block + "function onWallHit(x, y, imp, nx, ny) {")
# the clock: the decision's own time is real; the game's is slowed
rep("  if (LAB.on) labUpdate(dt); else update(dt);", "  decTick(dt);\n  if (LAB.on) labUpdate(dt); else update(dt * decScale());")
# the driver: under the limit (clean), a bit more top speed (floor it), the drift angle (hairpin)
rep("  if (AI.postT > 0) { AI.postT -= dt;", "  if (!LAB.on && DEC.capS > ri.p.s) TGT.v = Math.min(TGT.v, DEC.cap);           // you chose to stay under the limit\n  if (AI.postT > 0) { AI.postT -= dt;")
rep("  const P = road.pts, last = road.fin - 1, top = CRUISE * car.cruiseMul * lerp(LABP.vTop, Math.min(LABP.vTop, SAFE.vTop), c);",
    "  const P = road.pts, last = road.fin - 1, top = CRUISE * car.cruiseMul * lerp(LABP.vTop, Math.min(LABP.vTop, SAFE.vTop), c) * (!LAB.on && DEC.boostS > P[i].s ? 1.12 : 1);")
rep("    if (AI.straight) mag *= ALWAYS.ang;", "    if (AI.straight) mag *= ALWAYS.ang;\n    if (!LAB.on && DEC.angS > ri.p.s) mag *= DEC.angK;                 // the angle you chose for this hairpin")
# what the outlaw choices pay
rep("  pop('SPEED CAMERA  ' + Math.round(car.speed * COP.kmh) + ' km/h', '#ff6b5e', true);",
    "  pop('SPEED CAMERA  ' + Math.round(car.speed * COP.kmh) + ' km/h', '#ff6b5e', true);\n  if (DEC.dareCam === c) { DEC.dareCam = null; SCORE.total += 1000; pop('SPEED DEMON  +1,000', '#ffd36a', true); }")
rep("        if (c.trap && speeding() && COP.cool <= 0) { if (offence()) { COP.stats.traps++; go = true; pop('POLICE!', '#ff6b5e', true); } }",
    "        if (c.trap && speeding() && COP.cool <= 0) { if (offence()) { COP.stats.traps++; go = true; pop('POLICE!', '#ff6b5e', true); if (DEC.dareTrap === c) { DEC.dareTrap = null; SCORE.total += 1500; pop('SHOWBOAT  +1,500', '#ffd36a', true); } } }")
# the screen
rep("    drawSparks(k0);\n  }", "    drawSparks(k0);\n    drawDecisionWorld(k0);\n  }")
rep("  if (LAB.on) drawLabHud(); else { drawScore(); drawPoliceHud();", "  if (LAB.on) drawLabHud(); else { drawScore(); drawPoliceHud(); drawDecisionHud();")
# input: while you decide, a tap on the road doesn't start a drift; keys pick too (left/A/1, right/D/2)
rep("cv.addEventListener('pointerdown', e => { e.preventDefault();", "cv.addEventListener('pointerdown', e => { e.preventDefault(); if (DEC.on) return;")
rep("  if (e.code === 'KeyL') { labToggle(); return; }",
    "  if (DEC.on) { if (e.code === 'ArrowLeft' || e.code === 'KeyA' || e.code === 'Digit1') decChoose('L', false); else if (e.code === 'ArrowRight' || e.code === 'KeyD' || e.code === 'Digit2') decChoose('R', false); return; }\n  if (e.code === 'KeyL') { labToggle(); return; }")
# tests can open one
rep("    car, cam, road, chunks, setHold, TEST,", "    car, cam, road, chunks, setHold, TEST, DEC, decChoose,")
open(p, 'w').write(s); print('ok')
