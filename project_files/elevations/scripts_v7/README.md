# Elevations v7 (submission PDF) (7 Dec 2026)
Source model: models/Hostel_Whole_Building_v14_clean.3dm. Orientation: Rhino true north = +x, west = +y.
Needs: pip rhino3dm shapely numba matplotlib pillow opencv-python-headless; her tree + people .ai parsed with
sections/scripts_v44/trees_parse.py into ../trees/<upload id>.pkl (uploads 6edfe517... trees, 60fc705b... people);
Montserrat 500 ttf at ../fonts/montserrat-500.ttf.
  python3 extract.py Hostel_Whole_Building_v14_clean.3dm v14.pkl        # meshes (self-meshes breps without render meshes)
  python3 render.py v14.pkl S "South Elevation" South_Elevation_v1         # S | N | E | W
Orthographic, 1/16" = 1'-0" on 17x11 (same scale as Long Section A), 4K PNG + PDF (raster). Unit skins coloured by type
with corrugation ribs every 0.6 ft, ruin stone pieces with fine joints + stone grain, Frost Blue glass at 55%, PV cell grid,
her trees (Large deciduous / Pine 15 m / Birch) solid white at the model trunk spots, depth-correct, people outside the ruin,
grey ground texture under a 2.2 pt ground line. No text but the title.

v2 changes (Cindi, 7 Dec):
- Trees see-through (outline only) wherever they cross the building; solid white only against the sky.
- Light context from the site model (repo models/Design V Site Model_pines_2.1_v12.3dm, Git LFS; plan coords, x - 877 = v14):
    python3 extract.py "Design V Site Model_pines_2.1_v12.3dm" site.pkl site
    python3 render.py v14.pkl S "South Elevation" South_Elevation_v2 site.pkl
  Layers used: site buildings, Buildings Manhattan/Queens, pines (Southpoint Park + Island, Manhattan + Queens Context, Four Freedoms Park).
  Only what stands behind the building's front face, only in the sky, pale fill + hairlines, lighter with distance and toward the page top.

v3 (Cindi 09:27): background pines from the site model removed (set CTX_PINES=1 to bring them back); island buildings kept.

v4 = full set (14 Dec): South v4 + North/East/West v1, all from v14 + site v12. Trees over the building now show only a thin light silhouette (no inside lines), so the east face (south-court trees in front) stays readable. North has no context behind (water).
  for V in S N E W: python3 render.py v14.pkl $V "<Name> Elevation" <Name>_Elevation_vN site.pkl

v5 (14 Dec, Cindi: "sky a tad more blue"): pale blue sky gradient #DCE8F2 (top) to #F1F6FA (ground line) behind everything; context fades into the sky colour. Env SKY_TOP / SKY_BOT to adjust. South v5, North/East/West v2.

v6 (14 Dec, Cindi: sky "perfect", "fade the ground more"): ground texture strength 0.4 (was 0.6), fades to white within the top 55% of the band (env GROUND_STRENGTH / GROUND_FADE). South v6, North/East/West v3.

v7 (14 Dec, Cindi: "put these in 1 pdf with the same format" as the submission deck Final_Template_11x17_v66):
  render.py with an empty title (""), then
  python3 deck_pdf.py Elevations_11x17_v1.pdf North.png "North Elevation" South.png "South Elevation" East.png "East Elevation" West.png "West Elevation"
  -> 4 pages 1224x792 pt (11x17), each one full-bleed 3400x2200 JPEG q92 like the deck slides; title Montserrat 500 64 px at x160/y139, #22262A, matching the deck plan titles. Drawings = South v6, North/East/West v3.

Assignment format (her ARCH3512_E03_MM_*_CINDI.SOSA.pdf submissions, green Cormorant cover): assignment_pdf.py out.pdf "Assignment 07" "Elevations" North.png "North Elevation" ... (fonts/ = Cormorant Garamond 300 (big title) + 500 (subtitle, page titles), lining figures baked in, + Montserrat 500; positions ink-matched to her PDFs).
