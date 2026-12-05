"""Cut Gemini's main-screen tiles (prompt: art/gemini/prompts_menu.md, IMAGE 1).

- art/gemini/menu/tiles_v1.(png|jpg|jpeg|webp): three photo tiles with rounded corners on near-black (Artem's pick, 5 Dec 2026, "this"):
  a tall one on the left (Career: your car and a rival on a night mountain road) and two squares on the right, Police
  chase on top (a bridge at night, the police behind) and Tuning below (a car under a dust cover in a garage)
  -> assets/menu_career.webp, menu_chase.webp, menu_tune.webp

Each tile is found on the sheet by where it differs from the background (not by fixed numbers), then cut INSET px in
from its edge, so no background shows at its sides; its rounded corners are cut off in the game (MENUL.r, a larger
radius than the sheet's). The sheet is optional: without it nothing is cut (the game draws the tiles in code then).
numpy and Pillow only. Run from the repo root: python3 tools/cut_menu.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "art/gemini/menu"
OUT = ROOT / "assets"
INSET, Q = 3, 84   # (px off each edge; the webp's quality)


def runs(v, th):
    """(start, end) of each stretch where v is over th."""
    r, s = [], None
    for i, x in enumerate(v):
        if x > th and s is None:
            s = i
        if x <= th and s is not None:
            r.append((s, i)); s = None
    if s is not None:
        r.append((s, len(v)))
    return [p for p in r if p[1] - p[0] > 40]   # (a tile, not a speck)


def sheet(name):
    """The sheet as png, jpg, jpeg or webp, whichever is there (None if none is)."""
    for ext in ("png", "jpg", "jpeg", "webp"):
        p = SRC / f"{name}.{ext}"
        if p.exists():
            return Image.open(p).convert("RGB")
    return None


def main():
    im = sheet("tiles_v1")
    if im is None:
        print("no art/gemini/menu/tiles_v1 sheet: nothing cut")
        return
    a = np.asarray(im).astype(int)
    bg = np.median(np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3)]), axis=0)
    d = np.abs(a - bg).sum(2) > 18                     # (not background)
    cols = runs(d.mean(0), 0.05)
    if len(cols) != 2:
        raise SystemExit(f"expected two columns of tiles, found {cols}")
    (lx0, lx1), (rx0, rx1) = cols
    left = runs(d[:, lx0 + 20:lx1 - 20].mean(1), 0.02)
    right = runs(d[:, rx0 + 20:rx1 - 20].mean(1), 0.05)
    if len(left) != 1 or len(right) != 2:
        raise SystemExit(f"expected one tile on the left and two on the right, found {left} and {right}")
    tiles = {"career": (lx0, left[0][0], lx1, left[0][1]), "chase": (rx0, right[0][0], rx1, right[0][1]),
             "tune": (rx0, right[1][0], rx1, right[1][1])}
    for name, (x0, y0, x1, y1) in tiles.items():
        t = im.crop((x0 + INSET, y0 + INSET, x1 - INSET, y1 - INSET))
        p = OUT / f"menu_{name}.webp"
        t.save(p, "WEBP", quality=Q, method=6)
        print(name, (x0, y0, x1, y1), t.size, p.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
