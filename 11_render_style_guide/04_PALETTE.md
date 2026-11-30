# 04: Palette: adapt the colours, keep the light

The colours change per project. What stays fixed is **how light or dark each role is, and how much colour it carries.** A palette is a set of *roles*, not a list of nice colours. Every role has a lightness band (CIE L\*) and a chroma band (C\*). Pick any hue you like inside those bands.

`scripts/check_palette.py your_style.json` checks every role and the relationships between them. Run it every time you edit a palette.

## Roles

| Role | Used for | L\* band | C\* band | Reference value |
|---|---|---|---|---|
| `paper` | the sheet; the fade dissolves into this | 97–100 | 0–4 | `#FCFCFA` |
| `sky` | background seen through openings | 91–98 | 0–10 | `#F4F1EA` |
| `ceiling` | ceilings, soffits: **the brightest big plane** | 91–97 | 0–9 | `#F3EFE6` |
| `white_wall` | the quiet-side wall, partitions | 93–98.5 | 0–9 | `#F7F4EC` |
| `floor` | floors, paving, ground | 76–88 | 3–14 | `#D8CCBE` |
| `masonry` | existing stone or brick, concrete | 84–93 | 0–9 | `#E6E2DA` |
| `glass` | glazing (rendered see-through) | 85–95 | 0–9 | `#DCE5E2` |
| `massing` | anything unassigned, context | 85–94 | 0–10 | `#E8E4DC` |
| `structure` | timber, steel, columns, beams: the warm rhythm | 60–76 | 12–32 | `#C8A178` |
| `accent_wall` | **the one colour field** at the end of the view | 50–70 | 10–30 | `#B48A7E` (dusty rose) |
| `furniture` | planters, benches, built-ins | 50–68 | 8–24 | `#A88A6C` |
| `soil` | soil in beds, dark fill | 20–35 | 2–16 | `#4F3F33` |
| `light_housing` | light fixture bodies (makes the lens glow) | 24–40 | 0–5 | `#4B4A48` |
| `light_lens` | light diffusers (unlit, pure colour) | 95–100 | 0–10 | `#FFF8EC` |
| `ink` | edge lines | 14–30 | 0–12 | `#3A332C` |

**Relationships, which matter more than any single colour:**
- ceiling > floor > accent_wall in lightness (by at least 3 L\* each);
- structure is lighter than furniture;
- soil is much darker than its planter.

## How to build a palette for a new project

1. **Start from the project's real materials.** What is the structure (timber, steel, concrete)? What is the existing fabric (stone, brick)? What is the one colour the designer wants to be remembered (the accent)?
2. **Choose the accent hue first.** It is the image's signature. Good accents are dusty and mid-value: rose, terracotta, sage, dusty blue, ochre, plum grey. Put it on **one** surface: the end wall, a core, or the terminating plane of the view.
3. **Choose the warmth of the light:** warm white (default), neutral (cool morning) or golden (late afternoon). This sets `sun_color`, `atmosphere.glow`, `atmosphere.shaft`, `atmosphere.pollen`, `grade.warm` and `atmosphere.warmth`.
4. **Tint the neutrals toward the light,** not toward the accent. In warm light, the whites, ceiling and floor lean cream or beige. In cool light, they lean grey-green or grey-blue.
5. **Set the structure and furniture** to the material colour, desaturated into their band.
6. **Run `check_palette.py`** and fix anything it flags.
7. **Render the test scene with the new palette** before your real model (`examples/test_scene/run_example.sh your_palette.json`). Compare it against `examples/palette_variants_same_model.jpg`.

**Warmth stacks.** The plate light, `grade.warm`, `atmosphere.warmth` and the glow all add warmth. Keep `grade.warm + atmosphere.warmth ≤ 0.04`. If the whites turn orange or cream-yellow on the thumbnail, lower them, not the palette.

## Three palettes in `palettes/`

All three pass the checker. All three are rendered on the same test model in `examples/palette_variants_same_model.jpg`.

| File | Light | Accent | Structure | Mood |
|---|---|---|---|---|
| `indoor_garden_reference.json` | warm white | dusty rose `#B48A7E` | honey timber | the reference: soft, warm, late morning |
| `cool_morning_sage.json` | neutral, slightly cool | sage `#8FA394` | pale ash | calm, gallery-like, early morning |
| `golden_hour_dusty_blue.json` | golden, low sun | dusty blue `#8E9DAE` | warm timber | late afternoon; long shafts, stronger glow |

## The `style.json` file

One file drives every script. Copy a palette and add your `layer_roles` and `camera`.

```jsonc
{
  "name": "My project, ground-floor library",
  "roles": { "paper": "#FCFCFA", "ceiling": "#F3EFE6", ...see the table above },
  "layer_roles": [               // first match wins; regex on node / layer / material names, case-insensitive
    ["light_lens",    "lens|diffuser"],
    ["light_housing", "light|lamp|fixture|cable"],
    ["glass",         "glass|glazing|window"],
    ["soil",          "soil"],
    ["furniture",     "planter|furniture|bench|shelf"],
    ["structure",     "timber|column|beam|structure"],
    ["masonry",       "masonry|ruin|stone|brick"],
    ["accent_wall",   "core|accent"],
    ["white_wall",    "partition|white"],
    ["ceiling",       "ceiling|roof|soffit"],
    ["floor",         "floor|slab|ground"],
    ["layer",         "massing"]           // "layer" = keep the model's own layer colour (e.g. program colours)
  ],
  "default_role": "massing",
  "hide": "DIAGRAMS|REFERENCE|SECONDARY PROGRAM$",   // regex of things to leave out (e.g. the massing box of the room you stand in)
  "edges":  { "opacity": 0.28, "angle": 30, "skip": "light_lens|glass" },
  "light":  { "ambient": 2.4, "sky": 0.7, "sun": 3.0, "sun_color": "#FFF3E2", "sun_dir": [0.9, 0.28, 0.12] },
  "camera": { "space": "rhino", "unit_to_m": 0.3048, "eye": [x, y, 5.25], "target": [x2, y2, 5.25],
              "fov": 60, "shift": 0.10, "two_point": true, "width": 2980, "height": 2200 },
  "grade":  { "floor_blur": 6, "dapple": 0.10, "dapple_scale": 0.06, "lift": 14, "fade_contrast": 0.88,
              "desaturate": 0.82, "warm": 0.02, "grain": 4.0, "lines": 2.5, "line_period": 4 },
  "atmosphere": { "glow": "#FFEBCC", "shaft": "#FFF4DE", "pollen": "#FFF7E3", "warmth": 0.012,
                  "glow_strength": 0.30, "shaft_strength": 0.07, "pollen_per_mpx": 32 }
}
```

The `layer` role exists for program colour-coding. In the reference, the program volumes of the floors above were visible through the frame in their own program colours. If your model's layers carry colours the designer chose, map those layers to `layer` and the plate will use them. Even then, check them against the bands above, and grey them down in Rhino if they are louder than the accent.
