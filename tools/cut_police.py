"""Cut Gemini's sheet of the harder police's pieces (prompt: art/gemini/prompts_police.md).

- art/gemini/police/police_sheet.(png|jpg|jpeg|webp): four parts on green, seen from above (Artem sent it, 5 Dec 2026):
  the helicopter's body (nose up, no rotor), its main rotor on its own, a striped road barrier, a spike strip
  -> assets/cop_heli.png, cop_rotor.png, cop_bar.png, cop_spikes.png

The parts are found by where the sheet isn't green (each a blob of its own, not by fixed numbers), told apart by their
shape and place (the tall one is the body, the square one the rotor, the widest the spike strip, the other the
barrier), keyed off the green with the edges un-mixed, trimmed and scaled to MAX px on their longest side. The sheet is
optional: without it nothing is cut (the game draws the pieces in code then). numpy and Pillow only.
Run from the repo root: python3 tools/cut_police.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "art/gemini/police"
OUT = ROOT / "assets"
MAX = {"heli": 320, "rotor": 256, "bar": 192, "spikes": 384}   # (px on the longest side: about 2.5x what the game draws)
STEP = 4                                                       # (the blob search runs on a grid this coarse)


def key_chroma(img):
    """RGBA float array with the flat green background keyed out and the green un-mixed from the edges
    (as tools/cut_skills.py)."""
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    border = np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)])
    bg = np.median(border, axis=0)
    mb, m = bg[1] - max(bg[0], bg[2]), g - np.maximum(r, b)
    alpha = np.clip((mb - m) / (mb - 20.0), 0.0, 1.0)
    alpha = np.clip((alpha - 0.06) / 0.88, 0.0, 1.0)
    fg = np.clip((a - (1.0 - alpha[..., None]) * bg) / np.maximum(alpha[..., None], 0.05), 0, 255)
    fg[..., 1] = np.minimum(fg[..., 1], np.maximum(fg[..., 0], fg[..., 2]))   # (no green left in it: none of the art is green)
    return np.dstack([fg, alpha * 255.0])


def blobs(alpha):
    """Boxes (x0, y0, x1, y1) of the separate parts: what isn't green, on a coarse grid, joined where it touches."""
    h, w = alpha.shape
    gh, gw = h // STEP, w // STEP
    g = alpha[:gh * STEP, :gw * STEP].reshape(gh, STEP, gw, STEP).max(axis=(1, 3)) > 40
    lab = np.zeros(g.shape, int)
    boxes = []
    for sy, sx in zip(*np.nonzero(g)):
        if lab[sy, sx]:
            continue
        n = len(boxes) + 1
        lab[sy, sx] = n
        st, ys, xs = [(sy, sx)], [sy], [sx]
        while st:
            y, x = st.pop()
            for dy in (-2, -1, 0, 1, 2):          # (2 cells either way: a blade's thin end still joins its hub)
                for dx in (-2, -1, 0, 1, 2):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < gh and 0 <= xx < gw and g[yy, xx] and not lab[yy, xx]:
                        lab[yy, xx] = n
                        st.append((yy, xx)); ys.append(yy); xs.append(xx)
        if len(ys) > 30:                          # (a part, not a speck)
            boxes.append((min(xs) * STEP, min(ys) * STEP, (max(xs) + 1) * STEP, (max(ys) + 1) * STEP))
    return boxes


def sheet(name):
    for ext in ("png", "jpg", "jpeg", "webp"):
        p = SRC / f"{name}.{ext}"
        if p.exists():
            return Image.open(p)
    return None


def main():
    im = sheet("police_sheet")
    if im is None:
        print("no art/gemini/police/police_sheet: nothing cut")
        return
    a = key_chroma(im)
    boxes = blobs(a[..., 3])
    if len(boxes) != 4:
        raise SystemExit(f"expected 4 parts, found {len(boxes)}: {boxes}")
    asp = lambda b: (b[2] - b[0]) / (b[3] - b[1])
    left = sorted(boxes, key=asp)
    parts = {"heli": left[0], "spikes": left[-1]}            # (the tallest; the widest)
    rest = left[1:3]
    rest.sort(key=lambda b: abs(asp(b) - 1))                   # (the rotor is square, the barrier wide)
    parts["rotor"], parts["bar"] = rest
    for k, (x0, y0, x1, y1) in parts.items():
        sub = a[max(0, y0 - 2):y1 + 2, max(0, x0 - 2):x1 + 2]
        ys, xs = np.nonzero(sub[..., 3] > 6)
        sub = sub[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        h, w = sub.shape[:2]
        s = MAX[k] / max(h, w)
        out = Image.fromarray(sub.round().clip(0, 255).astype(np.uint8), "RGBA").resize((max(1, round(w * s)), max(1, round(h * s))), Image.LANCZOS)
        out.save(OUT / f"cop_{k}.png", optimize=True)
        print(f"cop_{k}.png {out.size[0]}x{out.size[1]} (from {w}x{h} at {x0},{y0})")


if __name__ == "__main__":
    main()
