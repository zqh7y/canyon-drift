# Racers at the parking lots: patch index.html (the checkpoint shop's place taken by the racers' cards)
import shutil, sys
P = '/home/claude/drift/game/index.html'
shutil.copy(P, '/tmp/phys/index_before_racers.html')
src = open(P).read()
def rep(a, b, n=1):
    global src
    c = src.count(a)
    if c != n: sys.exit('anchor %d x (want %d): %r' % (c, n, a[:120]))
    src = src.replace(a, b)

# --- assets: the road-car maker kept, the racers' pictures loaded in the background
rep("let carIdx = 0;                        // the red one", "let MAKE_ART = null;                   // (prepAssets' maker of a road car's art, for the racers' cars)\nlet carIdx = 0;                        // the red one")
rep("  CARS = [0, 1, 2].map(i => carArt(IMG['car_' + i], CAR_L, '#d9dbe6'));\n",
    "  CARS = [0, 1, 2].map(i => carArt(IMG['car_' + i], CAR_L, '#d9dbe6'));\n  MAKE_ART = carArt; rivalsLoad();\n")

# --- your three cars free to switch again (no garage for now): all yours, none pays more than another
rep("const GARAGE = [{ name: 'Red Fox', mult: 1, price: 0 }, { name: 'White Ghost', mult: 1.5, price: 500000 }, { name: 'Silver Wolf', mult: 2.5, price: 5000000 }];",
    "const GARAGE = [{ name: 'Red Fox', mult: 1, price: 0 }, { name: 'White Ghost', mult: 1, price: 500000 }, { name: 'Silver Wolf', mult: 1, price: 5000000 }];   // (no garage for now: all three yours)")
rep("const ECON = { lv: {}, own: [true, false, false],", "const ECON = { lv: {}, own: [true, true, true],")
rep("    ECON.own = GARAGE.map((c, i) => i === 0 || !!(s.own && s.own[i]));\n", "    ECON.own = GARAGE.map(() => true);\n    ECON.rivalN = Math.max(0, Math.floor(+s.rn || 0));\n")
rep("reb: ECON.reb, rate: ECON.rate, earned: Math.floor(ECON.earned), t: Date.now() }",
    "reb: ECON.reb, rate: ECON.rate, earned: Math.floor(ECON.earned), rn: ECON.rivalN, t: Date.now() }")

# --- the stop: at a lot whose racers you can pay (not a shop any more)
rep("  if (LAB.on || CP.state) return;\n  const s = road.pts[car.hint].s;", "  if (LAB.on || CP.state || RACE.state) return;\n  const s = road.pts[car.hint].s;")
rep("    if (!anyAffordable() || COP.cars.some(c => c.pad === pd && c.ambush)) continue;   // (asked again next frame)",
    "    if (!racersAt(pd) || COP.cars.some(c => c.pad === pd && c.ambush)) continue;   // (asked again next frame)")
rep("    if (sp && !sp.car) return sp;\n", "    if (sp && (!sp.car || sp.car === BAY_RES)) return sp;\n")
rep("  else if (anyAffordable() && cpStart()) return true;", "  else if (racersCan(CP.pd) && cpStart()) return true;")
rep("    if (tau >= 1) { cpPose(x, y, th, 0, CP.aEnd, 0); CP.state = 'wait'; CP.t = 0; econSave(); }",
    "    if (tau >= 1) { cpPose(x, y, th, 0, CP.aEnd, 0); CP.state = 'wait'; CP.t = 0; racersMet(); econSave(); }")
rep("function cpStep(dt) {\n  CP.t += dt;\n", "function cpStep(dt) {\n  CP.t += dt;\n  if (CP.state === 'race') return;      // (rolling out to a race: raceUpdate has the car)\n")
# the camera makes room for the racers' cards as it did for the shop
rep("function shopTopFrac() { const H = SH / PX; return Math.min(SHOPL.top, 1 - (SHOPL.tabs + SHOPL.rows0 + UPG.length * SHOPL.rowMin + SHOPL.gap + SHOPL.goH + SHOPL.goB) / H); }",
    "function shopTopFrac() { return clamp(pickLayout().top / (SH / PX), 0.1, 0.6); }   // (the racers' cards now, where the shop was)")

# --- the racers' code, after the checkpoints
RAC = open('/tmp/phys/racers/racers.js').read()
rep("\n// exhaust pops: the throttle snaps shut at speed and the exhaust spits a flame\n", "\n" + RAC + "\n// exhaust pops: the throttle snaps shut at speed and the exhaust spits a flame\n")

