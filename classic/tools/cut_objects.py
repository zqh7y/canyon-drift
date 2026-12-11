# cut every separate object off a magenta sheet: pieces closer than GAP px are one object; sorted top-to-bottom, left-to-right
import sys, numpy as np
from PIL import Image
from scipy import ndimage
src, outdir, prefix, GAP, MAXD = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
H, W, _ = im.shape
R, G, B = im[..., 0], im[..., 1], im[..., 2]
m = np.minimum(R, B) - G
a = 1 - np.clip((m - 45) / (150 - 45), 0, 1)
a = np.minimum(a, ndimage.minimum_filter(a, size=3) + 0.35)
K = np.array([255, 0, 255], np.float32)
rgb = np.clip((im - (1 - a)[..., None] * K) / np.maximum(a, 1e-3)[..., None], 0, 255)
ex = np.clip(np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1] - 18, 0, None) * (a < 0.995)
rgb[..., 0] -= ex; rgb[..., 2] -= ex
solid = a > 0.5
grown = ndimage.binary_dilation(solid, iterations=GAP)          # join the pieces of one object
lab, n = ndimage.label(grown)
objs = []
for k, sl in enumerate(ndimage.find_objects(lab)):
    if sl is None: continue
    mask = (lab == k + 1) & (a > 0.02)
    if (mask & solid).sum() < 400: continue
    ys, xs = np.nonzero(mask & solid)
    objs.append((ys.min(), ys.max(), xs.min(), xs.max(), k + 1))
rowh = H / 6
objs.sort(key=lambda o: (round(((o[0] + o[1]) / 2) / rowh), (o[2] + o[3]) / 2))
out = []
for idx, (y0, y1, x0, x1, k) in enumerate(objs):
    y0, x0, y1, x1 = max(0, y0 - 3), max(0, x0 - 3), min(H, y1 + 4), min(W, x1 + 4)
    keep = (lab[y0:y1, x0:x1] == k)
    alpha = a[y0:y1, x0:x1] * keep
    rgba = np.dstack([rgb[y0:y1, x0:x1], alpha * 255]).astype(np.uint8)
    sp = Image.fromarray(rgba, 'RGBA')
    s = min(1, MAXD / max(sp.size)); sp = sp.resize((max(1, round(sp.width * s)), max(1, round(sp.height * s))), Image.LANCZOS)
    sp.save(f'{outdir}/{prefix}{idx}.png'); out.append((idx, (x0, y0, x1 - x0, y1 - y0), sp.size))
print(out)
sheet = Image.new('RGBA', (sum(o[2][0] + 20 for o in out) + 20, max(o[2][1] for o in out) + 40), (40, 44, 52, 255)); x = 20
for idx, box, size in out:
    sp = Image.open(f'{outdir}/{prefix}{idx}.png'); sheet.alpha_composite(sp, (x, 20)); x += size[0] + 20
sheet.convert('RGB').save(f'{outdir}/_check_{prefix}.jpg')
