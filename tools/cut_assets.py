"""Cut the Gemini sheets into game-ready assets.

- trees.jpg  : 4x4 sheet on magenta -> pine_0..3, tree_0..3, bush_0..3, rock_0..3 (PNG with alpha)
- leaves.jpg : 4x4 sheet on magenta -> leaf_0..15 (PNG with alpha, small)
- textures.jpg: 2x2 panels -> grass, canopy, asphalt, cliff (seamless tiles)
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

SRC = Path(sys.argv[1])
OUT = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)


def key_magenta(img):
    """Return RGBA float array with magenta keyed out and colours un-mixed."""
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    # background colour estimate from the borders
    border = np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3),
                             a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)])
    bg = np.median(border, axis=0)
    mb = min(bg[0], bg[2]) - bg[1]           # magenta-ness of the background (~250)
    m = np.minimum(r, b) - g                  # magenta-ness of each pixel
    # foreground magenta-ness assumed <= 20; anything near mb is background
    alpha = np.clip((mb - m) / (mb - 20.0), 0.0, 1.0)
    alpha = np.clip((alpha - 0.06) / 0.88, 0.0, 1.0)
    # Solid interior = surely foreground. For every edge pixel take the colour of the
    # nearest interior pixel (F) and solve alpha on the line B -> F. No magenta fringe.
    interior = ndimage.binary_erosion(alpha > 0.97, iterations=2)
    _, (iy, ix) = ndimage.distance_transform_edt(~interior, return_indices=True)
    F = a[iy, ix]
    d = F - bg
    t = ((a - bg) * d).sum(-1) / np.maximum((d * d).sum(-1), 1.0)
    alpha2 = np.clip(t, 0.0, 1.0)
    alpha2 = np.where(interior, 1.0, np.minimum(alpha2, alpha + 0.15))
    alpha2 = np.clip((alpha2 - 0.08) / 0.92, 0.0, 1.0)      # trim the faint outer halo
    fg = np.where(interior[..., None], a, F)
    return np.dstack([fg, alpha2 * 255.0])


def cut_grid(rgba, rows, cols, dilate=10):
    """Find sprites, assign each to its grid cell, return list[(r, c, crop RGBA uint8)]."""
    h, w = rgba.shape[:2]
    mask = rgba[..., 3] > 40
    merged = ndimage.binary_dilation(mask, iterations=dilate)
    lab, n = ndimage.label(merged)
    cells = {}
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        ys, xs = sl
        comp = (lab[sl] == i) & mask[sl]
        if comp.sum() < 150:
            continue
        cy = (ys.start + ys.stop) / 2
        cx = (xs.start + xs.stop) / 2
        rc = (int(cy / h * rows), int(cx / w * cols))
        y0, y1, x0, x1 = ys.start, ys.stop, xs.start, xs.stop
        if rc in cells:
            a0, a1, b0, b1 = cells[rc]
            y0, y1, x0, x1 = min(y0, a0), max(y1, a1), min(x0, b0), max(x1, b1)
        cells[rc] = (y0, y1, x0, x1)
    out = []
    for (r, c), (y0, y1, x0, x1) in sorted(cells.items()):
        # tight bbox on the real (undilated) alpha
        sub = rgba[y0:y1, x0:x1]
        ys, xs = np.nonzero(sub[..., 3] > 4)
        if len(ys) == 0:
            continue
        pad = 3
        yy0 = max(y0 + ys.min() - pad, 0)
        yy1 = min(y0 + ys.max() + 1 + pad, h)
        xx0 = max(x0 + xs.min() - pad, 0)
        xx1 = min(x0 + xs.max() + 1 + pad, w)
        crop = rgba[yy0:yy1, xx0:xx1].copy()
        # only keep pixels that belong to this cell's components (avoid neighbours' bits)
        out.append((r, c, crop.round().astype(np.uint8)))
    return out


def square_pad(arr):
    """Pad RGBA crop to a centred square so rotation looks right in-game."""
    h, w = arr.shape[:2]
    s = max(h, w)
    canvas = np.zeros((s, s, 4), np.uint8)
    canvas[(s - h) // 2:(s - h) // 2 + h, (s - w) // 2:(s - w) // 2 + w] = arr
    return canvas


def save_rgba(arr, path, max_size=None):
    im = Image.fromarray(arr, "RGBA")
    if max_size and max(im.size) > max_size:
        k = max_size / max(im.size)
        im = im.resize((max(1, round(im.size[0] * k)), max(1, round(im.size[1] * k))), Image.LANCZOS)
    im.save(path, optimize=True)
    return im.size


# ---------- trees / bushes / rocks ----------
names = ["pine", "tree", "bush", "rock"]
rgba = key_magenta(Image.open(SRC / "trees.jpg"))
pieces = cut_grid(rgba, 4, 4)
print("tree sheet pieces:", len(pieces))
for r, c, crop in pieces:
    sz = save_rgba(square_pad(crop), OUT / f"{names[r]}_{c}.png", max_size=256)
    print(f"  {names[r]}_{c}: {crop.shape[1]}x{crop.shape[0]} -> {sz}")

# ---------- leaves ----------
rgba = key_magenta(Image.open(SRC / "leaves.jpg"))
pieces = cut_grid(rgba, 4, 4, dilate=6)
print("leaf sheet pieces:", len(pieces))
for r, c, crop in pieces:
    i = r * 4 + c
    sz = save_rgba(square_pad(crop), OUT / f"leaf_{i}.png", max_size=64)
    print(f"  leaf_{i}: {crop.shape[1]}x{crop.shape[0]} -> {sz}")


# ---------- textures ----------
def flatten_light(t, sigma):
    """Remove large-scale brightness variation (vignette etc.)."""
    low = np.stack([ndimage.gaussian_filter(t[..., k], sigma, mode="wrap") for k in range(3)], -1)
    mean = t.reshape(-1, 3).mean(0)
    return np.clip(t / np.maximum(low, 1) * mean, 0, 255)


def make_seamless(t):
    s = t.shape[0]
    off = np.roll(np.roll(t, s // 2, 0), s // 2, 1)
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    # distance to the tile border, normalised 0 (border) .. 1 (centre)
    d = np.minimum(np.minimum(xx, s - 1 - xx), np.minimum(yy, s - 1 - yy)) / (s / 2)
    m = np.clip(1.0 - d / 0.55, 0, 1)        # 1 near the border -> use the rolled (seamless) copy
    m = m * m * (3 - 2 * m)
    return t * (1 - m[..., None]) + off * m[..., None]


tex = np.asarray(Image.open(SRC / "textures.jpg").convert("RGB")).astype(np.float32)
H, W = tex.shape[:2]
lum = tex.mean(2)
# find the dark separator lines
col_dark = lum.mean(0)
row_dark = lum.mean(1)
vx = int(np.argmin(col_dark[W // 2 - 60: W // 2 + 60]) + W // 2 - 60)
hy = int(np.argmin(row_dark[H // 2 - 60: H // 2 + 60]) + H // 2 - 60)
print("separators at x", vx, "y", hy)
m = 12
panels = {
    "grass": tex[m:hy - m, m:vx - m],
    "canopy": tex[m:hy - m, vx + m:W - m],
    "asphalt": tex[hy + m:H - m, m:vx - m],
    "cliff": tex[hy + m:H - m, vx + m:W - m],
}
sizes = {"grass": 384, "canopy": 384, "asphalt": 256, "cliff": 384}
for name, p in panels.items():
    ph, pw = p.shape[:2]
    s = min(ph, pw)
    y0, x0 = (ph - s) // 2, (pw - s) // 2
    sq = p[y0:y0 + s, x0:x0 + s]
    sq = flatten_light(sq, sigma=s / 5)
    sq = make_seamless(sq)
    im = Image.fromarray(sq.round().astype(np.uint8), "RGB").resize((sizes[name], sizes[name]), Image.LANCZOS)
    if name == "cliff":
        im = im.rotate(90, expand=True)       # strata run along the canyon (vertical on screen)
    im.save(OUT / f"{name}.png", optimize=True)
    # a 2x2 tiled preview to eyeball seams
    prev = Image.new("RGB", (im.size[0] * 2, im.size[1] * 2))
    for yy in range(2):
        for xx in range(2):
            prev.paste(im, (xx * im.size[0], yy * im.size[1]))
    prev.save(OUT.parent / f"preview_{name}_tiled.png")
    print(f"  {name}: panel {pw}x{ph} -> {im.size}")
