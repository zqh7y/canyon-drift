import sys
P = '/home/claude/drift/game/index.html'
src = open(P, encoding='utf-8').read()
econ = open('/tmp/phys/shop/econ.js', encoding='utf-8').read()
shop = open('/tmp/phys/shop/shop.js', encoding='utf-8').read()

def rep(old, new, count=1):
    global src
    n = src.count(old)
    if n != count:
        print('ANCHOR COUNT', n, 'expected', count, ':', old[:90].replace('\n', '\\n')); sys.exit(1)
    src = src.replace(old, new)

# 1. the economy and the checkpoint logic, after the near-miss bonus
rep("// exhaust pops: the throttle snaps shut at speed and the exhaust spits a flame\n", econ + "\n// exhaust pops: the throttle snaps shut at speed and the exhaust spits a flame\n")
# 2. the shop drawing, after drawBanner (in the HUD block)
rep("  inkText(sub, tx + u, y + 15 * u, 10.5, INK.paper, ta * 0.92, 'left');\n  hudReset();\n}\nfunction scoreUpdate(dt) {",
    "  inkText(sub, tx + u, y + 15 * u, 10.5, INK.paper, ta * 0.92, 'left');\n  hudReset();\n}\n" + shop + "function scoreUpdate(dt) {")
# 3. score: the multipliers as points are earned, the combo's top, income for the night shift
rep("SCORE.chain += dt * (car.speed / 2) * (Math.abs(car.slip) * 57.3 / 10) * SCORE.combo;", "SCORE.chain += dt * (car.speed / 2) * (Math.abs(car.slip) * 57.3 / 10) * SCORE.combo * cashMult();")
rep("if (SCORE.lastDir && d !== SCORE.lastDir) { SCORE.combo = Math.min(9, SCORE.combo + 1); SCORE.pulse = 1; }", "if (SCORE.lastDir && d !== SCORE.lastDir) { SCORE.combo = Math.min(comboCap(), SCORE.combo + 1); SCORE.pulse = 1; }")
rep("const v = Math.round(SCORE.chain); SCORE.total += v;", "const v = Math.round(SCORE.chain); SCORE.total += v; econEarn(v);")
rep("  SCORE.combo = Math.min(9, SCORE.combo + 1); SCORE.chain += 1500 * SCORE.combo; SCORE.pulse = 1;\n  pop('Near miss +' + fmtN(1500 * SCORE.combo), 'good');",
    "  SCORE.combo = Math.min(comboCap(), SCORE.combo + 1); const b = 1500 * SCORE.combo * cashMult(); SCORE.chain += b; SCORE.pulse = 1;\n  pop('Near miss +' + fmtPts(b), 'good');")
# 4. police: fines and bonuses in step with what you earn; Shadow
rep("  const fine = Math.min(SCORE.total, 1000 * COP.stars + Math.round(SCORE.total * 0.0005) * 100);",
    "  const fine = Math.min(SCORE.total, Math.round((1000 * COP.stars * cashMult() + SCORE.total * 0.05) * (1 - 0.1 * upgLv('shadow')) / 100) * 100);")
rep("resSub: fine ? 'Fined ' + fmtN(fine) + ', combo lost' : 'Combo lost'", "resSub: fine ? 'Fined ' + fmtMoney(fine) + ', combo lost' : 'Combo lost'")
rep("  const bonus = 2000 * COP.stars + 1000 * COP.stars * COP.stars;\n  SCORE.total += bonus;",
    "  const bonus = Math.round((2000 * COP.stars + 1000 * COP.stars * COP.stars) * cashMult() * (1 + 0.25 * upgLv('shadow')));\n  SCORE.total += bonus; econEarn(bonus);")
