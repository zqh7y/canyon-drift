# draw a trace: road edges, lots, and every car's box over time (older = fainter); player red, traffic white, police blue
import json, sys, math
from PIL import Image, ImageDraw, ImageFont
tr = json.load(open(sys.argv[1])); out = sys.argv[2]
focus = sys.argv[3] if len(sys.argv) > 3 else 'player'      # 'player' or a car id
every = int(sys.argv[4]) if len(sys.argv) > 4 else 3
F = tr['frames']
xs, ys = [], []
for f in F:
    if focus == 'player': xs.append(f['p'][0]); ys.append(f['p'][1])
    else:
        for c in f['c']:
            if c[0] == focus: xs.append(c[1]); ys.append(c[2])
    for c in f['c']:
        if focus == 'all': xs.append(c[1]); ys.append(c[2])
pad = 260
x0, x1, y0, y1 = min(xs) - pad, max(xs) + pad, min(ys) - pad, max(ys) + pad
W = 1100; sc = W / (x1 - x0); H = int((y1 - y0) * sc)
if H > 2400: sc = 2400 / (y1 - y0); H = 2400; W = int((x1 - x0) * sc)
img = Image.new('RGB', (W, H), (16, 18, 24)); d = ImageDraw.Draw(img, 'RGBA')
P = lambda x, y: ((x - x0) * sc, (y - y0) * sc)
R = tr['road']
for side in (-1, 1):
    pts = [P(p[0] + p[2] * side * (p[4] if side < 0 else p[5]), p[1] + p[3] * side * (p[4] if side < 0 else p[5])) for p in R]
    d.line(pts, fill=(120, 120, 130, 255), width=2)
d.line([P(p[0], p[1]) for p in R], fill=(200, 170, 60, 120), width=1)
for (px, py, tx, ty, hl, hw) in tr['pads']:
    a = hl - hw; nx, ny = -ty, tx
    poly = []
    for k in range(0, 181, 10):
        t = math.radians(k - 90); ux, uy = math.cos(t), math.sin(t)
        poly.append(P(px + tx * (a + hw * ux) + nx * hw * uy, py + ty * (a + hw * ux) + ny * hw * uy))
    for k in range(180, 361, 10):
        t = math.radians(k - 90); ux, uy = math.cos(t), math.sin(t)
        poly.append(P(px + tx * (-a + hw * ux) + nx * hw * uy, py + ty * (-a + hw * ux) + ny * hw * uy))
    d.polygon(poly, outline=(140, 140, 150, 255))
def box(x, y, a, L, Wd, col):
    fx, fy = math.sin(a), -math.cos(a); rx, ry = -fy, fx
    pts = [P(x + fx * L / 2 * s1 + rx * Wd / 2 * s2, y + fy * L / 2 * s1 + ry * Wd / 2 * s2) for s1, s2 in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
    d.polygon(pts, outline=col)
    d.line([P(x, y), P(x + fx * L / 2, y + fy * L / 2)], fill=col, width=1)
n = len(F)
for i, f in enumerate(F):
    if i % every and i != n - 1: continue
    al = int(50 + 205 * (i / max(1, n - 1)))
    box(f['p'][0], f['p'][1], f['p'][2], 60, 30, (255, 70, 60, al))
    for c in f['c']:
        cid, x, y, a, L, Wd, cop, st, v, quit, dark = c
        col = (90, 150, 255, al) if cop else (230, 230, 230, al)
        if cop and quit: col = (255, 200, 60, al)
        box(x, y, a, L, Wd, col)
try: fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
except Exception: fnt = None
last = F[-1]
for c in last['c']:
    x, y = P(c[1], c[2]); d.text((x + 8, y - 8), f"{c[0]} {c[7]}{'*' if c[6] else ''} v{c[8]} {c[9]}", fill=(255, 255, 255, 255), font=fnt)
x, y = P(last['p'][0], last['p'][1]); d.text((x + 8, y - 8), 'YOU', fill=(255, 120, 120, 255), font=fnt)
d.text((8, 8), f"t {F[0]['t']} → {F[-1]['t']}  (fainter = earlier)", fill=(255, 255, 255, 255), font=fnt)
img.save(out); print(out, img.size)
