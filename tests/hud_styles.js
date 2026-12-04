// ================================================================ the HUD, in three looks to choose between
// ?hud=sticker, ?hud=pro, ?hud=touge (?hud=dash: the dashboard one before them). All three keep the same places: the
// total at the top, the drift you're in under it with the combo, the five stars top right with the meter under them
// (busted to the left, away to the right) and what's going on, the verdict and the stage banners in the middle.
// Fonts, SIL Open Font License 1.1 (assets/hud_fonts_OFL.txt): Kanit (Copyright 2020 The Kanit Project Authors),
// Barlow Condensed (Copyright 2017 The Barlow Project Authors), Dela Gothic One (Copyright 2020 The Dela Gothic
// Project Authors), Yuji Boku (Copyright 2021 The Yuji Project Authors; cut down to the few kanji used here).
const HUD_STYLE = (() => { try { const s = new URLSearchParams(location.search).get('hud'); return ['sticker', 'pro', 'touge', 'dash'].indexOf(s) >= 0 ? s : 'sticker'; } catch (e) { return 'sticker'; } })();
const HUDF = { kanit: "HudKanit, 'Arial Black', Impact, sans-serif", barlow: "HudBarlow, 'Arial Narrow', sans-serif",
  dela: "HudDela, 'Arial Black', sans-serif", yuji: "HudYuji, 'Yu Mincho', 'Hiragino Mincho ProN', serif" };
if (typeof FontFace !== 'undefined' && typeof document !== 'undefined' && document.fonts)
  for (const [fam, file, style, weight] of [['HudKanit', 'kanit_900i', 'italic', '900'], ['HudKanit', 'kanit_800i', 'italic', '800'], ['HudBarlow', 'barlow_800i', 'italic', '800'],
    ['HudBarlow', 'barlow_600i', 'italic', '600'], ['HudDela', 'dela', 'normal', '400'], ['HudYuji', 'yuji', 'normal', '400']])
    try { new FontFace(fam, 'url(assets/hud_' + file + '.woff2)', { style, weight }).load().then(f => document.fonts.add(f), () => {}); } catch (e) { /* the fallbacks will do */ }
