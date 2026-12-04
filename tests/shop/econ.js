// ================================================================ the checkpoints (the parking lots): when you can afford
// something, the car slides sideways into a free bay there and waits while you spend; Go and it pulls out and drifts
// on. The drift points are the cash (¥): the multipliers go on as the points are earned, so the figure in the middle is
// what lands in the total. Six tune upgrades, three cars, rebirth. Saved on this device at every checkpoint and every
// purchase, every few seconds, and when the page is put away; the night shift pays a share of your usual rate for the
// time you were away.
const UPG = [                    // seal, name, top level (0: none), price of the first level, × per level after it
  { id: 'eng', kan: '力', name: 'Engine', max: 10, p0: 6000, g: 1.75 },
  { id: 'grip', kan: '足', name: 'Tyres', max: 8, p0: 9000, g: 1.8 },
  { id: 'style', kan: '華', name: 'Style', max: 0, p0: 4000, g: 1.38 },
  { id: 'combo', kan: '連', name: 'Combo', max: 10, p0: 20000, g: 1.9 },
  { id: 'shadow', kan: '影', name: 'Shadow', max: 8, p0: 12000, g: 1.8 },
  { id: 'night', kan: '夜', name: 'Night shift', max: 10, p0: 15000, g: 1.75 },
];
const UPG_WHAT = { eng: 'Power', grip: 'Grip', style: 'Points', combo: 'Max combo', shadow: 'Escape', night: 'Pays' };
const GARAGE = [{ name: 'Red Fox', mult: 1, price: 0 }, { name: 'White Ghost', mult: 1.5, price: 750000 }, { name: 'Silver Wolf', mult: 2.5, price: 10000000 }];
const ECON = { lv: {}, own: [true, false, false], reb: 0, rate: 0, earned: 0, saveT: 0, rAcc: 0, rT: 0, away: null, hideAt: 0, armT: 0, buyT: {}, rebT: -9 };
for (const q of UPG) ECON.lv[q.id] = 0;
const TUNE = { grip: 1, top: 1 }, PH_POWER = PH.power;
const upgLv = id => ECON.lv[id] || 0;
const upgMaxed = q => q.max > 0 && upgLv(q.id) >= q.max;
const upgPrice = q => Math.round(q.p0 * Math.pow(q.g, upgLv(q.id)) / 100) * 100;
const rebMult = () => 1 + ECON.reb;
const cashMult = () => (1 + 0.25 * upgLv('style')) * GARAGE[carIdx].mult * rebMult();
const comboCap = () => 9 + upgLv('combo');
const rebNeed = () => 5e6 * Math.pow(5, ECON.reb);
const awayShare = () => 0.1 + 0.04 * upgLv('night'), awayCapH = () => 2 + upgLv('night');
// money: in full up to a million, then three figures and a letter (never more than you have: rounded down)
function fmtMoney(v) {
  v = Math.floor(Math.max(0, v));
  if (v < 1e6) return '¥' + fmtN(v);
  const U = ['M', 'B', 'T', 'Qa', 'Qi', 'Sx', 'Sp', 'Oc'];
  let k = 0, x = v / 1e6;
  while (x >= 1000 && k < U.length - 1) { x /= 1000; k++; }
  return '¥' + (x >= 100 ? Math.floor(x) : x >= 10 ? Math.floor(x * 10) / 10 : Math.floor(x * 100) / 100) + U[k];
}
const fmtPts = v => v < 1e7 ? fmtN(v) : fmtMoney(v).slice(1);
function upgSays(q, L) {             // what level L of it gives, in a word or two
  const n = x => String(Math.round(x * 100) / 100);
  switch (q.id) {
    case 'eng': return '+' + 10 * L + '%';
    case 'grip': return '+' + n(2.5 * L) + '%';
    case 'style': return '×' + n(1 + 0.25 * L);
    case 'combo': return 'x' + (9 + L);
    case 'shadow': return '+' + 15 * L + '%';
    default: return Math.round(100 * (0.1 + 0.04 * L)) + '% for ' + (2 + L) + ' h';
  }
}
function upgLine(q) {                // its line in the shop: what it gives now, and after the next level
  const L = upgLv(q.id), w = UPG_WHAT[q.id] + ' ';
  return upgMaxed(q) ? w + upgSays(q, L) : w + upgSays(q, L) + ' → ' + upgSays(q, L + 1);
}
// ---- buying
function canBuy(q) { return !upgMaxed(q) && SCORE.total >= upgPrice(q); }
function buyUpg(q) {
  if (!canBuy(q)) return false;
  SCORE.total -= upgPrice(q); ECON.lv[q.id]++; ECON.buyT[q.id] = T;
  applyTune(); econSave(); return true;
}
const carCanBuy = i => !ECON.own[i] && SCORE.total >= GARAGE[i].price;
function carTap(i) {                 // buy it (if it isn't yours yet) and drive it
  if (!ECON.own[i]) { if (!carCanBuy(i)) return false; SCORE.total -= GARAGE[i].price; ECON.own[i] = true; }
  if (carIdx !== i) setCar(i);
  ECON.buyT['car' + i] = T; econSave(); return true;
}
function setCar(i) {
  carIdx = i;
  try { localStorage.setItem('canyonDriftCar', String(carIdx)); } catch (e) {}
  for (let k = 0; k < 6; k++) emitSmoke(car.x + (rand() - 0.5) * 40, car.y + (rand() - 0.5) * 40, 0.4);
}
function rebirthTap() {              // the first tap arms it (it resets the tune), the second within 3 s does it
  if (SCORE.total < rebNeed()) return false;
  if (!(ECON.armT > 0)) { ECON.armT = 3; return true; }
  ECON.armT = 0; ECON.reb++; SCORE.total = 0;
  for (const q of UPG) ECON.lv[q.id] = 0;
  ECON.rebT = T; applyTune(); econSave(); return true;
}
const anyAffordable = () => UPG.some(canBuy) || GARAGE.some((c, i) => carCanBuy(i)) || SCORE.total >= rebNeed();
function applyTune() {               // the tune on the car (the lab trains on the stock one)
  const on = !LAB.on;
  PH.power = PH_POWER * (on ? 1 + 0.1 * upgLv('eng') : 1);
  TUNE.top = on ? 1 + 0.03 * upgLv('eng') : 1;
  TUNE.grip = on ? 1 + 0.025 * upgLv('grip') : 1;
}
// ---- the usual rate (cash a second while driving, smoothed), saving, and the night shift's pay
function econEarn(v) { ECON.rAcc += v; ECON.earned += v; }
function econTick(dt, driving) {
  if (driving) {
    ECON.rT += dt;
    if (ECON.rT >= 20) { const r = ECON.rAcc / ECON.rT; ECON.rate = ECON.rate > 0 ? ECON.rate * 0.75 + r * 0.25 : r; ECON.rAcc = 0; ECON.rT = 0; }
  }
  if (ECON.armT > 0) ECON.armT -= dt;
  const w = ECON.away;
  if (w) { w.t += dt; if (w.out && (w.out += dt) > 0.35) ECON.away = null; }
  if ((ECON.saveT += dt) > 5) econSave();
}
const SAVE_KEY = 'canyonDriftSave';
function econSave() {
  ECON.saveT = 0;
  try { localStorage.setItem(SAVE_KEY, JSON.stringify({ v: 1, cash: Math.floor(SCORE.total), lv: ECON.lv, own: ECON.own, car: carIdx, reb: ECON.reb, rate: ECON.rate, earned: Math.floor(ECON.earned), t: Date.now() })); } catch (e) {}
}
function econLoad() {
  let s = null;
  try { s = JSON.parse(localStorage.getItem(SAVE_KEY) || 'null'); } catch (e) {}
  if (s && s.v === 1) {
    SCORE.total = SCORE.odo = Math.max(0, Math.floor(+s.cash || 0));
    for (const q of UPG) ECON.lv[q.id] = clamp(Math.floor(+(s.lv && s.lv[q.id]) || 0), 0, q.max || 1e4);
    ECON.own = GARAGE.map((c, i) => i === 0 || !!(s.own && s.own[i]));
    ECON.reb = Math.max(0, Math.floor(+s.reb || 0)); ECON.rate = Math.max(0, +s.rate || 0); ECON.earned = Math.max(0, +s.earned || 0);
    if (s.car >= 0 && s.car < GARAGE.length) carIdx = s.car | 0;
    awayFrom(+s.t || 0);
  }
  if (!ECON.own[carIdx]) carIdx = 0;
  applyTune();
}
// back after a while (the page closed, or put away for over a minute): the night shift's pay, waiting to be collected
function awayFrom(t0) {
  const sec = t0 > 0 ? (Date.now() - t0) / 1000 : 0;
  if (sec < 60 || !(ECON.rate > 0)) return;
  const paid = Math.min(sec, awayCapH() * 3600), amt = Math.floor(ECON.rate * awayShare() * paid);
  if (amt >= 1) ECON.away = { amt, sec, capped: sec > paid, t: 0, out: 0 };
}
function awayCollect() {
  const w = ECON.away;
  if (!w || w.out) return;
  SCORE.total += w.amt; ECON.earned += w.amt; SCORE.fly = { v: w.amt, t: 0 }; w.out = 1e-6; econSave();
}
const fmtDur = s => s < 3600 ? Math.max(1, Math.round(s / 60)) + ' min' : s < 86400 ? Math.floor(s / 3600) + ' h ' + Math.floor(s % 3600 / 60) + ' min' : Math.floor(s / 86400) + (s < 172800 ? ' day' : ' days');

