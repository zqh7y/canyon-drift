// ---- the checkpoint banner: the lot's seal (関, a checkpoint on the old roads) stamped in as the car slides into its bay
function drawCpBanner() {
  const t = 2.8 - CP.bannerT, a = Math.min(1, CP.bannerT * 1.5, t * 3);
  drawBanner('Checkpoint', 'Progress saved', INK.paper, t, Math.max(0, a), '関');
}
// ---- the shop, while the car waits in its bay: a wash of ink brushed up over the bottom of the screen (a stroke of
// vermilion along its top edge), the three tabs painted on as words (the open one on a vermilion stroke), what's in the
// tab, and Go at the foot on a stroke of vermilion. All painted here; the see-through buttons over it (shopSync) take
// the taps and the keys. Prices: gold on a gold stroke when you can pay, faint when you can't.
const SHOPL = { top: 0.4, tabs: 26, rows0: 34, rowMin: 42, rowMax: 60, goB: 42, goH: 50, gap: 10, side: 14, seal: 34, priceW: 96 };   // (u)
const SHOP_TABS = ['Tune', 'Garage', 'Rebirth'];
function shopTopFrac() { const H = SH / PX; return Math.min(SHOPL.top, 1 - (SHOPL.tabs + SHOPL.rows0 + UPG.length * SHOPL.rowMin + SHOPL.gap + SHOPL.goH + SHOPL.goB) / H); }
function shopLayout() {
  const W = SW / PX, H = SH / PX, top = Math.round(H * shopTopFrac()), e = 1 - Math.pow(1 - CP.open, 3);
  const tabY = top + SHOPL.tabs, goY = H - SHOPL.goB, y0 = tabY + SHOPL.rows0, y1 = goY - SHOPL.goH / 2 - SHOPL.gap;
  return { W, H, top, slide: (1 - e) * (H - top + 40), tabY, goY, y0, y1, rowH: clamp((y1 - y0) / UPG.length, SHOPL.rowMin, SHOPL.rowMax),
    cw: (W - 2 * SHOPL.side) / 3, gw: Math.min(W - 2 * SHOPL.side, 280) };
}
function rebLayout(L) { const y = L.y0 + 34, my = y + 112; return { y, my, by: my + 56, bw: Math.min(L.W - 2 * SHOPL.side, 240) }; }
function drawShop() {
  const u = PX, L = shopLayout(), a = clamp(CP.open * 1.6, 0, 1), dy = L.slide, sw = Math.ceil(L.W * 1.6 / 16) * 16;
  // the wash: long strokes (their dry tails run off the sides), every other one brushed the other way
  drawStroke(inkStroke(sw, 12, 249, INK.shu), -20 * u, (L.top - 28 + dy) * u, 0.006, a);
  for (let k = 0, n = Math.ceil((L.H - L.top + 30) / 38) + 1; k < n; k++) {
    const s = inkStroke(sw, 64, 250 + (k % 4), INK.ink), y = (L.top + 8 + k * 38 + dy) * u;
    if (k % 2) drawStrokeOut(s, (L.W + 20) * u, y, -1, 0.96 * a, 1); else drawStroke(s, -20 * u, y, 0.004 * ((k % 3) - 1), 0.96 * a);
  }
  // the tabs
  for (let i = 0; i < 3; i++) {
    const x = SHOPL.side + L.cw * (i + 0.5), on = CP.tab === i, y = L.tabY + dy;
    if (on) { const tw = Math.ceil((inkMeasure(SHOP_TABS[i], 15) + 28) / 8) * 8; drawStroke(inkStroke(tw, 10, 240 + i, INK.shu), (x - tw / 2 - 2) * u, (y + 10) * u, -0.012, a); }
    inkText(SHOP_TABS[i], x * u, y * u, 15, INK.paper, a * (on ? 1 : 0.5));
  }
  if (CP.tab === 0) shopTune(L, a); else if (CP.tab === 1) shopGarage(L, a); else shopRebirth(L, a);
  // Go
  const gx = (L.W - L.gw) / 2, gy = L.goY + dy;
  drawStroke(inkStroke(Math.ceil(L.gw / 16) * 16, 46, 231, INK.shu), gx * u, gy * u, -0.01, a);
  drawSeal(inkSeal(38, 232, INK.gold), (gx + 30) * u, gy * u, -0.1, 1, a); sealText('出', 22, INK.ink, HUDF.yuji);
  inkText('Go', (gx + 60) * u, gy * u, 22, INK.paper, a, 'left');
  hudReset();
}
function shopPrice(t, x, y, can, maxed, a, seed) {     // a price (or what a tap does) on a stroke: gold you can, faint you can't
  const u = PX, w = SHOPL.priceW, cx = (x + w * 0.45) * u;
  if (maxed) { inkText(t, cx, y * u, 13, INK.gold, a); return; }
  drawStroke(inkStroke(w, 30, seed, can ? INK.gold : INK.paper, true), x * u, y * u, -0.01, a * (can ? 0.95 : 0.13));
  if (can) { rotT(cx, y * u, -0.01, 1); ctx.globalAlpha = a; sealText(t, 13, INK.ink); } else inkText(t, cx, y * u, 13, INK.paper, a * 0.5);
}
// the tune: a row each, its seal (gold once it's at the top level), its name and level, what the next level gives, the price
function shopTune(L, a) {
  const u = PX, tx = SHOPL.side + SHOPL.seal + 12, px = L.W - SHOPL.side - SHOPL.priceW, lw = inkMeasure('Lv', 9);
  for (let i = 0; i < UPG.length; i++) {
    const q = UPG[i], y = L.y0 + L.rowH * (i + 0.5) + L.slide, lv = upgLv(q.id), maxed = upgMaxed(q), bt = T - (ECON.buyT[q.id] || -9);
    const sx = (SHOPL.side + SHOPL.seal / 2) * u, col = maxed ? INK.gold : INK.shu;
    inkSpatter(sx, y * u, 300 + i * 7 + lv, col, (bt - 0.05) / 0.45, a, 17, 10, 6, 1.8);
    drawSeal(inkSeal(SHOPL.seal, 30 + i, col), sx, y * u, -0.08 + (i % 3) * 0.06, slapS(bt, 1.8, 0.18, 1.2), a);
    sealText(q.kan, 19, maxed ? INK.ink : INK.paper, HUDF.yuji);
    const nw = inkMeasure(q.name, 13);
    inkText(q.name, tx * u, (y - 8) * u, 13, INK.paper, a, 'left');
    inkText('Lv', (tx + nw + 8) * u, (y - 7.5) * u, 9, INK.shu, a, 'left');
    inkText(String(lv), (tx + nw + 11 + lw) * u, (y - 8) * u, 13, bt < 0.7 ? mixC(INK.gold, INK.paper, bt / 0.7) : INK.paper, a, 'left');
    const line = upgLine(q), es = Math.min(10.5, 10.5 * (px - 8 - tx) / inkMeasure(line, 10.5));
    inkText(line, tx * u, (y + 9.5) * u, es, INK.paper, a * 0.92, 'left');
    shopPrice(maxed ? 'Max' : fmtMoney(upgPrice(q)), px, y, canBuy(q), maxed, a, 40 + i);
  }
}
// the garage: the three cars side by side, nose up (in their own colours; the ones still to buy dimmed), what each pays
function shopGarage(L, a) {
  const u = PX, y0 = L.y0 + L.slide, ch = clamp(L.y1 - L.y0 - 112, 56, 100);
  for (let i = 0; i < GARAGE.length; i++) {
    const c = GARAGE[i], x = SHOPL.side + L.cw * (i + 0.5), own = ECON.own[i], on = carIdx === i, bt = T - (ECON.buyT['car' + i] || -9), art = CARS && CARS[i];
    if (art) {
      const h = ch * u; let m = art.mips[0];
      for (const q of art.mips) if (q.height >= h) m = q;
      const w = h * m.width / m.height, my = (y0 + 4) * u + h / 2;
      inkSpatter(x * u, my, 360 + i, INK.gold, (bt - 0.05) / 0.5, a, ch * 0.5, 16, 9, 2.4);
      ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = a * (own ? 1 : 0.42); ctx.drawImage(m, x * u - w / 2, (y0 + 4) * u, w, h);
    }
    const ty = y0 + ch + 26;
    inkText(c.name, x * u, ty * u, 13, INK.paper, a);
    inkText('Points ×' + c.mult, x * u, (ty + 18) * u, 10.5, INK.paper, a * 0.92);
    const by = ty + 48;
    if (on) inkText('Driving', x * u, by * u, 13, INK.gold, a);
    else shopPrice(own ? 'Drive' : fmtMoney(c.price), x - SHOPL.priceW * 0.45, by, own || carCanBuy(i), false, a, 60 + i);
  }
}
// rebirth: its seal (gold once you can), what you earn now, what it costs you and what it gives, how near you are, the
// button (tap twice: the first arms it, in vermilion, for three seconds)
function shopRebirth(L, a) {
  const u = PX, R = rebLayout(L), dy = L.slide, need = rebNeed(), f = clamp(SCORE.total / need, 0, 1), can = f >= 1, bt = T - ECON.rebT;
  const y = R.y + dy, sx = (SHOPL.side + 38) * u, tx = SHOPL.side + 86;
  inkSpatter(sx, y * u, 333 + ECON.reb, INK.gold, (bt - 0.05) / 0.5, a, 38, 20, 10, 3);
  drawSeal(inkSeal(66, 331, can ? INK.gold : INK.shu), sx, y * u, -0.08, slapS(bt, 2, 0.18, 1.1), a);
  sealText('転', 38, can ? INK.ink : INK.paper, HUDF.yuji);
  inkText('Rebirth', tx * u, (y - 12) * u, 22, INK.paper, a, 'left');
  inkText('You earn ×' + rebMult() + ' now', tx * u, (y + 13) * u, 10.5, INK.gold, a, 'left');
  const room = L.W - 2 * SHOPL.side;
  for (const [k, t] of [[0, 'Your cash and Tune levels go back to zero.'], [1, 'Cars stay, and you earn ×' + (rebMult() + 1) + ' after.']])
    inkText(t, SHOPL.side * u, (y + 56 + k * 18) * u, Math.min(10.5, 10.5 * room / inkMeasure(t, 10.5)), INK.paper, a * 0.92, 'left');
  const my = R.my + dy;
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 0.34 * a; ctx.fillStyle = INK.paper; ctx.fillRect(SHOPL.side * u, (my - 0.6) * u, room * u, 1.2 * u);
  drawStrokeOut(inkStroke(Math.ceil(room / 8) * 8, 12, 335, INK.gold, true), SHOPL.side * u, my * u, 1, a, f);
  inkText(fmtMoney(Math.min(SCORE.total, need)) + ' of ' + fmtMoney(need), (L.W / 2) * u, (my + 18) * u, 10.5, INK.paper, a * 0.92);
  const bx = (L.W - R.bw) / 2, by = R.by + dy, cx = (bx + R.bw * 0.45) * u, sw = Math.ceil(R.bw / 16) * 16;
  if (ECON.armT > 0) { drawStroke(inkStroke(sw, 40, 337, INK.shu), bx * u, by * u, -0.01, a); inkText('Tap again to rebirth', cx, by * u, 15, INK.paper, a); }
  else {
    drawStroke(inkStroke(sw, 40, 336, can ? INK.gold : INK.paper, true), bx * u, by * u, -0.01, a * (can ? 0.95 : 0.13));
    if (can) { rotT(cx, by * u, -0.01, 1); ctx.globalAlpha = a; sealText('Rebirth', 15, INK.ink); } else inkText('Rebirth', cx, by * u, 15, INK.paper, a * 0.5);
  }
}
// ---- back after a while: the night shift's pay, a seal stamped in over the dimmed game, the pay on a stroke of ink
// under it, Collect under that
function awayLayout() { const H = SH / PX, y = Math.round(H * 0.36); return { y, ay: y + 82, by: y + 146, bw: 200 }; }
function drawAway() {
  const w = ECON.away, u = PX, cx = SW / 2, Lw = awayLayout(), t = w.t, a = w.out ? Math.max(0, 1 - w.out / 0.35) : clamp(t * 3, 0, 1), y = Lw.y * u;
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 0.55 * a; ctx.fillStyle = INK.ink; ctx.fillRect(0, 0, SW, SH);
  const title = 'Night shift', sub = 'Your driver drifted on for ' + fmtDur(w.sec), sub2 = w.capped ? 'The night shift pays for up to ' + awayCapH() + ' h' : '';
  const tw = Math.max(inkMeasure(title, 22), inkMeasure(sub, 10.5), sub2 ? inkMeasure(sub2, 10.5) : 0), x0 = cx - (86 + tw) * u / 2, sx = x0 + 34 * u;
  drawStroke(inkStroke(Math.ceil((tw + 52) / 16) * 16, sub2 ? 74 : 62, 271, INK.ink), x0 + 64 * u, y + 4 * u, -0.02, 0.92 * a, clamp((t - 0.1) / 0.25, 0, 1));
  inkSpatter(sx, y, 272, INK.gold, (t - 0.14) / 0.6, a, 38, 20, 10, 3.2);
  drawSeal(inkSeal(66, 273, INK.gold), sx, y, 0.06, slapS(t, 2.2, 0.16, 1.1), a * clamp(t * 12, 0, 1));
  sealText('夜', 38, INK.ink, HUDF.yuji);
  const ta = a * clamp((t - 0.12) * 6, 0, 1);
  inkText(title, x0 + 84 * u, y - (sub2 ? 16 : 9) * u, 22, INK.gold, ta, 'left');
  inkText(sub, x0 + 85 * u, y + (sub2 ? 7 : 15) * u, 10.5, INK.paper, ta * 0.92, 'left');
  if (sub2) inkText(sub2, x0 + 85 * u, y + 23 * u, 10.5, INK.paper, ta * 0.92, 'left');
  const s = '+' + fmtMoney(w.amt), len = Math.ceil((inkMeasure(s, 32) + 50) / 16) * 16, hx = cx - len * u / 2, ay = Lw.ay * u, rev = clamp((t - 0.3) / 0.25, 0, 1);
  drawStroke(inkStroke(len + 8, 40, 12, INK.shu), hx + 10 * u, ay + 9 * u, 0.012, 0.95 * a, rev);
  drawStroke(inkStroke(len, 50, 11, INK.ink), hx, ay, -0.025, 0.94 * a, rev);
  inkText(s, hx + 24 * u, ay + u, 32, INK.gold, a * clamp((rev - 0.6) * 2.5, 0, 1), 'left');
  const bx = cx - Lw.bw * u / 2, by = Lw.by * u, ca = a * clamp((t - 0.5) * 4, 0, 1);
  drawStroke(inkStroke(Lw.bw, 40, 274, INK.gold, true), bx, by, -0.01, 0.95 * ca);
  rotT(bx + Lw.bw * 0.45 * u, by, -0.01, 1); ctx.globalAlpha = ca; sealText('Collect', 15, INK.ink);
  hudReset();
}
// the buttons that take the taps and the keys over the painted shop and card: real buttons, see-through (the painting
// shows), in the overlay the lab's buttons live in. Keys on them never reach the game (no hold, no lab).
const HB = { shop: null, away: null, tabs: [], rows: [], cars: [], reb: null, go: null, collect: null };
function hbBox(label) {
  const el = document.createElement('div');
  el.setAttribute('role', 'dialog'); el.setAttribute('aria-label', label);
  el.style.cssText = 'position:absolute;left:0;top:0;width:100%;height:100%;pointer-events:none;display:none';
  for (const ev of ['pointerdown', 'keydown', 'keyup']) el.addEventListener(ev, e => e.stopPropagation());
  labBox.appendChild(el);
  return el;
}
function hbButton(parent, onTap, role) {
  const b = document.createElement('button');
  b.type = 'button'; if (role) b.setAttribute('role', role);
  b.style.cssText = 'position:absolute;display:none;pointer-events:auto;background:transparent;border:0;padding:0;margin:0;color:transparent;cursor:pointer;' +
    'touch-action:manipulation;-webkit-tap-highlight-color:transparent;border-radius:10px';
  b.addEventListener('click', e => { e.stopPropagation(); onTap(); });
  parent.appendChild(b);
  return b;
}
function hbAttr(b, k, v) { if (b.getAttribute(k) !== v) b.setAttribute(k, v); }
function hbSet(b, show, x, y, w, h, label, off) {      // (u, from the canvas's top left)
  const d = show ? 'block' : 'none';
  if (b.style.display !== d) b.style.display = d;
  if (!show) return;
  const k = Math.round(x) + ',' + Math.round(y) + ',' + Math.round(w) + ',' + Math.round(h);
  if (b._k !== k) { b._k = k; Object.assign(b.style, { left: Math.round(x) + 'px', top: Math.round(y) + 'px', width: Math.round(w) + 'px', height: Math.round(h) + 'px' }); }
  hbAttr(b, 'aria-label', label); hbAttr(b, 'aria-disabled', off ? 'true' : 'false');
}
function shopSync() {
  const open = CP.state === 'wait' && CP.open > 0.85 && !LAB.on, away = !!(ECON.away && !ECON.away.out && ECON.away.t > 0.5);
  if (!HB.shop) {
    if (!open && !away) return;
    HB.shop = hbBox('Checkpoint shop'); HB.away = hbBox('Night shift');
    const tl = document.createElement('div'); tl.setAttribute('role', 'tablist'); tl.setAttribute('aria-label', 'Shop'); HB.shop.appendChild(tl);
    HB.tabs = SHOP_TABS.map((n, i) => hbButton(tl, () => { CP.tab = i; ECON.armT = 0; }, 'tab'));
    HB.rows = UPG.map(q => hbButton(HB.shop, () => buyUpg(q)));
    HB.cars = GARAGE.map((c, i) => hbButton(HB.shop, () => carTap(i)));
    HB.reb = hbButton(HB.shop, rebirthTap); HB.go = hbButton(HB.shop, cpGo); HB.collect = hbButton(HB.away, awayCollect);
  }
  const vis = (el, v) => { const d = v ? 'block' : 'none'; if (el.style.display !== d) el.style.display = d; };
  vis(HB.shop, open && !away); vis(HB.away, away);
  const lab = open || away || CP.open > 0 || !!ECON.away ? 'none' : '';
  if (labBtn.style.display !== lab) labBtn.style.display = lab;          // (it sits where Go does)
  if (away) { const Lw = awayLayout(); hbSet(HB.collect, true, SW / PX / 2 - Lw.bw / 2, Lw.by - 22, Lw.bw, 44, 'Collect ' + fmtMoney(ECON.away.amt)); }
  if (!open || away) return;
  const L = shopLayout(), R = rebLayout(L), side = SHOPL.side;
  HB.tabs.forEach((b, i) => { hbSet(b, true, side + L.cw * i, L.tabY - 17, L.cw, 34, SHOP_TABS[i]); hbAttr(b, 'aria-selected', CP.tab === i ? 'true' : 'false'); });
  UPG.forEach((q, i) => hbSet(HB.rows[i], CP.tab === 0, side, L.y0 + L.rowH * i + 2, L.W - 2 * side, L.rowH - 4,
    q.name + ', level ' + upgLv(q.id) + '. ' + upgLine(q) + '. ' + (upgMaxed(q) ? 'Top level' : 'Buy for ' + fmtMoney(upgPrice(q))), !canBuy(q)));
  GARAGE.forEach((c, i) => hbSet(HB.cars[i], CP.tab === 1, side + L.cw * i + 2, L.y0, L.cw - 4, L.y1 - L.y0,
    c.name + ', points ×' + c.mult + '. ' + (carIdx === i ? 'Driving' : ECON.own[i] ? 'Drive it' : 'Buy for ' + fmtMoney(c.price)), carIdx === i || (!ECON.own[i] && !carCanBuy(i))));
  hbSet(HB.reb, CP.tab === 2, (L.W - R.bw) / 2, R.by - 22, R.bw, 44, ECON.armT > 0 ? 'Tap again to rebirth' : 'Rebirth, needs ' + fmtMoney(rebNeed()), SCORE.total < rebNeed());
  hbSet(HB.go, true, (L.W - L.gw) / 2, L.goY - SHOPL.goH / 2, L.gw, SHOPL.goH, 'Go');
}
