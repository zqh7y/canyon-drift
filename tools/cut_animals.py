"""Cut the Gemini sheets for the living night.

- art/gemini/animals/animals_sheet.jpg: 4x3 on magenta, top-down animals, each as two frames
  (deer, fox / tanuki, boar / owl, cat) -> assets_night/animals.png, one strip of 12 frames
  on a shared grid (each frame centred on the animal's centre of mass, so the two frames of an
  animal line up), plus assets_night/animals.json with the frame size and each animal's length
- art/gemini/hud/horn_sheet.jpg: 2x2 on green; the bottom left (three curved brush strokes, the
  horn's sound waves) -> assets/hud_waves.png, cut into its three strokes (three frames, inner to outer)

Run from the repo root: python3 tools/cut_animals.py
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent


def key_chroma(img, kind):
    """RGBA float array with a flat magenta or green background keyed out, edge colours un-mixed."""
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    border = np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)])
    bg = np.median(border, axis=0)
    if kind == "magenta":
        mb, m = min(bg[0], bg[2]) - bg[1], np.minimum(r, b) - g
    else:
        mb, m = bg[1] - max(bg[0], bg[2]), g - np.maximum(r, b)
    alpha = np.clip((mb - m) / (mb - 20.0), 0.0, 1.0)
    alpha = np.clip((alpha - 0.06) / 0.88, 0.0, 1.0)
    # inside: surely the picture; at the edge take the colour of the nearest inside pixel and work the
    # alpha out on the line from the background to it (so no coloured fringe)
    interior = ndimage.binary_erosion(alpha > 0.97, iterations=2)
    _, (iy, ix) = ndimage.distance_transform_edt(~interior, return_indices=True)
    F = a[iy, ix]
    d = F - bg
    t = ((a - bg) * d).sum(-1) / np.maximum((d * d).sum(-1), 1.0)
    alpha2 = np.where(interior, 1.0, np.minimum(np.clip(t, 0.0, 1.0), alpha + 0.15))
    alpha2 = np.clip((alpha2 - 0.08) / 0.92, 0.0, 1.0)
    fg = np.where(interior[..., None], a, F)
    return np.dstack([fg, alpha2 * 255.0])


def pieces(rgba, rows, cols, dilate=8):
    """The sprites on the sheet, by grid cell: {(r, c): (y0, y1, x0, x1)} (the union of the bits in a cell)."""
    h, w = rgba.shape[:2]
    mask = rgba[..., 3] > 40
    lab, n = ndimage.label(ndimage.binary_dilation(mask, iterations=dilate))
    cells = {}
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        ys, xs = sl
        if ((lab[sl] == i) & mask[sl]).sum() < 150:
            continue
        rc = (int((ys.start + ys.stop) / 2 / h * rows), int((xs.start + xs.stop) / 2 / w * cols))
        y0, y1, x0, x1 = ys.start, ys.stop, xs.start, xs.stop
        if rc in cells:
            a0, a1, b0, b1 = cells[rc]
            y0, y1, x0, x1 = min(y0, a0), max(y1, a1), min(x0, b0), max(x1, b1)
        cells[rc] = (y0, y1, x0, x1)
    return cells


# ---------- the animals ----------
NAMES = [["deer_0", "deer_1", "fox_0", "fox_1"], ["tanuki_0", "tanuki_1", "boar_0", "boar_1"], ["owl_0", "owl_1", "cat_0", "cat_1"]]
rgba = key_chroma(Image.open(ROOT / "art/gemini/animals/animals_sheet.jpg"), "magenta")
cells = pieces(rgba, 3, 4)
assert len(cells) == 12, f"expected 12 animals, found {len(cells)}"
frames, info = {}, {}
for (r, c), (y0, y1, x0, x1) in cells.items():
    name = NAMES[r][c]
    sub = rgba[y0:y1, x0:x1]
    al = sub[..., 3] / 255.0
    cy, cx = ndimage.center_of_mass(al)
    frames[name] = (sub, y0 + cy, x0 + cx)
    ys, xs = np.nonzero(al > 0.1)
    info[name] = {"len": int(ys.max() - ys.min() + 1), "wid": int(xs.max() - xs.min() + 1)}
# one cell size for all: big enough for every frame round its centre of mass
half = 0
for name, (sub, cy, cx) in frames.items():
    (y0, y1, x0, x1) = cells[[(r, c) for r in range(3) for c in range(4) if NAMES[r][c] == name][0]]
    ys, xs = np.nonzero(sub[..., 3] > 4)
    half = max(half, cy - (y0 + ys.min()), (y0 + ys.max()) - cy, cx - (x0 + xs.min()), (x0 + xs.max()) - cx)
half = int(np.ceil(half)) + 3
S = 2 * half
OUTS = 128                                      # each frame in the strip, px
strip = Image.new("RGBA", (OUTS * 12, OUTS), (0, 0, 0, 0))
order = [n for row in NAMES for n in row]
for k, name in enumerate(order):
    sub, cy, cx = frames[name]
    (y0, y1, x0, x1) = cells[[(r, c) for r in range(3) for c in range(4) if NAMES[r][c] == name][0]]
    canvas = np.zeros((S, S, 4), np.float32)
    oy, ox = int(round(half - (cy - y0))), int(round(half - (cx - x0)))
    hh, ww = sub.shape[:2]
    ya, xa = max(0, oy), max(0, ox)
    yb, xb = min(S, oy + hh), min(S, ox + ww)
    canvas[ya:yb, xa:xb] = sub[ya - oy:yb - oy, xa - ox:xb - ox]
    im = Image.fromarray(canvas.round().clip(0, 255).astype(np.uint8), "RGBA").resize((OUTS, OUTS), Image.LANCZOS)
    strip.paste(im, (k * OUTS, 0))
strip.save(ROOT / "assets_night/animals.png", optimize=True)
k = OUTS / S                                    # sheet px -> strip px
meta = {"frame": OUTS, "order": order, "sheetPxPerFrame": S, "len": {n: round(info[n]["len"] * k, 1) for n in order}, "wid": {n: round(info[n]["wid"] * k, 1) for n in order}}
(ROOT / "assets_night/animals.json").write_text(json.dumps(meta, indent=1))
print("animals: frame", S, "px on the sheet ->", OUTS, "| lengths in strip px:", {n: meta["len"][n] for n in order[::2]})

# ---------- the horn's sound waves ----------
rgba = key_chroma(Image.open(ROOT / "art/gemini/hud/horn_sheet.jpg"), "green")
cells = pieces(rgba, 2, 2)
y0, y1, x0, x1 = cells[(1, 0)]
sub = rgba[y0:y1, x0:x1]
ys, xs = np.nonzero(sub[..., 3] > 4)
sub = sub[max(0, ys.min() - 2):ys.max() + 3, max(0, xs.min() - 2):xs.max() + 3]
# split into its three strokes (left to right: inner, middle, outer), each taking the white edge nearest it, as three
# frames of one strip: drawn over each other they make the sticker again, and the game ripples them out one by one
al = sub[..., 3]
ink = (al > 128) & (sub[..., :3].mean(-1) < 110)
lab, n = ndimage.label(ink, structure=np.ones((3, 3)))
size = ndimage.sum(ink, lab, range(1, n + 1))
keep = [int(k) + 1 for k in np.argsort(size)[::-1][:3]]
keep.sort(key=lambda k: ndimage.center_of_mass(lab == k)[1])
_, (iy, ix) = ndimage.distance_transform_edt(~np.isin(lab, keep), return_indices=True)
near = lab[iy, ix]
hh, ww = sub.shape[:2]
kk = 160 / max(hh, ww)
fw, fh = max(1, round(ww * kk)), max(1, round(hh * kk))
strip = Image.new("RGBA", (fw * 3, fh), (0, 0, 0, 0))
for j, k in enumerate(keep):
    f = sub.copy()
    f[..., 3] = np.where(near == k, al, 0)
    im = Image.fromarray(f.round().clip(0, 255).astype(np.uint8), "RGBA").resize((fw, fh), Image.LANCZOS)
    strip.paste(im, (j * fw, 0))
strip.save(ROOT / "assets/hud_waves.png", optimize=True)
print("waves:", ww, "x", hh, "-> 3 strokes of", fw, "x", fh)
