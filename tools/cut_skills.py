"""Cut the Gemini sheets for the skills (prompts: art/gemini/prompts_skills.md).

- art/gemini/skills/tiles_art_v2.(png|jpg): 4x4 on green, one hand-drawn tile per skill in SKILLS order, then locked
  and empty slot (Artem's pick, 4 Dec 2026) -> assets/skill_art.png, 4x4 cells of ART px. Each tile is cut to its
  body (the strokes that spill past it into the gap are left out), fitted, then given a coloured-pencil grain: the
  paper showing through in small holes along diagonal strokes ("like somebody drew it with pencils"). The game draws
  it as the whole button.
- art/gemini/skills/fx_sheet.(png|jpg): 5 rows x 5 frames on black (shockwave, smoke, sparks, shimmer, clock ring)
  -> assets/skill_fx.png, 5x5 frames of 192 px; the black turned to see-through (alpha from brightness, colour
  un-darkened), so a frame draws the same over anything

(The first ink-brush icons and lacquer tiles, icons_sheet and tiles_sheet, were cut into skill_icons.png and
skill_tiles.png; replaced by skill_art, see git history.)

Each sheet is optional: the ones that are there are cut. numpy and Pillow only. Run from the repo root:
python3 tools/cut_skills.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "art/gemini/skills"
ART, FX = 192, 192   # (px: a skill's tile, an effect frame)
# the pencil grain: paper (the HUD's), how much shows through, how soft the holes are, the paper's tooth (px), the
# strokes' length (px either way) and their share of the grain, the strokes' angle (rad, up to the right)
PENCIL = dict(paper=(246, 240, 227), hole=0.18, soft=0.26, tooth=3, L=7, wS=0.6, ang=(-1.0, -0.6), seed=7)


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


def body(cell, r=14, grow=2):
    """cell (RGBA float) with only its tile left: the strokes that spill out of it into the gap (thinner than 2r px)
    are taken off at its edge. A morphological opening (erode r, grow back r + grow) with an octagon, so the tile's
    own rounded corners keep their shape, whatever its tilt. A cell with no solid tile (the empty slot) is left as is."""
    m = cell[..., 3] > 128

    def step(z, grow, k):
        f = np.logical_or if grow else np.logical_and
        o = z.copy()
        nb = [(0, 1), (0, -1), (1, 0), (-1, 0)] + ([(1, 1), (1, -1), (-1, 1), (-1, -1)] if k % 2 else [])
        for dy, dx in nb:
            o = f(o, np.roll(np.roll(z, dy, 0), dx, 1))
        return o
    o = m
    for k in range(r):
        o = step(o, False, k)
    if o.sum() < 0.2 * m.sum():
        return cell
    for k in range(r + grow):
        o = step(o, True, k)
    soft = np.asarray(Image.fromarray(o.astype(np.uint8) * 255).filter(ImageFilter.GaussianBlur(1))).astype(np.float32) / 255
    out = cell.copy(); out[..., 3] *= soft
    return out


def pencil(im, rng, paper, hole, soft, tooth, L, wS, ang, seed=None):
    """im (RGBA) as if drawn in coloured pencil: each pixel's colour pulled toward the paper where the grain is low."""
    a = np.asarray(im).astype(np.float32)
    n = a.shape[0]

    def up(z):
        return np.asarray(Image.fromarray((z * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC)).astype(np.float32) / 255

    def rank(z):                       # (evened out to 0..1)
        f = z.ravel(); r = np.empty_like(f); r[np.argsort(f)] = np.linspace(0, 1, f.size); return r.reshape(z.shape)
    th = rng.uniform(*ang); dx, dy = np.cos(th), np.sin(th)
    z = rng.random((n, n)).astype(np.float32); s = np.zeros_like(z)
    for k in range(-L, L + 1):         # (strokes: the noise smeared along one direction)
        s += np.roll(np.roll(z, int(round(k * dy)), 0), int(round(k * dx)), 1)
    g = rank(rank(up(rng.random((n // tooth, n // tooth)))) * (1 - wS) + rank(s) * wS + 0.35 * up(rng.random((6, 6))))   # (+ the hand pressing harder here and there)
    cov = np.clip((g - hole) / soft, 0, 1)[..., None]
    P = np.array(paper, np.float32)
    return Image.fromarray(np.dstack([P + (a[..., :3] - P) * cov, a[..., 3]]).round().clip(0, 255).astype(np.uint8), "RGBA")


done = 0
img = sheet("tiles_art_v2")
if img is not None:
    rgba = key_chroma(img)
    H, W = rgba.shape[:2]
    rng = np.random.default_rng(PENCIL["seed"])
    out = Image.new("RGBA", (ART * 4, ART * 4), (0, 0, 0, 0))
    for r in range(4):
        for c in range(4):
            cell = body(rgba[r * H // 4:(r + 1) * H // 4, c * W // 4:(c + 1) * W // 4])
            out.paste(pencil(fit(cell, ART, ART), rng, **PENCIL), (c * ART, r * ART))
    out = out.quantize(colors=128, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)   # (a few inks on paper: 128 colours hold it, at a fifth of the size)
    out.save(ROOT / "assets/skill_art.png", optimize=True)
    print("art: 16 cut -> assets/skill_art.png")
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
