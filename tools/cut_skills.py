"""Cut the Gemini sheets for the skills (prompts: art/gemini/prompts_skills.md).

- art/gemini/skills/icons_sheet.(png|jpg): 4x4 on green, the 14 skills in SKILLS order, then locked and empty
  -> assets/skill_icons.png, 4x4 cells of 128 px, each icon centred and fitted to ICON px (the game's skIcon reads it)
- art/gemini/skills/tiles_sheet.(png|jpg): 2x2 on green, the tile for ready, on, recharging, locked
  -> assets/skill_tiles.png, a strip of 4 frames of 128 px (each tile squared and fitted)
- art/gemini/skills/fx_sheet.(png|jpg): 5 rows x 5 frames on black (shockwave, smoke, sparks, shimmer, clock ring)
  -> assets/skill_fx.png, 5x5 frames of 128 px; the black turned to see-through (alpha from brightness, colour
  un-darkened), so a frame draws the same over anything

Each sheet is optional: the ones that are there are cut. Run from the repo root: python3 tools/cut_skills.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "art/gemini/skills"
CELL, ICON = 128, 112


# (the keying and the grid finder are the animals cutter's: tools/cut_animals.py)
def key_chroma(img, kind):
    from scipy import ndimage  # (only the keyed sheets need it: icons, tiles)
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
    from scipy import ndimage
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


def sheet(name):
    for ext in ("png", "jpg", "jpeg", "webp"):
        p = SRC / f"{name}.{ext}"
        if p.exists():
            return Image.open(p)
    return None


def fit(sub, size, box):
    """sub (RGBA float array) trimmed to what's in it and fitted, centred, into a size x size image (box px at most)."""
    ys, xs = np.nonzero(sub[..., 3] > 6)
    sub = sub[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = sub.shape[:2]
    k = box / max(h, w)
    im = Image.fromarray(sub.round().clip(0, 255).astype(np.uint8), "RGBA").resize((max(1, round(w * k)), max(1, round(h * k))), Image.LANCZOS)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(im, ((size - im.width) // 2, (size - im.height) // 2), im)
    return out


done = 0
img = sheet("icons_sheet")
if img is not None:
    rgba = key_chroma(img, "green")
    cells = pieces(rgba, 4, 4)
    missing = [(r, c) for r in range(4) for c in range(4) if (r, c) not in cells]
    assert len(missing) <= 2, f"icons: expected 16 (or 14), cells empty: {missing}"
    out = Image.new("RGBA", (CELL * 4, CELL * 4), (0, 0, 0, 0))
    for (r, c), (y0, y1, x0, x1) in cells.items():
        out.paste(fit(rgba[y0:y1, x0:x1], CELL, ICON), (c * CELL, r * CELL))
    out.save(ROOT / "assets/skill_icons.png", optimize=True)
    print("icons:", len(cells), "cut ->", "assets/skill_icons.png", "(empty cells:", missing, ")")
    done += 1

img = sheet("tiles_sheet")
if img is not None:
    rgba = key_chroma(img, "green")
    cells = pieces(rgba, 2, 2)
    assert len(cells) == 4, f"tiles: expected 4, found {len(cells)}"
    out = Image.new("RGBA", (CELL * 4, CELL), (0, 0, 0, 0))
    for k, rc in enumerate([(0, 0), (0, 1), (1, 0), (1, 1)]):
        y0, y1, x0, x1 = cells[rc]
        out.paste(fit(rgba[y0:y1, x0:x1], CELL, CELL), (k * CELL, 0))
    out.save(ROOT / "assets/skill_tiles.png", optimize=True)
    print("tiles: 4 cut -> assets/skill_tiles.png")
    done += 1

img = sheet("fx_sheet")
if img is not None:
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    H, W = a.shape[:2]
    R = C = 5
    out = Image.new("RGBA", (CELL * C, CELL * R), (0, 0, 0, 0))
    for r in range(R):
        for c in range(C):
            cell = a[r * H // R:(r + 1) * H // R, c * W // C:(c + 1) * W // C]
            m = cell.max(-1)
            al = np.clip((m - 10.0) / 235.0, 0.0, 1.0)              # (black: see-through; the near-black haze of a jpeg too)
            col = np.clip(cell * 255.0 / np.maximum(m, 1.0)[..., None], 0, 255)   # (the colour at full strength; the alpha carries the fade)
            rgba = np.dstack([col, al * 255.0])
            im = Image.fromarray(rgba.round().clip(0, 255).astype(np.uint8), "RGBA").resize((CELL, CELL), Image.LANCZOS)
            out.paste(im, (c * CELL, r * CELL))
    out.save(ROOT / "assets/skill_fx.png", optimize=True)
    print("fx: 5 x 5 frames ->", "assets/skill_fx.png")
    done += 1

if not done:
    print("no sheets yet in", SRC, "(see art/gemini/prompts_skills.md)")