rep("resSub: 'Bonus +' + fmtN(bonus)", "resSub: 'Bonus +' + fmtMoney(bonus)")
rep("  if (COP.seen && !sight) COP.esc += dt / (3.5 + 2.2 * COP.stars);", "  if (COP.seen && !sight) COP.esc += dt / (3.5 + 2.2 * COP.stars) * (1 + 0.15 * upgLv('shadow'));")
# 5. the tune on the physics and the driver's speeds
rep("PH.mu = 1 - (1 - DIRT.mu) * car.dirt;", "PH.mu = (1 - (1 - DIRT.mu) * car.dirt) * TUNE.grip;")
rep("const P = road.pts, last = road.fin - 1, top = CRUISE * car.cruiseMul * lerp(LABP.vTop, Math.min(LABP.vTop, SAFE.vTop), c);",
    "const P = road.pts, last = road.fin - 1, top = CRUISE * TUNE.top * car.cruiseMul * lerp(LABP.vTop, Math.min(LABP.vTop, SAFE.vTop), c);")
rep("gl = lerp(PCTL.lat, Math.min(PCTL.lat, SAFE.lat), c) * PH.g;", "gl = lerp(PCTL.lat, Math.min(PCTL.lat, SAFE.lat), c) * PH.g * TUNE.grip;")
# 6. the HUD: cash at the top
rep("// seal slammed down. The total at the top,", "// seal slammed down. The cash at the top,")
rep("const tot = fmtN(SCORE.odo), lw = inkMeasure('Total', 9)", "const tot = fmtMoney(SCORE.odo), lw = inkMeasure('Cash', 9)")
rep("inkText('Total', tx, ty + 0.5 * u, 9, INK.shu, 1, 'left');", "inkText('Cash', tx, ty + 0.5 * u, 9, INK.shu, 1, 'left');")
rep("const str = fmtN(live ? SCORE.shown : SCORE.lost.v), seal = live && k > 1;", "const str = fmtPts(live ? SCORE.shown : SCORE.lost.v), seal = live && k > 1;")
rep("sy = y - 3 * u, col = k >= 9 ? INK.gold : INK.shu;", "sy = y - 3 * u, col = k >= comboCap() ? INK.gold : INK.shu;")
rep("sealText('x' + k, 15, k >= 9 ? INK.ink : INK.paper);", "sealText('x' + k, k >= 10 ? 13 : 15, k >= comboCap() ? INK.ink : INK.paper);")
rep("inkText('+' + fmtN(SCORE.fly.v), cx + (tcx - cx) * e,", "inkText('+' + fmtPts(SCORE.fly.v), cx + (tcx - cx) * e,")
rep("// ---- the score: the total on a dab of ink at the top,", "// ---- the score: the cash on a dab of ink at the top,")
# 7. cars: only the ones you own come round on C / two fingers
rep("function nextCar() {\n  carIdx = (carIdx + 1) % CARS.length;\n  try { localStorage.setItem('canyonDriftCar', String(carIdx)); } catch (e) {}\n  for (let k = 0; k < 6; k++) emitSmoke(car.x + (rand() - 0.5) * 40, car.y + (rand() - 0.5) * 40, 0.4);\n}",
    "function nextCar() {                 // (only the cars you own come round)\n  let i = carIdx;\n  do i = (i + 1) % CARS.length; while (!ECON.own[i] && i !== carIdx);\n  if (i !== carIdx) setCar(i);\n}")
# 8. no hold while the car waits at a checkpoint or the night shift's card is up
rep("function setHold(v) {\n  if (v && !car.hold)", "function setHold(v) {\n  if (v && (CP.state || ECON.away)) return;\n  if (v && !car.hold)")
# 9. the frame: the checkpoint in the loop
rep("  aiDrive(dt);\n  if (TEST.dbg)", "  const parked = !!CP.state;\n  if (!parked) { cpWatch(); aiDrive(dt); }\n  if (TEST.dbg)")
rep("  planDrive(dt);\n  const n = Math.max(2, Math.ceil(dt * PH.hz - 0.01));\n  for (let i = 0; i < n; i++) updateCar(dt / n);\n  if (TRAF.cars.length + COP.cars.length > 1) collideCars();   // (again: you may have knocked one into another)\n  updateCamera(dt, false);",
    "  if (parked) cpStep(dt);\n  else {\n    planDrive(dt);\n    if (!cpApproach()) { const n = Math.max(2, Math.ceil(dt * PH.hz - 0.01)); for (let i = 0; i < n; i++) updateCar(dt / n); }\n  }\n  if (TRAF.cars.length + COP.cars.length > 1) collideCars();   // (again: you may have knocked one into another)\n  cpUpdateUI(dt); econTick(dt, !parked);\n  updateCamera(dt, false);")
