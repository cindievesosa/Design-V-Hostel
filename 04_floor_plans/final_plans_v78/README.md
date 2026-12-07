# Final floor plans (v78, 7 Dec 2026)

These are the presentation floor plans, F1 to F5. They are drawn at 1/16" = 1'-0" when printed at 11x17, and saved here as 6800 x 4400 PNGs.

Drawing rules from Cindi's crits:
- No text on the plan, except the title, the scale bar and the north arrow (the site plan's arrow). The grid is labelled with letters on the left and numbers along the top.
- Only what is on that floor is drawn, cut 4 ft above the floor, from `Hostel_Whole_Building_v9.3dm`.
- Cut masonry uses a 45 degree brick hatch. Uncut masonry is not drawn.
- Every cut element (CLT walls, concrete cores, columns, masonry, mullions) has a white fill and the same 1.3 pt black outline. Walls that touch read as one silhouette. Columns and mullions have their stroke offset outward.
- Bridges are very light Sandstone with faint board lines, and a rail line set 4" in from every open edge. The rail stops at units, doors, cores and walls.
- The beams below each floor are wood-tone bands with grain and long dashed outlines, drawn under the bridges.
- Unit windows are triple glazed: a 1 3/4" IGU drawn as 3 panes, with 2 1/2" x 6" mullions.
- Corrugated polycarbonate skins are drawn as a wave in each unit's colour. Sliding doors are half thickness and slide into pockets.
- Thin grey circles mark where Trees A, B and C come up through a bridge.
- Furniture and fixtures have a white fill and light grey lines. Bathroom tile sits under the fixtures.

`scripts/`: run from `scripts/` with `DPI=200 python3 floor_plan_v78.py F3 style_v78.py ./`. This needs matplotlib, shapely and numpy, plus the Montserrat TTFs in `~/.fonts` (convert the `.woff` files in `11_render_style_guide` with fontTools). The `data/` folder holds the geometry pulled from the Rhino models.

Changes since v70: privates and ADA rooms are now chalk #E9E2D5 (no purple on any unit), plus the plan updates through v78. `Plan_Cut_Heights_3D_v1.png` shows where each floor is cut.
