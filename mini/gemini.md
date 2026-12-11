# Canyon Drift Mini: what to give Gemini

The game needs **4 pictures**, one per prompt below. Until they're in, it runs on plain stand-in shapes.

## How to do it

1. Open a new Gemini chat for each prompt.
2. **Attach your forest-track photo** (the red and blue cars on the track in the woods) to each one. It's the style
   reference: the look and light, not what's in it.
3. Paste the prompt as it is.
4. If a picture comes out wrong in a way that matters (text labels in it, a pink or purple object, items missing,
   cars at an angle), ask for one more try. Small things like a grid that's a little uneven are fine: the cutter
   handles them.
5. Send all four back to Claude and say which is which ("top", "side", "textures", "ui"). PNG if Gemini gives it.

Claude cuts them with `python3 mini/tools/cut.py SHEET top|side|tex|ui`. That keys out the magenta, finds each item
and saves it under the game's name (`mini/assets/`), and the game uses it from then on.

## Prompt 1: top (cars, ponds, smoke)

```
Make one image: a sprite sheet for a stylized 3D mobile racing game, in the same art style and lighting as the attached
picture (use it for the look only, not for its contents). Soft warm afternoon sunlight from the upper left, rich but
natural colours, clean chunky shapes, slightly toy-like proportions, crisp detail, high quality game art.

Background: one flat, solid pure magenta (#FF00FF) everywhere, no gradient, no floor, no shadows on it. Nothing in the
pictures may be pink, magenta or purple.

Layout: a grid of 4 columns and 3 rows (landscape, 4:3), 12 separate items, each one centred in its own cell with clear
magenta space all round it. Items must not touch or overlap. No text, numbers, labels, logos or brand badges anywhere.

Camera: every item seen from STRAIGHT ABOVE (a perfectly top-down orthographic view, like a map), not from the side and
not at an angle.

Row 1 and row 2: eight cars, each one pointing straight UP (front of the car at the top of its cell), perfectly
symmetric left to right, seen from directly above: we see the roof, the bonnet, the boot, the windscreen and rear
window, the tops of the mirrors and a little of the tyres at the sides. Headlights at the top end, red tail lights at
the bottom end. No shadow under the cars. All original designs, not real car models.
  1. The player's car: a sporty two-door coupe in bright blue with two white racing stripes from the bonnet over the
     roof to the boot, a small rear spoiler, wide wheel arches.
  2. A white compact hatchback.
  3. A red family saloon.
  4. A small dark navy city car, short and round.
  5. A silver estate car with roof rails.
  6. A yellow pickup truck with an empty load bed (longer than the others).
  7. A green box delivery truck: a short cab at the top and a long square cargo box behind it (the longest item, about
     1.5 times a car's length).
  8. A teal minivan.

Row 3:
  9, 10, 11. Three small forest ponds seen from above, each a different irregular natural shape (round-ish, kidney,
     long and narrow): clear dark-green to blue water with soft reflections, a few lily pads, a rim of reeds, mud and
     small mossy stones along the bank.
  12. One puff of white tyre smoke seen from above: a soft round cloud, light grey in the middle, wispy and fading at
     the edges.
```

## Prompt 2: side (trees, rocks, bushes, track pieces)

```
Make one image: a sprite sheet for a stylized 3D mobile racing game, in the same art style and lighting as the attached
picture (use it for the look only, not for its contents). Soft warm afternoon sunlight from the upper left, rich but
natural colours, clean chunky shapes, slightly toy-like proportions, crisp detail, high quality game art.

Background: one flat, solid pure magenta (#FF00FF) everywhere, no gradient, no ground, no grass under the items, no
shadows on the background. Nothing in the pictures may be pink, magenta or purple.

Layout: a square grid of 4 columns and 4 rows, 16 separate items, each one centred in its own cell with clear magenta
space all round it, standing on the bottom of its cell. Items must not touch or overlap. No text, numbers, labels or
logos anywhere.

Camera: every item seen as in the attached picture: from high up, looking down at about 40 degrees, so we see the
item's front and a good part of its top (the top of a tree's crown, the top of a rock).

Row 1:
  1. A tall dark-green spruce, full and dense, its trunk base showing at the bottom.
  2. A slightly shorter fir tree, a brighter green, a little rounder.
  3. A very tall slender pine tree (the tallest item on the sheet).
  4. A young conifer, short and bushy.
Row 2:
  5. A broadleaf tree with a round, full crown of fresh green leaves (like an oak).
  6. A smaller broadleaf tree, a lighter yellow-green crown, a pale trunk (like a birch).
  7. A grey granite boulder with patches of moss.
  8. A big tall rock, split and layered, a little moss on top.
Row 3:
  9. A small low rock.
  10. A flat wide rock half sunk into the ground.
  11. A round leafy green bush.
  12. A smaller low bush with a few tiny white flowers.
Row 4:
  13. A clump of tall green ferns.
  14. A short section of a race track's tyre wall: old black tyres stacked two high and four across, the top row
      painted alternately red and white, seen from the front (about twice as wide as it is tall).
  15. A corner warning sign on two short metal posts: a white board with three red chevron arrows pointing RIGHT (no
      letters).
  16. An old cut tree stump with moss and a few small mushrooms.
```

