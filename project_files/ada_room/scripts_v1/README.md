# ADA guest room drawings v1 (7 Dec 2026)
Unit ADA-1 (F3 +24, SW corner, grid 1/A), geometry from the v78 F3 plan data (repo 04_floor_plans/final_plans_v78/scripts).
- Plan: make_plan.py patches floor_plan_v78.py + style_v78.py into an enlarged 1/2" = 1'-0" crop (same graphics); extra_plan.py adds
  the two 60" turning circles (bath centre 801.35,-6.3; bedroom 807.42,-8.2) and dumps ADA-1 geometry (DUMP=1) for the axon.
  The repo script needs ctx_f5.json (not in the repo); rebuilt from Hostel_Whole_Building_v9.3dm: cols (+877 x) and cores.
- Axon: prep.py (cut heights: south + west walls 2'-6", others 8'-0") -> axon.py scene.json out.png 230 55 "title" 200 (DPI=200):
  numpy z-buffer fills + vector hidden-line edges, no browser needed.