// ---- the stop: picked when the lot comes up (a free bay, nothing after you, something to buy), the car eased down to
// the speed it slides in at, then a slide scripted along a curve from where it is to the bay: it turns in nose first,
// the tail swings round and it comes to rest sideways into the bay, straight, facing up the road. Go: a moment of
// wheelspin, then it pulls out along another curve and the driver has it again.
const CP = { state: '', pd: null, sp: null, t: 0, D: 0, v0: 0, path: null, len: null, a0: 0, aEnd: 0, side: 1, psi: 0, smk: 0, open: 0, cam: 0, bannerT: 0, tab: 0 };
const CPK = { look: 1300, late: 420, trig: 260, vIn: 210, dec: 300, swing: 0.6, out: 200, vOut: 190, spinT: 0.5, acc: 300 };
function bez(P, t) {                 // the point at t on a cubic (8 numbers), and the way it heads there
  const m = 1 - t, a = m * m * m, b = 3 * m * m * t, c = 3 * m * t * t, d = t * t * t;
  const dx = 3 * (m * m * (P[2] - P[0]) + 2 * m * t * (P[4] - P[2]) + t * t * (P[6] - P[4])), dy = 3 * (m * m * (P[3] - P[1]) + 2 * m * t * (P[5] - P[3]) + t * t * (P[7] - P[5]));
  return [a * P[0] + b * P[2] + c * P[4] + d * P[6], a * P[1] + b * P[3] + c * P[5] + d * P[7], Math.atan2(dx, -dy)];
}
function bezLen(P) {                 // its length at 64 steps along it
  const L = [0]; let s = 0, q = bez(P, 0);
  for (let i = 1; i <= 64; i++) { const r = bez(P, i / 64); s += Math.hypot(r[0] - q[0], r[1] - q[1]); L.push(s); q = r; }
  return { L, total: s };
}
function bezAtLen(P, tab, f) {       // the point f of the way along it (by length)
  const want = clamp(f, 0, 1) * tab.total, L = tab.L;
  let i = 1; while (i < 64 && L[i] < want) i++;
  return bez(P, clamp((i - 1 + (want - L[i - 1]) / Math.max(1e-6, L[i] - L[i - 1])) / 64, 0, 1));
}
// a lot coming up: stop at it?
function cpWatch() {
  if (LAB.on || CP.state) return;
  const s = road.pts[car.hint].s;
  if (CP.pd) { if (COP.chase || s > CP.pd.s + CP.sp.u) cpDrop(); return; }
  for (const pd of road.pads) {
    if (pd.cpDone) continue;
    const d = pd.s - s;
    if (d > CPK.look) break;
    if (d < CPK.late) { pd.cpDone = true; continue; }   // too near to stop well now: drive through
    if (COP.chase || !anyAffordable() || COP.cars.some(c => c.pad === pd)) continue;   // (asked again next frame)
    const sp = cpBay(pd);
    if (!sp) continue;
    pd.cpDone = true; pd.aiDone = true; CP.pd = pd; CP.sp = sp; sp.car = CP;
    if (AI.pad === pd) endDonut();
    break;
  }
}
function cpBay(pd) {                 // a free bay: the far one on the side the car is on, the far one across, a near one
  const S = padSpots(pd), side = roadInfo(car.x, car.y, car.hint).lat >= 0 ? 1 : -1;
  for (const [u, sd] of [[SPOT_U[1], side], [SPOT_U[1], -side], [SPOT_U[0], side], [SPOT_U[0], -side]]) {
    const sp = S.find(q => q.u === u && q.side === sd);
    if (sp && !sp.car) return sp;
  }
  return null;
}
// on the way in (after the driver has picked its speed): ease down to the slide-in speed by where the slide starts,
// and start it there (true: started)
function cpApproach() {
  if (!CP.pd || CP.state) return false;
  const pd = CP.pd, d = CP.sp.u - CPK.trig - ((car.x - pd.x) * pd.tx + (car.y - pd.y) * pd.ty);
  TGT.v = Math.min(TGT.v, Math.sqrt(CPK.vIn * CPK.vIn + 2 * CPK.dec * Math.max(0, d)));
  if (d > 0) return false;
  if (cpStart()) return true;
  cpDrop(); return false;
}
function cpStart() {
  const pd = CP.pd, sp = CP.sp, v0 = car.speed, aEnd = Math.atan2(pd.tx, -pd.ty);
  if (COP.chase || v0 < 60 || Math.abs(wrapAngle(Math.atan2(car.vx, -car.vy) - aEnd)) > 1.1) return false;   // (spun, or crawling)
  for (const tc of TRAF.cars) if (tc.live && tc.v > 5 && Math.abs(tc.s - (pd.s + sp.u)) < 330) return false;   // a car driving through: not now
  const bv = spotLat(pd, sp), bx = pd.x + pd.tx * sp.u + pd.nx * bv, by = pd.y + pd.ty * sp.u + pd.ny * bv;
  const L = Math.hypot(bx - car.x, by - car.y), vx = car.vx / v0, vy = car.vy / v0;
  CP.path = [car.x, car.y, car.x + vx * L * 0.45, car.y + vy * L * 0.45, bx - pd.nx * sp.side * L * 0.32, by - pd.ny * sp.side * L * 0.32, bx, by];
  CP.len = bezLen(CP.path); CP.v0 = Math.min(v0, 260); CP.D = 1.6 * CP.len.total / CP.v0;
  Object.assign(CP, { state: 'park', t: 0, a0: car.a, aEnd, side: sp.side, psi: car.a, bannerT: 2.8, tab: 0 });
  car.hold = false; car.orbit = null; AI.pad = null;
  return true;
}
function cpStep(dt) {
  CP.t += dt;
  if (CP.state === 'park') {
    // speed falls off as it slides (v0 (1 - τ)^0.6: most of the way in the first half, then it settles in)
    const tau = Math.min(1, CP.t / CP.D), sig = 1 - Math.pow(1 - tau, 1.6), v = CP.v0 * Math.pow(1 - tau, 0.6);
    const [x, y, th] = bezAtLen(CP.path, CP.len, sig);
    const turnIn = smooth(clamp(sig / 0.3, 0, 1)), swing = Math.pow(Math.sin(Math.PI * Math.pow(sig, 1.4)), 2);
    cpPose(x, y, th, v, CP.aEnd + wrapAngle(CP.a0 - CP.aEnd) * (1 - turnIn) + CP.side * CPK.swing * swing, dt);
    if (tau >= 1) { cpPose(x, y, th, 0, CP.aEnd, 0); CP.state = 'wait'; CP.t = 0; econSave(); }
  } else if (CP.state === 'wait') {
    car.vx = car.vy = 0; car.speed = 0; car.w = 0; car.slip = 0; car.rearSlide = car.frontSlide = 0;
  } else if (CP.state === 'leave') {
    if (CP.t < CPK.spinT) { cpBurn(dt); return; }      // wheelspin first
    const tt = CP.t - CPK.spinT, tA = CPK.vOut / CPK.acc, v = Math.min(CPK.vOut, CPK.acc * tt);
    const d = tt < tA ? 0.5 * CPK.acc * tt * tt : 0.5 * CPK.vOut * tA + CPK.vOut * (tt - tA), f = Math.min(1, d / CP.len.total);
    const [x, y, th] = bezAtLen(CP.path, CP.len, f);
    cpPose(x, y, th, v, th, dt);
    car.rearSlide = Math.max(car.rearSlide, 300 * Math.max(0, 1 - tt / 0.6));   // still spinning up as it goes
    if (f >= 1) cpHandBack(v, th);
  }
}
function cpPose(x, y, th, v, psi, dt) {
  const w = dt > 0 ? wrapAngle(psi - CP.psi) / dt : 0; CP.psi = psi;
  car.x = x; car.y = y; car.a = psi; car.w = w; car.vx = Math.sin(th) * v; car.vy = -Math.cos(th) * v;
  car.speed = v; car.slip = v > 3 ? wrapAngle(psi - th) : 0;
  const vl = car.vx * Math.cos(psi) + car.vy * Math.sin(psi);      // sideways, at the rear axle and the front
  car.rearSlide = Math.abs(vl - w * PH.lr); car.frontSlide = Math.abs(vl + w * PH.lf) * 0.6;
  car.hint = roadInfo(car.x, car.y, car.hint).i;
}
function cpBurn(dt) {                // standing still, the rears spinning: smoke blown out behind
  car.vx = car.vy = 0; car.speed = 0; car.w = 0; car.slip = 0;
  const W = wheels(), bx = -Math.sin(car.a) * 70, by = Math.cos(car.a) * 70;
  CP.smk += dt * 34;
  while (CP.smk >= 1) { CP.smk -= 1; const k = rand() < 0.5 ? 0 : 2; emitSmoke(W[k] + (rand() - 0.5) * 6, W[k + 1] + (rand() - 0.5) * 6, 0.75, bx, by); }
}
function cpGo() {
  if (CP.state !== 'wait') return;
  const pd = CP.pd, sp = CP.sp, eu = sp.u + CPK.out;
  const ex = pd.x + pd.tx * eu + pd.nx * sp.side * 22, ey = pd.y + pd.ty * eu + pd.ny * sp.side * 22;
  CP.path = [car.x, car.y, car.x + pd.tx * 80, car.y + pd.ty * 80, ex - pd.tx * 100, ey - pd.ty * 100, ex, ey];
  CP.len = bezLen(CP.path); CP.state = 'leave'; CP.t = 0; CP.smk = 0; ECON.armT = 0;
  econSave();
}
function cpHandBack(v, th) {         // back to the driver (or to you, if you're holding)
  Object.assign(car, { vx: Math.sin(th) * v, vy: -Math.cos(th) * v, a: th, w: 0, speed: v, slip: 0, prevW: null, prevF: null, orbit: null, cruiseMul: 1, driftT: 0 });
  Object.assign(AI, { latOff: roadInfo(car.x, car.y, car.hint).lat, latT: 0, pad: null, exitT: 0, postT: 0 });
  cpDrop();
  if (userHolding()) setHold(true);
}
function cpDrop() { if (CP.sp && CP.sp.car === CP) CP.sp.car = null; CP.pd = null; CP.sp = null; CP.state = ''; CP.path = null; }
function cpReset() { cpDrop(); CP.open = 0; CP.cam = 0; CP.bannerT = 0; }
function cpUpdateUI(dt) {            // the shop sliding up and away, the camera making room for it, the banner
  const want = CP.state === 'wait';
  CP.open = clamp(CP.open + dt * (want ? 2.6 : -3.5), 0, 1);
  CP.cam = clamp(CP.cam + dt * (want || (CP.state === 'park' && CP.t > CP.D * 0.6) ? 1.3 : -1.6), 0, 1);
  if (CP.bannerT > 0) CP.bannerT -= dt;
}
