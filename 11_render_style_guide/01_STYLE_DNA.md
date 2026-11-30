# 01: Style DNA

The style has a name: **pastel collage realism.** It combines three things:

- a *drawn* building, which gives clarity and abstraction
- a *photographed* life, which gives warmth and believability
- a *painted* atmosphere, which gives mood

The mood words are **calm, sunlit, lived-in, a little enchanted.** It should feel like a late-morning memory, not a photograph and not a diagram.

Compare these files in `examples/`:
- `01_plate_graded.jpg`: the drawn building alone, already graded.
- `02_collage_before_atmosphere.jpg`: the same with the photo life layered in.
- `03_after_atmosphere.jpg`: the finished image.
- `00_final_sheet_page17.jpg`: the image on the sheet with its title.

## 1. The building layer (drawn)

- **Shading:** flat Lambert surfaces. Each material is one solid colour, and the light changes only its value.
- **No textures,** except where the model itself carries geometry, such as the stone coursing on a ruin wall drawn as a light, low-contrast block pattern.
- **Ink edges:** thin lines (1 px at 3000 px wide) on creases sharper than about 30°. Their colour is warm dark brown-grey (`ink` role) at about 28 % opacity. They are barely there. They make the render read as *drawn*.
- **Light:**
  - an even, bright ambient fill, so every surface sits close to its palette colour;
  - a sky dome;
  - one soft sun through the openings, which casts gentle window patches and shadows.
  - There are no hard black shadows anywhere. Shadowed planes are about 10–15 % darker than lit ones, never more.
- **Value structure:**
  - The ceiling is the brightest large plane, a warm off-white.
  - The floor is a light warm grey-beige.
  - The accent wall is the darkest *large* field, at mid value, never dark.
  - Light lenses are near-white, inside dark grey housings. That housing is the only near-dark architectural colour allowed, because it makes the lights glow.
- **Glass and openings** read as pale, nearly white light. The view out is overexposed, never detailed.

## 2. The life layer (photographed)

- **Real photo cutouts with clean alpha:** people, vegetables, flowers, fruit, watering cans, tools.
- **Photographic, but toned into the pastel world.** Desaturate them slightly, lift their blacks, and warm them a touch, so they share the plate's air. They stay *recognisably photographic*: you can see real leaf veins, cloth folds and hair.
- **Planting is dense and varied, but disciplined:**
  - tidy rows of crops (lettuce in green and red-edged, tomatoes on stakes with red, orange and green fruit, peppers in red and yellow, herbs and leafy greens);
  - the plant mass reads as a soft green cloud, and small saturated fruit read as jewel-like dots inside it;
  - flowers only along edges, if at all.
- **People:**
  - real people in casual, slightly vintage, muted clothes: linen, denim, olive, rust, cream, a straw hat;
  - each one is *doing* the space's activity: picking, watering, reaching up to a branch or light, a child pointing;
  - three or four adults and one child is the right density for a hall.

## 3. The atmosphere layer (painted)

These go in this order. The strengths are calibrated against the reference: `enchant.py` reproduces it to within about ±10/255 brightness in every region of the frame.

| Effect | What it looks like | Strength |
|---|---|---|
| Pastel grade | blacks lifted ~14/255, contrast ×0.88, saturation ×0.82, warm +0.02 R / −0.02 B | always |
| Paper grain | monochrome noise, σ ≈ 4/255 | always |
| Fine vertical lines | a 4 px vertical pinstripe, ±2.5/255; you feel it, you don't see it | always (plate only) |
| Floor blur | Gaussian ~6 px at 3000 px wide; the floor reads as a soft concept surface | interiors |
| Dappled light | big soft patches ±10 % brighter or darker on the floor only | interiors, courtyards |
| Bloom | warm halo (`#FFEBCC`) around each light source, two radii (1.2 % and 4.5 % of width), screen ~0.30 | wherever there are lights or bright windows |
| Light shafts | 4–6 diagonal soft beams from the window side, screen ~0.07, fading toward the floor | when there is a window wall |
| Pollen | ~32 tiny warm-white motes per megapixel, 1–3 px with a soft halo, denser in the light, almost none in the bottom 20 % | always, very sparse |
| Fade to paper | the title corner (top-left by default) dissolves fully into the sheet colour, with a light veil down that edge and along the top | always |

## 4. What this style is NOT

- Not photoreal (no V-Ray or Lumion look, no glossy floor reflections, no HDRI sky).
- Not a line drawing (lines are a whisper on the plate, never the main read).
- Not a 3D-entourage render (no 3D trees, no mannequins, no low-poly plants).
- Not a moody or dark night render (even an evening variant stays pastel; see `04_PALETTE.md`).
- Not a busy collage (no sticker pile, no overlapping random people, no text on the image except the title).
- Not saturated (no pure greens, no pure reds except tiny fruit, no blue skies at full saturation).

## 5. Exteriors: the same DNA

The deck's cover (`examples/04_sibling_cover_aerial.jpg`) is the same family seen from the air:

- a pastel, flat-shaded model;
- trees as soft cloud canopies;
- water as pale blue-grey with fine ripple marks;
- a few birds;
- context buildings as pale grey ghosts;
- a wide fade to white around the edges.

For exterior eye-level views, follow the composition rules in `02_COMPOSITION.md`, with the sky (pale, slightly retro, a few soft clouds) as the bright plane in place of the ceiling.
