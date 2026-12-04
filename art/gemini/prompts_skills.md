# Gemini prompts: the skills (icons, tiles, effects)

Three images, one prompt each, so three requests in all (Artem has 3 Gemini accounts: one image per account is fine).
Attach `art/style_ref.png` and `art/gemini/hud/horn_sheet.jpg` to each, so the brush style matches the HUD.
Save what Gemini gives back as:

- `art/gemini/skills/icons_sheet.png` (or .jpg)
- `art/gemini/skills/tiles_sheet.png`
- `art/gemini/skills/fx_sheet.png`

Then run `python3 tools/cut_skills.py` from the repo root. It writes `assets/skill_icons.png`, `assets/skill_tiles.png`
and `assets/skill_fx.png`, and prints what it found. The game draws its own icons, tiles and effects until then.

The palette is the HUD's: paper white `#f6f0e3`, vermilion `#e5432f`, gold `#ecc35f`, black lacquer `#120e0c`.

---

## 1. Icons (4 × 4 sheet)

```
A sheet of 16 game skill icons in a 4 by 4 grid, for a night-time Japanese mountain drift game. Style: bold Japanese
ink-brush stickers, like the attached references: thick confident brush strokes, slightly rough dry-brush edges, flat
colour, no gradients, no 3D, no shadows on the background. Only three colours: off-white paper (#f6f0e3), vermilion red
(#e5432f) and gold (#ecc35f). Each icon is centred in its own square cell with a wide empty margin round it, and must
read clearly when shrunk to 40 pixels: one simple shape, chunky strokes, no fine detail. Background: one flat pure
green (#00FF00) everywhere, no texture, no grid lines, no borders. No text, no letters, no numbers, no kanji.
Any car is a simple made-up cartoon car seen from above, not a real model.

Row 1, left to right:
1. Full Send: three stacked upward chevrons, the top one vermilion, the other two white.
2. Nitro: a flame, vermilion outside, white core.
3. Rocket: a small rocket taking off straight up, white body, vermilion fins, a gold flame under it.
4. Overdrive: a half-circle speed gauge, white, with its needle slammed into a vermilion red zone.
Row 2:
5. Slipstream: a small white car from above, three wind streams flowing up behind it, the middle one vermilion.
6. Sticky Tyres: a white tyre with a gold hub and short gold heat lines rising off it.
7. Perfect Line: a gold dashed racing line snaking through an S-bend, a white dot at its apex.
8. Shortcut: a thick white curve of road, a vermilion arrow cutting straight across the inside of the bend.
Row 3:
9. Ghost: a round friendly white ghost with two dark eyes.
10. Part the Road: a vermilion arrow pointing up between two small white cars pushed out to the sides.
11. Empty Road: a white road narrowing to the horizon, empty, a gold four-point sparkle above it.
12. Bullet Time: a white hourglass with gold sand falling.
Row 4:
13. Smoke Screen: a thick white cloud of smoke with a small vermilion police light glowing through its top.
14. Decoy: a solid white car and a dashed vermilion outline of the same car splitting off to its upper right.
15. Locked: a small white padlock.
16. Empty slot: one faint white brush circle.
```

## 2. Tiles (2 × 2 sheet)

```
Four square game buttons with rounded corners (corner radius about a quarter of the side), in a 2 by 2 grid, for the
same Japanese ink-brush drift game as the attached references. Each is a black lacquer tile (#120e0c) with a subtle
brushed texture, seen straight on, flat, no perspective, no drop shadow, the same size and shape. The middle of each
tile is plain and empty (an icon is put on top later). Background: one flat pure green (#00FF00), no texture, no grid
lines. No text, no symbols, no icons.

Top left, "ready": a clean vermilion (#e5432f) brush rim round the edge.
Top right, "on": the tile glowing warm vermilion from inside, a bright off-white (#f6f0e3) rim.
Bottom left, "recharging": darker, a thin dull gold (#ecc35f) rim.
Bottom right, "locked": dull grey-black lacquer with a fine crack, no rim colour.
```

## 3. Effects (5 rows × 5 frames)

```
A sprite sheet of game effect animations on a pure black background, 5 rows by 5 columns of equal square cells, seen
from straight above, for a night-time Japanese ink-brush drift game (see the attached references). Each row is one
effect, its 5 frames left to right in time: small and bright at the start, biggest and faded at the end. Each frame
stays inside its own cell, centred, with black round it. Glowing, soft, painterly brush light; no text, no grid lines,
no borders.

Row 1: a shockwave ring of white and vermilion (#e5432f) brush light bursting out from the centre and fading.
Row 2: a puff of blue-grey smoke billowing out and thinning away.
Row 3: a burst of gold (#ecc35f) sparks flying out from the centre and dying.
Row 4: a cyan shimmer of light breaking up into small glowing specks and vanishing.
Row 5: a pale blue clock-face ring with tick marks round it, fading in, turning a little, fading out.
```