# --- a racer's car is a ghost while it drives: no hold from your finger, its own knocks
rep("const userHolding = () => !LAB.on && (pointers.size > 0 || keys.size > 0);", "const userHolding = () => !LAB.on && !LAB.ghost && (pointers.size > 0 || keys.size > 0);")
rep("    const g = LAB.ghost; g.hits++; if (imp > LABW.out) g.big++;\n", "    const g = LAB.ghost; g.hits++; if (imp > LABW.out) g.big++;\n    if (g.racer && imp > 60) raceCrash(RACE.sOp);\n")
rep("  if (imp > 60) scoreCrash();\n", "  if (imp > 60) { scoreCrash(); raceCrash(RACE.sMe); }\n")

# --- while you race: no traffic comes, no police
rep("if (tc.wait <= 0 && !spawnTraffic(tc, sP, T < 4)) tc.wait = 0.4;", "if (tc.wait <= 0 && (RACE.state || !spawnTraffic(tc, sP, T < 4))) tc.wait = 0.4;")
rep("function copSpawn(force) {\n", "function copSpawn(force) {\n  if (RACE.state) return false;\n")
rep("function offence() {\n  if (!COP.chase) {", "function offence() {\n  if (RACE.state) return false;\n  if (!COP.chase) {")

# --- any car drawn: yours, or a racer's (its art, its car, its controls, its lamps: 0 parked, 1 driving)
OLD_DC = src[src.index("function drawCar(k0) {"):src.index("function nextCar() {")]
NEW_DC = '''function drawCar(k0, C, cc, ctl, lamps) {
  const main = !C;
  if (main) { C = CARS[carIdx]; cc = car; ctl = CTL; lamps = 1; }
  const L = CAR_L, Wd = C.w;
  const c = Math.cos(cc.a) * k0, s = Math.sin(cc.a) * k0;
  const at = (x, y) => ctx.setTransform(c, s, -s, c, LCX + (x - LCAMX) * k0, LCY + (y - LCAMY) * k0);
  const sl = CAR_H * SHADOW_K * 0.35;          // night: the shadow sits under the car
  at(cc.x + SUN_X * sl, cc.y + SUN_Y * sl);
  ctx.globalAlpha = 0.5;
  ctx.drawImage(C.sh, -Wd * C.kx / 2, -L * C.ky / 2, Wd * C.kx, L * C.ky);
  ctx.globalAlpha = 1;
  // headlights throwing light down the road, tail lights (brighter on the brakes)
  at(cc.x, cc.y);
  if (lamps > 0) { ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = 0.6 * lamps; ctx.drawImage(BEAM, -58, -L / 2 - 200, 116, 222); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; }
  // tyres under the body: the fronts turn with the real steering, so countersteer shows at the edges
  cc.steerVis = (cc.steerVis || 0) + ((ctl.d || 0) - (cc.steerVis || 0)) * 0.35;
  ctx.fillStyle = '#17161a';
  const tw = 5.2, tl = 11.5, tx = Wd / 2 - 3.4;
  for (const sd of [-1, 1]) {
    ctx.fillRect(sd * tx - tw / 2, PH.lr - tl / 2 - 1, tw, tl);                      // rear
    at(cc.x, cc.y);
    const ox = sd * tx, oy = -PH.lf + 1, cs = Math.cos(cc.steerVis), sn = Math.sin(cc.steerVis);
    ctx.transform(cs, sn, -sn, cs, ox, oy);
    ctx.fillRect(-tw / 2, -tl / 2, tw, tl);
    at(cc.x, cc.y);
  }
  const px = L * k0;
  let mi = 0;
  for (let i = 0; i < C.mips.length; i++) if (C.mips[i].height >= px) mi = i;
  ctx.drawImage(C.dark[mi], -Wd / 2, -L / 2, Wd, L);
  const lit = lampLight(cc.x, cc.y);
  if (lit > 0.02) { ctx.globalAlpha = lit; ctx.drawImage(C.lit[mi], -Wd / 2, -L / 2, Wd, L); ctx.globalAlpha = 1; }
  if (C.wing) drawWingTop(ctx, C.wing, Wd, L, C.paint);       // (a racer's wing)
  ctx.globalCompositeOperation = 'lighter';                   // the lamps themselves, on top of the body
  if (main) for (const p of POPS) {                            // exhaust flame
    if (p.t < 0) continue;
    const k = 1 - p.t / p.life;
    ctx.globalAlpha = k; ctx.drawImage(FLAME, -p.s / 2 + p.o + 4, L / 2 - 2, p.s, p.s * 1.6);
  }
  if (lamps > 0) { ctx.globalAlpha = 0.8 * Math.min(1, lamps * 1.4); ctx.drawImage(GLOW, -Wd / 2 + 1, -L / 2 - 3, 11, 11); ctx.drawImage(GLOW, Wd / 2 - 12, -L / 2 - 3, 11, 11); }
  ctx.globalAlpha = (ctl.brake > 0.05 || ctl.spin < -20 ? 1 : 0.6) * (lamps > 0 ? 1 : 0.3);
  ctx.drawImage(TAIL, -Wd / 2, L / 2 - 9, 13, 13); ctx.drawImage(TAIL, Wd / 2 - 13, L / 2 - 9, 13, 13);
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
}
'''
src = src.replace(OLD_DC, NEW_DC)

