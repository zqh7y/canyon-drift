# strobe picture from a harness run: road edges + car outline every 0.1 s (front in red), coloured by speed
import json, sys, math
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
d = json.load(open(sys.argv[1])); out = sys.argv[2]; t0, t1 = float(sys.argv[3]), float(sys.argv[4]); panels = int(sys.argv[5]) if len(sys.argv) > 5 else 3
T = d['trace']; road = d['road']
# trace is every 2 frames (1/30 s) from t=0
seg = [t for k, t in enumerate(T) if t0 <= k / 30 <= t1]
per = len(seg) // panels
fig, axes = plt.subplots(1, panels, figsize=(6 * panels, 9))
for k, ax in enumerate(axes):
    S = seg[k * per:(k + 1) * per]
    xs = [t[0] for t in S]; ys = [t[1] for t in S]
    x0, x1, y0, y1 = min(xs) - 110, max(xs) + 110, min(ys) - 110, max(ys) + 110
    for side in (-1, 1):
        for idx, col, ms in ((None, '#555', 1.6), (7, '#bbb', 1)):
            pts = [(r[0] + r[2] * side * (r[7] if idx else (r[4] if side < 0 else r[5])), r[1] + r[3] * side * (r[7] if idx else (r[4] if side < 0 else r[5]))) for r in road if x0 - 150 < r[0] < x1 + 150 and y0 - 150 < r[1] < y1 + 150]
            ax.plot([q[0] for q in pts], [q[1] for q in pts], '.', color=col, ms=ms)
    ax.plot(xs, ys, color='#999', lw=0.7)
    for j, t in enumerate(S):
        if j % 3: continue
        x, y, a, sp = t[0], t[1], t[4], t[3]
        fx, fy = math.sin(a), -math.cos(a); rx, ry = -fy, fx; L, W = 30, 13
        poly = [(x + fx * L + rx * W, y + fy * L + ry * W), (x + fx * L - rx * W, y + fy * L - ry * W), (x - fx * L - rx * W, y - fy * L - ry * W), (x - fx * L + rx * W, y - fy * L + ry * W)]
        ax.add_patch(Polygon(poly, closed=True, fill=False, ec=plt.cm.viridis(min(1, sp / 400)), lw=0.9))
        ax.plot([x + fx * L * 0.55, x + fx * L], [y + fy * L * 0.55, y + fy * L], color='r', lw=1.5)
    ax.set_xlim(x0, x1); ax.set_ylim(y1, y0); ax.set_aspect('equal')
plt.tight_layout(); plt.savefig(out, dpi=65)
