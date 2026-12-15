# Room type plans + cutaway axons v1 (15 Dec 2026)
Same pipeline as 8bed_unit/scripts_v2 (8-Bed plan v4 + cutaway v4). Units (all F4 +36, from repo floor_plan_v78 data):
4-bed bunk 4B-4, queen 4B-3, 6-bed 6B-1, single private P-1, twin private P-4, shower room SR-2 (see units.py).
- Setup: copy repo 04_floor_plans/final_plans_v78/scripts to /tmp/work/fp (HERE -> /tmp/work/fp/, ctx path -> /tmp/work/ctx_f5.json);
  ctx_f5.json rebuilt with mkctx.py from models/Hostel_Whole_Building_v9.3dm (pip rhino3dm). Montserrat ttf in ~/.fonts. Scripts here go in /tmp/work/ada.
- Plans: ZOOM env (8 = 1/2"=1', 6 = 3/8"=1' for the queen room, which is 20 ft N-S and doesn't fit the sheet at 1/2").
  mkunit.sh TAG "Title" X0 X1 Y0 Y1 -> fp_TAG.py + style_TAG_mt.py; then in /tmp/work/fp:
  ZOOM=8 WAVEA=0.26 LWF=2.5 OUTNAME=X_Plan_v1.png DPI=200 python3 /tmp/work/ada/fp_TAG.py F4 /tmp/work/ada/style_TAG_mt.py OUT/  (DUMP=1 DUMPBOX DUMPOUT to dump TAG_geom.json)
  Crop = unit box -2/+2.5 ft in x, -1.75/+2.5 ft in y (twin top +0.9 to keep 4B-7 out).
- Axons: axons.sh (prep2.py WHITEFURN=1 WHITEALL=1 + BCLIP beam clip, then axon.py el 55, PPF 200). Run at most 2 at once at PPF 200 (16 GB box ran out of memory with 6).
  View from SE (az 310, south + east walls cut 2'-6") except queen + twin from SW (az 230, south + west cut).
  Skins/ribs: 4-bed + queen Frost Blue #C2D1DC/#98A8B5, 6-bed Pale Sage #C5D6C6/#9DB09E, privates Chalk #E9E2D5/#B9B1A3, shower Mist Sage #DCE8DB/#AFC0AE.
