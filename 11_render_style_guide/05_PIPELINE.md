# 05: Pipeline, step by step

All the scripts are in `scripts/`. They are tested: the outputs in `examples/test_scene/` came from exactly these commands. Run Python with `-I` (isolated mode).

## 0. Setup (once)

```bash
pip install numpy pillow rhino3dm trimesh mapbox_earcut
npm install three@0.160.0 playwright        # in your working folder; shoot_plate.js looks for ./node_modules/three
npx playwright install chromium             # skip if a Chromium + Playwright is already installed
```

The plate renders in headless Chromium using SwiftShader (software WebGL), so no GPU is needed. A 2980 × 2200 plate takes 5–60 s, depending on the model's size.

**Network note:** many environments block image sites. Never plan on downloading photos. Ask the person to upload cutouts (`03_ELEMENTS.md` lists the kit). Fonts are bundled in `fonts/`.

## 1. Get the model into `model.glb`

**Option A, you have the CAD tool:** export the visible model as **glTF binary (.glb), in metres.** Keep the layer or material names; the plate assigns palette roles from them.

**Option B, headless with a Rhino file:**
```bash
python3 -I scripts/rhino_to_glb.py MyModel.3dm myview/model.glb \
    --exclude "DIAGRAMS,REFERENCE"            # skip annotation layers
    [--bbox x0,y0,z0,x1,y1,z1]                # model units; keep only one room + its surroundings (faster, cleaner)
```
- It honours layer visibility, expands blocks and converts units to metres.
- It names each node by its full Rhino layer path.
- It prints the layer list. Use that list to write `layer_roles`.
- Breps need their render mesh cached: open the file in Rhino, switch to Shaded once, and save.

**Prepare the model for the plate:**
- Planters and containers must be **open-topped,** with a soil volume set **inside** the walls about 5–8 cm (2–3 in) below the rim. Delete any lids.
- Light fixtures: a thin dark **housing** plus a slightly smaller **lens** just below it, on separate layers or with names that say "lens". Add hanging cables as thin boxes; they add to the drawn character.
- **No people, plants or furniture clutter** in the model. Those come in as photos.
- Hide (`hide` regex in `style.json`) the massing box of the room the camera stands in, and any annotation.

## 2. The plate

1. `mkdir myview && cp palettes/indoor_garden_reference.json myview/style.json`
2. Put `model.glb` in `myview/`.
3. Edit `myview/style.json`:
   - `roles` (`04_PALETTE.md`) and run `check_palette.py`.
   - `layer_roles` (regex → role; first match wins). The run prints `roles used (mesh count)`. If something you care about lands in `massing`, add a rule.
   - `camera`. Read it from Rhino: set up a perspective view at eye level and run `ViewportProperties`, then copy Camera location and Target location. Use `"space": "rhino", "unit_to_m": 0.3048` for a feet model (`1` for metres, `0.001` for mm). Set the eye and target z to eye height (5.25 ft / 1.6 m). Apply the rules in `02_COMPOSITION.md`. Then:
     - `fov` around 60;
     - `shift` around 0.10 (positive shows more ceiling);
     - `width × height` of 2980 × 2200 (the plate is a little taller than the sheet; the atmosphere step crops it to 17:11).
   - `light.sun_dir`: a vector (glTF Y-up) pointing *from the scene toward the sun*. Make it come through the window wall, low enough (y ≈ 0.25–0.4) for the patches to land inside the room.
4. Render:
   ```bash
   node scripts/plate/shoot_plate.js myview out/view ./node_modules/three
   ```
   This writes:
   - `out/view_color.png`: the plate;
   - `out/view_mask.png`: role ID colours (floor red, soil green, glass blue, light lens yellow, ceiling magenta);
   - `out/view_depth.png`: distance per pixel;
   - `out/view_camera.json`: the camera, used by the collage step.
5. **Check the plate.** Big surfaces should sit within about 5 L\* of their palette colour. If the whole plate is dull or grey, raise `light.ambient` (2.0–2.8). If you see no window patches, raise `light.sun` (2.5–3.5) or lower the sun. If the shadows are too dark, the ambient is too low. Re-render until it looks like `examples/01_plate_graded.jpg` before grading.

## 3. Grade the plate

```bash
python3 -I scripts/grade_plate.py out/view_color.png out/view_mask.png myview/style.json out/view_graded.png
```
This blurs the floor (mask-limited), adds dappled light on the floor, applies the pastel grade (lift, flatten, desaturate, warm), then adds paper grain and a fine vertical pinstripe. Compare against `examples/01_plate_graded.jpg`. If the floor still reads as "too much", lower `grade.dapple` toward 0.06.

**Hand this file to the person if they will do the collage** (recommended), together with the cutout kit list from `03_ELEMENTS.md`.

## 4. Collage the life (the step that matters most)

### 4a. By hand in Photoshop (how the reference was made, and the best result)

