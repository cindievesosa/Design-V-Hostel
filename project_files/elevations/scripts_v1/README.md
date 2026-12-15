# Elevations v1 (7 Dec 2026)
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