# --- drawing: the lines across the road, the racers' cars, the race corner and its banners, the cards (not the shop)
rep("  else {\n    drawTraffic(k0);\n    drawCops(k0);\n", "  else {\n    drawRaceLines(k0);\n    drawTraffic(k0);\n    drawCops(k0);\n    drawRacers(k0);\n")
rep("if (LAB.on) drawLabHud(); else { drawScore(); drawPoliceHud(); if (LAB.newsT > 0) drawNews(); else if (CP.bannerT > 0) drawCpBanner(); else if (DIRT.toastT > 0) drawDirtToast(); if (CP.open > 0) drawShop(); if (ECON.away) drawAway(); }\n  shopSync(); P_('overlay');",
    "if (LAB.on) drawLabHud(); else { drawScore(); drawPoliceHud(); if (RACE.state) drawRaceCorner(); if (RACE.bnr) drawRaceBanner(); else if (LAB.newsT > 0) drawNews(); else if (CP.bannerT > 0) drawCpBanner(); else if (DIRT.toastT > 0) drawDirtToast(); if (CP.open > 0) drawPick(); if (ECON.away) drawAway(); }\n  pickSync(); P_('overlay');")
# the cash moves left out of the race corner's way too (on a narrow screen), as it does for the police's
rep("  const tcx = COP.stars > 0 ? cx + (Math.max(bw * u / 2 + 8 * u, Math.min(cx, policeLeft() - 8 * u - bw * u / 2)) - cx) * COP.showT : cx, tx0 = tcx - bw * u / 2;",
    "  const cornerA = RACE.state ? RACE.aIn : COP.stars > 0 ? COP.showT : 0;\n  const tcx = cornerA > 0 ? cx + (Math.max(bw * u / 2 + 8 * u, Math.min(cx, policeLeft() - 8 * u - bw * u / 2)) - cx) * cornerA : cx, tx0 = tcx - bw * u / 2;")

# --- the frame: the race after your car has moved
rep("  if (TRAF.cars.length + COP.cars.length > 1) collideCars();   // (again: you may have knocked one into another)\n  cpUpdateUI(dt); econTick(dt, !parked);",
    "  if (TRAF.cars.length + COP.cars.length > 1) collideCars();   // (again: you may have knocked one into another)\n  raceUpdate(dt);\n  cpUpdateUI(dt); econTick(dt, !parked);")
# the lab can't start in the middle of a race without ending it (your bet back)
rep("  LAB.on = true; cpReset(); applyTune();", "  raceAbort(); LAB.on = true; cpReset(); applyTune();")

# --- keys: ← → look through the racers
rep("  if (e.code === 'KeyF' && LAB.on) { labSpeed(); return; } keys.add(e.code);",
    "  if (e.code === 'KeyF' && LAB.on) { labSpeed(); return; }\n  if (CP.state === 'wait' && (e.code === 'ArrowLeft' || e.code === 'ArrowRight')) { pickStep(e.code === 'ArrowLeft' ? -1 : 1); return; }\n  keys.add(e.code);")

# --- test hooks
rep("    CP, ECON, UPG, GARAGE, TUNE, cpGo, buyUpg, carTap, rebirthTap, econSave, econLoad, awayFrom, applyTune, shopLayout, get carIdx() { return carIdx; }",
    "    CP, ECON, UPG, GARAGE, TUNE, cpGo, buyUpg, carTap, rebirthTap, econSave, econLoad, awayFrom, applyTune, shopLayout, get carIdx() { return carIdx; },\n    RACE, RACEK, RIVALS, raceStart, raceAbort, pickStep, racersAt, pickLayout, rivalSheet, rivalArt, get rivalsIn() { return RIV_IMG.filter(o => o && o.t && o.q).length; }")
open(P, 'w').write(src)
print('patched', len(src))
