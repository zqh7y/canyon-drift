import sys, json
import numpy as np
from PIL import Image
from scipy import ndimage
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


im = Image.open(sys.argv[1]); print('sheet', im.size)
rgba = key_magenta(im)
mask = rgba[..., 3] > 40
lab, n = ndimage.label(ndimage.binary_dilation(mask, iterations=6))
objs = []
for i, sl in enumerate(ndimage.find_objects(lab), start=1):
    if (lab[sl] == i).sum() < 3000: continue
    objs.append((sl[1].start, sl))
objs.sort(key=lambda o: o[0])
print('cars found', len(objs))
lens = []
for k, (_, sl) in enumerate(objs[:5]):
    sub = rgba[sl]
    yy, xx = np.nonzero(sub[..., 3] > 4)
    y0, y1, x0, x1 = yy.min(), yy.max() + 1, xx.min(), xx.max() + 1
    crop = sub[max(0, y0 - 3):y1 + 3, max(0, x0 - 3):x1 + 3].round().astype(np.uint8)
    out = Image.fromarray(crop, 'RGBA')
    lens.append(int(y1 - y0)); kk = 200 / out.size[1]
    out = out.resize((round(out.size[0] * kk), 200), Image.LANCZOS)
    out.save(f'game/assets/traffic_{k}.png', optimize=True)
    print(f'traffic_{k}', crop.shape[1], 'x', crop.shape[0], '->', out.size)
print('sheet lengths', lens)
json.dump(lens, open('src_img/traffic/lengths.json', 'w'))
