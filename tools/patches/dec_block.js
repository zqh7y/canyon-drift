// ---------------------------------------------------------------- your decisions
// The AI drives; at the moments that matter the game slows right down and you choose with the two buttons at the
// bottom: play it clean, or be the outlaw. The choice changes what the driver does next, the points, the police,
// and your rep (CLEAN ... OUTLAW). Let the timer run out and the driver does what it was going to do anyway.
// slow: how slow the game runs while you decide; T: how long you have (real seconds); gap: rest between two; cap:
// the speed (px/s) "clean" keeps under past a camera or a patrol car (the limit is 60 km/h, COP.limit / COP.kmh)
const DEC = { on: null, k: 0, t: 0, T: 4.6, gap: 7, cool: 6, rep: 0, repShow: 0, streak: 0, cap: 200, capS: -1e9, boostS: -1e9,
  angK: 1, angS: -1e9, hair: null, dareCam: null, dareTrap: null, asked: new Set(), lastHair: -99, res: null, resT: 0, stats: { asked: 0, clean: 0, outlaw: 0, timeout: 0 } };
const decScale = () => 1 - 0.85 * DEC.k;          // the game's clock while deciding (0.15 at the slowest)
function repName(r) { return r < -0.6 ? 'SAINT' : r < -0.2 ? 'CLEAN' : r < 0.2 ? 'DRIVER' : r < 0.6 ? 'WILD' : 'OUTLAW'; }
// what can come up, nearest first; each knows where it is (for the ring), what it says, and its two answers
function decScan() {
  if (LAB.on || DEC.on || DEC.cool > 0 || !READY || car.orbit || COP.pullT > 0 || COP.resT > 1) return;
  const P = road.pts, ps = playerRoad(), i0 = car.hint, kmh = Math.round(car.speed * COP.kmh);
  // the police right behind you: pull over or run
  if (COP.chase && !DEC.asked.has('chase' + COP.stats.chases)) {
    const c = COP.cars.find(c => c.state === 'chase' && !c.quit && Math.hypot(c.x - car.x, c.y - car.y) < 420);
    if (c) return decOpen({ key: 'chase' + COP.stats.chases, x: c.x, y: c.y, follow: c, title: 'POLICE BEHIND YOU', sub: 'lights on · they want you to stop',
      L: ['PULL OVER', 'pay a fine · it\'s over', () => copPullOver()], R: ['RUN', 'lose them · big bonus', () => {}], def: 'R' });
  }
  if (COP.chase) return;
  // a speed camera up the road
  for (let b = (i0 / COP.block) | 0, e = ((i0 + 1300 / DS) / COP.block) | 0; b <= e + 1; b++) {
    const c = camOf(b);
    if (!c || DEC.asked.has('cam' + c.i)) continue;
    const d = P[c.i].s - ps.s;
    if (d < 620 || d > 1300) continue;
    if (car.speed < 170 && speedTarget(i0) < 260) continue;      // not going to be speeding there anyway
    const [x, y] = camPt(c, -18, -2);
    return decOpen({ key: 'cam' + c.i, x, y, title: 'SPEED CAMERA AHEAD', sub: 'limit 60 km/h · you\'re doing ' + kmh,
      L: ['SLOW DOWN', 'stay under 60 · no trouble', () => { DEC.capS = P[c.i].s + 40; }],
      R: ['FLOOR IT', '+1,000 · it flashes you ★', () => { DEC.boostS = P[c.i].s + 40; DEC.dareCam = c; }], def: 'R' });
  }
  // a patrol car waiting in a lot ahead, lights off
  for (const c of COP.cars) {
    if (!c.trap || !c.dark || DEC.asked.has(c)) continue;
    const d = c.s - ps.s;
    if (d < 650 || d > 1400) continue;
    return decOpen({ key: c, x: c.x, y: c.y, title: 'POLICE CAR WAITING', sub: 'parked in the lot ahead · lights off',
      L: ['PASS QUIETLY', 'under the limit · they let you go', () => { DEC.capS = c.s + 60; }],
      R: ['SHOW OFF', '+1,500 · they come after you', () => { DEC.boostS = c.s + 40; DEC.dareTrap = c; }], def: 'R' });
  }
  // a parking lot: donuts or not
  for (const pd of road.pads) {
    const d = pd.s - ps.s;
    if (d < 0) continue;
    if (d > 1150) break;
    if (d < 700 || DEC.asked.has(pd) || pd.aiDone || nh(Math.round(pd.s), 931) > 0.6 || trafficInLot(pd)) continue;
    return decOpen({ key: pd, x: pd.x, y: pd.y, title: 'PARKING LOT', sub: 'room for some donuts',
      L: ['DRIVE ON', 'no time to lose', () => { pd.aiWant = false; pd.aiDone = true; }],
      R: ['DONUTS', 'spin it for the crowd', () => { pd.aiWant = true; pd.aiDone = false; }], def: 'R' });
  }
  // a hairpin: how wild
  if (T - DEC.lastHair > 22) {
    const a = i0 + Math.round(430 / DS), b = Math.min(road.fin - 1, i0 + Math.round(820 / DS));
    let best = -1, bk = 0.0068;
    for (let j = a; j <= b; j++) { const k = P[j].k || 0; if (k > bk) { bk = k; best = j; } }
    if (best > 0 && !padAt(P[best].x, P[best].y, 60) && nh(best, 932) < 0.55) {
      const q = P[best];
      DEC.lastHair = T;
      return decOpen({ key: 'hair' + best, x: q.x, y: q.y, title: 'HAIRPIN AHEAD', sub: 'a tight one',
        L: ['SAFE LINE', 'a smaller slide · no risk', () => { DEC.angK = 0.8; DEC.angS = q.s + 160; }],
        R: ['MAX ANGLE', '+1,200 · if you keep off the wall', () => { DEC.angK = 1.18; DEC.angS = q.s + 160; DEC.hair = { s: q.s + 160, hits: STATS.hits }; }], def: 'L' });
    }
  }
}
function decOpen(d) {
  DEC.on = d; DEC.t = 0; DEC.asked.add(d.key); DEC.stats.asked++;
  if (DEC.asked.size > 300) DEC.asked.delete(DEC.asked.values().next().value);
  decButtons(d);
}
function decChoose(side, timedOut) {
  const d = DEC.on; if (!d) return;
  DEC.on = null; DEC.cool = DEC.gap;
  const [label, , act] = side === 'L' ? d.L : d.R;
  act();
  const clean = side === 'L';
  DEC.rep = clamp(DEC.rep + (clean ? -0.2 : 0.2), -1, 1);
  DEC.streak = clean ? DEC.streak + 1 : 0;
  if (timedOut) DEC.stats.timeout++; else DEC.stats[clean ? 'clean' : 'outlaw']++;
  if (clean) { const pts = 300 * Math.min(DEC.streak, 5); SCORE.total += pts; pop((DEC.streak > 1 ? 'CLEAN ×' + DEC.streak : 'CLEAN') + '  +' + fmtN(pts), '#7fe3ff'); }
  else pop(label + '!', '#ff6b5e');
  DEC.res = side; DEC.resT = 0.5;
  decButtons(null);
}
// the police let you off: a fine, they go, it's over (no bust, the combo stays)
function copPullOver() {
  if (!COP.chase) return;
  const fine = Math.min(SCORE.total, 500 * COP.stars);
  SCORE.total -= fine;
  Object.assign(COP, { res: 'PULLED OVER', resSub: (fine ? '−' + fmtN(fine) + '  ·  ' : '') + 'they let you go', resCol: '#7fe3ff', resT: 2.8, pullT: 1.4 });
  COP.stats.pulled = (COP.stats.pulled || 0) + 1;
  copEnd('gone');
}
// every frame, on the real clock: slow down into a decision and back out of it, the timer, what's been earned
function decTick(real) {
  if (LAB.on) { if (DEC.on) { DEC.on = null; decButtons(null); } DEC.k = 0; return; }
  DEC.cool = Math.max(0, DEC.cool - real);
  DEC.k = clamp(DEC.k + (DEC.on ? real / 0.22 : -real / 0.3), 0, 1);
  DEC.repShow += (DEC.rep - DEC.repShow) * Math.min(1, real * 4);
  if (DEC.resT > 0) DEC.resT -= real;
  if (DEC.on) {
    DEC.t += real;
    if (DEC.on.follow) { DEC.on.x = DEC.on.follow.x; DEC.on.y = DEC.on.follow.y; }
    if (DEC.t >= DEC.T) decChoose(DEC.on.def, true);
    return;
  }
  const ps = playerRoad();
  if (DEC.hair && ps.s > DEC.hair.s) {           // made it round the hairpin flat out, off the wall: paid
    if (STATS.hits === DEC.hair.hits) { SCORE.total += 1200; pop('MAX ANGLE  +1,200', '#ffd36a', true); }
    DEC.hair = null;
  }
  decScan();
}
// the buttons: two, side by side over the bottom (like the AI LAB button: dark, a coloured edge, italic bold)
const decBox = document.createElement('div');
decBox.style.cssText = 'position:absolute;pointer-events:none;z-index:9;left:0;right:0;bottom:46px;display:none;gap:10px;padding:0 10px;justify-content:center';
document.body.appendChild(decBox);
function decButton(side) {
  const b = document.createElement('button'), col = side === 'L' ? '127,227,255' : '255,107,94';
  b.style.cssText = 'flex:1;max-width:220px;pointer-events:auto;padding:10px 8px 9px;border-radius:12px;border:1.5px solid rgba(' + col + ',0.75);' +
    'background:rgba(8,12,20,0.82);color:rgb(' + col + ');font:italic 800 17px system-ui,-apple-system,Segoe UI,sans-serif;letter-spacing:0.5px;' +
    'cursor:pointer;touch-action:manipulation;-webkit-tap-highlight-color:transparent;line-height:1.15;position:relative;overflow:hidden';
  b.innerHTML = '<span class="bar" style="position:absolute;left:0;bottom:0;height:3px;width:0;background:rgb(' + col + ')"></span><div class="t"></div><div class="h" style="font-size:11px;font-weight:700;opacity:0.85;margin-top:3px"></div>';
  b.addEventListener('pointerdown', e => { e.stopPropagation(); e.preventDefault(); if (DEC.on) decChoose(side, false); });
  decBox.appendChild(b);
  return b;
}
const decL = decButton('L'), decR = decButton('R');
function decButtons(d) {
  decBox.style.display = d ? 'flex' : 'none';
  if (!d) return;
  for (const [b, o] of [[decL, d.L], [decR, d.R]]) { b.querySelector('.t').textContent = o[0]; b.querySelector('.h').textContent = o[1]; }
}
// in the world while you decide: the night pulled darker, the edges darker still, a ring on what it's about
let DEC_VIG = null;
function drawDecisionWorld(k0) {
  if (DEC.k <= 0.001) return;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalAlpha = 0.42 * DEC.k; ctx.fillStyle = '#060a18'; ctx.fillRect(0, 0, SW, SH);
  if (!DEC_VIG) DEC_VIG = radial(128, [[0, 'rgba(0,0,0,0)'], [0.55, 'rgba(0,0,0,0)'], [1, 'rgba(0,0,0,0.85)']]);
  ctx.globalAlpha = DEC.k; ctx.drawImage(DEC_VIG, -SW * 0.25, -SH * 0.15, SW * 1.5, SH * 1.3);
  const d = DEC.on;
  if (d) {
    const sx = LCX + (d.x - LCAMX) * k0, sy = LCY + (d.y - LCAMY) * k0, pulse = 0.5 + 0.5 * Math.sin(performance.now() / 160), r = (34 + 8 * pulse) * k0;
    ctx.globalAlpha = DEC.k; ctx.lineWidth = 3 * PX; ctx.strokeStyle = 'rgba(255,211,106,0.95)';
    ctx.beginPath(); ctx.arc(sx, sy, r, 0, TAU); ctx.stroke();
    ctx.globalAlpha = 0.35 * DEC.k; ctx.lineWidth = 9 * PX; ctx.stroke();
  }
  ctx.globalAlpha = 1;
}
// on top: what it's about, the time left; your rep at the bottom left (always)
function drawDecisionHud() {
  const u = PX, cx = SW / 2;
  const text = (t, x, y, size, col, a, al) => {
    ctx.globalAlpha = a; ctx.textAlign = al || 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
    ctx.font = 'italic 800 ' + Math.round(size * u) + 'px system-ui, -apple-system, Segoe UI, sans-serif';
    ctx.lineWidth = Math.max(2, size * u * 0.16); ctx.strokeStyle = 'rgba(8,10,16,0.85)'; ctx.strokeText(t, x, y); ctx.fillStyle = col; ctx.fillText(t, x, y);
  };
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  const d = DEC.on;
  if (d && DEC.k > 0.05) {
    const y = 150 * u, a = DEC.k;
    text(d.title, cx, y, 22, '#ffd36a', a);
    text(d.sub, cx, y + 24 * u, 10, '#e9edf5', a * 0.9);
    const w = 150 * u, left = 1 - DEC.t / DEC.T;                 // the time left
    ctx.globalAlpha = 0.8 * a; ctx.fillStyle = 'rgba(8,10,16,0.8)'; ctx.fillRect(cx - w / 2 - 2 * u, y + 37 * u, w + 4 * u, 7 * u);
    ctx.globalAlpha = a; ctx.fillStyle = left < 0.3 ? '#ff6b5e' : '#ffd36a'; ctx.fillRect(cx - w / 2, y + 39 * u, w * left, 3 * u);
    const bar = (d.def === 'L' ? decL : decR).querySelector('.bar'); bar.style.width = (100 * DEC.t / DEC.T).toFixed(1) + '%';
    (d.def === 'L' ? decR : decL).querySelector('.bar').style.width = '0';
  }
  // the rep meter: CLEAN (blue) ... OUTLAW (red), where you stand, and what that makes you
  const w = 118 * u, x0 = 14 * u, y = SH - 24 * u, r = DEC.repShow, mx = x0 + w * (r + 1) / 2;
  ctx.globalAlpha = 0.8; ctx.fillStyle = 'rgba(8,10,16,0.8)'; ctx.fillRect(x0 - 2 * u, y - 5 * u, w + 4 * u, 10 * u);
  const gr = ctx.createLinearGradient(x0, 0, x0 + w, 0); gr.addColorStop(0, '#7fe3ff'); gr.addColorStop(0.5, '#c9ced8'); gr.addColorStop(1, '#ff6b5e');
  ctx.globalAlpha = 0.9; ctx.fillStyle = gr; ctx.fillRect(x0, y - 3 * u, w, 6 * u);
  ctx.globalAlpha = 1; ctx.fillStyle = '#ffffff'; ctx.fillRect(mx - 2 * u, y - 7 * u, 4 * u, 14 * u);
  ctx.strokeStyle = 'rgba(8,10,16,0.9)'; ctx.lineWidth = 1.5 * u; ctx.strokeRect(mx - 2 * u, y - 7 * u, 4 * u, 14 * u);
  text(repName(r), x0, y - 14 * u, 10, r < -0.2 ? '#7fe3ff' : r > 0.2 ? '#ff6b5e' : '#e9edf5', 0.95, 'left');
  ctx.globalAlpha = 1; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
}
