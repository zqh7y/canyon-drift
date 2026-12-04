import sys
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, '/home/claude/drift/tools')

def key_magenta(img):
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    border = np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)])
    bg = np.median(border, axis=0)
    mb = min(bg[0], bg[2]) - bg[1]
    m = np.minimum(r, b) - g
    alpha = np.clip((mb - m) / (mb - 20.0), 0.0, 1.0)
    alpha = np.clip((alpha - 0.06) / 0.88, 0.0, 1.0)
    interior = ndimage.binary_erosion(alpha > 0.97, iterations=2)
    _, (iy, ix) = ndimage.distance_transform_edt(~interior, return_indices=True)
    F = a[iy, ix]
    d = F - bg
    t = ((a - bg) * d).sum(-1) / np.maximum((d * d).sum(-1), 1.0)
    alpha2 = np.where(interior, 1.0, np.minimum(np.clip(t, 0, 1), alpha + 0.15))
    alpha2 = np.clip((alpha2 - 0.08) / 0.92, 0.0, 1.0)
    fg = np.where(interior[..., None], a, F)
    return np.dstack([fg, alpha2 * 255.0])

SHEET = sys.argv[1] if len(sys.argv) > 1 else 'src_img/cars.jpg'
ONLY = [int(v) for v in sys.argv[2].split(',')] if len(sys.argv) > 2 else [0, 1, 2]
im = Image.open(SHEET); print('sheet', SHEET, im.size)
rgba = key_magenta(im)
mask = rgba[..., 3] > 40
lab, n = ndimage.label(ndimage.binary_dilation(mask, iterations=8))
objs = []
for i, sl in enumerate(ndimage.find_objects(lab), start=1):
    ys, xs = sl
    if (lab[sl] == i).sum() < 2000: continue
    objs.append((xs.start, sl))
objs.sort(key=lambda o: o[0])
print('cars found', len(objs))
for k, (_, sl) in enumerate(objs[:3]):
    if k not in ONLY: continue
    ys, xs = sl
    sub = rgba[ys, xs]
    yy, xx = np.nonzero(sub[..., 3] > 4)
    y0, y1, x0, x1 = yy.min(), yy.max() + 1, xx.min(), xx.max() + 1
    crop = sub[max(0, y0 - 3):y1 + 3, max(0, x0 - 3):x1 + 3].round().astype(np.uint8)
    out = Image.fromarray(crop, 'RGBA')
    kk = 200 / out.size[1]
    out = out.resize((round(out.size[0] * kk), 200), Image.LANCZOS)
    out.save(f'game/assets/car_{k}.png', optimize=True)
    print(f'car_{k}', crop.shape[1], 'x', crop.shape[0], '->', out.size)
# check sheet on dark + light
cs = [Image.open(f'game/assets/car_{k}.png') for k in range(3)]
W = sum(c.size[0] for c in cs) + 40 * 4
sheet = Image.new('RGBA', (W * 2, 240), (40, 46, 42, 255))
x = 40
for c in cs: sheet.alpha_composite(c, (x, 20)); x += c.size[0] + 40
x = W + 40
from PIL import ImageDraw
ImageDraw.Draw(sheet).rectangle([W, 0, W * 2, 240], fill=(120, 120, 124, 255))
for c in cs: sheet.alpha_composite(c, (x, 20)); x += c.size[0] + 40
sheet.save('previews/cars_check.png'); print('ok')
