# 8-bed dorm drawings v1 (7 Dec 2026): unit 8B-2, F5 +48, SW corner (grid 1/A), 23'-6" x 12'-3"
Same tools as ada_room/scripts_v1, made generic. Run from a copy of repo 04_floor_plans/final_plans_v78/scripts (HERE + ctx_f5.json paths patched; see ada_room README).
- python3 make_plan2.py 793.5 821.5 -13.2 3.3 8bed "8-Bed Dorm Plan" -> fp_8bed.py / style_8bed.py
- DUMP=1 DUMPBOX='[795.3,-11.7,819.3,1.1]' DUMPOUT=8b2_geom.json OUTNAME=8Bed_Dorm_Plan_v1.png DPI=200 python3 fp_8bed.py F5 style_8bed.py OUTDIR/
- python3 prep2.py 8b2_geom.json scene8b.json '#DDB7BF' -10.4 -818.6 '[]' 821 2.5   (front walls = south + east entry end, cut 2'-6"; others 8'-0")
- DPI=200 python3 axon.py scene8b.json 8Bed_Dorm_Cutaway_Axon_v1.png 310 55 "8-Bed Dorm Cutaway Axon" 200   (view from the south-east)
Plans keep the v78 scale bar + north arrow (the v80+ sheets use the midterm bar).
