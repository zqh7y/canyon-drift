import json, sys, math
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
d = json.load(open(sys.argv[1])); out = sys.argv[2]; wins = [tuple(map(float, w.split('-'))) for w in sys.argv[3].split(',')]
T = d['trace']; road = d['road']
fig, axes = plt.subplots(1, len(wins), figsize=(7 * len(wins), 8), squeeze=False); axes = axes[0]
for ax, (t0, t1) in zip(axes, wins):
    S = [t for k, t in enumerate(T) if t0 <= k / 30 <= t1]
    xs = [t[0] for t in S]; ys = [t[1] for t in S]
    x0, x1, y0, y1 = min(xs) - 80, max(xs) + 80, min(ys) - 80, max(ys) + 80
    for side in (-1, 1):
        pts = [(r[0] + r[2] * side * (r[4] if side < 0 else r[5]), r[1] + r[3] * side * (r[4] if side < 0 else r[5])) for r in road if x0 - 150 < r[0] < x1 + 150 and y0 - 150 < r[1] < y1 + 150]
        ax.plot([q[0] for q in pts], [q[1] for q in pts], '.', color='#555', ms=1.5)
    F = [(t[0] + math.sin(t[4]) * 18, t[1] - math.cos(t[4]) * 18) for t in S]
    Rr = [(t[0] - math.sin(t[4]) * 18, t[1] + math.cos(t[4]) * 18) for t in S]
    ax.plot([p[0] for p in F], [p[1] for p in F], color='tab:blue', lw=1.5, label='front axle')
    ax.plot([p[0] for p in Rr], [p[1] for p in Rr], color='tab:red', lw=1.5, label='rear axle')
    for j, t in enumerate(S):
        if j % 2: continue
        x, y, a = t[0], t[1], t[4]
        fx, fy = math.sin(a), -math.cos(a); rx, ry = -fy, fx; L, W = 30, 13
        poly = [(x + fx * L + rx * W, y + fy * L + ry * W), (x + fx * L - rx * W, y + fy * L - ry * W), (x - fx * L - rx * W, y - fy * L - ry * W), (x - fx * L + rx * W, y - fy * L + ry * W)]
        ax.add_patch(Polygon(poly, closed=True, fill=False, ec='#888', lw=0.6))
    ax.legend(); ax.set_xlim(x0, x1); ax.set_ylim(y1, y0); ax.set_aspect('equal'); ax.set_title(f'{t0}-{t1}s')
plt.tight_layout(); plt.savefig(out, dpi=65)
