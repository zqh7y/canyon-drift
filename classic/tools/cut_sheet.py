# cut Gemini's 4x2 building sheet (magenta background) into 8 transparent sprites
import sys, numpy as np
from PIL import Image
from scipy import ndimage
src, outdir, prefix, ROWS, COLS, MAXD = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
H, W, _ = im.shape
R, G, B = im[..., 0], im[..., 1], im[..., 2]
m = np.minimum(R, B) - G                       # how magenta a pixel is
a = 1 - np.clip((m - 45) / (150 - 45), 0, 1)   # opaque where not magenta
a = np.minimum(a, ndimage.minimum_filter(a, size=3) + 0.35)   # shave the outermost fringe
K = np.array([255, 0, 255], np.float32)
al = np.maximum(a, 1e-3)[..., None]
rgb = np.clip((im - (1 - a)[..., None] * K) / al, 0, 255)   # take the magenta back out of the edge pixels
ex = np.clip(np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1] - 18, 0, None) * (a < 0.995)   # any pink left at the edges
rgb[..., 0] -= ex; rgb[..., 2] -= ex
solid = a > 0.5
lab, n = ndimage.label(solid)
objs = ndimage.find_objects(lab)
cells = {}
for k, sl in enumerate(objs):
    if sl is None: continue
    area = (lab[sl] == k + 1).sum()
    if area < 300: continue
    cy, cx = (sl[0].start + sl[0].stop) / 2, (sl[1].start + sl[1].stop) / 2
    key = (int(cy // (H / ROWS)), int(cx // (W / COLS)))
    y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
    if key in cells:
        b = cells[key]; cells[key] = (min(b[0], y0), max(b[1], y1), min(b[2], x0), max(b[3], x1))
    else: cells[key] = (y0, y1, x0, x1)
out = []
for idx, key in enumerate(sorted(cells)):
    y0, y1, x0, x1 = cells[key]
    y0, x0 = max(0, y0 - 4), max(0, x0 - 4); y1, x1 = min(H, y1 + 4), min(W, x1 + 4)
    rgba = np.dstack([rgb[y0:y1, x0:x1], a[y0:y1, x0:x1] * 255]).astype(np.uint8)
    # keep only the pieces of this cell (no specks from a neighbour)
    sp = Image.fromarray(rgba, 'RGBA')
    k = min(1, MAXD / max(sp.size)); sp = sp.resize((max(1, round(sp.width * k)), max(1, round(sp.height * k))), Image.LANCZOS)
    sp.save(f'{outdir}/{prefix}{idx}.png'); out.append((idx, key, sp.size))
print(out)
# a check sheet on a dark ground
sheet = Image.new('RGBA', (len(out) * 250, MAXD + 20), (60, 52, 40, 255))
for idx, key, size in out:
    sp = Image.open(f'{outdir}/{prefix}{idx}.png'); sheet.alpha_composite(sp, (idx * 250 + (250 - sp.width) // 2, (MAXD + 20 - sp.height) // 2))
sheet.convert('RGB').save(f'{outdir}/_check_{prefix}.jpg')
