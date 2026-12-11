import json, sys, math
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
d = json.load(open(sys.argv[1])); out = sys.argv[2]
t0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0; t1 = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9
D = [r for r in d['dbg'] if t0 <= r[0] <= t1]
t = [r[0] for r in D]
fig, ax = plt.subplots(5, 1, figsize=(16, 14), sharex=True)
ax[0].plot(t, [r[1] for r in D], label='speed'); ax[0].plot(t, [r[2] for r in D], label='target v'); ax[0].legend(); ax[0].grid()
ax[1].plot(t, [57.3 * r[3] for r in D], label='slip'); ax[1].plot(t, [57.3 * r[4] for r in D], label='target slip'); ax[1].plot(t, [57.3 * r[5] for r in D], label='steer', alpha=0.6); ax[1].legend(); ax[1].grid()
ax[2].plot(t, [r[6] for r in D], label='spin'); ax[2].plot(t, [100 * r[7] for r in D], label='brake x100'); ax[2].plot(t, [r[13] for r in D], label='rear slide'); ax[2].legend(); ax[2].grid()
ax[3].plot(t, [r[8] for r in D], label='lat'); ax[3].plot(t, [r[9] for r in D], label='line'); ax[3].axhline(60, color='k'); ax[3].axhline(-60, color='k'); ax[3].legend(); ax[3].grid()
ax[4].plot(t, [r[10] for r in D], label='wanted turn'); ax[4].plot(t, [r[11] for r in D], label='yaw rate'); ax[4].plot(t, [r[12] for r in D], label='hold'); ax[4].plot(t, [r[14] for r in D], label='road k x1000'); ax[4].legend(); ax[4].grid()
for h in d.get('hitsAt', []):
    if t0 <= h <= t1:
        for a in ax: a.axvline(h, color='r', lw=2, alpha=0.5)
plt.tight_layout(); plt.savefig(out, dpi=50)