1. Open `view_graded.png`. Put each cutout on its own layer and group the layers as `FAR`, `MID` and `NEAR` (bottom to top).
2. Draw the horizon: a guide at the camera's eye height. On a level 1.6 m camera, every standing adult's head touches this line wherever they stand. Scale every person to it. Scale plants against the planter rim height.
3. **Plants:**
   - Fill each bed row by row, back to front. Use 3+ variants per row, flipped and ±15 % scaled.
   - The root line sits on the soil surface, below the rim.
   - Mask each plant layer with the bed's front wall (select the planter in `view_mask.png`, which shows white/unassigned for furniture, or paint the mask), so the plants sit *in* the bed.
   - Nothing crosses outside the soil boundary.
4. **People:** 3–5 at three depths (`02_COMPOSITION.md` §3). Mask them behind anything in front of them. Add a soft contact shadow: a black ellipse with ~20 % opacity and a heavy feather, under the feet.
5. **Tone every cutout into the plate,** with one adjustment group clipped to all the cutouts: Hue/Saturation −15 to −20 saturation; Levels output black 14; Photo Filter warm about 5 %. The photos must still look photographic.
6. Defringe edges by 1 px. Export as `view_collage.png` at full plate size.

### 4b. Scripted with `collage.py` (when the person asks Claude to do it)

Write `placements.json`, with one entry per cutout. Pick `foot` pixels from `view_mask.png`: soil pixels for plants, floor pixels for people. Then:
```bash
python3 -I scripts/collage.py out/view_graded.png out/view_depth.png out/view_camera.json placements.json myview/style.json out/view_collage.png
```
- Each cutout is scaled from `height_m` and the depth at its foot.
- Each is occluded by any nearer geometry (a planter wall in front, a column).
- Plants are clipped at the soil line.
- Each is toned to the plate grade and pasted far to near, with contact shadows under people and objects.

Rules for placement:
- Lay plants out on a jittered grid inside each soil area.
- Put about 1 plant per 0.25–0.4 m² for leafy crops and 1 per 0.6 m² for tomatoes and peppers.
- Alternate the cutouts and flip every other one.
- Height ranges: lettuce 0.2–0.3 m, herbs 0.3–0.5, peppers 0.5–0.8, tomatoes 0.9–1.5, people 1.55–1.85, a child 1.0–1.3.

Then **look at the result** at 100 % in the foreground and at thumbnail size. Fix any float, halo or overlap by moving `foot` points and re-running.

### 4c. If there are no cutouts

Stop at the graded plate. Show it to the person and ask for cutouts (the kit in `03_ELEMENTS.md`). Do **not** substitute 3D or procedurally drawn plants (`07_LESSONS_FROM_REVIEW.md`, rounds 4–5).

## 5. Atmosphere

```bash
python3 -I scripts/enchant.py out/view_collage.png out/view_final.png --style myview/style.json \
        --fade top-left --window-side right [--lights auto] [--keep 0.48] [--debug-dir out/dbg]
```

It runs these steps in order:
1. crops to 17:11 and resizes to 3400 × 2200 (sharpening if it upscaled);
2. applies a gentle warm grade;
3. adds **bloom** around the detected light sources;
4. adds **light shafts** from `--window-side`;
5. scatters **pollen**;
6. **fades** the title corner to the `paper` colour, with veils down that edge and along the top;
7. adds a final grain.

- `--lights auto` finds bright strokes next to dark housings (linear pendants, lamps). If it misses or over-catches, pass boxes as fractions of the image: `--lights "0.52,0.0,0.75,0.28;0.83,0.15,1.0,0.3"`.
- `--debug-dir` writes each effect's mask so you can see what it did.
- `--fade none` is for a sheet where the title sits elsewhere; `--window-side none` is for a room without a window wall.

Calibration: on the reference collage this script lands within ±10/255 brightness of the hand-approved final in most regions. The default strengths *are* the style, so change them only within about ±30 %.

## 6. Title

**Image deliverable:**
```bash
python3 -I scripts/title.py out/view_final.png out/view_sheet.png \
  --kicker "SECONDARY PROGRAM  ·  F1" --title "The Indoor Garden" \
  --subtitle "fruit and vegetables grown under light, inside the ruin"
```

**Slide deck (keeps the text editable),** in PptxGenJS on a 17 × 11 in layout:
```js
slide.addImage({ path: "view_final.png", x: 0, y: 0, w: 17, h: 11 });
const T = { x: 0.8, margin: 0, align: "left", valign: "top", isTextBox: true, color: "000000" };
slide.addText("SECONDARY PROGRAM  ·  F1", { ...T, y: 0.9, w: 6, h: 0.4, fontFace: "Montserrat", fontSize: 12, bold: true, charSpacing: 5 });
slide.addText("The Indoor Garden", { ...T, y: 1.45, w: 7, h: 1.3, fontFace: "Cormorant Garamond", fontSize: 60, lineSpacingMultiple: 0.85 });
slide.addText("fruit and vegetables grown under light, inside the ruin", { ...T, y: 2.6, w: 6.5, h: 0.6, fontFace: "Cormorant Garamond", fontSize: 22, italic: true, color: "333333" });
```
Set the slide background to the `paper` colour (`FCFCFA`). In other tools (InDesign, Illustrator, PowerPoint by hand), use the same positions, fonts and sizes.

## Versioning

- Name outputs `<View>_<Stage>_vN.png` and never overwrite.
- Keep the person's hand-edited collage untouched next to every enhanced version.
- Save `style.json` next to each delivered image, so it can be re-made.
