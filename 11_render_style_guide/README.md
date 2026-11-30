# Pastel Collage Render: Style Guide

**Read this whole folder before you render anything.**

You are an AI assistant, or a person, who has been handed this folder. It teaches you one presentation-rendering style. Use it on *your* project's model. The colours change with each project. The atmosphere, the composition rules and the way the elements are combined do not.

The source image is page 17 of the DESIGN V midterm deck, "The Indoor Garden" (`examples/00_final_sheet_page17.jpg`). It shows an eye-level interior of a timber-framed hall inside a stone ruin. Raised planter beds hold photographic vegetables. Real people are tending them. Everything is bathed in soft, warm, pastel light, and the image dissolves into white paper where the title sits.

---

## The style in one paragraph

**The building is drawn and the life is photographed.**

- **The architecture** is a clean, flat-shaded, faintly inked 3D render in a muted pastel palette.
- **The life** is real photo cutouts collaged on top, Photoshop-style: people, plants and fruit.
- **The atmosphere** ties both into one dreamy image: a pastel grade, paper grain, soft bloom on the lights, faint light shafts, floating pollen, and a fade to paper-white in the corner that holds the title.

Never let the architecture become photoreal. Never let the life become 3D-modelled or drawn.

## How this folder is organised

| File | What it gives you |
|---|---|
| `01_STYLE_DNA.md` | The look, described precisely: atmosphere, light, texture, what it is and is not |
| `02_COMPOSITION.md` | Camera, horizon, framing, zones of the frame, where people and plants go, the title corner |
| `03_ELEMENTS.md` | The layer stack and the rules for combining modelled and photographic elements |
| `04_PALETTE.md` | Colour *roles* and how to build a new palette for any project, with three examples |
| `05_PIPELINE.md` | The exact steps and commands, from the 3D model to the finished sheet |
| `06_QA_CHECKLIST.md` | Checks to run before you show anyone the image |
| `07_LESSONS_FROM_REVIEW.md` | What the designer rejected while this style was developed, and the rule each rejection became |
| `scripts/` | Working, tested tools: `rhino_to_glb.py`, `plate/` (three.js plate renderer), `grade_plate.py`, `collage.py`, `enchant.py`, `title.py` |
| `palettes/` | Palette files (`style.json` format). Copy one and edit it |
| `fonts/` | Cormorant Garamond and Montserrat (SIL Open Font License, free to use and share) |
| `examples/` | The real stages of the reference image, plus a test scene you can run end to end |

## The pipeline at a glance

```
3D model (.3dm / .glb)
  │  STEP 1  export visible geometry, one node per layer          scripts/rhino_to_glb.py (or the CAD tool's glTF export)
  ▼
  │  STEP 2  PLATE: flat pastel render + mask + depth + camera    scripts/plate/shoot_plate.js + plate.html
  ▼
  │  STEP 3  GRADE the plate: blur floor, dapple, pastel, grain    scripts/grade_plate.py
  ▼
  │  STEP 4  COLLAGE photo cutouts: people, plants, fruit          by hand in Photoshop (best), or scripts/collage.py
  ▼
  │  STEP 5  ATMOSPHERE: crop to sheet, bloom, shafts, pollen, fade scripts/enchant.py
  ▼
  │  STEP 6  TITLE in the faded corner                              scripts/title.py, or live text in the deck
  ▼
finished sheet (17 x 11 in landscape, 3400 x 2200 px)
```

In the reference project, Claude made steps 1 to 3 and 5 to 6. The designer did step 4 by hand in Photoshop from real photo cutouts. **Step 4 decides whether the image works.** Read `07_LESSONS_FROM_REVIEW.md` before you attempt it.

## Ten rules you must not break

1. **The camera is at standing eye level (about 1.6 m / 5'3").** Verticals stay vertical (two-point perspective), with a deep view down the space.
2. **Architecture is flat colour with soft light and thin ink edges.** No photo textures on the building, no reflections and no visible bump.
3. **People, plants and produce are real photographs.** They are cut out and layered with correct scale and occlusion. Never use 3D trees or plants, and never draw vegetation procedurally.
4. **Everything is pastel.** Blacks are lifted (nothing darker than about 20 % grey except tiny fruit or plant shadows). Saturation is gentle, and the light is warm and soft.
5. **One accent colour field** sits at the end of the view, as the back wall or terminating plane, so the figures read against it.
6. **One quiet corner fades to paper-white.** The title lives there, and nothing important sits in that corner.
7. **People are doing the program,** never posing or walking toward the camera. Put them at three depths, in muted clothes, with at most one red or terracotta accent.
8. **Planting stays inside its containers.** Nothing hangs past the soil boundary, and the soil sits *inside* the planter rim.
9. **Atmosphere is subtle.** Bloom, shafts, pollen and grain should be felt before they are seen. If someone notices an effect first, it is too strong.
10. **The floor is calm.** It is softly blurred with gentle dappled light, and has no busy pattern.

## Quick start (headless, Linux or macOS)

```bash
# once
npm install three@0.160.0 playwright && npx playwright install chromium
pip install numpy pillow rhino3dm trimesh mapbox_earcut

# your project
mkdir -p myview && cp palettes/indoor_garden_reference.json myview/style.json     # then edit roles, layer_roles, camera
python3 -I scripts/rhino_to_glb.py MyModel.3dm myview/model.glb                    # or export model.glb from your CAD tool
node scripts/plate/shoot_plate.js myview out/view  ./node_modules/three            # -> out/view_color.png, _mask, _depth, _camera.json
python3 -I scripts/grade_plate.py out/view_color.png out/view_mask.png myview/style.json out/view_graded.png
#   STEP 4: collage the cutouts (Photoshop over out/view_graded.png, or collage.py with placements.json)
python3 -I scripts/enchant.py out/view_collage.png out/view_final.png --style myview/style.json --fade top-left --window-side right
python3 -I scripts/title.py out/view_final.png out/view_sheet.png --kicker "Program  ·  Level" --title "Name of the Space" --subtitle "one lower-case line on what happens here"
```

To check your setup first, run `examples/test_scene/run_example.sh`. It builds a small hall and runs every step except the cutouts.
