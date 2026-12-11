// ================================================================ the racers. Up to three wait in every parking lot you
// come to, each in a car of their own (a stock body with their paint, their rims and their wing). When you can pay one
// of their bets, your car slides into the free bay and their cards come up: the car seen from its front corner, the
// driver, the car, four stats and the bet; ‹ › (a swipe, the arrow keys) to look through them. Race: both cars roll out
// to a line painted across the road just past the lot, 3, 2, 1, go, and race the next five floors (stretches of road,
// a line painted across the end of each, about a bend apiece). Whoever drifts more points on a floor takes it, first to
// three. Win and you get your bet back and theirs; lose and they keep yours. They come in order (low class first, three
// to a lot, the same three until you stop and meet them) and the order is saved. Every car and driver here is made up.
// pow, grip, top, skill: 1 to 10 (skill: how good a driver); wing: 0 none, 1 ducktail, 2 small, 3 GT, 4 swan neck,
// 5 two-tier, 6 time attack; at: the rear deck in the 3/4 picture (a share of its width and height), where a wing stands
const RIVALS = [
  { name: 'Ren Asagiri', car: 'Kaze R', kan: '風', cls: 0, paint: '#c8202a', rim: '#d7dbe2', wing: 2, pow: 3, grip: 3, top: 3, skill: 3, bet: 5000, at: [0.942, 0.251] },
  { name: 'Shun Takamine', car: 'Hagane', kan: '鋼', cls: 0, paint: '#efeee9', rim: '#2a2c31', wing: 1, pow: 3, grip: 4, top: 3, skill: 3, bet: 8000, at: [0.942, 0.231] },
  { name: 'Daigo Kuroiwa', car: 'Tetsu GT', kan: '鬼', cls: 0, paint: '#3a3f49', rim: '#e0b330', wing: 3, pow: 5, grip: 4, top: 5, skill: 3, bet: 12000, at: [0.942, 0.135] },
  { name: 'Mio Sakuraba', car: 'Kogarashi', kan: '桜', cls: 0, paint: '#ff8fb8', rim: '#f4f4f4', wing: 0, pow: 3, grip: 5, top: 3, skill: 4, bet: 18000, at: [0.942, 0.124] },
  { name: 'Kenta Oboro', car: 'Ryuen', kan: '龍', cls: 0, paint: '#f2c200', rim: '#1d1f24', wing: 4, pow: 5, grip: 4, top: 5, skill: 4, bet: 25000, at: [0.942, 0.163] },
  { name: 'Yuki Hanabusa', car: 'Shiraha', kan: '雪', cls: 0, paint: '#7fd3ff', rim: '#ffffff', wing: 2, pow: 4, grip: 5, top: 4, skill: 5, bet: 35000, at: [0.942, 0.174] },
  { name: 'Tora Minase', car: 'Kamaitachi', kan: '虎', cls: 0, paint: '#ff7a18', rim: '#202226', wing: 3, pow: 5, grip: 5, top: 5, skill: 5, bet: 50000, at: [0.942, 0.167] },
  { name: 'Aoi Tsukishiro', car: 'Yozora', kan: '月', cls: 0, paint: '#2a3a8c', rim: '#c9cdd6', wing: 1, pow: 5, grip: 6, top: 5, skill: 6, bet: 70000, at: [0.942, 0.165] },
  { name: 'Rei Kagami', car: 'Shinden', kan: '雷', cls: 1, paint: '#e9e7e1', rim: '#c62828', wing: 1, pow: 6, grip: 5, top: 6, skill: 5, bet: 100000, at: [0.942, 0.139] },
  { name: 'Haru Isurugi', car: 'Akatsuki', kan: '紅', cls: 1, paint: '#b3121f', rim: '#1c1d21', wing: 4, pow: 6, grip: 6, top: 6, skill: 6, bet: 140000, at: [0.94, 0.141] },
  { name: 'Goro Tenma', car: 'Raijin', kan: '嵐', cls: 1, paint: '#4a5260', rim: '#ff9f1a', wing: 0, pow: 7, grip: 5, top: 7, skill: 6, bet: 200000, at: [0.942, 0.126] },
  { name: 'Saki Hoshino', car: 'Kiriha', kan: '星', cls: 1, paint: '#9b5cff', rim: '#f2f2f2', wing: 6, pow: 6, grip: 7, top: 6, skill: 6, bet: 280000, at: [0.942, 0.153] },
  { name: 'Jin Kuroba', car: 'Oborozuki', kan: '狼', cls: 1, paint: '#25282f', rim: '#3fd0ff', wing: 3, pow: 7, grip: 6, top: 7, skill: 6, bet: 400000, at: [0.942, 0.165] },
  { name: 'Nao Shirogane', car: 'Tenrai', kan: '光', cls: 1, paint: '#c5cad3', rim: '#14161a', wing: 2, pow: 7, grip: 6, top: 7, skill: 7, bet: 560000, at: [0.942, 0.145] },
  { name: 'Ken Amagiri', car: 'Hisui', kan: '霧', cls: 1, paint: '#1e8f6a', rim: '#d9b24a', wing: 0, pow: 7, grip: 7, top: 7, skill: 7, bet: 800000, at: [0.942, 0.143] },
  { name: 'Riku Hayasaka', car: 'Gekko', kan: '鷹', cls: 1, paint: '#e04a10', rim: '#111216', wing: 5, pow: 7, grip: 7, top: 7, skill: 7, bet: 1100000, at: [0.942, 0.167] },
  { name: 'Kyo Ashura', car: 'Hien', kan: '炎', cls: 2, paint: '#ff3b1f', rim: '#1a1b1f', wing: 5, pow: 8, grip: 8, top: 8, skill: 8, bet: 1600000, at: [0.942, 0.105] },
  { name: 'Sora Ikaruga', car: 'Kurenai', kan: '鳳', cls: 2, paint: '#6a24a6', rim: '#e8c45a', wing: 0, pow: 9, grip: 7, top: 9, skill: 7, bet: 2200000, at: [0.942, 0.178] },
  { name: 'Mikoto Raikou', car: 'Tenkuu', kan: '刃', cls: 2, paint: '#0f6fff', rim: '#f5f5f5', wing: 6, pow: 8, grip: 8, top: 8, skill: 8, bet: 3000000, at: [0.942, 0.103] },
  { name: 'Ryo Hiiragi', car: 'Homura', kan: '剣', cls: 2, paint: '#ff6a00', rim: '#1b1c20', wing: 3, pow: 9, grip: 8, top: 9, skill: 8, bet: 4200000, at: [0.942, 0.119] },
  { name: 'Akira Kaminari', car: 'Fujin', kan: '蒼', cls: 2, paint: '#163a66', rim: '#ff3d3d', wing: 4, pow: 9, grip: 9, top: 9, skill: 8, bet: 6000000, at: [0.942, 0.118] },
  { name: 'Kaguya Tsukimi', car: 'Mikazuki', kan: '雲', cls: 2, paint: '#f4efe4', rim: '#b89a5a', wing: 0, pow: 9, grip: 9, top: 10, skill: 9, bet: 8500000, at: [0.942, 0.132] },
  { name: 'Taiga Onikiri', car: 'Senkou', kan: '闇', cls: 2, paint: '#2b2f38', rim: '#7dff3a', wing: 5, pow: 10, grip: 9, top: 9, skill: 9, bet: 12000000, at: [0.942, 0.094] },
  { name: 'Hayate Kirishima', car: 'Ryusei', kan: '天', cls: 2, paint: '#d8dde6', rim: '#2a6bff', wing: 6, pow: 10, grip: 10, top: 10, skill: 10, bet: 18000000, at: [0.942, 0.113] },
];
const RCLS = ['Low class', 'Mid class', 'High class'];
const RSTATS = [['Power', 'pow'], ['Grip', 'grip'], ['Top speed', 'top'], ['Driver', 'skill']];
const BAY_RES = { res: true };          // (a bay kept free for your car: nobody else parks there)
// floors: fMin..fMax long, ending on a straight-ish bit (k under kFlat) after a bend (k over kBend); wait: how long the
// one behind has to reach a floor's line once the other is over it; line: the start line past the end of the lot;
// lat: each car's lane off the middle; roll: how fast they roll out to it
const RACEK = { floors: 5, wins: 3, fMin: 1150, fMax: 2300, kBend: 0.0012, kFlat: 0.0006, wait: 8, line: 70, lat: 24, roll: 125, cnt: 3, bye: 22 };
const RACE = { state: '', t: 0, pd: null, e: null, i: -1, bet: 0, opp: null, sMe: null, sOp: null, s0: 0, ends: null, done: 0, wins: [0, 0], res: [], bnr: null,
  cross: [[], []], pick: 0, pMe: null, pOp: null, dMe: 0, dOp: 0, memMe: { psi: 0 }, aIn: 0 };
