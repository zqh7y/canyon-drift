// ================================================================ the HUD: the night pass in sumi ink and the vermilion
// of the torii. Figures in paper white on strokes of ink, with a stroke of vermilion under each (black ink alone would
// vanish on the dark road); the combo pressed in at the end of the drift as a seal; the stars stamped on; a verdict a
// seal slammed down. The total at the top, the drift you're in under it, the five stars top right with the meter under
// them (vermilion running out to the left: nearer busted; gold to the right: nearer away) and what's going on; the
// verdict and the stage banners in the middle. The strokes are painted once into little canvases and kept.
// Fonts, SIL Open Font License 1.1 (licences in assets/hud_fonts_OFL.txt): Dela Gothic One (Copyright 2020 The Dela
// Gothic Project Authors) for the words and figures; Yuji Boku (Copyright 2021 The Yuji Project Authors), cut down to
// the few kanji used here, for the seals.
const HUDF = { dela: "HudDela, 'Arial Black', sans-serif", yuji: "HudYuji, 'Yu Mincho', 'Hiragino Mincho ProN', serif" };
if (typeof FontFace !== 'undefined' && typeof document !== 'undefined' && document.fonts)
  for (const [fam, file] of [['HudDela', 'dela'], ['HudYuji', 'yuji']])
    try { new FontFace(fam, 'url(assets/hud_' + file + '.woff2)').load().then(f => document.fonts.add(f), () => {}); } catch (e) { /* the fallbacks will do */ }
