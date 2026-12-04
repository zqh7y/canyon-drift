"""Cut the Gemini sheets for the skills (prompts: art/gemini/prompts_skills.md).

- art/gemini/skills/icons_sheet.(png|jpg): 4x4 on green, the 14 skills in SKILLS order, then locked and empty
  -> assets/skill_icons.png, 4x4 cells of 128 px, each icon centred and fitted to ICON px (the game's skIcon reads it)
- art/gemini/skills/tiles_sheet.(png|jpg): 2x2 on green, the tile for ready, on, recharging, locked
  -> assets/skill_tiles.png, a strip of 4 frames of 256 px (each tile squared and fitted)
- art/gemini/skills/fx_sheet.(png|jpg): 5 rows x 5 frames on black (shockwave, smoke, sparks, shimmer, clock ring)
  -> assets/skill_fx.png, 5x5 frames of 192 px; the black turned to see-through (alpha from brightness, colour
  un-darkened), so a frame draws the same over anything

Each sheet is optional: the ones that are there are cut. numpy and Pillow only. Run from the repo root:
python3 tools/cut_skills.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "art/gemini/skills"
CELL, ICON, TILE, FX = 128, 112, 256, 192   # (px: an icon cell and the icon in it, a tile, an effect frame)


# numpy only (no scipy): the sheets are on a clean, even grid, so each cell is cut where it is
def key_chroma(img):
    """RGBA float array with the flat green background keyed out and the green un-mixed from the edges."""
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    border = np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)])
    bg = np.median(border, axis=0)
    mb, m = bg[1] - max(bg[0], bg[2]), g - np.maximum(r, b)          # (how green: the background's, each pixel's)
    alpha = np.clip((mb - m) / (mb - 20.0), 0.0, 1.0)
    alpha = np.clip((alpha - 0.06) / 0.88, 0.0, 1.0)
    # an edge pixel is the picture over the green: take the green back out (fg = (px - (1 - a) bg) / a)
    fg = np.clip((a - (1.0 - alpha[..., None]) * bg) / np.maximum(alpha[..., None], 0.05), 0, 255)
    fg[..., 1] = np.minimum(fg[..., 1], np.maximum(fg[..., 0], fg[..., 2]))   # (no green left in it: none of the art is green)
    return np.dstack([fg, alpha * 255.0])


def pieces(rgba, rows, cols, keep=3):
    """What's in each grid cell: {(r, c): (y0, y1, x0, x1)}, the box of the rows and columns with at least keep pixels
    (so a stray speck doesn't stretch it)."""
    h, w = rgba.shape[:2]
    mask = rgba[..., 3] > 40
    cells = {}
    for r in range(rows):
        for c in range(cols):
            y0, y1, x0, x1 = r * h // rows, (r + 1) * h // rows, c * w // cols, (c + 1) * w // cols
            m = mask[y0:y1, x0:x1]
            ys, xs = np.nonzero(m.sum(1) >= keep)[0], np.nonzero(m.sum(0) >= keep)[0]
            if len(ys) and len(xs) and m.sum() >= 150:
                cells[(r, c)] = (y0 + ys[0], y0 + ys[-1] + 1, x0 + xs[0], x0 + xs[-1] + 1)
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
    rgba = key_chroma(img)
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
    rgba = key_chroma(img)
    cells = pieces(rgba, 2, 2)
    assert len(cells) == 4, f"tiles: expected 4, found {len(cells)}"
    out = Image.new("RGBA", (TILE * 4, TILE), (0, 0, 0, 0))
    for k, rc in enumerate([(0, 0), (0, 1), (1, 0), (1, 1)]):
        y0, y1, x0, x1 = cells[rc]
        out.paste(fit(rgba[y0:y1, x0:x1], TILE, TILE), (k * TILE, 0))
    out.save(ROOT / "assets/skill_tiles.png", optimize=True)
    print("tiles: 4 cut -> assets/skill_tiles.png")
    done += 1

img = sheet("fx_sheet")
if img is not None:
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    H, W = a.shape[:2]
    R = C = 5
    out = Image.new("RGBA", (FX * C, FX * R), (0, 0, 0, 0))
    for r in range(R):
        for c in range(C):
            cell = a[r * H // R:(r + 1) * H // R, c * W // C:(c + 1) * W // C]
            m = cell.max(-1)
            al = np.clip((m - 10.0) / 235.0, 0.0, 1.0)              # (black: see-through; the near-black haze of a jpeg too)
            col = np.clip(cell * 255.0 / np.maximum(m, 1.0)[..., None], 0, 255)   # (the colour at full strength; the alpha carries the fade)
            rgba = np.dstack([col, al * 255.0])
            im = Image.fromarray(rgba.round().clip(0, 255).astype(np.uint8), "RGBA").resize((FX, FX), Image.LANCZOS)
            out.paste(im, (c * FX, r * FX))
    out.save(ROOT / "assets/skill_fx.png", optimize=True)
    print("fx: 5 x 5 frames ->", "assets/skill_fx.png")
    done += 1

if not done:
    print("no sheets yet in", SRC, "(see art/gemini/prompts_skills.md)")