ECON.rivalN = 0;                        // the next racer you'll meet (in RIVALS' order, round and round)

// ---- their cars: the stock pictures (green paint, blue rims) as they load, then painted for each racer
const RIV_IMG = [], RIV_ART = [];
function rivalsLoad() {
  for (let i = 0; i < RIVALS.length; i++) {
    const o = RIV_IMG[i] = { t: null, q: null };
    for (const k of ['t', 'q']) {
      const im = new Image();
      im.onload = () => { o[k] = im; };
      im.src = 'assets/rivals/r' + String(i + 1).padStart(2, '0') + '_' + k + '.webp';
    }
  }
}
// the paint and the rims put on: the stock green (hue 140) and blue (hue 226) recoloured, their shading kept (the
// shadows darker, the highlights lighter, the paler shine toward white)
function recolor(img, paint, rim) {
  const c = mk(img.width, img.height), g = c.getContext('2d');
  g.drawImage(img, 0, 0);
  const D = g.getImageData(0, 0, c.width, c.height), p = D.data, P = hexRGB(paint), Q = hexRGB(rim);
  const band = (h, h0, w) => { let d = Math.abs(h - h0) % 360; if (d > 180) d = 360 - d; return clamp(1 - (d - w) / 18, 0, 1); };
  for (let i = 0; i < p.length; i += 4) {
    if (!p[i + 3]) continue;
    const r = p[i] / 255, gr = p[i + 1] / 255, b = p[i + 2] / 255, mx = Math.max(r, gr, b), mn = Math.min(r, gr, b), d = mx - mn;
    if (d < 0.04) continue;                                         // greys: the glass, the tyres, the outline
    const S = d / mx, V = mx, H = (mx === r ? ((gr - b) / d + 6) % 6 : mx === gr ? (b - r) / d + 2 : (r - gr) / d + 4) * 60;
    const fade = clamp((V - 0.08) / 0.1, 0, 1);
    const mP = band(H, 140, 32) * clamp((S - 0.18) / 0.17, 0, 1) * fade, mR = band(H, 226, 22) * clamp((S - 0.45) / 0.15, 0, 1) * fade;
    if (mP <= 0 && mR <= 0) continue;
    const m = mP >= mR ? mP : mR, T = mP >= mR ? P : Q, sh = V / (mP >= mR ? 0.753 : 1);
    const wh = clamp((1 - S) * 1.1, 0, 1) * clamp((V - 0.45) / 0.25, 0, 1) * 0.85, lift = Math.max(0, sh - 1) * 0.5 * 255;
    for (let k = 0; k < 3; k++) {
      let v = T[k] * Math.min(sh, 1) + lift; v += (255 - v) * wh;
      p[i + k] = p[i + k] + (clamp(v, 0, 255) - p[i + k]) * m;
    }
  }
  g.putImageData(D, 0, 0);
  return c;
}
function rivalArt(i) {                  // (null until its pictures are in)
  if (RIV_ART[i]) return RIV_ART[i];
  const im = RIV_IMG[i], R = RIVALS[i];
  if (!im || !im.t || !im.q || !MAKE_ART) return null;
  const A = MAKE_ART(recolor(im.t, R.paint, R.rim), CAR_L);
  A.wing = R.wing; A.paint = R.paint; A.q = recolor(im.q, R.paint, R.rim);
  return RIV_ART[i] = A;
}
// a wing seen from above, on the car's own frame (its tail at +L/2): carbon, a hairline round it
function drawWingTop(G, type, Wd, L, paint) {
  const dark = '#18191d';
  G.lineWidth = 0.7; G.strokeStyle = '#060607';
  const bar = (y, w, d, col) => { G.fillStyle = col; G.fillRect(-w / 2, y - d / 2, w, d); G.strokeRect(-w / 2, y - d / 2, w, d); };
  const plates = (y, w, d) => { G.fillStyle = dark; for (const sd of [-1, 1]) { G.fillRect(sd * w / 2 - 1.1, y - d / 2, 2.2, d); G.strokeRect(sd * w / 2 - 1.1, y - d / 2, 2.2, d); } };
  if (type === 1) bar(L / 2 - 4, Wd * 0.78, 2.4, mixC(paint, '#000000', 0.55));   // ducktail: the boot lid kicked up
  else if (type === 2) bar(L / 2 - 5, Wd * 0.8, 3, dark);                            // a small wing low on the boot
  else if (type === 3) { bar(L / 2 - 3, Wd * 0.98, 4.6, dark); plates(L / 2 - 3, Wd * 0.98, 7); }
  else if (type === 4) { bar(L / 2 - 2, Wd * 1.0, 5.2, dark); plates(L / 2 - 2, Wd * 1.0, 8); G.fillStyle = '#2a2c31'; G.fillRect(-Wd * 0.22, L / 2 - 2.5, 1.6, 3); G.fillRect(Wd * 0.22 - 1.6, L / 2 - 2.5, 1.6, 3); }
  else if (type === 5) { bar(L / 2 - 4.2, Wd * 1.02, 3.6, dark); bar(L / 2 - 0.2, Wd * 1.02, 2.6, dark); plates(L / 2 - 2.2, Wd * 1.02, 9); }
  else if (type === 6) { bar(L / 2 - 1, Wd * 1.1, 6.6, dark); plates(L / 2 - 1, Wd * 1.1, 11); }
}
// a wing in the 3/4 picture: drawn before the car, so the body hides all of it but what stands up over the deck and the
// roof (as you'd see a wing from the front corner). Box x, y, w, h (canvas px); at: the rear deck
const WING34 = { 2: [0.07, 0.014], 3: [0.15, 0.02], 4: [0.17, 0.02], 5: [0.16, 0.018], 6: [0.22, 0.026] };   // height over the deck, blade thickness (share of h)
function drawWing34(G, type, x, y, w, h, at) {
  const W = WING34[type];
  if (!W) return;
  const ax = x + at[0] * w, ay = y + at[1] * h + 0.02 * h, H = W[0] * h, th = Math.max(1.5, W[1] * h);
  const sx = -0.27 * w, sy = -0.05 * w, cx = 0.05 * w, cy = -0.006 * w;        // along the blade (to its far end), across it (to its back)
  const n = [ax, ay - H], f = [ax + sx, ay + sy - H];
  G.setTransform(1, 0, 0, 1, 0, 0); G.lineJoin = 'round'; G.strokeStyle = '#08080a'; G.lineWidth = Math.max(1, 0.006 * w);
  G.fillStyle = '#25272c';                                                    // the posts, down to the deck
  for (const k of [0.18, 0.82]) {
    const px = n[0] + sx * k, py = n[1] + sy * k, pw = 0.012 * w;
    G.beginPath(); G.moveTo(px - pw, py); G.lineTo(px + pw, py); G.lineTo(px + pw, py + H * 1.2); G.lineTo(px - pw, py + H * 1.2); G.closePath(); G.fill(); G.stroke();
    if (type === 4) { G.beginPath(); G.moveTo(px - pw, py); G.quadraticCurveTo(px + cx * 1.6, py - th * 3, px + cx * 1.2, py - th); G.stroke(); }
  }
  const blade = (dy, k, top, front) => {                                         // its top face, then its front edge
    G.fillStyle = top;
    G.beginPath(); G.moveTo(n[0], n[1] + dy); G.lineTo(f[0], f[1] + dy); G.lineTo(f[0] + cx * k, f[1] + cy * k + dy); G.lineTo(n[0] + cx * k, n[1] + cy * k + dy); G.closePath(); G.fill(); G.stroke();
    G.fillStyle = front;
    G.beginPath(); G.moveTo(n[0], n[1] + dy); G.lineTo(f[0], f[1] + dy); G.lineTo(f[0], f[1] + dy + th); G.lineTo(n[0], n[1] + dy + th); G.closePath(); G.fill(); G.stroke();
  };
  blade(0, type === 6 ? 1.6 : 1, '#3b3e46', '#141518');
  if (type === 5) blade(-th * 2.2, 0.7, '#3b3e46', '#141518');
  if (type >= 3) {                                                               // the end plate on the near end
    const ph = th * (type === 6 ? 5 : 3.6), pw = cx * (type === 6 ? 1.9 : 1.4);
    G.fillStyle = '#1d1f23';
    G.beginPath(); G.moveTo(n[0], n[1] - ph * 0.45); G.lineTo(n[0] + pw, n[1] + cy - ph * 0.45); G.lineTo(n[0] + pw, n[1] + cy + ph * 0.55); G.lineTo(n[0], n[1] + ph * 0.55); G.closePath(); G.fill(); G.stroke();
  }
}
// the 3/4 picture: wing, then the car over it, into a box (canvas px) keeping its shape (false: not in yet)
function drawRivalPic(G, i, x, y, w, h, a) {
  const A = rivalArt(i);
  if (!A) return false;
  const R = RIVALS[i], k = Math.min(w / A.q.width, h / A.q.height), dw = A.q.width * k, dh = A.q.height * k, x0 = x + (w - dw) / 2, y0 = y + h - dh;
  G.globalAlpha = a;
  drawWing34(G, R.wing, x0, y0, dw, dh, R.at);
  G.setTransform(1, 0, 0, 1, 0, 0); G.globalAlpha = a; G.drawImage(A.q, x0, y0, dw, dh);
  return true;
}

