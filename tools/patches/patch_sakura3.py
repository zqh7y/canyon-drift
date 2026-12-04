# torii drawn as you'd see a gate standing over the road: its front leans ahead along the road (a tilted view), so the
# posts, the tie beam, the plaque and the curved black top beam all show; a soft shadow under it on the road
import sys
p = sys.argv[1]; s = open(p).read()
def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count: sys.exit(f'pattern found {n}x (want {count}): {old[:90]!r}')
    s = s.replace(old, new)
def cut(a, b, new):
    global s
    i = s.index(a); j = s.index(b, i)
    s = s[:i] + new + s[j:]
rep("const TORII = { block: 64, tunnelP: 0.32, singleP: 0.55, from: 12, to: 52, gap: 4, H: 64, nuki: 46, post: 7.5, cam: 1500, kMax: 0.0018 };",
    "const TORII = { block: 64, tunnelP: 0.32, singleP: 0.55, from: 12, to: 52, gap: 4, H: 76, nuki: 52, post: 8, f: 0.42, kMax: 0.0018, cam: 1100 };")
# the shape, in road coordinates: u across the road, v along it (+ ahead); height h shows as v = h * f
cut("// the parts of a gate: [lat from, lat to, height, depth (along the road), colour key]", "// the stretches of these runs that are dirt road", r"""// a gate's pieces as polygons in road coordinates (u across, v ahead), with a colour key:
// 0 red, 1 darker red, 2 black, 3 the plaque, 4 the posts' black feet
function toriiPolys(p) {
  const L = p.wl - 3, R = p.wr - 3, f = TORII.f, vk = TORII.H * f, vs = (TORII.H - 8) * f, vn = TORII.nuki * f, out = [], pw = TORII.post / 2;
  for (const u of [-L, R]) { out.push([0, [[u - pw, 0], [u + pw, 0], [u + pw, vs], [u - pw, vs]]]); out.push([4, [[u - pw - 0.4, -1.2], [u + pw + 0.4, -1.2], [u + pw + 0.4, 3.2], [u - pw - 0.4, 3.2]]]); }
  out.push([1, [[-L - 9, vn - 2.3], [R + 9, vn - 2.3], [R + 9, vn + 2.3], [-L - 9, vn + 2.3]]]);           // tie beam
  out.push([3, [[-6, vn + 2.6], [6, vn + 2.6], [6, vs - 2.4], [-6, vs - 2.4]]]);                           // the plaque
  out.push([0, [[-L - 12, vs - 2.6], [R + 12, vs - 2.6], [R + 12, vs + 2.4], [-L - 12, vs + 2.4]]]);       // the red beam under the top
  const top = [], bot = [], n = 14;                                                                         // the top beam, its ends swept up
  for (let k = 0; k <= n; k++) {
    const u = -L - 20 + (R + L + 40) * k / n, out2 = u < 0 ? Math.max(0, (-u - L + 2) / 22) : Math.max(0, (u - R + 2) / 22);
    const lift = 6.5 * out2 * out2, th = 7.4 * (1 - 0.55 * out2 * out2);
    top.push([u, vk + 3.4 + lift]); bot.push([u, vk + 3.4 + lift - th]);
  }
  out.push([2, top.concat(bot.reverse())]);
  return out;
}
function toriiPath(g, p, poly, dx, dy) {
  g.beginPath();
  for (let m = 0; m < poly.length; m++) { const [u, v] = poly[m], x = p.x + p.nx * u + p.tx * v + dx, y = p.y + p.ny * u + p.ty * v + dy; if (m) g.lineTo(x, y); else g.moveTo(x, y); }
  g.closePath();
}
// its shadow on the road, a little off to the side
function drawToriiShadows(g, gates) {
  g.fillStyle = 'rgba(0,0,0,0.34)';
  for (const p of gates) for (const [, poly] of toriiPolys(p)) { toriiPath(g, p, poly, 5, 6); g.fill(); }
}

""")
cut("// the gates overhead: posts standing up off the road,", "// ---------------------------------------------------------------- particles", r"""// the gates over the road (above the cars), coloured by the lanterns' light where they stand
function drawTorii() {
  if (!PETALS) return;
  const [x0, y0, x1, y1] = visibleRange(160), gates = [];
  for (const [i0, i1] of roadRuns(x0, y0, x1, y1)) for (let i = i0; i <= i1; i++) {
    const j = i % TORII.block;
    if (j < TORII.from || j > TORII.to) continue;
    const p = toriiAt(i);
    if (p) gates.push(p);
  }
  if (!gates.length) return;
  const k0 = LZ;
  ctx.setTransform(k0, 0, 0, k0, LCX - LCAMX * k0, LCY - LCAMY * k0);
  for (const p of gates) {
    const L = clamp(Math.max(lampLight(p.x + p.nx * p.wr, p.y + p.ny * p.wr), lampLight(p.x - p.nx * p.wl, p.y - p.ny * p.wl)) * 1.25, 0, 1);
    const mix = (a, b) => 'rgb(' + Math.round(lerp(a[0], b[0], L)) + ',' + Math.round(lerp(a[1], b[1], L)) + ',' + Math.round(lerp(a[2], b[2], L)) + ')';
    const cols = [mix([128, 36, 32], [226, 74, 42]), mix([100, 26, 26], [184, 50, 32]), mix([26, 20, 24], [50, 34, 34]), mix([34, 24, 26], [74, 44, 36]), mix([18, 14, 16], [34, 24, 24])];
    for (const [key, poly] of toriiPolys(p)) { toriiPath(ctx, p, poly, 0, 0); ctx.fillStyle = cols[key]; ctx.fill(); }
    // a sheen along the top beam and down the posts
    const f = TORII.f, vk = TORII.H * f, vs = (TORII.H - 8) * f, Lw = p.wl - 3, Rw = p.wr - 3;
    ctx.lineWidth = 1.4; ctx.strokeStyle = mix([70, 52, 62], [150, 104, 88]);
    ctx.beginPath(); ctx.moveTo(p.x - p.nx * (Lw + 8) + p.tx * (vk + 1.6), p.y - p.ny * (Lw + 8) + p.ty * (vk + 1.6)); ctx.lineTo(p.x + p.nx * (Rw + 8) + p.tx * (vk + 1.6), p.y + p.ny * (Rw + 8) + p.ty * (vk + 1.6)); ctx.stroke();
    ctx.strokeStyle = mix([160, 60, 50], [255, 132, 92]); ctx.lineWidth = 1.2;
    for (const u of [-Lw, Rw]) { ctx.beginPath(); ctx.moveTo(p.x + p.nx * (u - 1.6) + p.tx * 3.4, p.y + p.ny * (u - 1.6) + p.ty * 3.4); ctx.lineTo(p.x + p.nx * (u - 1.6) + p.tx * (vs - 2.6), p.y + p.ny * (u - 1.6) + p.ty * (vs - 2.6)); ctx.stroke(); }
  }
}

""")
open(p, 'w').write(s); print('ok')
