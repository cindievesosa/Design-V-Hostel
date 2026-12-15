Long Section A v42 (7 Dec 2026) = scripts_v41 plus:
- Trees (Cindi): solid white fill, silhouette 50% heavier (#8E949B) than the light grey inside lines, cropped wherever a wall,
  floor or anything nearer is in front. Only the tall long-trunk species: Large deciduous 18 m, Pine 15 m, Birch 14 m.
- People: her 1/8" people (trees_parse.py Elevation-People_1-8in.ai trees/people_v1.pkl) on real standing spots on every floor
  (ground 10, F2 6, F3 5, F4 5, F5 4), none in the cores, hidden behind walls and behind nearer trees. Layer Landscape/People.
- F1 + F2 wood fills muted ivory. Door lever handles on all 49 doors (clean.py, layer 15 DOOR HANDLES).
- Piers + footings 25% thinner (pier 1'-3 3/4" sq, footing 3'-4 1/2" sq).
- Masonry cut checked: hatch = true slice of the two end walls through their solid piers (cutsA_v5.json jogs at y=43).
- Model v14 = v13 + thinner foundations + door handles, built by: python3 add_v14.py Hostel_Whole_Building_v13_clean.3dm Hostel_Whole_Building_v14_clean.3dm
Run order: clean.py -> prep.py -> trees_parse.py (trees + people) -> vec.py cutsA_v5.json "Long Section" out_stem -> add_v14.py