// ---- the lots: a lot coming up gets its racers (the next three in the order, the same three until you stop and meet
// them), parked in three of its bays; the fourth is kept free for you. True: you can pay at least one of their bets
function racersAt(pd) {
  if (!pd.rv) {
    pd.rv = [];
    if (LAB.on) return false;
    const S = padSpots(pd), keep = S.find(sp => !sp.car && sp.u === SPOT_U[1] && sp.side === 1) || S.find(sp => !sp.car), free = S.filter(sp => !sp.car && sp !== keep);
    if (!keep || !free.length) return false;
    keep.car = BAY_RES;
    for (let k = 0; k < Math.min(3, free.length); k++) { const e = { i: (ECON.rivalN + k) % RIVALS.length, sp: free[k], gone: false }; free[k].car = e; pd.rv.push(e); }
  }
  return racersCan(pd);
}
const racersCan = pd => !!(pd && pd.rv && pd.rv.some(e => !e.gone && RIVALS[e.i].bet <= SCORE.total));
function racersMet() {                  // parked beside them: met (the order moves on), the first one you can race picked
  const pd = CP.pd;
  if (!pd || !pd.rv || !pd.rv.length) return;
  if (!pd.met) { pd.met = true; ECON.rivalN = (ECON.rivalN + pd.rv.length) % (RIVALS.length * 1000); }
  const k = pd.rv.findIndex(e => !e.gone && RIVALS[e.i].bet <= SCORE.total);
  RACE.pick = k < 0 ? 0 : k;
}
function pickStep(d) {
  const pd = CP.pd;
  if (CP.state !== 'wait' || !pd || !pd.rv || !pd.rv.length) return;
  const n = pd.rv.length; RACE.pick = ((RACE.pick + d) % n + n) % n;
}
// the racers parked in the lots on screen (the one you're looking at flashes its lights), and the one you race
function drawRacers(k0) {
  for (const pd of road.pads) {
    if (!pd.rv || !pd.rv.length || Math.abs(pd.x - cam.x) > 1000 || Math.abs(pd.y - cam.y) > 1300) continue;
    for (let k = 0; k < pd.rv.length; k++) {
      const e = pd.rv[k], A = rivalArt(e.i);
      if (e.gone || !A) continue;
      const bv = spotLat(pd, e.sp), x = pd.x + pd.tx * e.sp.u + pd.nx * bv, y = pd.y + pd.ty * e.sp.u + pd.ny * bv;
      const look = CP.state === 'wait' && CP.pd === pd && RACE.pick === k ? (Math.sin(T * 9) > 0 ? 0.55 : 0.1) : 0;
      drawCar(k0, A, { x, y, a: Math.atan2(pd.tx, -pd.ty), steerVis: 0 }, PARKED_CTL, look);
    }
  }
  const o = RACE.opp, A = o && rivalArt(o.i);
  if (A) drawCar(k0, A, o.car, o.ctl, 1);
}
const PARKED_CTL = { d: 0, brake: 0, spin: 0 };