const HUDL = { tot: 22, hero: 94, pop: 138, star: 22, bar: 46, stat: 63, verd: 192 };      // where things sit (u from the top)
const backOut = (t, k = 2.2) => { t = clamp(t, 0, 1) - 1; return 1 + (k + 1) * t * t * t + k * t * t; };
const slapS = (t, from, dur, k) => t >= dur ? 1 : t <= 0 ? from : from + (1 - from) * backOut(t / dur, k);   // put on big, settling with a little squash
function rotT(x, y, r, s) { const c = Math.cos(r) * s, n = Math.sin(r) * s; ctx.setTransform(c, n, -n, c, x, y); }
function lgrad(x0, y0, x1, y1, stops) { const g = ctx.createLinearGradient(x0, y0, x1, y1); for (const [o, c] of stops) g.addColorStop(o, c); return g; }
function rrectOn(g, x, y, w, h, r) {
  r = Math.max(0, Math.min(r, w / 2, h / 2)); g.beginPath(); g.moveTo(x + r, y);
  g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath();
}
const rrect = (x, y, w, h, r) => rrectOn(ctx, x, y, w, h, r);
function starPts(R, k) { const p = []; for (let i = 0; i < 10; i++) { const an = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? R * k : R; p.push([Math.cos(an) * r, Math.sin(an) * r]); } return p; }
function polyPath(p) { const P = new Path2D(); p.forEach(([x, y], i) => i ? P.lineTo(x, y) : P.moveTo(x, y)); P.closePath(); return P; }
const hexRGB = h => { const n = parseInt(h.slice(1), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; };
function mixC(a, b, t) { const A = hexRGB(a), B = hexRGB(b), q = clamp(t, 0, 1); return 'rgb(' + Math.round(A[0] + (B[0] - A[0]) * q) + ',' + Math.round(A[1] + (B[1] - A[1]) * q) + ',' + Math.round(A[2] + (B[2] - A[2]) * q) + ')'; }
function seeded(seed) { let a = seed | 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const copMsg = () => COP.bust > 0.45 ? ['Pull over!', 'bust'] : !COP.seen ? ['Police on the way', 'warn'] : COP.sightNow ? ['They can see you', 'seen'] : ['Losing them…', 'esc'];
const verdictY = () => (DIRT.toastT > 0 || LAB.newsT > 0 ? HUDL.verd + 74 : HUDL.verd) * PX;
const popKind = c => c === DASH.teal ? 'good' : c === DASH.amber ? 'warn' : c === '#ff6a5e' ? 'bad' : '';
const STAGE_KANJI = ['峠', '泥', '桜'];

// ---- sticker: every bit of it a die-cut vinyl sticker slapped on the glass, like the decals all over a drift car (the
// print, a dark keyline round it, the white border it was cut along, its shadow), each stuck on a little crooked
const STK = { white: '#fbf7ee', ink: '#17120e', shade: 'rgba(0,0,0,0.5)', red: '#ff3a2f', cyan: '#33d8ff', amber: '#ffb12e', gold: '#ffd21a' };
const STK_FILL = { score: [[0, '#fff8b0'], [0.42, '#ffd21a'], [1, '#ff7f1a']], red: [[0, '#ffb8ae'], [0.42, '#ff3a2f'], [1, '#b30f13']], cyan: [[0, '#e0fcff'], [0.42, '#33d8ff'], [1, '#0d78c8']] };
const FOIL = { gold: [[0, '#fff8d2'], [0.3, '#ffd640'], [0.55, '#e69a00'], [0.8, '#ffd23a'], [1, '#a86b00']],
  red: [[0, '#ffd9d2'], [0.3, '#ff5a46'], [0.55, '#d0140f'], [0.8, '#ff4836'], [1, '#860604']],
  blue: [[0, '#dbe9ff'], [0.3, '#5c97ff'], [0.55, '#1747d6'], [0.8, '#4a86ff'], [1, '#0a2a8c']] };
const stkFont = (size, w) => 'italic ' + (w || 900) + ' ' + Math.round(size * PX) + 'px ' + HUDF.kanit;
const stkCol = c => ({ good: STK.cyan, warn: STK.amber, bad: STK.red })[popKind(c)] || c;
function stkMeasure(t, size, w) { ctx.font = stkFont(size, w); return ctx.measureText(t).width / PX; }
function stkText(t, x, y, size, fill, o) {
  o = o || {}; const u = PX, a = o.a === undefined ? 1 : o.a;
  if (!(a > 0.003)) return;
  const px = Math.round(size * u), key = Math.max(1, px * 0.06), cut = Math.max(2, px * (o.cut || 0.13)), dy = -px * 0.04;
  rotT(x, y, o.r || 0, o.s || 1);
  ctx.font = stkFont(size, o.w); ctx.textAlign = o.al || 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  ctx.lineWidth = 2 * (key + cut);
  ctx.globalAlpha = a * 0.6; ctx.strokeStyle = STK.shade; ctx.strokeText(t, 0.6 * u, dy + 2.8 * u);
  ctx.globalAlpha = a; ctx.strokeStyle = STK.white; ctx.strokeText(t, 0, dy);
  ctx.lineWidth = 2 * key; ctx.strokeStyle = STK.ink; ctx.strokeText(t, 0, dy);
  ctx.fillStyle = Array.isArray(fill) ? lgrad(0, -px * 0.4, 0, px * 0.42, fill) : fill; ctx.fillText(t, 0, dy);
  const sh = o.sheen === undefined || o.sheen < 0 ? -1 : o.sheen % 1;     // now and then the vinyl catches the light
  if (sh >= 0 && sh < 0.35) {
    const w = ctx.measureText(t).width, x0 = ctx.textAlign === 'center' ? -w / 2 : ctx.textAlign === 'right' ? -w : 0, bx = x0 - px * 0.5 + (w + px) * sh / 0.35;
    ctx.save(); ctx.beginPath(); ctx.moveTo(bx + px * 0.25, -px); ctx.lineTo(bx + px * 0.55, -px); ctx.lineTo(bx + px * 0.05, px); ctx.lineTo(bx - px * 0.25, px); ctx.closePath(); ctx.clip();
    ctx.globalAlpha = a * 0.6; ctx.fillStyle = '#ffffff'; ctx.fillText(t, 0, dy); ctx.restore();
  }
}
// a small black label with the same white border round it; its frame stays set for what goes on it (plateText)
function stkPlate(x, y, w, h, a, r, s) {
  if (!(a > 0.003)) return false;
  const u = PX, c = 2.4 * u, q = h * 0.34;
  rotT(x, y, r || 0, s || 1);
  ctx.globalAlpha = a * 0.6; ctx.fillStyle = STK.shade; rrect(-w / 2 - c + 0.6 * u, -h / 2 - c + 2.8 * u, w + 2 * c, h + 2 * c, q + c); ctx.fill();
  ctx.globalAlpha = a; ctx.fillStyle = STK.white; rrect(-w / 2 - c, -h / 2 - c, w + 2 * c, h + 2 * c, q + c); ctx.fill();
  ctx.fillStyle = STK.ink; rrect(-w / 2, -h / 2, w, h, q); ctx.fill();
  return true;
}
function plateText(t, x, size, col, al, w) { ctx.font = stkFont(size, w || 800); ctx.textAlign = al || 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = col; ctx.fillText(t, x, -size * PX * 0.04); }
// the combo: a round sticker, red (gold once it's topped out)
function stkBadge(x, y, k, s, r, a) {
  const u = PX, R = 16.5 * u, c = 3 * u, max = k >= 9;
  rotT(x, y, r, s);
  ctx.globalAlpha = a * 0.6; ctx.fillStyle = STK.shade; ctx.beginPath(); ctx.arc(0.6 * u, 2.8 * u, R + c + u, 0, Math.PI * 2); ctx.fill();
  ctx.globalAlpha = a; ctx.fillStyle = STK.white; ctx.beginPath(); ctx.arc(0, 0, R + c + u, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = STK.ink; ctx.beginPath(); ctx.arc(0, 0, R + u, 0, Math.PI * 2); ctx.fill();
  const g = ctx.createRadialGradient(-R * 0.35, -R * 0.45, R * 0.05, 0, 0, R * 1.05);
  for (const [o, cc] of max ? [[0, '#fff6c8'], [0.45, '#ffcf2e'], [1, '#c98100']] : [[0, '#ff8a70'], [0.5, '#ff3a2f'], [1, '#b3121a']]) g.addColorStop(o, cc);
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, R, 0, Math.PI * 2); ctx.fill();
  ctx.font = stkFont(19); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.globalAlpha = a * 0.35; ctx.fillStyle = '#000'; ctx.fillText('x' + k, 0.4 * u, 0.6 * u);
  ctx.globalAlpha = a; ctx.fillStyle = max ? STK.ink : STK.white; ctx.fillText('x' + k, 0, -0.8 * u);
}
let STK_STAR = null, STK_STAR_R = 0;
function stkStar(x, y, R, r, s, a, foil) {
  const u = PX;
  if (STK_STAR_R !== R) { STK_STAR = polyPath(starPts(R, 0.5)); STK_STAR_R = R; }
  const P = STK_STAR, key = 1.2 * u, cut = 2.6 * u;
  rotT(x, y, r, s); ctx.lineJoin = 'round';
  if (!foil) {      // not won yet: where the sticker will go, its cut line dashed on the backing
    ctx.globalAlpha = a * 0.3; ctx.fillStyle = '#000'; ctx.fill(P);
    ctx.globalAlpha = a * 0.75; ctx.setLineDash([2.4 * u, 2 * u]); ctx.lineWidth = 1.3 * u; ctx.strokeStyle = STK.white; ctx.stroke(P); ctx.setLineDash([]);
    return;
  }
  ctx.lineWidth = 2 * (key + cut);
  ctx.save(); ctx.translate(0.6 * u, 2.8 * u); ctx.globalAlpha = a * 0.6; ctx.strokeStyle = ctx.fillStyle = STK.shade; ctx.stroke(P); ctx.fill(P); ctx.restore();
  ctx.globalAlpha = a; ctx.strokeStyle = ctx.fillStyle = STK.white; ctx.stroke(P); ctx.fill(P);
  ctx.lineWidth = 2 * key; ctx.strokeStyle = STK.ink; ctx.stroke(P);
  ctx.fillStyle = lgrad(-R, -R, R * 0.8, R, FOIL[foil]); ctx.fill(P);
  ctx.globalAlpha = a * 0.7; ctx.fillStyle = '#ffffff';            // a glint on the foil
  ctx.beginPath(); ctx.ellipse(-R * 0.22, -R * 0.38, R * 0.2, R * 0.09, -0.6, 0, Math.PI * 2); ctx.fill();
}
function stkBar(xc, y, W, H, bust, esc, a, r) {
  const u = PX, c = 2.6 * u, k = 1.2 * u;
  rotT(xc, y, r, 1);
  ctx.globalAlpha = a * 0.6; ctx.fillStyle = STK.shade; rrect(-W / 2 - c + 0.6 * u, -H / 2 - c + 2.8 * u, W + 2 * c, H + 2 * c, H / 2 + c); ctx.fill();
  ctx.globalAlpha = a; ctx.fillStyle = STK.white; rrect(-W / 2 - c, -H / 2 - c, W + 2 * c, H + 2 * c, H / 2 + c); ctx.fill();
  ctx.fillStyle = STK.ink; rrect(-W / 2, -H / 2, W, H, H / 2); ctx.fill();
  const iw = W - 2 * k - 2 * u, ih = H - 2 * k - 2 * u, hw = iw / 2;
  ctx.save(); rrect(-iw / 2, -ih / 2, iw, ih, ih / 2); ctx.clip();
  ctx.fillStyle = '#3a322b'; ctx.fillRect(-iw / 2, -ih / 2, iw, ih);
  if (bust > 0) { ctx.fillStyle = lgrad(0, -ih / 2, 0, ih / 2, [[0, '#ff8a7a'], [0.5, STK.red], [1, '#b8121a']]); ctx.fillRect(-hw * bust, -ih / 2, hw * bust, ih); }
  if (esc > 0) { ctx.fillStyle = lgrad(0, -ih / 2, 0, ih / 2, [[0, '#b2f2ff'], [0.5, STK.cyan], [1, '#0f88d6']]); ctx.fillRect(0, -ih / 2, hw * esc, ih); }
  ctx.globalAlpha = a * 0.2; ctx.strokeStyle = '#000'; ctx.lineWidth = 2.4 * u;            // hazard stripes, running
  const sp = 7 * u, off = (T * 22 * u) % sp; ctx.beginPath();
  for (let xx = -iw / 2 - ih + off; xx < iw / 2 + ih; xx += sp) { ctx.moveTo(xx, ih / 2); ctx.lineTo(xx + ih, -ih / 2); }
  ctx.stroke(); ctx.restore();
  ctx.globalAlpha = a; ctx.fillStyle = STK.white; ctx.fillRect(-0.8 * u, -H / 2 - 1.5 * u, 1.6 * u, H + 3 * u);
}
function stickerScore() {
  const u = PX, cx = SW / 2, live = SCORE.chain > 1, k = SCORE.combo, lost = !live && SCORE.lost;
  // the total: a black label at the top, white figures; it jumps when points land on it
  const tot = fmtN(SCORE.odo), tw = stkMeasure(tot, 14, 900), lw = stkMeasure('Total', 9.5, 800), pw = lw + tw + 22;
  if (stkPlate(cx, HUDL.tot * u, pw * u, 21 * u, 1, -0.025, 1 + 0.16 * SCORE.odoPulse)) { plateText('Total', (-pw / 2 + 8) * u, 9.5, STK.gold, 'left', 800); plateText(tot, (pw / 2 - 8) * u, 14, STK.white, 'right', 900); }
  // the drift you're in: slapped on when it starts, the combo beside it (slapped on again every link)
  if (live || lost) {
    const str = fmtN(live ? SCORE.shown : SCORE.lost.v), bw = live && k > 1 ? 42 : 0;
    let size = 46, nw = stkMeasure(str, size); const maxW = SW / u - 40;
    if (nw + bw > maxW) { size *= maxW / (nw + bw); nw = stkMeasure(str, size); }
    const W = nw + bw, y = HUDL.hero * u;
    let s = 1, r = -0.04, dy = 0, a = 1;
    if (live) s = slapS(SCORE.liveT, 1.5, 0.3) * (1 + 0.07 * SCORE.pulse * SCORE.pulse);
    else { const q = SCORE.lost.t / 0.55; dy = 80 * u * q * q; r += 0.6 * q; a = 1 - q * q; }      // crashed: it comes unstuck and falls off
    stkText(str, cx + (-W / 2 + nw / 2) * u, y + dy, size, lost ? STK_FILL.red : STK_FILL.score, { r, s, a, sheen: T * 0.2 });
    if (bw) stkBadge(cx + (W / 2 - bw / 2 + 3) * u, y - 10 * u, k, slapS((1 - SCORE.pulse) / 3, 1.6, 0.26), 0.16 + (k % 2 ? 0.06 : -0.05), 1);
  }
  // banked: it flies up onto the total
  if (SCORE.fly) {
    const f = clamp(SCORE.fly.t / 0.42, 0, 1), e = f * f * (3 - 2 * f), a = SCORE.fly.t < 0.42 ? 1 : Math.max(0, 1 - (SCORE.fly.t - 0.42) / 0.12);
    stkText('+' + fmtN(SCORE.fly.v), cx, (HUDL.hero + (HUDL.tot - HUDL.hero) * e) * u, 40, STK_FILL.score, { r: -0.04 + 0.3 * Math.sin(e * Math.PI), s: 1 - 0.6 * e, a });
  }
  for (const p of SCORE.pops) {
    const q = p.t / 1.3, a = q < 0.8 ? 1 : 1 - (q - 0.8) / 0.2, size = p.big ? 13.5 : 12, w = stkMeasure(p.text, size, 800) + 18;
    if (stkPlate(cx + p.x * SW, (HUDL.pop + (p.big ? 5 : 0) - q * 10) * u, w * u, (size + 9) * u, Math.max(0, a), p.x > 0 ? 0.04 : -0.04, slapS(p.t, 1.45, 0.24))) plateText(p.text, 0, size, stkCol(p.col), 'center', 800);
  }
}
function stickerPolice(a) {
  const u = PX, n = 5, R = 10.5 * u, sp = 23.5 * u, xR = SW - 15 * u, y = HUDL.star * u;
  const fl = (T * 2.4) % 1, seeing = COP.chase ? !!COP.sightNow : !COP.resWin, ROT = [-0.16, 0.1, -0.06, 0.13, -0.1];
  for (let i = 0; i < n; i++) {
    const x = xR - R - (n - 1 - i) * sp, lit = i < COP.stars, isNew = lit && i === COP.stars - 1 && COP.starPop > 0, t = isNew ? (1 - COP.starPop) / 2.5 : 1;
    const foil = !lit ? null : seeing ? ((fl + (i % 2) * 0.5) % 1 < 0.5 ? 'red' : 'blue') : 'gold';      // in their sight: flashing like the lights
    stkStar(x, y, R, ROT[i] - (isNew ? 0.7 * (1 - backOut(t / 0.34)) : 0), isNew ? slapS(t, 2, 0.34) : 1, a, foil);
  }
  if (!COP.chase) return;
  const W = (n - 1) * sp + 2 * R + 2 * u;
  stkBar(xR - W / 2 + u, HUDL.bar * u, W, 11 * u, COP.bust, COP.esc, a, -0.025);
  const [msg, kind] = copMsg(), col = { bust: STK.red, warn: STK.amber, seen: '#ff6a5e', esc: STK.cyan }[kind], w = stkMeasure(msg, 11, 800) + 16;
  if (stkPlate(xR - w * u / 2, HUDL.stat * u, w * u, 18 * u, a, 0.02, 1)) plateText(msg, 0, 11, kind === 'bust' && (T * 4) % 1 > 0.5 ? STK.white : col, 'center', 800);
}
function stickerVerdict() {
  if (!(COP.resT > 0)) return;
  const u = PX, cx = SW / 2, t = 2.8 - COP.resT, a = Math.min(1, COP.resT * 2.5), win = COP.resWin, y = verdictY();
  stkText(COP.res + '!', cx, y, 50, win ? STK_FILL.cyan : STK_FILL.red, { r: win ? 0.06 : -0.07, s: slapS(t, 2.2, 0.3), a, sheen: (t - 0.32) * 0.9 });
  if (t > 0.14) { const w = stkMeasure(COP.resSub, 12, 800) + 20; if (stkPlate(cx + 4 * u, y + 39 * u, w * u, 21 * u, a, win ? -0.03 : 0.03, slapS(t - 0.14, 1.5, 0.24))) plateText(COP.resSub, 0, 12, STK.white, 'center', 800); }
}
function stickerBanner(title, sub, col, t, a) {
  const u = PX, cx = SW / 2, y = HUDL.verd * u;
  stkText(title, cx, y, 30, [[0, mixC(col, '#ffffff', 0.55)], [0.45, col], [1, mixC(col, '#000000', 0.32)]], { r: -0.04, s: slapS(t, 1.8, 0.3), a });
  if (t > 0.12) { const w = stkMeasure(sub, 11.5, 800) + 20; if (stkPlate(cx, y + 31 * u, w * u, 20 * u, a, 0.025, slapS(t - 0.12, 1.5, 0.24))) plateText(sub, 0, 11.5, STK.white, 'center', 800); }
}

// ---- pro: a racing game's glass and metal: dark glass plates leaning forward, chrome figures, an orange edge on the
// drift, gold stars cut like badges, and the pursuit meter of the street-racing games under them
const PROH = { k: 0.21, glass: ['rgba(20,27,44,0.9)', 'rgba(6,9,17,0.82)'], orange: '#ff7b1c', gold: '#ffc63a', red: '#ff2f45', green: '#3be07c', blue: '#3f7dff', ink: '#04070d', white: '#ffffff' };
const CHROME = { white: [[0, '#ffffff'], [0.47, '#edf1f7'], [0.5, '#9fabbd'], [0.68, '#dde4ee'], [1, '#ffffff']],
  red: [[0, '#ffd6cf'], [0.47, '#ff5b4a'], [0.5, '#a10d18'], [0.68, '#ff3f3a'], [1, '#ffb3a3']],
  green: [[0, '#dcffe8'], [0.47, '#5cf093'], [0.5, '#0d8a44'], [0.68, '#3be07c'], [1, '#c9ffda']],
  gold: [[0, '#fff6d0'], [0.47, '#ffd65a'], [0.5, '#b07800'], [0.68, '#ffc63a'], [1, '#fff0b8']] };
const BEVEL = { gold: ['#fff4b8', '#ffc63a', '#8f5a00'], dim: ['#46516a', '#1b2232', '#06080d'], red: ['#ffc8bf', '#ff3b30', '#6e0807'], blue: ['#cfe0ff', '#3f7dff', '#0b2370'] };
const proCol = c => ({ good: '#5ff2d4', warn: PROH.gold, bad: '#ff6a5e' })[popKind(c)] || c;
function proSkew(x, y, s) { s = s || 1; ctx.setTransform(s, 0, -PROH.k * s, s, x, y); }
function proPlate(x, y, w, h, a, edge, fill, s) {
  if (!(a > 0.003)) return;
  const u = PX, l = Math.max(1, u);
  proSkew(x, y, s);
  ctx.globalAlpha = a * 0.5; ctx.fillStyle = '#000'; ctx.fillRect(-w / 2 + 2 * u, -h / 2 + 3 * u, w, h);
  ctx.globalAlpha = a; ctx.fillStyle = lgrad(0, -h / 2, 0, h / 2, fill || [[0, PROH.glass[0]], [1, PROH.glass[1]]]); ctx.fillRect(-w / 2, -h / 2, w, h);
  ctx.fillStyle = 'rgba(255,255,255,' + (fill ? 0.5 : 0.2) + ')'; ctx.fillRect(-w / 2, -h / 2, w, l);
  ctx.fillStyle = 'rgba(0,0,0,0.45)'; ctx.fillRect(-w / 2, h / 2 - l, w, l);
  if (edge) { ctx.fillStyle = edge; ctx.fillRect(-w / 2, -h / 2, 3.5 * u, h); }
}
const proFont = (size, w) => 'italic ' + (w || 800) + ' ' + Math.round(size * PX) + 'px ' + HUDF.barlow;
function proMeasure(t, size, w) { ctx.font = proFont(size, w); return ctx.measureText(t).width / PX; }
function proText(t, x, y, size, fill, a, al, w) {
  if (!(a > 0.003)) return;
  const u = PX, px = Math.round(size * u), yy = y - px * 0.03;
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.font = proFont(size, w); ctx.textAlign = al || 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  ctx.globalAlpha = a * 0.75; ctx.fillStyle = PROH.ink; ctx.fillText(t, x + 0.8 * u, yy + 2.2 * u);
  ctx.globalAlpha = a; ctx.lineWidth = Math.max(1.5, px * 0.075); ctx.strokeStyle = PROH.ink; ctx.strokeText(t, x, yy);
  ctx.fillStyle = Array.isArray(fill) ? lgrad(0, yy - px * 0.36, 0, yy + px * 0.38, fill) : fill; ctx.fillText(t, x, yy);
}
// a star cut like a badge: ten facets rising to a point in the middle, lit from the top left
function bevelStar(x, y, R, pal, a, s) {
  if (!(a > 0.003)) return;
  const u = PX, p = starPts(R, 0.47), h = R * 0.38, L = [-0.42, -0.68, 0.6], ln = Math.hypot(L[0], L[1], L[2]);
  ctx.setTransform(s, 0, 0, s, x, y); ctx.globalAlpha = a; ctx.lineJoin = 'miter';
  const P = polyPath(p); ctx.lineWidth = 2.6 * u; ctx.strokeStyle = PROH.ink; ctx.stroke(P); ctx.fillStyle = pal[1]; ctx.fill(P);
  for (let i = 0; i < 10; i++) {
    const A = p[i], B = p[(i + 1) % 10], O = i % 2 ? B : A, I = i % 2 ? A : B;
    let nx = h * (I[1] - O[1]), ny = h * (O[0] - I[0]), nz = O[0] * I[1] - O[1] * I[0];
    if (nz < 0) { nx = -nx; ny = -ny; nz = -nz; }
    const q = clamp(((nx * L[0] + ny * L[1] + nz * L[2]) / (Math.hypot(nx, ny, nz) * ln) - 0.2) / 0.7, 0, 1);
    ctx.fillStyle = q > 0.5 ? mixC(pal[1], pal[0], (q - 0.5) * 2) : mixC(pal[2], pal[1], q * 2);
    ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(A[0], A[1]); ctx.lineTo(B[0], B[1]); ctx.closePath(); ctx.fill();
  }
}
function proScore() {
  const u = PX, cx = SW / 2, live = SCORE.chain > 1, k = SCORE.combo, lost = !live && SCORE.lost;
  const tot = fmtN(SCORE.odo), tw = proMeasure(tot, 17), lw = proMeasure('Total', 11, 600), pw = lw + tw + 30, ty = HUDL.tot * u;
  proPlate(cx, ty, pw * u, 22 * u, 1, PROH.gold, null, 1 + 0.08 * SCORE.odoPulse);
  proText('Total', cx + (-pw / 2 + 10) * u, ty, 11, PROH.gold, 1, 'left', 600);
  proText(tot, cx + (pw / 2 - 9) * u, ty, 17, SCORE.odoPulse > 0.05 ? CHROME.gold : CHROME.white, 1, 'right');
  if (live || lost) {
    const str = fmtN(live ? SCORE.shown : SCORE.lost.v), kw = live && k > 1 ? 46 : 0;
    let size = 52, nw = proMeasure(str, size); const maxW = SW / u - 70;
    if (nw + kw > maxW) { size *= maxW / (nw + kw); nw = proMeasure(str, size); }
    const pw2 = nw + 36, ph = 50, W = pw2 + kw, y = HUDL.hero * u;
    const a = live ? clamp(SCORE.liveT * 7, 0, 1) : 1 - SCORE.lost.t / 0.55;
    const dx = (live ? -(1 - backOut(clamp(SCORE.liveT / 0.28, 0, 1))) * 40 : Math.sin(SCORE.lost.t * 70) * 4 * (1 - SCORE.lost.t / 0.55)) * u, x0 = cx - W * u / 2 + dx;
    proPlate(x0 + pw2 * u / 2, y, pw2 * u, ph * u, a, lost ? PROH.red : PROH.orange);
    proText(str, x0 + (pw2 - 12) * u, y, size, lost ? CHROME.red : CHROME.white, a, 'right');
    if (live) {           // how long you've got to keep it going: runs down once the slide stops (empty: banked)
      const f = 1 - clamp(SCORE.idle / 1.3, 0, 1);
      proSkew(x0, y + (ph / 2 + 5) * u); ctx.globalAlpha = a * 0.6; ctx.fillStyle = '#000'; ctx.fillRect(0, -1.5 * u, pw2 * u, 3 * u);
      ctx.globalAlpha = a; ctx.fillStyle = f < 0.4 ? PROH.red : PROH.orange; ctx.fillRect(0, -1.5 * u, pw2 * u * f, 3 * u);
    }
    if (kw) {
      const s = slapS((1 - SCORE.pulse) / 3, 1.4, 0.22), kx = x0 + (pw2 + kw / 2 + 3) * u, ky = y + 3 * u;
      proPlate(kx, ky, (kw - 4) * u, 34 * u, a, null, k >= 9 ? [[0, '#fff1b0'], [1, '#ffb81c']] : [[0, '#ffb15a'], [1, '#ff6a12']], s);
      ctx.setTransform(s, 0, 0, s, kx, ky); ctx.globalAlpha = a; ctx.font = proFont(25); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = PROH.ink; ctx.fillText('x' + k, 0, -0.6 * u);
    }
  }
  if (SCORE.fly) {
    const f = clamp(SCORE.fly.t / 0.42, 0, 1), e = f * f * (3 - 2 * f), a = SCORE.fly.t < 0.42 ? 1 : Math.max(0, 1 - (SCORE.fly.t - 0.42) / 0.12);
    proText('+' + fmtN(SCORE.fly.v), cx, (HUDL.hero + (HUDL.tot - HUDL.hero) * e) * u, 40 - 22 * e, CHROME.gold, a);
  }
  for (const p of SCORE.pops) {
    const q = p.t / 1.3, a = q < 0.1 ? q / 0.1 : 1 - Math.max(0, (q - 0.65) / 0.35), x = cx + p.x * SW, y = (HUDL.pop + (p.big ? 5 : 0) - q * 12) * u, size = p.big ? 16 : 14;
    const col = proCol(p.col), w = proMeasure(p.text, size), g = Math.min(1, p.t / 0.25);
    proText(p.text, x + (1 - backOut(clamp(p.t / 0.2, 0, 1))) * 20 * u, y, size, col, a);
    proSkew(x, y + size * 0.62 * u); ctx.globalAlpha = a; ctx.fillStyle = col; ctx.fillRect(-w * u / 2 * g, -u, w * u * g, 2 * u);
  }
}
function proPolice(a) {
  const u = PX, n = 5, R = 9.5 * u, sp = 21 * u, xR = SW - 14 * u, pw = n * sp + 16 * u, ph = 30 * u, xc = xR - pw / 2, y = HUDL.star * u;
  const fl = (T * 2.4) % 1, seeing = COP.chase ? !!COP.sightNow : !COP.resWin;
  proPlate(xc, y, pw, ph, a, seeing ? (fl < 0.5 ? PROH.red : PROH.blue) : PROH.gold);
  for (let i = 0; i < n; i++) {
    const x = xc - pw / 2 + 9 * u + sp * (i + 0.5), lit = i < COP.stars, isNew = lit && i === COP.stars - 1 && COP.starPop > 0, t = isNew ? (1 - COP.starPop) / 2.5 : 1;
    const pal = !lit ? BEVEL.dim : seeing ? ((fl + (i % 2) * 0.5) % 1 < 0.5 ? BEVEL.red : BEVEL.blue) : BEVEL.gold;
    bevelStar(x, y + 0.5 * u, R, pal, a, isNew ? slapS(t, 1.8, 0.3) : 1);
    if (isNew && t < 0.4) { ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = a * (1 - t / 0.4); const g = 30 * u; ctx.drawImage(FLASH, x - g, y - g, 2 * g, 2 * g); ctx.globalCompositeOperation = 'source-over'; }
  }
  if (!COP.chase) return;
  const bh = 13 * u, by = HUDL.bar * u, bw = pw, ix = bw / 2 - 2.5 * u, ih = bh - 4 * u;
  proSkew(xc, by);
  ctx.globalAlpha = a * 0.5; ctx.fillStyle = '#000'; ctx.fillRect(-bw / 2 + 2 * u, -bh / 2 + 2.5 * u, bw, bh);
  ctx.globalAlpha = a; ctx.fillStyle = 'rgba(8,12,20,0.9)'; ctx.fillRect(-bw / 2, -bh / 2, bw, bh);
  ctx.fillStyle = 'rgba(255,255,255,0.07)'; ctx.fillRect(-ix, -ih / 2, ix * 2, ih);
  if (COP.bust > 0) { ctx.fillStyle = lgrad(0, -ih / 2, 0, ih / 2, [[0, '#ff8a7c'], [0.5, PROH.red], [1, '#a30e1c']]); ctx.fillRect(-ix * COP.bust, -ih / 2, ix * COP.bust, ih); }
  if (COP.esc > 0) { ctx.fillStyle = lgrad(0, -ih / 2, 0, ih / 2, [[0, '#a8f7c6'], [0.5, PROH.green], [1, '#0e8a45']]); ctx.fillRect(0, -ih / 2, ix * COP.esc, ih); }
  ctx.fillStyle = 'rgba(255,255,255,0.3)'; ctx.fillRect(-bw / 2, -bh / 2, bw, Math.max(1, u));
  ctx.fillStyle = '#ffffff'; ctx.fillRect(-0.75 * u, -bh / 2, 1.5 * u, bh);
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.font = proFont(9.5); ctx.textBaseline = 'middle';
  ctx.textAlign = 'left'; ctx.fillStyle = COP.bust > 0.8 ? '#ffffff' : 'rgba(255,130,140,0.8)'; ctx.fillText('Busted', xc - ix + 3 * u, by);
  ctx.textAlign = 'right'; ctx.fillStyle = COP.esc > 0.8 ? '#ffffff' : 'rgba(130,240,175,0.8)'; ctx.fillText('Escape', xc + ix - 3 * u, by);
  const [msg, kind] = copMsg(), col = { bust: PROH.red, warn: PROH.gold, seen: '#ff6a5e', esc: PROH.green }[kind];
  proText(msg, xR - 2 * u, (HUDL.stat + 1) * u, 12.5, col, a * (kind === 'bust' && (T * 4) % 1 > 0.5 ? 0.55 : 1), 'right');
}
function proBand(y, t, a, col) {          // a band of glass right across, wiped in from the left, edged in the colour
  const u = PX, w = SW * 1.3 * backOut(clamp(t / 0.26, 0, 1), 1.2), h = 62 * u;
  proSkew(SW / 2 - SW * 0.65 + w / 2, y); ctx.globalAlpha = a * 0.92;
  ctx.fillStyle = lgrad(0, -h / 2, 0, h / 2, [[0, 'rgba(14,20,34,0.92)'], [1, 'rgba(4,7,13,0.86)']]); ctx.fillRect(-w / 2, -h / 2, w, h);
  ctx.globalAlpha = a; ctx.fillStyle = col; ctx.fillRect(-w / 2, -h / 2, w, 2.5 * u); ctx.fillRect(-w / 2, h / 2 - 2.5 * u, w, 2.5 * u);
}
function proVerdict() {
  if (!(COP.resT > 0)) return;
  const u = PX, cx = SW / 2, t = 2.8 - COP.resT, a = Math.min(1, COP.resT * 2.5), win = COP.resWin, y = verdictY();
  proBand(y, t, a, win ? PROH.green : PROH.red);
  proText(COP.res.toUpperCase(), cx + (1 - backOut(clamp((t - 0.06) / 0.3, 0, 1))) * 60 * u, y - 8 * u, 46, win ? CHROME.green : CHROME.red, a * clamp((t - 0.04) * 8, 0, 1));
  proText(COP.resSub, cx, y + 20 * u, 13, PROH.white, a * clamp((t - 0.2) * 6, 0, 1), 'center', 600);
}
function proBanner(title, sub, col, t, a) {
  const u = PX, cx = SW / 2, y = HUDL.verd * u;
  proBand(y, t, a, col);
  proText(title, cx + (1 - backOut(clamp((t - 0.06) / 0.3, 0, 1))) * 60 * u, y - 8 * u, 30, [[0, '#ffffff'], [0.47, mixC(col, '#ffffff', 0.5)], [0.5, mixC(col, '#000000', 0.35)], [1, mixC(col, '#ffffff', 0.4)]], a * clamp((t - 0.04) * 8, 0, 1));
  proText(sub, cx, y + 18 * u, 12, PROH.white, a * clamp((t - 0.2) * 6, 0, 1), 'center', 600);
}

// ---- touge: the night pass in sumi ink and the vermilion of the torii: the figures in paper white on strokes of ink,
// the combo pressed in at the end as a seal, the stars stamped on, the verdict a seal slammed down
const INK = { ink: '#120e0c', paper: '#f6f0e3', shu: '#e5432f', gold: '#ecc35f' };
const INKC = new Map();
const inkCol = c => ({ good: INK.gold, warn: '#ffb46a', bad: '#ff8a76' })[popKind(c)] || c;
function inkMemo(key, make) { let c = INKC.get(key); if (!c) { if (INKC.size > 80) INKC.clear(); c = make(); INKC.set(key, c); } return c; }
function inkCanvas(w, h) { const c = document.createElement('canvas'); c.width = Math.max(1, Math.ceil(w)); c.height = Math.max(1, Math.ceil(h)); return c; }
// one stroke of the brush, w by h (u): pressed down at the left (the ink pools there), dragged right and lifted off, dry
// at the tail (the bristles leave hairline gaps), a few spatters where it came down
function inkStroke(w, h, seed, col) {
  return inkMemo('s' + w + ',' + h + ',' + seed + ',' + col + ',' + PX, () => {
    const u = PX, R = seeded(seed * 7919 + 17), pad = 16 * u, L = w * u, H = h * u;
    const c = inkCanvas(L + 2 * pad, H * 1.4 + 2 * pad), g = c.getContext('2d'), x0 = pad, yc = c.height / 2;
    const N = Math.max(10, Math.round(L / (1.5 * u))), top = [], bot = [];
    let jt = 0, jb = 0;
    for (let i = 0; i <= N; i++) {
      const f = i / N, th = H * (f < 0.05 ? 0.6 + 0.4 * Math.sqrt(f / 0.05) : f > 0.64 ? Math.max(0.1, 1 - 0.9 * Math.pow((f - 0.64) / 0.36, 1.3)) : 1) * (0.95 + 0.05 * Math.sin(f * 11 + seed));
      jt = jt * 0.78 + (R() - 0.5) * 1.1 * u; jb = jb * 0.78 + (R() - 0.5) * 1.1 * u;
      const ym = yc - Math.sin(f * Math.PI) * 0.05 * H + (f - 0.5) * 0.05 * H;
      top.push([x0 + f * L, ym - th / 2 + jt]); bot.push([x0 + f * L, ym + th / 2 + jb]);
    }
    g.fillStyle = col; g.beginPath(); g.moveTo(top[0][0], top[0][1]);
    for (const [x, y] of top) g.lineTo(x, y);
    for (let i = bot.length - 1; i >= 0; i--) g.lineTo(bot[i][0], bot[i][1]);
    g.closePath(); g.fill();
    g.beginPath(); g.ellipse(x0 + H * 0.16, yc, H * 0.2, H * 0.53, 0, 0, Math.PI * 2); g.fill();
    g.globalCompositeOperation = 'destination-out'; g.lineCap = 'round';
    for (let k = 0, n = Math.round(12 + h * 0.7); k < n; k++) {
      const yy = yc + (R() - 0.5) * H * 0.92, xs = x0 + L * (0.2 + 0.6 * R() * R()), xe = x0 + L * 1.02;
      g.lineWidth = (0.35 + R() * 1.2) * u; g.globalAlpha = 0.4 + 0.6 * R(); g.beginPath();
      for (let x = xs; x < xe;) { const seg = (4 + R() * 24) * u; g.moveTo(x, yy); g.lineTo(Math.min(xe, x + seg), yy + (R() - 0.5) * 0.7 * u); x += seg + (1 + R() * 8) * u * (0.3 + 3 * (x - x0) / L); }
      g.stroke();
    }
    for (let k = 0, n = Math.round(w * h * 0.04); k < n; k++) { g.globalAlpha = 0.1 + R() * 0.25; const s = (0.5 + R()) * u; g.fillRect(x0 + R() * L, yc + (R() - 0.5) * H, s, s); }
    g.globalCompositeOperation = 'source-over';
    for (let k = 0; k < 6; k++) { g.globalAlpha = 0.6 + R() * 0.4; g.beginPath(); g.arc(x0 - R() * 9 * u, yc + (R() - 0.5) * H * 1.3, (0.5 + R() * 1.6) * u, 0, Math.PI * 2); g.fill(); }
    g.globalAlpha = 1;
    return { c, x0, yc };
  });
}
function drawStroke(s, x, y, r, a, reveal) {     // its start (left end, middle) at x, y; reveal: how much is painted yet
  if (!(a > 0.003)) return;
  rotT(x, y, r || 0, 1); ctx.globalAlpha = a;
  if (reveal === undefined || reveal >= 1) { ctx.drawImage(s.c, -s.x0, -s.yc); return; }
  const w = Math.max(1, Math.round(s.c.width * reveal)); ctx.drawImage(s.c, 0, 0, w, s.c.height, -s.x0, -s.yc, w, s.c.height);
}
// a seal, S (u) square, pressed by hand: the vermilion a little uneven, the dark showing through in pits and nicks
function inkSeal(S, seed, col) {
  return inkMemo('k' + S + ',' + seed + ',' + col + ',' + PX, () => {
    const u = PX, R = seeded(seed * 104729 + 3), s = S * u, pad = 3 * u, c = inkCanvas(s + 2 * pad, s + 2 * pad), g = c.getContext('2d'), m = c.width / 2;
    g.fillStyle = col; g.beginPath();
    for (let i = 0; i < 72; i++) {
      const an = i / 72 * Math.PI * 2, ca = Math.cos(an), sa = Math.sin(an), r = s * 0.5 / Math.pow(Math.pow(Math.abs(ca), 5) + Math.pow(Math.abs(sa), 5), 0.2) + (R() - 0.5) * 1.1 * u;
      i ? g.lineTo(m + ca * r, m + sa * r) : g.moveTo(m + ca * r, m + sa * r);
    }
    g.closePath(); g.fill();
    g.strokeStyle = INK.paper; g.globalAlpha = 0.85; g.lineWidth = Math.max(1, 1.3 * u); rrectOn(g, pad + s * 0.1, pad + s * 0.1, s * 0.8, s * 0.8, s * 0.08); g.stroke();
    g.globalCompositeOperation = 'destination-out';
    for (let k = 0; k < S * 2.2; k++) { g.globalAlpha = 0.35 + R() * 0.65; g.beginPath(); g.arc(pad + R() * s, pad + R() * s, (0.3 + R() * 0.9) * u, 0, Math.PI * 2); g.fill(); }
    for (let k = 0; k < 10; k++) { const an = R() * Math.PI * 2; g.globalAlpha = 1; g.beginPath(); g.arc(m + Math.cos(an) * s * 0.53, m + Math.sin(an) * s * 0.53, (0.8 + R() * 2) * u, 0, Math.PI * 2); g.fill(); }
    g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1;
    return { c, h: m };
  });
}
function inkStar(R, seed, col) {
  return inkMemo('t' + R + ',' + seed + ',' + col + ',' + PX, () => {
    const u = PX, rnd = seeded(seed * 31337 + 5), r = R * u, pad = 3 * u, c = inkCanvas(2 * (r + pad), 2 * (r + pad)), g = c.getContext('2d'), m = c.width / 2;
    const p = starPts(r, 0.48).map(([x, y]) => [m + x + (rnd() - 0.5) * 0.9 * u, m + y + (rnd() - 0.5) * 0.9 * u]);
    g.fillStyle = g.strokeStyle = col; g.lineJoin = 'round'; g.lineWidth = 1.6 * u;
    g.beginPath(); p.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.closePath(); g.fill(); g.stroke();
    g.globalCompositeOperation = 'destination-out';
    for (let k = 0; k < R * 2.5; k++) { g.globalAlpha = 0.3 + rnd() * 0.6; g.beginPath(); g.arc(m + (rnd() - 0.5) * 2 * r, m + (rnd() - 0.5) * 2 * r, (0.3 + rnd() * 0.8) * u, 0, Math.PI * 2); g.fill(); }
    g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1;
    return { c, h: m };
  });
}
function drawSeal(k, x, y, r, s, a) { if (!(a > 0.003)) return; rotT(x, y, r, s); ctx.globalAlpha = a; ctx.drawImage(k.c, -k.h, -k.h); }
function inkMeasure(t, size, font) { ctx.font = Math.round(size * PX) + 'px ' + (font || HUDF.dela); return ctx.measureText(t).width / PX; }
function inkText(t, x, y, size, col, a, al, font) {
  if (!(a > 0.003)) return;
  const u = PX;
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.font = Math.round(size * u) + 'px ' + (font || HUDF.dela); ctx.textAlign = al || 'center'; ctx.textBaseline = 'middle';
  ctx.globalAlpha = a * 0.75; ctx.fillStyle = INK.ink; ctx.fillText(t, x + 0.5 * u, y + 1.6 * u);
  ctx.globalAlpha = a; ctx.fillStyle = col; ctx.fillText(t, x, y);
}
function tougeScore() {
  const u = PX, cx = SW / 2, live = SCORE.chain > 1, k = SCORE.combo, lost = !live && SCORE.lost;
  const tot = fmtN(SCORE.odo), bw = Math.ceil((inkMeasure(tot, 13) + 40) / 12) * 12, ty = HUDL.tot * u;
  drawStroke(inkStroke(bw, 22, 3, INK.ink), cx - bw * u / 2, ty, -0.015, 0.9);
  inkText(tot, cx + 3 * u, ty, 13, SCORE.odoPulse > 0.05 ? mixC(INK.paper, INK.gold, SCORE.odoPulse) : INK.paper, 1);
  if (live || lost) {
    const str = fmtN(live ? SCORE.shown : SCORE.lost.v), seal = live && k > 1;
    let size = 32, nw = inkMeasure(str, size); const maxW = SW / u - 100;
    if (nw > maxW) { size *= maxW / nw; nw = inkMeasure(str, size); }
    const len = Math.ceil((nw + (seal ? 76 : 50)) / 16) * 16, x0 = cx - len * u / 2, y = HUDL.hero * u;
    const a = lost ? 1 - SCORE.lost.t / 0.55 : 1, rev = live ? clamp(SCORE.liveT / 0.2, 0, 1) : 1;
    drawStroke(inkStroke(len, 50, 11, INK.ink), x0, y, -0.025, 0.9 * a, rev);
    inkText(str, x0 + 24 * u + (lost ? Math.sin(SCORE.lost.t * 60) * 2 * u : 0), y + u, size, lost ? INK.shu : INK.paper, a * clamp((rev - 0.4) * 3, 0, 1), 'left');
    if (seal) {
      drawSeal(inkSeal(36, 7, k >= 9 ? INK.gold : INK.shu), x0 + (len - 24) * u, y - 3 * u, -0.12 + (k % 2) * 0.06, slapS((1 - SCORE.pulse) / 3, 1.8, 0.2, 1.2), 1);
      ctx.font = Math.round(15 * u) + 'px ' + HUDF.dela; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = k >= 9 ? INK.ink : INK.paper; ctx.fillText('x' + k, 0, 0.5 * u);
    }
  }
  if (SCORE.fly) {
    const f = clamp(SCORE.fly.t / 0.42, 0, 1), e = f * f * (3 - 2 * f), a = SCORE.fly.t < 0.42 ? 1 : Math.max(0, 1 - (SCORE.fly.t - 0.42) / 0.12);
    inkText('+' + fmtN(SCORE.fly.v), cx, (HUDL.hero + (HUDL.tot - HUDL.hero) * e) * u, 26 - 12 * e, INK.gold, a);
  }
  for (const p of SCORE.pops) {
    const q = p.t / 1.3, a = q < 0.1 ? q / 0.1 : 1 - Math.max(0, (q - 0.7) / 0.3), size = p.big ? 13 : 11.5;
    const w = Math.ceil((inkMeasure(p.text, size) + 30) / 12) * 12, x = cx + p.x * SW, y = (HUDL.pop + (p.big ? 4 : 0) - q * 10) * u;
    drawStroke(inkStroke(w, 21, 5 + (w % 7), INK.ink), x - w * u / 2, y, 0.01, 0.85 * a, clamp(p.t / 0.15, 0, 1));
    inkText(p.text, x + 2 * u, y, size, inkCol(p.col), a);
  }
}
function tougePolice(a) {
  const u = PX, n = 5, R = 10.5, sp = 22.5, xR = SW - 16 * u, y = HUDL.star * u, W = (n - 1) * sp + 2 * R + 30;
  const fl = (T * 2.4) % 1, seeing = COP.chase ? !!COP.sightNow : !COP.resWin, ROT = [-0.12, 0.08, -0.04, 0.11, -0.07];
  drawStroke(inkStroke(Math.ceil(W / 8) * 8, 32, 21, INK.ink), xR - (W - 8) * u, y, 0.015, 0.88 * a);
  for (let i = 0; i < n; i++) {
    const x = xR - (R + (n - 1 - i) * sp) * u, lit = i < COP.stars, isNew = lit && i === COP.stars - 1 && COP.starPop > 0;
    if (!lit) { rotT(x, y, ROT[i], 1); ctx.globalAlpha = a * 0.4; ctx.strokeStyle = INK.paper; ctx.lineWidth = 1.1 * u; ctx.lineJoin = 'round'; ctx.stroke(polyPath(starPts(R * u * 0.92, 0.48))); continue; }
    const t = isNew ? (1 - COP.starPop) / 2.5 : 1, col = seeing && (fl + (i % 2) * 0.5) % 1 < 0.5 ? INK.paper : INK.shu;
    drawSeal(inkStar(R, 40 + i, col), x, y, ROT[i], isNew ? slapS(t, 2, 0.2, 1.2) : 1, a);
  }
  if (!COP.chase) return;
  const bw = Math.ceil((W - 26) / 8) * 8, bx = xR - bw * u - 2 * u, by = HUDL.bar * u, hw = bw * u / 2, mid = bx + hw;
  drawStroke(inkStroke(bw, 10, 33, INK.ink), bx, by, 0, 0.85 * a);
  for (const [f, col, side] of [[COP.bust, INK.shu, -1], [COP.esc, INK.gold, 1]]) {
    if (!(f > 0)) continue;
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.beginPath(); ctx.rect(side < 0 ? mid - hw * f : mid, by - 10 * u, hw * f, 20 * u); ctx.clip();
    drawStroke(inkStroke(bw, 8, 34, col), bx, by, 0, a); ctx.restore();
  }
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = a; ctx.fillStyle = INK.paper; ctx.fillRect(mid - 0.7 * u, by - 7 * u, 1.4 * u, 14 * u);
  const [msg, kind] = copMsg(), col = { bust: INK.shu, warn: '#ffb46a', seen: '#ff8a76', esc: INK.gold }[kind];
  inkText(msg, xR, HUDL.stat * u, 10.5, col, a * (kind === 'bust' && (T * 4) % 1 > 0.5 ? 0.5 : 1), 'right');
}
function inkSpatter(x, y, seed, col, t, a) {     // ink thrown out as the seal comes down
  if (t < 0 || t > 1.2) return;
  const u = PX, R = seeded(seed);
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = col;
  for (let k = 0; k < 11; k++) {
    const an = R() * Math.PI * 2, d = (38 + R() * 22) * u * (0.7 + 0.3 * Math.min(1, t * 8)), r = (0.8 + R() * 2.6) * u;
    ctx.globalAlpha = a * Math.max(0, 1 - t / 1.2); ctx.beginPath(); ctx.arc(x + Math.cos(an) * d, y + Math.sin(an) * d * 0.8, r, 0, Math.PI * 2); ctx.fill();
  }
}
function tougeVerdict() {
  if (!(COP.resT > 0)) return;
  const u = PX, cx = SW / 2, t = 2.8 - COP.resT, a = Math.min(1, COP.resT * 2.5), win = COP.resWin, y = verdictY();
  const kan = win ? ['逃', '走'] : ['逮', '捕'], col = win ? INK.gold : INK.shu;
  const W = 74 + 16 + Math.max(inkMeasure(COP.res, 30), inkMeasure(COP.resSub, 11)), x0 = cx - W * u / 2, sx = x0 + 37 * u;
  inkSpatter(sx, y, win ? 71 : 72, col, t - 0.16, a);
  drawSeal(inkSeal(74, win ? 61 : 62, col), sx, y, win ? 0.08 : -0.1, slapS(t, 2.2, 0.16, 1.1), a * clamp(t * 12, 0, 1));
  ctx.font = Math.round(28 * u) + 'px ' + HUDF.yuji; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = win ? INK.ink : INK.paper;
  ctx.fillText(kan[0], 0, -14 * u); ctx.fillText(kan[1], 0, 15 * u);
  const ta = a * clamp((t - 0.12) * 6, 0, 1);
  inkText(COP.res, x0 + 90 * u, y - 9 * u, 30, INK.paper, ta, 'left');
  inkText(COP.resSub, x0 + 91 * u, y + 19 * u, 11, win ? INK.gold : '#ffb3a6', ta, 'left');
}
function tougeBanner(title, sub, col, t, a, kan) {
  const u = PX, cx = SW / 2, y = HUDL.verd * u;
  const W = (kan ? 56 + 14 : 0) + Math.max(inkMeasure(title, 22), inkMeasure(sub, 10.5)), x0 = cx - W * u / 2, tx = x0 + (kan ? 70 : 0) * u;
  const len = Math.ceil((W - (kan ? 50 : 0) + 40) / 16) * 16;
  drawStroke(inkStroke(len, 56, 51, INK.ink), tx - 22 * u, y + 2 * u, -0.02, 0.88 * a, clamp(t / 0.25, 0, 1));
  if (kan) {
    drawSeal(inkSeal(56, 81, INK.shu), x0 + 28 * u, y, -0.08, slapS(t, 2, 0.16, 1.1), a * clamp(t * 12, 0, 1));
    ctx.font = Math.round(32 * u) + 'px ' + HUDF.yuji; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = INK.paper; ctx.fillText(kan, 0, u);
  }
  const ta = a * clamp((t - 0.14) * 6, 0, 1);
  inkText(title, tx, y - 8 * u, 22, col, ta, 'left');
  inkText(sub, tx + u, y + 15 * u, 10.5, INK.paper, ta * 0.92, 'left');
}

// ---- which one draws
function drawScore() {
  if (HUD_STYLE === 'sticker') stickerScore(); else if (HUD_STYLE === 'pro') proScore(); else if (HUD_STYLE === 'touge') tougeScore(); else drawScoreDash();
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic'; ctx.lineJoin = 'miter';
}
function policeStyled() {
  const showing = COP.chase || COP.resT > 0;
  COP.showT = clamp((COP.showT || 0) + (showing ? 0.08 : -0.04), 0, 1);
  if (COP.showT > 0 && COP.stars > 0) (HUD_STYLE === 'pro' ? proPolice : HUD_STYLE === 'touge' ? tougePolice : stickerPolice)(COP.showT);
  (HUD_STYLE === 'pro' ? proVerdict : HUD_STYLE === 'touge' ? tougeVerdict : stickerVerdict)();
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic'; ctx.lineJoin = 'miter';
}
function bannerStyled(title, sub, col, t, a, kan) {
  if (HUD_STYLE === 'pro') proBanner(title, sub, col, t, a); else if (HUD_STYLE === 'touge') tougeBanner(title, sub, col, t, a, kan); else stickerBanner(title, sub, col, t, a);
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic'; ctx.lineJoin = 'miter';
}
