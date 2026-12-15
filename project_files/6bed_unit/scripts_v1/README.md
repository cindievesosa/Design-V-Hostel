# 6-bed dorm exploded axon v1 (7 Dec 2026): unit 6B-1, F4 +36, SW corner (grid 1-2/A), 23'-5" x 11'-6"
- extract.py = repo 04_floor_plans/final_plans_v78/scripts/floor_plan_v78.py up to the unit drawing (all F4 v28 window/wall edits applied),
  ctx stubbed, dumps 6B-1 items/curtains/deck/beams: python3 extract.py F4 x out/  -> 6b1_geom.json (needs repo scripts at /tmp/w/fp/)
- explode_prep.py: layers = floor CLT (+finishes), perimeter CLT wall panels per face, windows+door per face, regenerated sage corrugated skin per face
  (full 12 ft box minus frame openings), interior (partitions, bath tiles, frosted sliding doors, white furniture), roof CLT; base = platform deck + beams.
  Unit made 12 ft: 8 in floor, walls to 10'-8", 8 in roof. Old 8'-3" fascia bands dropped. Lower unit: no solar, no sedum.
  WALLD=5 WIND=9.5 SKIND=14 ROOFD=15 FLOORD=-5 BASED=-10 python3 explode_prep.py 6b1_geom.json sc3.json
- explode_axon.py = ada_room/scripts_v3/axon2.py (shadows, node wood) + deck z, two-sided corrugation, CLT grain, arrows.py (open-V arrows, hidden ones skipped).
  Needs /tmp/work/axon/wood_*.npy (ada_room/scripts_v3/woodtex.py) and Montserrat ttf in /root/.fonts (converted from repo 11_render_style_guide/fonts woff).
  RIBC='#9DB09E' DPI=200 python3 explode_axon.py sc3.json 6Bed_Dorm_Exploded_Axon_v1.png 310 45 "6-Bed Dorm Exploded Axon" 150
