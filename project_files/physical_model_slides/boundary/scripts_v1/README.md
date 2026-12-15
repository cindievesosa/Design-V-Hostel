# Model boundary v1 (1/8" model, mm)
python3 export_walls.py /mnt/project-files/models/Hostel_Whole_Building_v14_clean.3dm   # walls.json (ft x 3.175)
python3 boundary.py Model_Boundary_1-8in_v1.3dm      # closed flat polyline, z=0, Rhino 8 file, layer "MODEL BOUNDARY 1-8in"
python3 boundary_preview.py preview.png             # needs geom.json (frame) for the preview
Outline = outer edge of the ruin walls in plan (0.1 mm raster, 2.5 mm gap sealing, 0.15 mm simplification);
courtyard openings closed by straight lines along the wing end walls' outer faces (east y~-46 mm, west y~288 mm).
Same coordinates as Frame_Joints_Units_1-8in_v2.3dm.