## Prompt 3: textures (ground and road)

```
Make one image: four seamless tiling ground textures for a stylized 3D mobile racing game, in the same art style as the
attached picture (use it for the look only). Each texture is seen from STRAIGHT ABOVE, completely flat, evenly lit (no
strong shadows, no light falling off at the edges, no vignette), and must tile seamlessly: its left edge continues into
its right edge and its top edge into its bottom edge. No objects, no text, no road markings.

Layout: a square image split into a 2 x 2 grid of four squares, edge to edge, no borders or gaps between them.

  Top left: short lush meadow grass, varied greens with a few slightly drier patches and the odd tiny clover leaf, soft
  and not too busy, so it repeats without obvious patterns.
  Top right: smooth dark grey road asphalt, fine grain, slightly worn, a few faint darker patches, no lines or cracks
  that would repeat noticeably.
  Bottom left: the road's sandy gravel shoulder: light brown-grey fine gravel with small pebbles.
  Bottom right: a race track kerb (rumble strip) seen from above: the TOP HALF of this square solid red, the BOTTOM HALF
  solid white, each with a slight raised bevel and fine ridges running across, a little scuffed with tyre marks.
```

## Prompt 4: ui (logo, results card, hand, crash badge)

```
Make one image: user interface pieces for a stylized 3D mobile racing game set on a forest mountain road, matching the
colours and polish of the attached picture (use it for the look only). Bold, clean, modern mobile game UI, chunky and
readable on a phone, slight 3D depth and soft shading.

Background: one flat, solid pure magenta (#FF00FF) everywhere, no gradient, no shadows on it. Nothing in the pieces may
be pink, magenta or purple.

Layout: a square grid of 2 columns and 2 rows, 4 separate pieces, each centred in its own cell with clear magenta space
all round it. Pieces must not touch or overlap.

  Top left: the game's logo. The words "CANYON DRIFT" in big bold italic 3D letters (white with a dark outline and a
  warm orange-to-red edge), with tyre smoke and a skid mark swooshing under them, and the word "MINI" smaller under
  them in yellow. The logo is wide, about three times as wide as it is tall. Spell the words exactly as given.
  Top right: an EMPTY results panel for the end of a run, a little wider than it is tall: a dark charcoal panel with
  rounded corners, a thin bright edge and a subtle carbon or brushed-metal texture, dark and plain in the middle so
  white numbers can be written on it later. No text or icons on it.
  Bottom left: a cartoon hand with the index finger pressing down on the screen, with a small white ring rippling out
  under the fingertip (a "hold here" hint icon). No text.
  Bottom right: a crash emblem: a bold red and orange impact burst shape with a cracked-glass texture and a few flying
  shards. No text.
```

## Which item goes where

| Sheet | Cells, left to right, row by row | In the game |
|---|---|---|
| top | `car_me`, `car_t0`–`car_t6`, `pond_0`–`pond_2`, `smoke` | your car, the traffic, ponds on the grass, drift smoke |
| side | `tree_0`–`tree_5`, `rock_0`–`rock_3`, `bush_0`–`bush_2`, `tyres`, `sign_turn`, `stump` | the forest, the tyre walls and signs at drift corners |
| tex | `tex_grass`, `tex_asphalt`, `tex_gravel`, `tex_kerb` | the ground, the road, the shoulders, the kerbs |
| ui | `ui_logo`, `ui_card`, `ui_hand`, `ui_badge` | the title, the crash card, the hold hint, over the card |

The game reads the cars from above and stacks the picture in layers to give it height, so they must be straight
top-down. The trees and rocks always face the camera, so they're drawn from the camera's angle.
