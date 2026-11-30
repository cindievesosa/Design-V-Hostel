# 07: Lessons from review

The reference image went through about ten rounds with the designer. Each rejection below became a rule. Read them before you start, because they are the mistakes you will be tempted to make.

| Round | What was shown | Designer's reaction | Rule it became |
|---|---|---|---|
| 1 | Plain model render, raised beds planted with simple 3D plants, white figures | "No, make it the same quality as the cover page. Add colours, lighting." | Every presentation render gets the full treatment: palette, light, atmosphere. A bare model render is never the deliverable. |
| 2 | Ink outlines, daylight, glow, richer greens | "Make the garden lush, give it a floor, the boxes surrounding should have their colour, have the scale figures do things." | Planting is dense. The floor exists and has a material. Surrounding program shows in its colours. **Every figure performs the program.** |
| 2 | (same) | "The masonry walls should be offset from the timber structure, remember?" | The plate must respect the design's real rules (here, a new structure standing free of old walls). Check the model; fix it in the render only if you must, and say so. |
| 3 | Blob-shaped 3D plants | "The vegetation looks horrible. Make it better, like architectural rendering. Blur the floor more, it's just a concept." | Floor = soft concept surface (blurred). Vegetation must read like architectural-render entourage, not geometry. |
| 4 | Better 3D leaves, pastel grade, grain, vertical lines, dappled shadows, coloured people (after studying a collage precedent) | "This greenery is horrible. Look at the reference again: it's not a 3D model they render, it's almost like photoshopping the plants." | **Vegetation = photo cutouts layered in. Never 3D-modelled.** (`examples/X_rejected_3d_plants.jpg`) |
| 4 | (same) | "The floor is too much." / "Get rid of this scale figure." / "The plants should not exceed the boundary of the soil." | Dapple stays *subtle*. Remove any figure that doesn't add to the story. **Plants stay inside the soil boundary.** |
| 5 | Procedurally painted 2D "photo-style" plant cutouts, collaged | (dropped; the designer asked for all vegetation removed) | Fake photo cutouts don't pass. If you cannot get real cutouts, deliver the empty plate and ask for them. |
| 6 | Empty beds | "Make the dirt beds fit inside the planter boxes." | Containers are open-topped. Soil sits **inside** the walls, just below the rim (a real model had solid lids on the boxes; remove them). |
| 7 | The designer collaged real photo plants and people over the empty plate in Photoshop | ✔ accepted | This is the method: Claude's plate plus real photo collage. |
| 8 | Atmosphere pass: upscale, fade to white top-left, glow, faint shafts, pollen, cover-style title | ✔ accepted: the final page 17 | The finishing pass is the same family as the cover: it makes the set of sheets cohesive. |

## What the designer's precedent taught (the collage school)

The precedent the designer pointed to was an exterior courtyard collage:
- pale pink paving with soft dappled tree shadows;
- loose wildflower meadow beds;
- apple trees with photographic fruit;
- people in vintage clothes doing things (gardening, chatting, children playing in a pool);
- chickens;
- a slightly retro pale-blue sky with soft clouds;
- light vertical-slat timber pavilions;
- an overall paper grain with very fine vertical lines.

What to take from it:
- **photo life on a simplified architecture;**
- pastel and faded colour;
- dappled light as the main "lighting effect";
- paper texture;
- people from another era, so the image feels like a memory rather than an ad.

## Working agreements that made it go faster

- **Ask choice questions with a recommended option** (lighting mood, planting style, figure colour, grain strength) instead of guessing. The designer answered quickly.
- **Keep the person's own edits sacred.** In the final pass, "your plants and people are untouched", and the original was saved next to the enhanced version.
- **Save every version** (`_v1`, `_v2`, …) and never overwrite. Rejected versions were useful to compare.
- **Report resolution honestly.** The collage came back at 1460 px wide and was upscaled for print. Ask for a larger export when the source is under about 2400 px wide.
