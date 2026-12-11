"""Cut Gemini's sheets for Canyon Drift Mini (the prompts are in mini/gemini.md) into mini/assets/.

    python3 mini/tools/cut.py SHEET KIND [--show]

KIND says which sheet it is and what each cell becomes (row by row, left to right):
  top   4 x 3, seen from straight above, on magenta: 8 cars (nose up), 3 ponds, a smoke puff
  side  4 x 4, seen from the game's camera, on magenta: 6 trees, 4 rocks, 3 bushes, tyres, the turn sign, a stump
  tex   2 x 2, edge to edge: grass, asphalt, gravel, kerb (made to tile)
  ui    2 x 2, on magenta: the logo, the results card, the hold hand, the crash badge

A sheet's background is whatever colour its border is (magenta asked for; green or white work too). Each object is
found as a blob where the sheet isn't that colour. With exactly one blob a cell, they're taken in reading order (rows
found by the gaps between them, so a grid that came out uneven still works); otherwise each blob goes to the cell its
middle falls in (bits of one object stay together), so a tree that pokes over a cell's line still comes out whole. It's keyed off the background with the edges un-mixed (no pink fringe), trimmed
and scaled to at most MAX px on its longest side, and saved as assets/NAME.png; assets/art.json then lists every
picture in assets/, which is how the game knows to use it instead of its stand-in. --show also writes
mini/art/check_KIND.png: the cut pictures on grey, to look over.

numpy and Pillow only.
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(os.environ.get("CUT_OUT", ROOT / "assets"))     # (CUT_OUT: somewhere else, for a try)
ART = Path(os.environ.get("CUT_OUT", ROOT / "art"))

SHEETS = {
    "top": (4, 3, ["car_me", "car_t0", "car_t1", "car_t2",
                   "car_t3", "car_t4", "car_t5", "car_t6",
                   "pond_0", "pond_1", "pond_2", "smoke"]),
    "side": (4, 4, ["tree_0", "tree_1", "tree_2", "tree_3",
                    "tree_4", "tree_5", "rock_0", "rock_1",
                    "rock_2", "rock_3", "bush_0", "bush_1",
                    "bush_2", "tyres", "sign_turn", "stump"]),
    "tex": (2, 2, ["tex_grass", "tex_asphalt", "tex_gravel", "tex_kerb"]),
    "ui": (2, 2, ["ui_logo", "ui_card", "ui_hand", "ui_badge"]),
}
MAX = {"car": 320, "tree": 420, "pond": 384, "ui": 640, "tex": 1024}
STEP = 4          # the blob search runs on a grid this coarse (px)


def max_px(name):
    for k, v in MAX.items():
        if name.startswith(k):
            return v
    return 256


def key(img):
    """RGBA float array: the background colour (the border's median) keyed out, edges un-mixed from it.

    For a coloured background (magenta, green) the key is its own channels' lead: for magenta min(R, B) - G. A pixel
    part object, part background has that lead in proportion, so the alpha comes out exact on soft edges (smoke, a
    tree's needles) and the un-mixing takes the background off them. Objects mustn't be the background's colour (no
    pink or purple on magenta): that's in the prompts. A white or black background falls back to how far from it.
    """
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    border = np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3), a[:, :6].reshape(-1, 3), a[:, -6:].reshape(-1, 3)])
    bg = np.median(border, axis=0)
    hi, lo = [c for c in range(3) if bg[c] > 128], [c for c in range(3) if bg[c] <= 128]
    if hi and lo:
        lead = lambda x: x[..., hi].min(axis=-1) - x[..., lo].max(axis=-1)
        full = float(lead(bg))
        alpha = np.clip((full - lead(a)) / full, 0.0, 1.0)
    else:
        d = np.sqrt(((a - bg) ** 2).sum(axis=2))
        alpha = np.clip((d - 38.0) / 90.0, 0.0, 1.0)
    alpha[alpha < 0.06] = 0.0                       # (the sheet's own noise)
    fg = np.clip((a - (1.0 - alpha[..., None]) * bg) / np.maximum(alpha[..., None], 0.05), 0, 255)
    return np.dstack([fg, alpha * 255.0]), bg


def blobs(alpha, min_cells=12):
    """Connected blobs of the coarse mask (8-neighbours, grown by a cell so a trunk stays with its crown):
    a list of (x0, y0, x1, y1, cx, cy) in full-size px."""
    h, w = alpha.shape
    gh, gw = h // STEP, w // STEP
    m = alpha[: gh * STEP, : gw * STEP].reshape(gh, STEP, gw, STEP).max(axis=(1, 3)) > 0.35
    grown = m.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            grown |= np.roll(np.roll(m, dy, axis=0), dx, axis=1)
    seen = np.zeros_like(grown)
    out = []
    for y in range(gh):
        for x in range(gw):
            if not grown[y, x] or seen[y, x]:
                continue
            stack, cells = [(y, x)], []
            seen[y, x] = True
            while stack:
                cy, cx = stack.pop()
                cells.append((cy, cx))
                for ny in (cy - 1, cy, cy + 1):
                    for nx in (cx - 1, cx, cx + 1):
                        if 0 <= ny < gh and 0 <= nx < gw and grown[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            stack.append((ny, nx))
            if len(cells) < min_cells:
                continue
            ys = np.array([c[0] for c in cells])
            xs = np.array([c[1] for c in cells])
            out.append((xs.min() * STEP, ys.min() * STEP, (xs.max() + 1) * STEP, (ys.max() + 1) * STEP,
                        xs.mean() * STEP + STEP / 2, ys.mean() * STEP + STEP / 2, len(cells)))
    return out


def seamless(img):
    """Make a texture tile: blend it with itself moved half a tile, the original kept in the middle."""
    a = np.asarray(img).astype(np.float32)
    h, w = a.shape[:2]
    b = np.roll(np.roll(a, h // 2, axis=0), w // 2, axis=1)
    yy, xx = np.mgrid[0:h, 0:w]
    edge = np.minimum(np.minimum(xx, w - 1 - xx) / (w / 2), np.minimum(yy, h - 1 - yy) / (h / 2))
    m = np.clip(edge * 2.2, 0, 1)[..., None]
    return Image.fromarray(np.clip(a * m + b * (1 - m), 0, 255).astype(np.uint8))


def cut_tex(img, cols, rows, names):
    w, h = img.size
    for i, name in enumerate(names):
        cx, cy = i % cols, i // cols
        x0, y0, x1, y1 = cx * w // cols, cy * h // rows, (cx + 1) * w // cols, (cy + 1) * h // rows
        ins = int(min(x1 - x0, y1 - y0) * 0.03)          # (off any line between them)
        t = img.convert("RGB").crop((x0 + ins, y0 + ins, x1 - ins, y1 - ins))
        if name == "tex_kerb":                            # (red over white: it tiles as it is, edges kept hard)
            t = t.resize((128, 256), Image.LANCZOS)
        else:
            n = min(MAX["tex"], 1 << int(round(np.log2(min(t.size)))))
            t = seamless(t.resize((n, n), Image.LANCZOS))
        t.save(OUT / f"{name}.png")
        print("  ", name, t.size)


def cut_sprites(img, cols, rows, names):
    rgba, bg = key(img)
    alpha = rgba[..., 3] / 255.0
    h, w = alpha.shape
    found = blobs(alpha)
    print(f"  background {bg.round().astype(int).tolist()}, {len(found)} blobs")
    cells = {}
    if len(found) == len(names):
        # reading order: split into rows at the biggest gaps between the middles' heights
        by_y = sorted(found, key=lambda b: b[5])
        gaps = sorted(range(1, len(by_y)), key=lambda i: by_y[i][5] - by_y[i - 1][5])[-(rows - 1):] if rows > 1 else []
        cuts = [0] + sorted(gaps) + [len(by_y)]
        order = []
        for a, b in zip(cuts, cuts[1:]):
            order += sorted(by_y[a:b], key=lambda bb: bb[4])
        if all(b - a == cols for a, b in zip(cuts, cuts[1:])):
            cells = {i: [b] for i, b in enumerate(order)}
    if not cells:
        for b in found:
            cx = min(cols - 1, int(b[4] / (w / cols)))
            cy = min(rows - 1, int(b[5] / (h / rows)))
            cells.setdefault(cy * cols + cx, []).append(b)
    made = []
    for i, name in enumerate(names):
        bs = cells.get(i)
        if not bs:
            print("   (nothing in cell", i + 1, "for", name + ")")
            continue
        x0 = int(min(b[0] for b in bs)); y0 = int(min(b[1] for b in bs))
        x1 = int(max(b[2] for b in bs)); y1 = int(max(b[3] for b in bs))
        part = rgba[y0:y1, x0:x1]
        al = part[..., 3] > 8
        ys, xs = np.where(al)
        if not len(xs):
            continue
        part = part[ys.min(): ys.max() + 1, xs.min(): xs.max() + 1]
        pic = Image.fromarray(part.astype(np.uint8), "RGBA")
        k = min(1.0, max_px(name) / max(pic.size))
        if k < 1:
            pic = pic.resize((max(1, round(pic.width * k)), max(1, round(pic.height * k))), Image.LANCZOS)
        pic.save(OUT / f"{name}.png")
        made.append(pic)
        print("  ", name, pic.size)
    return made


def write_list():
    files = sorted(p.name for p in OUT.glob("*.png") if not p.name.startswith("check_"))
    (OUT / "art.json").write_text(json.dumps({"files": files}, indent=1) + "\n")
    print("assets/art.json:", len(files), "pictures")


def main():
    if len(sys.argv) < 3 or sys.argv[2] not in SHEETS:
        print(__doc__)
        sys.exit(1)
    src, kind = Path(sys.argv[1]), sys.argv[2]
    cols, rows, names = SHEETS[kind]
    OUT.mkdir(exist_ok=True)
    img = Image.open(src)
    print(f"{src.name}: {img.size[0]}x{img.size[1]}, {kind} ({cols} x {rows})")
    if kind == "tex":
        cut_tex(img, cols, rows, names)
    else:
        made = cut_sprites(img, cols, rows, names)
        if "--show" in sys.argv and made:
            ART.mkdir(exist_ok=True)
            W = sum(p.width + 16 for p in made) + 16
            H = max(p.height for p in made) + 32
            sheet = Image.new("RGBA", (W, H), (110, 110, 110, 255))
            x = 16
            for p in made:
                sheet.alpha_composite(p, (x, 16))
                x += p.width + 16
            sheet.save(ART / f"check_{kind}.png")
    write_list()


if __name__ == "__main__":
    main()
