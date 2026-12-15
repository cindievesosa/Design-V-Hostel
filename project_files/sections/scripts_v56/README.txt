Long Section A v56: beam-column node callout (Cindi, 7 Dec 2026)
- Callout box at the left of the section (where she drew it), leader + square to the node at grid 8, F4 (+36).
- Top: assembled view; bottom: exploded view. Colour with the original wood grain + shadows (her 08:39 change),
  linework on top: every object's silhouette 1.5x its inside lines; bolts, dowels and plates hairline.
- Source model: connection/scripts_v3 (beam-column node v3). node.js here = v3 node.js + render passes:
  pass=id (mesh ids + kinds), pass=lines (white meshes, black edges), pass=arrows (exploded arrows only), pass=color (wood + shadows, no lines).
- Run (needs node_modules three + playwright-core, Chrome):
    node shoot_bw.cjs assembled id 2400 2400 assembled_id.png   (repeat for lines, color; exploded at 2400 1950, plus arrows)
    python3 bw_callout.py --color     -> callout/assembled_color_v2.png, callout/exploded_color_v2.png
    python3 vec.py cutsA_v5.json "Long Section" Long_Section_A_v56   (rest of the scripts as in scripts_v55 / v44)
- Standalone image: sections/figures/Beam_Column_Callout_v2.png.
