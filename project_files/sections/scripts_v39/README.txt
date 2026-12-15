Long Section A v39 (7 Dec 2026): Cindi's v38 review fixes. Same pipeline as scripts_v38.
Run in a folder that has node_modules (three, playwright-core), v9.pkl (dump.py of Hostel_Whole_Building_v9.3dm) and
extra.pkl (extra.py from scripts_v36), with /tmp/v9.3dm for the model export. pip: rhino3dm shapely matplotlib pillow
manifold3d pikepdf scipy opencv-python-headless.
  python3 clean.py                 # audit + clean -> clean.pkl, audit_v2.json, elevators.json (~5 s)
  python3 prep.py                  # facets, feature edges, ribs, facet planes -> sc38/ (~10 s)
  python3 vec.py cutsA_v5.json "Long Section" Long_Section_A_v39   # renders, hidden lines, poche, plants, ground, elevators -> PDF (~1 min)
  python3 export3dm.py Hostel_Whole_Building_v11_clean.3dm          # cleaned model
Delete tmp38/ (cached renders + cut slices) whenever clean.pkl or the cut JSON changes.
v39 changes:
- poche 0.65 pt (was 1.3), ground line 2.2 pt (was 4.4); every cut object has its OWN white fill + outline (units, rooms,
  lobby pieces, cores, stair flights, decks, footings); cut beams + columns 25% heavier (0.81 pt).
- cores (stair + elevator shafts, stairs) filled white, no grey.
- stair cores: full-height curtain wall on the grid C (east) face, concrete wall opened behind it (clean.py CWO).
- platforms slide fully over every beam they meet (clean.py deck sweep, perpendicular to the beam only).
- lobby roof = 8 in slab flush with the F2 platform; joists dropped 1 ft (model only).
- one footing per grid number, gravel around it; earth line hatches removed (stones kept).
- masonry: cutsA_v5 cuts both end walls through their solid piers (y=43) instead of the window bays (y=48), so the hatch
  is continuous with the wall; outline closed (no stone-joint notches).
- garden: cafe planting left out of the renders and drawn as 2D CAD plants (shrub / grass / perennial) at their true
  position and depth, clipped by whatever stands in front (per-pixel depth from the facet planes).
- elevators drawn as real lifts: car + sling + guide rails, landing doors at every platform, machine + sheave,
  counterweight, ropes, compensation chain, travelling cable, pit buffers + ladder.
- cafe seats + tables at grid 1-2 left out (plans v80 removed that furniture); planters + plants kept.