# 10. the camera makes room for the shop (the car framed in the space above it)
rep("  const tx = car.x + car.vx * 0.2, ty = car.y + car.vy * 0.2 - vh * 0.16;",
    "  const tx = car.x + car.vx * 0.2, ty = car.y + car.vy * 0.2 - vh * 0.16 + (CP.cam > 0 ? vh * (0.66 - shopTopFrac() / 2) * smooth(CP.cam) : 0);")
# 11. drawing it
rep("if (LAB.on) drawLabHud(); else { drawScore(); drawPoliceHud(); if (LAB.newsT > 0) drawNews(); else if (DIRT.toastT > 0) drawDirtToast(); } P_('overlay');",
    "if (LAB.on) drawLabHud(); else { drawScore(); drawPoliceHud(); if (LAB.newsT > 0) drawNews(); else if (CP.bannerT > 0) drawCpBanner(); else if (DIRT.toastT > 0) drawDirtToast(); if (CP.open > 0) drawShop(); if (ECON.away) drawAway(); }\n  shopSync(); P_('overlay');")
# 12. input: two fingers don't swap cars at a checkpoint; Enter is Go there (and Collect on the card)
rep("if (pointers.size === 2 && CARS) nextCar(); setHold(true); });", "if (pointers.size === 2 && CARS && !CP.state) nextCar(); setHold(true); });")
rep("window.addEventListener('keydown', e => { if (e.repeat) return; if (e.code === 'KeyC') {",
    "window.addEventListener('keydown', e => { if (e.repeat) return;\n  if (e.code === 'Enter' || e.code === 'NumpadEnter') { if (ECON.away && !ECON.away.out) { awayCollect(); return; } if (CP.state === 'wait') { cpGo(); return; } }\n  if (e.code === 'KeyC') {")
# 13. away and back: save on the way out, the night shift's pay on the way back
rep("document.addEventListener('visibilitychange', () => { running = !document.hidden; last = performance.now(); });",
    "document.addEventListener('visibilitychange', () => {\n  running = !document.hidden; last = performance.now();\n  if (document.hidden) { ECON.hideAt = Date.now(); econSave(); } else if (ECON.hideAt) { awayFrom(ECON.hideAt); ECON.hideAt = 0; }\n});\nwindow.addEventListener('pagehide', () => econSave());")
# 14. the lab trains on the stock car, and takes the car out of any checkpoint
rep("  LAB.on = true; LAB.T0 = T;", "  LAB.on = true; cpReset(); applyTune(); LAB.T0 = T;")
rep("  LAB.on = false; LAB.pop = [];", "  LAB.on = false; applyTune(); LAB.pop = [];")
# 15. load the save before the first frame
rep("\nrequestAnimationFrame(frame);\nstart().catch(", "\neconLoad();\nrequestAnimationFrame(frame);\nstart().catch(")
# 16. test hooks
rep("    padAhead() { const pd = road.pads.find(p => p.y < car.y); return pd ? Math.round(car.y - pd.y) : -1; }\n  };",
    "    padAhead() { const pd = road.pads.find(p => p.y < car.y); return pd ? Math.round(car.y - pd.y) : -1; },\n    CP, ECON, UPG, GARAGE, TUNE, cpGo, buyUpg, carTap, rebirthTap, econSave, econLoad, awayFrom, applyTune, shopLayout, get carIdx() { return carIdx; }\n  };")
open(P, 'w', encoding='utf-8').write(src)
print('patched', len(src))
