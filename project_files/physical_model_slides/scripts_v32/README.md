# PM_05 v13: construction lines ONLY at the 21 corners she marked (pick=$(cat pick_v13.txt): css-px marks snapped to the nearest real wall corner), corner -> frame edge. 4K: add &pr=2.258823529 and DSF=2.258823529
python3 export_walls.py /mnt/project-files/models/Hostel_Whole_Building_v14_clean.3dm   # -> walls.json (01 RUIN WALLS layers, ft x 3.175 = model mm)
python3 wall_edges.py                     # adds silhouette + crease edges per wall for the fixed axon view
Q="1b&dark=1&walls=chains&wd=180&wdn=215&wsl=.6&wcr=.3&cl=2.4&nocon=1&pick=$(cat pick_v13.txt)"
python3 shot.py <root> "$Q" m1.png
python3 shot.py <root> "1b&walls=chains&wd=180&wdn=215&mask=1" m1mask.png   # mask on white bg
python3 outline.py m1.png m1mask.png out.png 3 1A1A1A in
Params: walls=out|up, wd = far-side offset mm, wdn = near-side offset mm, wg = gap between stacked walls, wu = lift for walls=up,
wsl/wcr = wall silhouette/crease line widths, cl = construction line width. Masonry: #D5D7DA + grain, 12 ft texture tile.
