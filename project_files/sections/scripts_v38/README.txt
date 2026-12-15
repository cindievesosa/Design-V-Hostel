Long Section A v38 (7 Dec 2026): geometry audit + clean, layered vector PDF.
Run in a folder that has node_modules (three, playwright-core), v9.pkl (dump.py of Hostel_Whole_Building_v9.3dm) and
extra.pkl (extra.py from scripts_v36), with /tmp/v9.3dm for the model export. pip: rhino3dm shapely matplotlib pillow
manifold3d pikepdf scipy opencv-python-headless.
  python3 clean.py                 # audit + clean -> clean.pkl, audit_v1.json, elevators.json (~5 s)
  python3 prep.py                  # facets, feature edges, ribs -> sc38/ (~10 s)
  python3 vec.py cutsA_v4.json "Long Section" Long_Section_A_v38   # ID renders, hidden lines, poche, ground, elevators -> PDF (~1 min first run)
  python3 export3dm.py Hostel_Whole_Building_v10_clean.3dm          # cleaned model
Notes: the view is the true camera view looking south (grid 1 on the right); v17-v37 had the cut mirrored against the view.
cutsA_v4 = cutsA_v3 plus a jog into the north elevator car of each core on every floor. PDF layers = one matplotlib page per
layer merged with pikepdf into nested optional-content groups (ORDER list in vec.py = drawing order).
