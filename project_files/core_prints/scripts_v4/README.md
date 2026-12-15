# v3 STEP (9 Dec)
pip install cadquery. python3 build_step.py OUT.stp -> one STEP with only the 6 print pieces (OpenCascade B-rep solids, mm, print orientation, side by side). geom_cq.py reuses geom_v3.py piece logic with B-rep primitives. Checked: 6 solids, BRepCheck valid, 0 free edges, one closed shell each, re-meshed STL watertight.
