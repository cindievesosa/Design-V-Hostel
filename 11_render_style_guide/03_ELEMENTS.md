# 03: Elements and how they combine

## The layer stack (bottom to top)

| # | Layer | Made by | Rule |
|---|---|---|---|
| 1 | **Plate:** architecture, structure, containers, lights | 3D render (`plate.html`) | flat pastel colour, soft light, thin ink edges; no people, no plants |
| 2 | **Plate grade:** floor blur, dapple, pastel, grain, pinstripe | `grade_plate.py` | applied before any cutout, so the cutouts stay sharper than the floor |
| 3 | **Far life:** back-row planting, far figures | photo cutouts | smallest, slightly more desaturated (atmospheric depth) |
| 4 | **Mid life:** mid beds, mid figures, props | photo cutouts | full detail, contact shadows |
| 5 | **Near life:** the foreground bed's planting, fruit | photo cutouts | most detail, densest, cut by the frame |
| 6 | **Atmosphere:** bloom, shafts, pollen, warm grade | `enchant.py` | over everything, so plate and photos share one light |
| 7 | **Paper fade and grain** | `enchant.py` | the outermost skin |
| 8 | **Title** | `title.py` or live deck text | only in the faded corner |

Order matters. **Far to near** within the life layers. **Atmosphere after the collage**, never before. If the bloom and pollen are under the cutouts, the photos look pasted on.

## Modelled vs photographed: who does what

| Element | Modelled (in the plate) | Photographed (cutout) | Painted (atmosphere) |
|---|---|---|---|
| Walls, floors, ceilings, structure | ✔ | | |
| Masonry or brick texture | ✔ as faint geometry or coursing only | | |
| Planter boxes, furniture, stairs | ✔ (open-topped containers, with the soil set inside the rim) | | |
| Soil surface | ✔ flat dark brown (`soil` role) | optional photo soil texture | |
| Light fixtures | ✔ dark housing + white lens | | ✔ bloom |
| Windows, openings | ✔ pale glass or void | | ✔ shafts |
| Plants, crops, flowers, trees (interior) | ✘ never | ✔ always | |
| Fruit and vegetables | ✘ | ✔ | |
| People, animals | ✘ (no mannequins in the final) | ✔ always | |
| Props (watering can, crate, basket) | ✘ | ✔ | |
| Dust, pollen, haze | | | ✔ |
| Exterior trees in an aerial | ✔ as soft cloud canopies (see the cover) | | |

## Combination rules

1. **Scale from the camera, not by eye.** `collage.py` sizes each cutout from its real height and the depth at its foot point. In Photoshop, use the people heads-on-horizon rule (all standing adult heads at the horizon line) and the room's module (planter rim height, door height) as rulers.
2. **Occlusion is mandatory.** A plant in a bed is hidden behind the bed's front wall. A person behind a bed is cut by it. A column in front of a person hides them. One floating figure ruins the image.
3. **Containment.** Planting lives inside its container: roots at the soil surface below the rim, and foliage rising above. Nothing spills over the rim or outside the bed's footprint, unless the design calls for trailing plants, and then only on the outer face of a planter.
4. **Tone-matching.** Each cutout gets the plate's grade (desaturate, lift, warm), then the whole image gets the atmosphere. The photos keep their detail but lose their "stock photo" contrast.
5. **One light.** The sun comes from the window side. The bloom sits on the lights. Contact shadows sit under feet and props. Do not mix cutouts lit from opposite directions; flip a cutout horizontally (`"flip": true`) so its light matches.
6. **Edges.** Cutouts need clean alpha with a 0.5–1 px soft edge. Halos of the original background (white fringes) must be removed (defringe or erode the mask by 1 px).
7. **No repetition you can spot.** Re-use plant cutouts, but flip them, scale them ±15 %, and alternate 3+ variants per row. Never repeat a person.
8. **Restraint in the fade.** Elements that run into the faded corner simply dissolve with it. Don't move them out, and don't put a hero there.

## The cutout kit to ask for

When the network blocks image sites (common), **ask the person to upload transparent PNGs.** A good kit:

- **People (5–8):** working poses (picking, watering, reaching up, kneeling, carrying a basket), plus 1 child. Muted clothes. Side or three-quarter views, never facing the camera.
- **Crops (8–12):** lettuce green, lettuce red-edged, tomato vine with fruit, pepper plant with red and yellow fruit, kale, herbs (basil or parsley), strawberries, a small citrus tree.
- **Flowers (optional, 2–3):** daisies, cosmos, calendula, for edges only.
- **Props (2–4):** a galvanised watering can, wooden stakes, a crate of produce, a wicker basket.

Their usual architecture entourage library is fine. Higher resolution is better. Each plant should be at least 600 px tall for the foreground bed.

**Never substitute** 3D-modelled plants or procedurally drawn plants. Both were tried and rejected (see `07_LESSONS_FROM_REVIEW.md`).