// ---- the race. Their car is a ghost of the kind the AI lab races (its own car, controls, plan, memory and dice), driven
// by a brain between v1 and the cloud brain (by skill), with its own tune swapped in while it drives
function newRival(i, x, y, a) {
  const R = RIVALS[i], q = (R.skill - 1) / 9, X = PRO.map((v, k) => clamp(lerp(v, SHIPPED.x[k], q), 0, 1));
  X[0] = clamp(X[0] * (0.8 + 0.02 * R.skill), 0, 1);                   // (the weaker ones also trust less speed)
  return { i, x: X, racer: true, kind: 'racer', hits: 0, big: 0, rng: mulberry32((SEED ^ (i * 7919 + 13)) >>> 0), mem: { psi: a },
    pw: 0.86 + 0.04 * R.pow, tp: 0.94 + 0.02 * R.top, gr: 0.95 + 0.01 * R.grip,
    car: blankLike(car, CAR0, { x, y, a, vx: 0, vy: 0, w: 0, speed: 0, slip: 0, hint: roadInfo(x, y).i, dir: 1, noDrift: 1, onAsphalt: true, cruiseMul: 1, hold: false, orbit: null, prevW: null, prevF: null, steerVis: 0 }),
    ctl: blankLike(CTL, CTL0), tgt: blankLike(TGT, TGT0), ai: blankLike(AI, AI0, { on: true, t: 1, ph: rand() * 100, pad: null, lastAng: null }) };
}
let RSAVE = null;
function rivalIn(o) {
  RSAVE = [car, CTL, TGT, AI, PH.power, TUNE.top, TUNE.grip, PH.mu];
  car = o.car; CTL = o.ctl; TGT = o.tgt; AI = o.ai; geneSet(o.x); arand = o.rng; LAB.ghost = o;
  PH.power = PH_POWER * o.pw; TUNE.top = o.tp; TUNE.grip = o.gr;
}
function rivalOut() {
  car = RSAVE[0]; CTL = RSAVE[1]; TGT = RSAVE[2]; AI = RSAVE[3]; PH.power = RSAVE[4]; TUNE.top = RSAVE[5]; TUNE.grip = RSAVE[6]; PH.mu = RSAVE[7];
  arand = RAND0; LAB.ghost = null;
  if (LAB.champ) { LAB.blendC = -1; labBlend(0); } else geneSet(PRO);    // (your own driver back)
}
function rivalDrive(o, dt) {
  rivalIn(o);
  aiDrive(dt); planDrive(dt);
  const n = Math.max(2, Math.ceil(dt * PH.hz - 0.01));
  for (let i = 0; i < n; i++) updateCar(dt / n);
  emitEffects(dt);
  rivalOut();
}
// a car moved by script (rolling to the line, the launch): where it is, where it's heading, how fast, which way it faces
function racePose(c, mem, x, y, th, v, psi, dt) {
  const w = dt > 0 ? wrapAngle(psi - mem.psi) / dt : 0; mem.psi = psi;
  c.x = x; c.y = y; c.a = psi; c.w = w; c.vx = Math.sin(th) * v; c.vy = -Math.cos(th) * v; c.speed = v; c.slip = v > 3 ? wrapAngle(psi - th) : 0;
  const vl = c.vx * Math.cos(psi) + c.vy * Math.sin(psi);
  c.rearSlide = Math.abs(vl - w * PH.lr); c.frontSlide = Math.abs(vl + w * PH.lf) * 0.6;
  c.hint = roadInfo(c.x, c.y, c.hint).i;
}
function raceBurn(c, mem, dt) {          // standing on the line, the rears spinning: smoke blown out behind
  c.vx = c.vy = 0; c.speed = 0; c.w = 0; c.slip = 0;
  const fx = Math.sin(c.a), fy = -Math.cos(c.a), rx = -fy, ry = fx, bx = -fx * 70, by = -fy * 70;
  mem.smk = (mem.smk || 0) + dt * 34;
  while (mem.smk >= 1) { mem.smk -= 1; const sd = rand() < 0.5 ? -1 : 1; emitSmoke(c.x - fx * PH.lr + rx * sd * 11 + (rand() - 0.5) * 6, c.y - fy * PH.lr + ry * sd * 11 + (rand() - 0.5) * 6, 0.75, bx, by); }
}
// the floors: from the start line, each ends on a straight-ish bit after a bend (fMin..fMax long), clear of the lots
function floorEnds(s0) {
  const P = road.pts, ends = [];
  let last = s0, bend = false;
  for (let i = idxAtS(s0); i < road.fin - 1 && ends.length < RACEK.floors; i++) {
    const p = P[i], d = p.s - last, k = p.k || 0;
    if (k > RACEK.kBend) bend = true;
    if (d >= RACEK.fMax || (d >= RACEK.fMin && bend && k < RACEK.kFlat && !padAt(p.x, p.y, 140))) { ends.push(p.s); last = p.s; bend = false; }
  }
  while (ends.length < RACEK.floors) ends.push(last += RACEK.fMax);
  return ends;
}
// from a bay to the line, coming in straight (its own lane)
function linePath(x0, y0, a0, x1, y1, tx, ty) {
  const L = Math.hypot(x1 - x0, y1 - y0), fx = Math.sin(a0), fy = -Math.cos(a0);
  const P = [x0, y0, x0 + fx * L * 0.42, y0 + fy * L * 0.42, x1 - tx * L * 0.42, y1 - ty * L * 0.42, x1, y1];
  return { P, len: bezLen(P) };
}
const scorer = () => ({ pts: [0, 0, 0, 0, 0], chain: 0, cf: -1, combo: 1, lastDir: 0, idle: 0, maxS: -1e9, fi: 0 });
function raceStart() {
  if (CP.state !== 'wait' || RACE.state || !CP.pd || !CP.pd.rv || !CP.pd.rv.length) return false;
  const pd = CP.pd, e = pd.rv[clamp(RACE.pick, 0, pd.rv.length - 1)], R = e && RIVALS[e.i];
  if (!e || e.gone || SCORE.total < R.bet || !rivalArt(e.i)) return false;
  SCORE.total -= R.bet; econSave();
  const aUp = Math.atan2(pd.tx, -pd.ty), bv = spotLat(pd, e.sp), bx = pd.x + pd.tx * e.sp.u + pd.nx * bv, by = pd.y + pd.ty * e.sp.u + pd.ny * bv;
  e.gone = true; if (e.sp.car === e) e.sp.car = null;
  RACE.opp = newRival(e.i, bx, by, aUp);
  RACE.s0 = pd.s + pd.hl + RACEK.line;
  ensureRoadTo(RACE.s0 + RACEK.floors * RACEK.fMax + 900); finalizeWidths();
  RACE.ends = floorEnds(RACE.s0);
  const sEnd = RACE.ends[RACE.ends.length - 1];
  for (const q of road.pads) if (q.s > pd.s - 10 && q.s < sEnd + 700) { q.aiDone = true; q.cpDone = true; }   // (no donuts, no stops on the way)
  // the lanes: whoever's bay is further right takes the right
  const myLat = (car.x - pd.x) * pd.nx + (car.y - pd.y) * pd.ny, side = myLat >= bv ? 1 : -1, r = roadAt(RACE.s0 - 30);
  const lx = r.x, ly = r.y, nx = r.nx, ny = r.ny, tx = r.tx, ty = r.ty;
  RACE.pMe = linePath(car.x, car.y, car.a, lx + nx * RACEK.lat * side, ly + ny * RACEK.lat * side, tx, ty);
  RACE.pOp = linePath(bx, by, aUp, lx - nx * RACEK.lat * side, ly - ny * RACEK.lat * side, tx, ty);
  RACE.dMe = 1.5 * RACE.pMe.len.total / RACEK.roll; RACE.dOp = 1.5 * RACE.pOp.len.total / RACEK.roll;
  RACE.memMe = { psi: car.a, smk: 0 };
  Object.assign(RACE, { state: 'line', t: 0, pd, e, i: e.i, bet: R.bet, sMe: scorer(), sOp: scorer(), done: 0, wins: [0, 0], res: [], cross: [[], []], aIn: 0 });
  raceBanner(R.name, 'Five floors, first to three takes it', INK.paper, R.kan, 2.4);
  CP.state = 'race'; car.hold = false; car.orbit = null; AI.pad = null;
  // the police stand off; the traffic out of sight goes, no more comes till it's over
  copClear(); for (const tc of TRAF.cars) if (tc.live && offScreen(tc.x, tc.y)) dropTraffic(tc);
  return true;
}
function raceBanner(title, sub, col, kan, dur) { RACE.bnr = { title, sub, col, kan, t: 0, dur }; }
// the drift points a car scores on the floor it's on (as your points are counted: speed, angle, combo); a hard knock
// loses the drift it was in
function raceScore(S, c, dt) {
  const drifting = c.speed > 110 && Math.abs(c.slip) > 0.2;
  if (drifting) {
    const v = dt * (c.speed / 2) * (Math.abs(c.slip) * 57.3 / 10) * S.combo, f = S.fi;
    if (f < RACEK.floors && f >= RACE.done) { if (S.cf !== f) { S.cf = f; S.chain = 0; } S.pts[f] += v; S.chain += v; }
    S.idle = 0;
    const d = Math.sign(c.slip);
    if (S.lastDir && d !== S.lastDir) S.combo = Math.min(9, S.combo + 1);
    S.lastDir = d;
  } else if ((S.idle += dt) > 1.3) { S.chain = 0; S.combo = 1; S.lastDir = 0; }
}
function raceCrash(S) {
  if (!S || RACE.state !== 'go') return;
  if (S.cf >= RACE.done && S.cf < RACEK.floors) S.pts[S.cf] = Math.max(0, S.pts[S.cf] - S.chain);
  S.chain = 0; S.combo = 1; S.lastDir = 0;
}
function carS(c) { const ri = roadInfo(c.x, c.y, c.hint), p = ri.p; return p.s + (c.x - p.x) * p.tx + (c.y - p.y) * p.ty; }
function raceUpdate(dt) {
  if (!RACE.state) return;
  RACE.t += dt;
  if (RACE.bnr && (RACE.bnr.t += dt) > RACE.bnr.dur) RACE.bnr = null;
  const o = RACE.opp, oc = o.car;
  RACE.aIn = Math.min(1, RACE.aIn + dt * 2.5);
  if (RACE.state === 'line') {                       // both roll out to the line, ease in and stop on it
    for (const [c, m, Pt, D] of [[car, RACE.memMe, RACE.pMe, RACE.dMe], [oc, o.mem, RACE.pOp, RACE.dOp]]) {
      const u = clamp(RACE.t / D, 0, 1), g = smooth(u), v = Pt.len.total * 6 * u * (1 - u) / D;
      const [x, y, th] = bezAtLen(Pt.P, Pt.len, g);
      racePose(c, m, x, y, th, v, th, dt);
    }
    if (RACE.t > Math.max(RACE.dMe, RACE.dOp) + 0.4) { RACE.state = 'count'; RACE.t = 0; raceBanner('3', 'Ready', INK.paper, '三', 1.05); }
    return;
  }
  if (RACE.state === 'count') {                      // 3, 2, 1 (the revs up: a puff of smoke on each)
    for (const [c, m] of [[car, RACE.memMe], [oc, o.mem]]) { c.vx = c.vy = 0; c.speed = 0; c.w = 0; c.slip = 0; if ((RACE.t % 1) < 0.12) raceBurn(c, m, dt * 0.4); }
    const k = Math.floor(RACE.t);
    if (k >= RACEK.cnt) {
      RACE.state = 'launch'; RACE.t = 0; raceBanner('Go!', 'Drift for points', INK.gold, '走', 1.3);
      for (const [c, m] of [[car, RACE.memMe], [oc, o.mem]]) { const p = roadAt(carS(c)); m.ox = c.x; m.oy = c.y; m.th = Math.atan2(p.tx, -p.ty); m.go = -1; }
      o.mem.spin = CPK.spinT + 0.05 + rand() * 0.15; RACE.memMe.spin = CPK.spinT;
    } else if (!RACE.bnr || RACE.bnr.title !== String(3 - k)) raceBanner(String(3 - k), 'Ready', INK.paper, ['三', '二', '一'][k], 1.05);
    return;
  }
  if (RACE.state === 'launch') {                     // wheelspin, then off the line straight up the road, then the drivers have them
    let left = 0;
    for (const [c, m, who] of [[car, RACE.memMe, 0], [oc, o.mem, 1]]) {
      if (m.go === 1) continue;
      if (RACE.t < m.spin) { raceBurn(c, m, dt); left++; continue; }
      const tt = RACE.t - m.spin, acc = CPK.acc * (who ? o.pw : PH.power / PH_POWER), tA = CPK.vOut / acc, v = Math.min(CPK.vOut, acc * tt);
      const d = tt < tA ? 0.5 * acc * tt * tt : 0.5 * CPK.vOut * tA + CPK.vOut * (tt - tA), x = m.ox + Math.sin(m.th) * d, y = m.oy - Math.cos(m.th) * d;
      racePose(c, m, x, y, m.th, v, m.th, dt);
      c.rearSlide = Math.max(c.rearSlide, 300 * Math.max(0, 1 - tt / 0.6));
      if (d >= 70) {
        m.go = 1;
        if (who === 0) cpHandBack(v, m.th);
        else { Object.assign(oc, { vx: Math.sin(m.th) * v, vy: -Math.cos(m.th) * v, a: m.th, w: 0, speed: v, slip: 0, prevW: null, prevF: null, orbit: null, cruiseMul: 1, driftT: 0 });
          Object.assign(o.ai, { latOff: roadInfo(oc.x, oc.y, oc.hint).lat, latT: 0, pad: null, exitT: 0, postT: 0, t: 1 }); }
      } else left++;
    }
    if (o.mem.go === 1) rivalDrive(o, dt);
    if (!left) { RACE.state = 'go'; RACE.t = 0; }
    return;
  }
  // racing (and after: they drive on a while, then they're gone)
  rivalDrive(o, dt);
  if (RACE.state === 'done') {
    const far = Math.hypot(oc.x - car.x, oc.y - car.y) > 900 && offScreen(oc.x, oc.y);
    if ((RACE.t > 6 && far) || RACE.t > RACEK.bye) raceEnd();
    return;
  }
  for (const [S, c, w] of [[RACE.sMe, car, 0], [RACE.sOp, oc, 1]]) {
    S.maxS = Math.max(S.maxS, carS(c));
    while (S.fi < RACEK.floors && S.maxS >= RACE.ends[S.fi]) { RACE.cross[w][S.fi] = T; S.fi++; }
    raceScore(S, c, dt);
  }
  // a floor is decided once both are over its line (or the one behind took too long)
  const f = RACE.done, a = RACE.cross[0][f], b = RACE.cross[1][f];
  if (f < RACEK.floors && ((a !== undefined && b !== undefined) || (a !== undefined && T - a > RACEK.wait) || (b !== undefined && T - b > RACEK.wait))) raceFloor(f);
}
function raceFloor(f) {
  const A = RACE.sMe.pts[f], B = RACE.sOp.pts[f], w = A > B ? 0 : B > A ? 1 : -1, R = RIVALS[RACE.i];
  RACE.res[f] = w; RACE.done = f + 1; RACE.resT = T;
  if (w >= 0) RACE.wins[w]++;
  const end = RACE.wins[0] >= RACEK.wins || RACE.wins[1] >= RACEK.wins || RACE.done >= RACEK.floors;
  if (!end) {
    raceBanner('Floor ' + (f + 1), w === 0 ? 'You take it, ' + RACE.wins[0] + ' to ' + RACE.wins[1] : w === 1 ? R.name.split(' ')[0] + ' takes it, ' + RACE.wins[1] + ' to ' + RACE.wins[0] : 'Even, nobody takes it',
      w === 0 ? INK.gold : w === 1 ? '#ff8a76' : INK.paper, w === 0 ? '勝' : w === 1 ? '負' : null, 2.2);
    return;
  }
  const win = RACE.wins[0] > RACE.wins[1] ? 0 : RACE.wins[1] > RACE.wins[0] ? 1 : -1;
  if (win === 0) { SCORE.total += 2 * RACE.bet; SCORE.fly = { v: 2 * RACE.bet, t: 0 }; raceBanner('You win', '+' + fmtMoney(2 * RACE.bet) + ', ' + R.name + ' is beaten', INK.gold, '勝', 3.4); }
  else if (win === 1) raceBanner('You lose', R.name + ' keeps your ' + fmtMoney(RACE.bet), INK.shu, '敗', 3.4);
  else { SCORE.total += RACE.bet; raceBanner('A draw', 'Your ' + fmtMoney(RACE.bet) + ' back', INK.paper, null, 3); }
  RACE.win = win; RACE.state = 'done'; RACE.t = 0; econSave();
}
function raceEnd() {                    // over: their car goes, the road fills up again
  RACE.opp = null; RACE.state = ''; RACE.ends = null; RACE.pd = null; RACE.e = null;
}
function raceAbort() {                  // (the lab started in the middle of one: the bet comes back)
  if (!RACE.state) return;
  if (RACE.state !== 'done') SCORE.total += RACE.bet;
  RACE.bnr = null; raceEnd();
  if (CP.state === 'race') { cpDrop(); car.vx = car.vy = 0; }
}
// the lines painted across the road: the start, the end of each floor (the last one in checks), the floor's number
// painted big on the road just before its line
function drawRaceLines(k0) {
  if (!RACE.state || !RACE.ends) return;
  const S = [RACE.s0, ...RACE.ends];
  ctx.setTransform(k0, 0, 0, k0, LCX - LCAMX * k0, LCY - LCAMY * k0);
  for (let j = 0; j < S.length; j++) {
    const r = roadAt(S[j]), x = r.x, y = r.y, nx = r.nx, ny = r.ny, tx = r.tx, ty = r.ty, hw = r.hw - 3;
    if (Math.abs(x - cam.x) > 900 || Math.abs(y - cam.y) > 1300) continue;
    const decided = j > 0 && RACE.res[j - 1] !== undefined, al = decided ? 0.45 : 0.85;
    if (j === S.length - 1) {                      // the last line: in checks
      const n = 12, sq = 2 * hw / n;
      for (let row = 0; row < 2; row++) for (let i = 0; i < n; i++) {
        ctx.fillStyle = (i + row) % 2 ? 'rgba(20,18,16,' + al + ')' : 'rgba(240,236,226,' + al + ')';
        const ox = -hw + i * sq, oy = (row - 1) * sq;
        ctx.beginPath(); ctx.moveTo(x + nx * ox + tx * oy, y + ny * ox + ty * oy); ctx.lineTo(x + nx * (ox + sq) + tx * oy, y + ny * (ox + sq) + ty * oy);
        ctx.lineTo(x + nx * (ox + sq) + tx * (oy + sq), y + ny * (ox + sq) + ty * (oy + sq)); ctx.lineTo(x + nx * ox + tx * (oy + sq), y + ny * ox + ty * (oy + sq)); ctx.closePath(); ctx.fill();
      }
    } else {
      ctx.strokeStyle = 'rgba(240,236,226,' + al + ')'; ctx.lineWidth = 7; ctx.lineCap = 'butt';
      ctx.beginPath(); ctx.moveTo(x - nx * hw, y - ny * hw); ctx.lineTo(x + nx * hw, y + ny * hw); ctx.stroke();
    }
    if (j > 0) {                                   // the floor's number, painted on the road before its line
      const bx = x - tx * 46, by = y - ty * 46;
      ctx.save(); ctx.translate(bx, by); ctx.rotate(r.a);
      ctx.font = '34px ' + HUDF.dela; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = 'rgba(240,236,226,' + al * 0.7 + ')';
      ctx.fillText(String(j), 0, 0); ctx.restore();
    }
  }
  ctx.globalAlpha = 1;
}

