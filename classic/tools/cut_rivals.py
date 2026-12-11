# Cut the rival car sheets (magenta #FF00FF background, 2 rows: 3/4 view left, top view right).
# usage: cut_rivals.py manifest.json sheetdir outdir   (sheetdir has s01.png .. s15.png in manifest order)
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage
man, sdir, odir = sys.argv[1], sys.argv[2], sys.argv[3]
M = json.load(open(man))

def key_magenta(im):
    im = im.astype(np.float32)
    R, G, B = im[..., 0], im[..., 1], im[..., 2]
    m = np.minimum(R, B) - G                       # how magenta a pixel is
    a = 1 - np.clip((m - 60) / (175 - 60), 0, 1)
    a = np.minimum(a, ndimage.minimum_filter(a, size=3) + 0.35)
    K = np.array([255, 0, 255], np.float32)
    rgb = np.clip((im - (1 - a)[..., None] * K) / np.maximum(a, 1e-3)[..., None], 0, 255)
    ex = np.clip(np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1] - 20, 0, None) * (a < 0.995)
    rgb[..., 0] -= ex; rgb[..., 2] -= ex           # kill magenta spill on the edges
    return rgb, a

def objects(a, gap):
    solid = a > 0.5
    lab, n = ndimage.label(ndimage.binary_dilation(solid, iterations=gap))
    objs = []
    for k, sl in enumerate(ndimage.find_objects(lab)):
        if sl is None: continue
        sz = (lab[sl] == k + 1).sum()
        if sz < 0.004 * a.size: continue
        ys, xs = np.nonzero((lab == k + 1) & solid)
        objs.append(dict(y0=ys.min(), y1=ys.max(), x0=xs.min(), x1=xs.max(), k=k + 1))
    return lab, objs

def crop(rgb, a, lab, o, pad=4):
    H, W = a.shape
    y0, x0 = max(0, o['y0'] - pad), max(0, o['x0'] - pad)
    y1, x1 = min(H, o['y1'] + pad + 1), min(W, o['x1'] + pad + 1)
    keep = lab[y0:y1, x0:x1] == o['k']
    al = a[y0:y1, x0:x1] * keep
    return Image.fromarray(np.dstack([rgb[y0:y1, x0:x1], al * 255]).astype(np.uint8), 'RGBA')

report = []
for i, s in enumerate(M['sheets']):
    im = np.asarray(Image.open(next(p for p in [f'{sdir}/s{i+1:02d}.png', f'{sdir}/s{i+1:02d}.jpg'] if __import__('os').path.exists(p))).convert('RGB'))
    H, W, _ = im.shape
    rgb, a = key_magenta(im)
    lab, objs = objects(a, max(2, W // 300))
    for row, car in s['rows'].items():
        r = int(row) - 1
        inrow = [o for o in objs if (r * H / 2) <= (o['y0'] + o['y1']) / 2 < ((r + 1) * H / 2)]
        inrow.sort(key=lambda o: (o['x0'] + o['x1']) / 2)
        if len(inrow) < 2:
            report.append(f'sheet {i+1} row {row}: found {len(inrow)} objects'); continue
        q, t = inrow[0], inrow[-1]
        qi = crop(rgb, a, lab, q)
        if car in s.get('flip34', []): qi = qi.transpose(Image.FLIP_LEFT_RIGHT)
        ti = crop(rgb, a, lab, t).transpose(Image.ROTATE_270)   # front pointing left -> front up
        qi.save(f'{odir}/r{car:02d}_q.png'); ti.save(f'{odir}/r{car:02d}_t.png')
        report.append(f'car {car}: q {qi.size} t {ti.size}')
print('\n'.join(report))