const HUDL = { tot: 56, hero: 104, pop: 148, star: 22, bar: 46, stat: 64, verd: 206 };     // where things sit (u from the top)
const INK = { ink: '#120e0c', paper: '#f6f0e3', shu: '#e5432f', gold: '#ecc35f', good: '#ecc35f', warn: '#ffb46a', bad: '#ff8a76' };
const STAGE_KANJI = ['峠', '泥', '桜'];          // the pass, mud, cherry blossom
const backOut = (t, k = 2.2) => { t = clamp(t, 0, 1) - 1; return 1 + (k + 1) * t * t * t + k * t * t; };
const slapS = (t, from, dur, k) => t >= dur ? 1 : t <= 0 ? from : from + (1 - from) * backOut(t / dur, k);   // comes down big, lands with a little squash
function rotT(x, y, r, s) { const c = Math.cos(r) * s, n = Math.sin(r) * s; ctx.setTransform(c, n, -n, c, x, y); }
function rrectOn(g, x, y, w, h, r) {
  r = Math.max(0, Math.min(r, w / 2, h / 2)); g.beginPath(); g.moveTo(x + r, y);
  g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath();
}
function starPts(R, k) { const p = []; for (let i = 0; i < 10; i++) { const an = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? R * k : R; p.push([Math.cos(an) * r, Math.sin(an) * r]); } return p; }
function polyPath(p) { const P = new Path2D(); p.forEach(([x, y], i) => i ? P.lineTo(x, y) : P.moveTo(x, y)); P.closePath(); return P; }
const hexRGB = h => { const n = parseInt(h.slice(1), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; };
function mixC(a, b, t) { const A = hexRGB(a), B = hexRGB(b), q = clamp(t, 0, 1); return 'rgb(' + Math.round(A[0] + (B[0] - A[0]) * q) + ',' + Math.round(A[1] + (B[1] - A[1]) * q) + ',' + Math.round(A[2] + (B[2] - A[2]) * q) + ')'; }
function seeded(seed) { let a = seed | 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const copMsg = () => COP.bust > 0.45 ? ['Pull over!', 'bust'] : !COP.seen ? ['Police on the way', 'warn'] : COP.sightNow ? ['They can see you', 'seen'] : ['Losing them…', 'esc'];
const verdictY = () => (DIRT.toastT > 0 || LAB.newsT > 0 ? HUDL.verd + 74 : HUDL.verd) * PX;
// ---- the ink: brush strokes, seals and stamped stars, each painted once (for its size, colour and the screen's scale)
const INKC = new Map();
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
  if (!(a > 0.003) || reveal <= 0) return;
  rotT(x, y, r || 0, 1); ctx.globalAlpha = Math.min(1, a);
  if (reveal === undefined || reveal >= 1) { ctx.drawImage(s.c, -s.x0, -s.yc); return; }
  const w = Math.max(1, Math.round(s.c.width * reveal)); ctx.drawImage(s.c, 0, 0, w, s.c.height, -s.x0, -s.yc, w, s.c.height);
}
// a seal, S (u) square, pressed by hand: the colour a little uneven, the dark showing through in pits and nicks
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
function inkStar(R, seed, col) {          // a star stamped on, its edge a touch uneven, a few pits where the ink missed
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
function drawSeal(k, x, y, r, s, a) { if (!(a > 0.003)) return; rotT(x, y, r, s); ctx.globalAlpha = Math.min(1, a); ctx.drawImage(k.c, -k.h, -k.h); }
// ink thrown out round a seal as it comes down (t: 0 when it lands, gone at 1); n drops, d0 + dd (u) out, up to rM (u) big
function inkSpatter(x, y, seed, col, t, a, d0, dd, n, rM) {
  if (!(t >= 0 && t < 1)) return;
  const u = PX, R = seeded(seed), out = 0.75 + 0.25 * Math.min(1, t * 6);
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = col; ctx.globalAlpha = a * (1 - t);
  for (let k = 0; k < n; k++) {
    const an = R() * Math.PI * 2, d = (d0 + R() * dd) * u * out, r = (0.6 + R() * (rM - 0.6)) * u;
    ctx.beginPath(); ctx.arc(x + Math.cos(an) * d, y + Math.sin(an) * d * 0.8, r, 0, Math.PI * 2); ctx.fill();
  }
}
function inkMeasure(t, size, font) { ctx.font = Math.round(size * PX) + 'px ' + (font || HUDF.dela); return ctx.measureText(t).width / PX; }
function inkText(t, x, y, size, col, a, al, font) {
  if (!(a > 0.003)) return;
  const u = PX;
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.font = Math.round(size * u) + 'px ' + (font || HUDF.dela); ctx.textAlign = al || 'center'; ctx.textBaseline = 'middle';
  ctx.globalAlpha = Math.min(1, a) * 0.75; ctx.fillStyle = INK.ink; ctx.fillText(t, x + 0.5 * u, y + 1.6 * u);
  ctx.globalAlpha = Math.min(1, a); ctx.fillStyle = col; ctx.fillText(t, x, y);
}
function sealText(t, size, col, font) {   // on a seal (its frame is still set)
  ctx.font = Math.round(size * PX) + 'px ' + (font || HUDF.dela); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = col; ctx.fillText(t, 0, 0.5 * PX);
}
function hudReset() { ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic'; }
// ---- the score: the total on a dab of ink at the top, the drift you're in painted on under it (its stroke goes on as
// the slide starts), the combo stamped in at its end as a seal (again on every link, gold once it tops out). Banked:
// the figures fly up into the total (gold there for a moment) and the stroke fades. A crash: the figures go vermilion,
// shake and fade. What just happened, in a word, on a dab under it all.
const HERO = { len: 0 };
function drawScore() {
  const u = PX, cx = SW / 2, live = SCORE.chain > 1, k = SCORE.combo, lost = !live && SCORE.lost;
  const tot = fmtN(SCORE.odo), lw = inkMeasure('Total', 9), nw = inkMeasure(tot, 13), bw = Math.ceil((lw + nw + 46) / 12) * 12, ty = HUDL.tot * u, tx0 = cx - bw * u / 2;
  drawStroke(inkStroke(bw - 8, 9, 4, INK.shu), tx0 + 7 * u, ty + 9 * u, 0.01, 0.95);
  drawStroke(inkStroke(bw, 22, 3, INK.ink), tx0, ty, -0.015, 0.94);
  const tx = cx - (lw + 6 + nw) * u / 2 + 4 * u;
  inkText('Total', tx, ty + 0.5 * u, 9, INK.shu, 1, 'left');
  inkText(tot, tx + (lw + 6) * u, ty, 13, SCORE.odoPulse > 0.05 ? mixC(INK.paper, INK.gold, SCORE.odoPulse) : INK.paper, 1, 'left');
  const y = HUDL.hero * u;
  if (live || lost) {
    const str = fmtN(live ? SCORE.shown : SCORE.lost.v), seal = live && k > 1;
    let size = 32, sw = inkMeasure(str, size); const maxW = SW / u - 110;
    if (sw > maxW) { size *= maxW / sw; sw = inkMeasure(str, size); }
    const len = Math.ceil((sw + (seal ? 78 : 50)) / 16) * 16, hx = cx - len * u / 2;
    const a = lost ? 1 - SCORE.lost.t / 0.55 : 1, rev = live ? clamp(SCORE.liveT / 0.2, 0, 1) : 1, sh = lost ? Math.sin(SCORE.lost.t * 60) * 2.5 * u * a : 0;
    HERO.len = len;
    drawStroke(inkStroke(len + 8, 40, 12, INK.shu), hx + 10 * u + sh, y + 9 * u, 0.012, 0.95 * a, rev);
    drawStroke(inkStroke(len, 50, 11, INK.ink), hx + sh, y, -0.025, 0.94 * a, rev);
    inkText(str, hx + 24 * u + sh, y + u, size, lost ? INK.shu : INK.paper, a * clamp((rev - 0.4) * 3, 0, 1), 'left');
    if (seal) {
      const tp = (1 - SCORE.pulse) / 3, sx = hx + (len - 24) * u, sy = y - 3 * u, col = k >= 9 ? INK.gold : INK.shu;
      inkSpatter(sx, sy, 90 + k, col, (tp - 0.1) / 0.23, 1, 22, 12, 7, 2);
      drawSeal(inkSeal(36, 7, col), sx, sy, -0.12 + (k % 2) * 0.06, slapS(tp, 1.8, 0.2, 1.2), 1);
      sealText('x' + k, 15, k >= 9 ? INK.ink : INK.paper);
    }
  } else if (SCORE.fly && SCORE.fly.t < 0.3 && HERO.len) {
    const a = 1 - SCORE.fly.t / 0.3, hx = cx - HERO.len * u / 2;
    drawStroke(inkStroke(HERO.len + 8, 40, 12, INK.shu), hx + 10 * u, y + 9 * u, 0.012, 0.95 * a);
    drawStroke(inkStroke(HERO.len, 50, 11, INK.ink), hx, y, -0.025, 0.94 * a);
  }
  if (SCORE.fly) {
    const f = clamp(SCORE.fly.t / 0.42, 0, 1), e = f * f * (3 - 2 * f), a = SCORE.fly.t < 0.42 ? 1 : Math.max(0, 1 - (SCORE.fly.t - 0.42) / 0.12);
    inkText('+' + fmtN(SCORE.fly.v), cx, (HUDL.hero + (HUDL.tot - HUDL.hero) * e) * u, 26 - 12 * e, INK.gold, a);
  }
  for (const p of SCORE.pops) {
    const q = p.t / 1.3, a = q < 0.1 ? q / 0.1 : 1 - Math.max(0, (q - 0.7) / 0.3), size = p.big ? 13 : 11.5;
    const w = Math.ceil((inkMeasure(p.text, size) + 30) / 12) * 12, x = cx + p.x * SW, py = (HUDL.pop + (p.big ? 4 : 0) - q * 10) * u;
    drawStroke(inkStroke(w, 21, 5 + (w % 7), INK.ink), x - w * u / 2, py, 0.01, 0.85 * a, clamp(p.t / 0.15, 0, 1));
    inkText(p.text, x + 2 * u, py, size, INK[p.kind] || INK.paper, a);
  }
  hudReset();
}
// ---- the police, top right: five stars on a stroke of ink (stamped on in vermilion as they come; flashing paper and
// vermilion like the lights while they can see you), the meter under them, what's going on under that
function drawPoliceCorner(a) {
  const u = PX, n = 5, R = 10.5, sp = 22.5, xR = SW - 16 * u, y = HUDL.star * u, W = (n - 1) * sp + 2 * R + 30;
  const fl = (T * 2.4) % 1, seeing = COP.chase ? !!COP.sightNow : !COP.resWin, ROT = [-0.12, 0.08, -0.04, 0.11, -0.07], ts = (1 - COP.starPop) / 2.5;
  drawStroke(inkStroke(Math.ceil(W / 8) * 8 - 16, 12, 22, INK.shu), xR - (W - 22) * u, y + 15 * u, -0.01, 0.95 * a);
  drawStroke(inkStroke(Math.ceil(W / 8) * 8, 32, 21, INK.ink), xR - (W - 8) * u, y, 0.015, 0.92 * a);
  for (let i = 0; i < n; i++) {
    const x = xR - (R + (n - 1 - i) * sp) * u, lit = i < COP.stars;
    if (!lit) { rotT(x, y, ROT[i], 1); ctx.globalAlpha = a * 0.4; ctx.strokeStyle = INK.paper; ctx.lineWidth = 1.1 * u; ctx.lineJoin = 'round'; ctx.stroke(polyPath(starPts(R * u * 0.92, 0.48))); continue; }
    const isNew = i === COP.stars - 1 && COP.starPop > 0, col = seeing && (fl + (i % 2) * 0.5) % 1 < 0.5 ? INK.paper : INK.shu;
    if (isNew) inkSpatter(x, y, 120 + i, INK.shu, (ts - 0.1) / 0.3, a, 13, 9, 6, 1.7);
    drawSeal(inkStar(R, 40 + i, col), x, y, ROT[i], isNew ? slapS(ts, 2.2, 0.2, 1.2) : 1, a);
  }
  if (!COP.chase) return;
  const bw = Math.ceil((W - 26) / 8) * 8, bx = xR - bw * u - 2 * u, by = HUDL.bar * u, hw = bw * u / 2, mid = bx + hw;
  drawStroke(inkStroke(bw, 13, 33, INK.paper), bx, by, 0, 0.24 * a);
  for (const [f, col, side] of [[COP.bust, INK.shu, -1], [COP.esc, INK.gold, 1]]) {
    if (!(f > 0)) continue;
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.beginPath(); ctx.rect(side < 0 ? mid - hw * f : mid, by - 12 * u, hw * f, 24 * u); ctx.clip();
    drawStroke(inkStroke(bw, 13, 34, col), bx, by, 0, a); ctx.restore();
  }
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = a; ctx.fillStyle = INK.paper; ctx.fillRect(mid - 0.7 * u, by - 8 * u, 1.4 * u, 16 * u);
  const [msg, kind] = copMsg(), col = { bust: INK.shu, warn: INK.warn, seen: INK.bad, esc: INK.gold }[kind];
  inkText(msg, xR, HUDL.stat * u, 10.5, col, a * (kind === 'bust' && (T * 4) % 1 > 0.5 ? 0.5 : 1), 'right');
}
// ---- the verdict: a seal slammed down (逮捕, arrested, in vermilion; 逃走, got away, in gold), ink thrown out round it,
// the word and what it cost (or paid) beside it on a stroke of ink
function drawVerdict() {
  if (!(COP.resT > 0)) return;
  const u = PX, cx = SW / 2, t = 2.8 - COP.resT, a = Math.min(1, COP.resT * 2.5), win = COP.resWin, y = verdictY();
  const kan = win ? ['逃', '走'] : ['逮', '捕'], col = win ? INK.gold : INK.shu;
  const tw = Math.max(inkMeasure(COP.res, 30), inkMeasure(COP.resSub, 11)), x0 = cx - (90 + tw) * u / 2, sx = x0 + 37 * u;
  drawStroke(inkStroke(Math.ceil((tw + 52) / 16) * 16, 62, 63, INK.ink), x0 + 68 * u, y + 3 * u, -0.02, 0.9 * a, clamp((t - 0.1) / 0.25, 0, 1));
  inkSpatter(sx, y, win ? 71 : 72, col, (t - 0.14) / 0.6, a, 40, 22, 11, 3.4);
  drawSeal(inkSeal(74, win ? 61 : 62, col), sx, y, win ? 0.08 : -0.1, slapS(t, 2.2, 0.16, 1.1), a * clamp(t * 12, 0, 1));
  ctx.font = Math.round(28 * u) + 'px ' + HUDF.yuji; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = win ? INK.ink : INK.paper;
  ctx.fillText(kan[0], 0, -14 * u); ctx.fillText(kan[1], 0, 15 * u);
  const ta = a * clamp((t - 0.12) * 6, 0, 1);
  inkText(COP.res, x0 + 90 * u, y - 9 * u, 30, INK.paper, ta, 'left');
  inkText(COP.resSub, x0 + 91 * u, y + 19 * u, 11, win ? INK.gold : '#ffb3a6', ta, 'left');
}
// ---- a banner (the next stage, the AI's upgrade): its seal stamped in, the words painted on beside it
function drawBanner(title, sub, col, t, a, kan) {
  const u = PX, cx = SW / 2, y = HUDL.verd * u;
  const W = (kan ? 70 : 0) + Math.max(inkMeasure(title, 22), inkMeasure(sub, 10.5)), x0 = cx - W * u / 2, tx = x0 + (kan ? 70 : 0) * u;
  const len = Math.ceil((W - (kan ? 50 : 0) + 40) / 16) * 16, rev = clamp(t / 0.25, 0, 1);
  drawStroke(inkStroke(len, 44, 52, INK.shu), tx - 12 * u, y + 11 * u, 0.012, 0.95 * a, rev);
  drawStroke(inkStroke(len, 56, 51, INK.ink), tx - 22 * u, y + 2 * u, -0.02, 0.92 * a, rev);
  if (kan) {
    inkSpatter(x0 + 28 * u, y, 140, INK.shu, (t - 0.12) / 0.5, a, 30, 14, 8, 2.6);
    drawSeal(inkSeal(56, 81, INK.shu), x0 + 28 * u, y, -0.08, slapS(t, 2, 0.16, 1.1), a * clamp(t * 12, 0, 1));
    sealText(kan, 32, INK.paper, HUDF.yuji);
  }
  const ta = a * clamp((t - 0.14) * 6, 0, 1);
  inkText(title, tx, y - 8 * u, 22, col, ta, 'left');
  inkText(sub, tx + u, y + 15 * u, 10.5, INK.paper, ta * 0.92, 'left');
  hudReset();
}