// ---- the racers' cards, while your car waits in its bay: the wash brushed up over the bottom (as the shop's was), the
// three racers' seals across the top (the one you're looking at on a stroke of vermilion), their car seen from the front
// corner with ‹ › either side, the driver and the car, four stats (each a stroke of gold painted out along a line), the
// bet and what a win pays, Race (gold when you can pay it) and Go
const PICKL = { head: 30, pic: 132, side: 14, seal: 34, row: 21, race: 40, gap: 12, arrow: 22 };   // (u)
function pickLayout() {
  const W = SW / PX, H = SH / PX, e = 1 - Math.pow(1 - CP.open, 3);
  const goY = H - SHOPL.goB, raceY = goY - SHOPL.goH / 2 - PICKL.gap - PICKL.race / 2, betY = raceY - PICKL.race / 2 - 20;
  const statY = betY - 32, nameY = statY - 3 * PICKL.row - 36, picB = nameY - 24, picT = picB - PICKL.pic, headY = picT - 14, top = headY - PICKL.head;
  return { W, H, top, slide: (1 - e) * (H - top + 40), headY, picT, picB, nameY, statY, betY, raceY, goY, gw: Math.min(W - 2 * PICKL.side, 280), bw: Math.min(W - 2 * PICKL.side, 280) };
}
function drawPick() {
  const pd = CP.pd;
  if (!pd || !pd.rv || !pd.rv.length) return;
  const u = PX, L = pickLayout(), a = clamp(CP.open * 1.6, 0, 1), dy = L.slide, wash = shopWash(L.W, L.H, L.top), n = pd.rv.length, k = clamp(RACE.pick, 0, n - 1);
  const e = pd.rv[k], R = RIVALS[e.i], can = !e.gone && SCORE.total >= R.bet;
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = a; ctx.drawImage(wash.c, 0, Math.round((wash.y0 + dy) * u));
  // their seals across the top
  for (let i = 0; i < n; i++) {
    const x = L.W / 2 + (i - (n - 1) / 2) * 62, y = L.headY + dy, on = i === k, Ri = RIVALS[pd.rv[i].i];
    if (on) drawStroke(inkStroke(48, 10, 240 + i, INK.shu), (x - 25) * u, (y + 15) * u, -0.012, a);
    drawSeal(inkSeal(26, 500 + pd.rv[i].i, INK.shu), x * u, y * u, -0.08 + (i % 2) * 0.1, 1, a * (on ? 1 : 0.42));
    sealText(Ri.kan, 15, INK.paper, HUDF.yuji);
  }
  // the car, ‹ › either side
  const pw = L.W - 2 * (PICKL.side + PICKL.arrow + 8), px = (L.W - pw) / 2, py = L.picT + dy;
  drawRivalPic(ctx, e.i, px * u, py * u, pw * u, PICKL.pic * u, a);
  if (n > 1) for (const [t, x] of [['‹', PICKL.side + PICKL.arrow / 2], ['›', L.W - PICKL.side - PICKL.arrow / 2]]) inkText(t, x * u, (py + PICKL.pic * 0.55) * u, 30, INK.paper, a * 0.8);
  // the driver: their seal, the name, the car and its class
  const ny = L.nameY + dy, sx = (PICKL.side + PICKL.seal / 2) * u, tx = PICKL.side + PICKL.seal + 12;
  drawSeal(inkSeal(PICKL.seal, 520 + e.i, INK.shu), sx, ny * u, -0.08, 1, a); sealText(R.kan, 19, INK.paper, HUDF.yuji);
  inkText(R.name, tx * u, (ny - 8) * u, 22, INK.paper, a, 'left');
  inkText(R.car + ', ' + RCLS[R.cls].toLowerCase(), (tx + 1) * u, (ny + 15) * u, 10.5, INK.paper, a * 0.92, 'left');
  // the stats
  const bx0 = PICKL.side + 86, bx1 = L.W - PICKL.side - 22, blen = Math.max(40, bx1 - bx0);
  for (let j = 0; j < RSTATS.length; j++) {
    const y = L.statY - (RSTATS.length - 1 - j) * PICKL.row + dy, v = R[RSTATS[j][1]];
    inkText(RSTATS[j][0], PICKL.side * u, y * u, 13, INK.paper, a, 'left');
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 0.34 * a; ctx.fillStyle = INK.paper; ctx.fillRect(bx0 * u, (y - 0.6) * u, blen * u, 1.2 * u);
    drawStrokeOut(inkStroke(Math.ceil(blen / 8) * 8, 12, 620 + j, INK.gold, true), bx0 * u, y * u, 1, a, v / 10);
    inkText(String(v), (L.W - PICKL.side) * u, y * u, 13, INK.paper, a, 'right');
  }
  // the bet, and what a win pays
  const by = L.betY + dy, lw = inkMeasure('Bet', 9), ww = inkMeasure('Win', 9), wv = fmtMoney(2 * R.bet);
  inkText('Bet', PICKL.side * u, (by + 0.5) * u, 9, INK.shu, a, 'left');
  inkText(fmtMoney(R.bet), (PICKL.side + lw + 6) * u, by * u, 13, INK.gold, a, 'left');
  inkText('Win', (L.W - PICKL.side - inkMeasure(wv, 13) - 6 - ww) * u, (by + 0.5) * u, 9, INK.shu, a, 'left');
  inkText(wv, (L.W - PICKL.side) * u, by * u, 13, INK.gold, a, 'right');
  // Race
  const rx = (L.W - L.bw) / 2, ry = L.raceY + dy, sw = Math.ceil(L.bw / 16) * 16;
  tapStroke(sw, PICKL.race, 641, can, rx * u, ry * u, a);
  tapText(e.gone ? 'Raced' : can ? 'Race ' + R.name.split(' ')[0] : 'Need ' + fmtMoney(R.bet), (rx + L.bw * 0.45) * u, ry * u, 15, can, a);
  // Go
  const gx = (L.W - L.gw) / 2, gy = L.goY + dy;
  drawStroke(inkStroke(Math.ceil(L.gw / 16) * 16, 46, 231, INK.shu), gx * u, gy * u, -0.01, a);
  drawSeal(inkSeal(38, 232, INK.gold), (gx + 30) * u, gy * u, -0.1, 1, a); sealText('出', 22, INK.ink, HUDF.yuji);
  inkText('Go', (gx + 60) * u, gy * u, 22, INK.paper, a, 'left');
  inkText('All cars and drivers are made up', (L.W / 2) * u, (L.H - 8) * u, 9, INK.paper, a * 0.5);
  hudReset();
}
// ---- while you race: the corner where the police show (they don't, while you race): five seals for the floors (to
// come: an outline with its number; taken: gold 勝, lost: vermilion 負), the floor you're on as a tug of war (gold out to
// the right as you lead, vermilion out to the left as they do), the margin under it
function drawRaceCorner() {
  const st = RACE.state, a = (st === 'done' ? clamp(1 - (RACE.t - 3) / 0.6, 0, 1) : 1) * RACE.aIn;
  if (!(a > 0.003)) return;
  const u = PX, n = RACEK.floors, R = 10.5, sp = 22.5, xR = SW - 16 * u, y = HUDL.star * u, W = POLICE_W, ROT = [-0.12, 0.08, -0.04, 0.11, -0.07], tp = (T - (RACE.resT || -9)) / 2.5;
  drawStroke(inkStroke(Math.ceil(W / 8) * 8 - 24, 7, 22, INK.shu), xR - (W - 26) * u, y + 13 * u, -0.012, 0.95 * a);
  drawStroke(inkStroke(Math.ceil(W / 8) * 8, 32, 21, INK.ink), xR - (W - 8) * u, y, 0.015, 0.92 * a);
  for (let i = 0; i < n; i++) {
    const x = xR - (R + (n - 1 - i) * sp) * u, w = RACE.res[i];
    if (w === undefined) {
      const now = i === RACE.done && st === 'go';
      rotT(x, y, ROT[i], 1); ctx.globalAlpha = a * (now ? 0.9 : 0.4); ctx.strokeStyle = INK.paper; ctx.lineWidth = 1.1 * u; ctx.strokeRect(-R * 0.85 * u, -R * 0.85 * u, 1.7 * R * u, 1.7 * R * u);
      ctx.font = Math.round(10 * u) + 'px ' + HUDF.dela; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = INK.paper; ctx.fillText(String(i + 1), 0, 0.5 * u);
      continue;
    }
    const col = w === 0 ? INK.gold : w === 1 ? INK.shu : INK.paper, isNew = i === RACE.done - 1;
    if (isNew) inkSpatter(x, y, 640 + i, col, (tp - 0.1) / 0.3, a, 13, 9, 6, 1.7);
    drawSeal(inkSeal(21, 650 + i, col), x, y, ROT[i], isNew ? slapS(tp, 2.2, 0.2, 1.2) : 1, a);
    sealText(w === 0 ? '勝' : w === 1 ? '負' : '・', 12, w === 0 || w === -1 ? INK.ink : INK.paper, HUDF.yuji);
  }
  // the floor you're on: who's ahead on it, and by how much
  const hl = Math.round((W - 26) / 2), hw = hl * u, mid = xR - hw - 2 * u, by = HUDL.bar * u, f = Math.min(RACE.done, n - 1);
  const A = RACE.sMe ? RACE.sMe.pts[f] : 0, B = RACE.sOp ? RACE.sOp.pts[f] : 0, sh = A + B > 0 ? (A - B) / Math.max(A + B, 1) : 0, live = st === 'go';
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 0.34 * a; ctx.fillStyle = INK.paper; ctx.fillRect(mid - hw, by - 0.6 * u, 2 * hw, 1.2 * u);
  if (live) { drawStrokeOut(inkStroke(hl, 12, 34, INK.shu, true), mid, by, -1, a, Math.max(0, -sh)); drawStrokeOut(inkStroke(hl, 12, 35, INK.gold, true), mid, by, 1, a, Math.max(0, sh)); }
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = a; ctx.fillStyle = INK.paper; ctx.fillRect(mid - 0.7 * u, by - 7.5 * u, 1.4 * u, 15 * u);
  const first = RIVALS[RACE.i].name.split(' ')[0], d = Math.round(Math.abs(A - B));
  const [msg, col] = st === 'done' ? (RACE.win === 0 ? ['You beat ' + first, INK.gold] : RACE.win === 1 ? [first + ' beat you', INK.bad] : ['A draw', INK.paper])
    : !live ? ['vs ' + RIVALS[RACE.i].name, INK.paper] : d < 1 ? ['Floor ' + (f + 1) + ': even', INK.paper] : A > B ? ['Floor ' + (f + 1) + ': you by ' + fmtPts(d), INK.gold] : ['Floor ' + (f + 1) + ': ' + first + ' by ' + fmtPts(d), INK.bad];
  inkText(msg, xR, HUDL.stat * u, 10.5, col, a, 'right');
  hudReset();
}
function drawRaceBanner() {
  const b = RACE.bnr, a = Math.min(1, (b.dur - b.t) * 3, b.t * 4);
  drawBanner(b.title, b.sub, b.col, b.t, Math.max(0, a), b.kan);
}
// the see-through buttons over the cards (and the night shift's Collect): their seals as tabs, ‹ ›, the car (swipe it),
// Race, Go. Keys: ← → look through them, Enter is Go
const PB = { box: null, tl: null, tabs: [], prev: null, next: null, pic: null, race: null, go: null };
function pickSync() {
  const pd = CP.pd, open = CP.state === 'wait' && CP.open > 0.85 && !LAB.on && !!(pd && pd.rv && pd.rv.length), away = !!(ECON.away && !ECON.away.out && ECON.away.t > 0.5);
  if (!PB.box) {
    if (!open && !away) return;
    PB.box = hbBox('Racers'); HB.away = hbBox('Night shift');
    PB.tl = document.createElement('div'); PB.tl.setAttribute('role', 'tablist'); PB.tl.setAttribute('aria-label', 'Racers here'); PB.box.appendChild(PB.tl);
    PB.tabs = [0, 1, 2].map(i => hbButton(PB.tl, () => { RACE.pick = i; }, 'tab'));
    PB.prev = hbButton(PB.box, () => pickStep(-1)); PB.next = hbButton(PB.box, () => pickStep(1));
    PB.pic = document.createElement('div'); PB.pic.setAttribute('role', 'img');
    PB.pic.style.cssText = 'position:absolute;display:none;pointer-events:auto;touch-action:pan-y';
    PB.pic.addEventListener('pointerdown', ev => { ev.stopPropagation(); PB.px = ev.clientX; try { PB.pic.setPointerCapture(ev.pointerId); } catch (_) {} });
    PB.pic.addEventListener('pointerup', ev => { ev.stopPropagation(); const d = ev.clientX - (PB.px === undefined ? ev.clientX : PB.px); if (Math.abs(d) > 36) pickStep(d < 0 ? 1 : -1); PB.px = undefined; });
    PB.box.appendChild(PB.pic);
    PB.race = hbButton(PB.box, raceStart); PB.go = hbButton(PB.box, cpGo); HB.collect = hbButton(HB.away, awayCollect);
  }
  const vis = (el, v) => { const d = v ? 'block' : 'none'; if (el.style.display !== d) el.style.display = d; };
  vis(PB.box, open && !away); vis(HB.away, away);
  const lab = open || away || CP.open > 0 || !!ECON.away || !!RACE.state ? 'none' : '';
  if (labBtn.style.display !== lab) labBtn.style.display = lab;          // (it sits where Go does)
  if (away) { const Lw = awayLayout(); hbSet(HB.collect, true, SW / PX / 2 - Lw.bw / 2, Lw.by - 22, Lw.bw, 44, 'Collect ' + fmtMoney(ECON.away.amt)); }
  if (!open || away) return;
  const L = pickLayout(), n = pd.rv.length, k = clamp(RACE.pick, 0, n - 1), e = pd.rv[k], R = RIVALS[e.i], can = !e.gone && SCORE.total >= R.bet;
  const desc = Ri => Ri.name + ', ' + Ri.car + ', ' + RCLS[Ri.cls].toLowerCase() + ', bet ' + fmtMoney(Ri.bet);
  PB.tabs.forEach((b, i) => { const on = i < n; hbSet(b, on, L.W / 2 + (i - (n - 1) / 2) * 62 - 24, L.headY - 20, 48, 40, on ? desc(RIVALS[pd.rv[i].i]) : ''); if (on) hbAttr(b, 'aria-selected', i === k ? 'true' : 'false'); });
  hbSet(PB.prev, n > 1, PICKL.side - 6, L.picT, PICKL.arrow + 16, PICKL.pic, 'Previous racer'); hbSet(PB.next, n > 1, L.W - PICKL.side - PICKL.arrow - 10, L.picT, PICKL.arrow + 16, PICKL.pic, 'Next racer');
  const pw = L.W - 2 * (PICKL.side + PICKL.arrow + 8);
  hbSet(PB.pic, true, (L.W - pw) / 2, L.picT, pw, PICKL.pic, R.car + ': ' + RSTATS.map(s => s[0] + ' ' + R[s[1]]).join(', ') + '. Swipe for the next racer');
  hbSet(PB.race, true, (L.W - L.bw) / 2, L.raceY - PICKL.race / 2, L.bw, PICKL.race, e.gone ? 'Raced' : can ? 'Race ' + R.name + ' for ' + fmtMoney(R.bet) + ', a win pays ' + fmtMoney(2 * R.bet) : 'Race ' + R.name + ', needs ' + fmtMoney(R.bet), !can);
  hbSet(PB.go, true, (L.W - L.gw) / 2, L.goY - SHOPL.goH / 2, L.gw, SHOPL.goH, 'Go');
}
// for checking: every racer's 3/4 picture and road car in one picture (a data URL), once they've all loaded
function rivalSheet(w) {
  w = w || 220;
  const h = w * 0.5, c = mk(4 * (w + 10) + 10, 6 * (h + 70) + 10), g = c.getContext('2d');
  g.fillStyle = '#262a31'; g.fillRect(0, 0, c.width, c.height);
  for (let i = 0; i < RIVALS.length; i++) {
    const A = rivalArt(i);
    if (!A) continue;
    const x = 10 + (i % 4) * (w + 10), y = 10 + Math.floor(i / 4) * (h + 70);
    drawRivalPic(g, i, x, y, w, h, 1);
    g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1;
    const k = 0.9;
    g.save(); g.translate(x + w / 2, y + h + 34); g.rotate(-Math.PI / 2); g.scale(k, k); g.drawImage(A.mips[0], -A.w / 2, -CAR_L / 2, A.w, CAR_L); drawWingTop(g, A.wing, A.w, CAR_L, A.paint); g.restore();
    g.fillStyle = '#ddd'; g.font = '11px sans-serif'; g.fillText((i + 1) + ' ' + RIVALS[i].car + ' w' + RIVALS[i].wing, x, y + h + 64);
  }
  return c.toDataURL('image/png');
}
