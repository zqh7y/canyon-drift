"""Cut a theme's Gemini sheets into game assets: trees.jpg (4x4: pine, tree, bush, rock) and textures.jpg (2x2: grass, canopy, asphalt, cliff)."""
import sys, re
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
src = open('/home/claude/drift/tools/cut_assets.py').read()
defs = src[:src.index('names = ["pine"')]
defs = re.sub(r'^(SRC|OUT)\b.*$', '', defs, flags=re.M)
exec(defs)
exec(src[src.index('def flatten_light'):src.index('tex = np.asarray')])
SRC = Path(sys.argv[1]); OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
what = sys.argv[3] if len(sys.argv) > 3 else 'all'
if what in ('all', 'trees'):
    names = ["pine", "tree", "bush", "rock"]
    rgba = key_magenta(Image.open(SRC / "trees.jpg"))
    pieces = cut_grid(rgba, 4, 4)
    print("tree sheet pieces:", len(pieces))
    for r, c, crop in pieces:
        sz = save_rgba(square_pad(crop), OUT / f"{names[r]}_{c}.png", max_size=256)
        print(f"  {names[r]}_{c}: {crop.shape[1]}x{crop.shape[0]} -> {sz}")
if what in ('all', 'textures'):
    tex = np.asarray(Image.open(SRC / "textures.jpg").convert("RGB")).astype(np.float32)
    H, W = tex.shape[:2]
    lum = tex.mean(2)
    # separator lines may be dark or light: take the most extreme line near the middle
    cm, rm = lum.mean(0), lum.mean(1)
    vx = int(np.argmax(np.abs(cm[W // 2 - 80: W // 2 + 80] - np.median(cm))) + W // 2 - 80)
    hy = int(np.argmax(np.abs(rm[H // 2 - 80: H // 2 + 80] - np.median(rm))) + H // 2 - 80)
    print("separators at x", vx, "y", hy)
    m = 46
    panels = {"grass": tex[m:hy - m, m:vx - m], "canopy": tex[m:hy - m, vx + m:W - m], "asphalt": tex[hy + m:H - m, m:vx - m], "cliff": tex[hy + m:H - m, vx + m:W - m]}
    sizes = {"grass": 384, "canopy": 384, "asphalt": 256, "cliff": 384}
    for name, p in panels.items():
        ph, pw = p.shape[:2]; s = min(ph, pw); y0, x0 = (ph - s) // 2, (pw - s) // 2
        sq = make_seamless(flatten_light(p[y0:y0 + s, x0:x0 + s], sigma=s / 5))
        im = Image.fromarray(sq.round().astype(np.uint8), "RGB").resize((sizes[name], sizes[name]), Image.LANCZOS)
        if name == "cliff": im = im.rotate(90, expand=True)
        im.save(OUT / f"{name}.png", optimize=True)
        print(f"  {name}: panel {pw}x{ph} -> {im.size}")
