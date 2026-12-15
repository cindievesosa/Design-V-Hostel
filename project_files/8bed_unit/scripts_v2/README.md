# Enlarged plans v2 (ADA_Room_Plan_v2, 8Bed_Dorm_Plan_v2), 7 Dec 2026
Same as scripts_v1, plus:
- mt_block.py replaces the v78 scale bar + north arrow with the midterm ones used on the v80+ floor plans: bar redrawn for 1/2" = 1' (0 1 2 4 8 FEET),
  north arrow = mt_north.png cropped from stair_cores/Floor_5_Plan_v90.png (px 2550-2790, 3700-3900), pasted 1:1 at 200 dpi.
  In style_<tag>.py, the block from "_bx=0.72" to the grid-bubble comment is swapped for exec(mt_block.py) -> style_<tag>_mt.py.
- LWF=2.5 env: every line weight on the plan x2.5, so the enlarged plans read like the floor plans (heavy wall outlines, bold skin wave).
- ADA: LWF=2.5 CIRCLES='[[801.35,-6.3],[807.42,-8.2]]' OUTNAME=ADA_Room_Plan_v2.png DPI=200 python3 fp_ada.py F3 style_ada_mt.py OUT/
- v3: WAVEA=0.26 env (wave amplitude 0.26 x skin band instead of 0.8, round joins) so the corrugation stays inside the skin band, clear of the wall, and reads soft.
- v4 (8-bed only): bath-suite jamb stub at x803.3-804.5, y-3.03..-2.7 extended to x804.83 so it forms one L with the partition (it only touched at a corner). Same defect is in the F5 floor plans.
- Cutaways v2 (8-bed + ADA): axon.py now merges all cut tops at each height into one poche with a single outer outline (continuous section cut),
  corrugated skin with 0.3 ft rounded ribs + thin rib lines (RIBC env: #B98F98 pink for the 8-bed, #B9B1A3 for chalk/ADA).
  prep2.py with WHITEFURN=1: furniture white (bench, counters, vanities, lamps, coats, rug...), beds unchanged (oak frames, cane, drawers, linen, duvet, throw).
  8-bed: WHITEFURN=1 prep2.py 8b2_geom.json scene8c.json '#DDB7BF' -10.4 -818.6 '[]' 821 2.5 ; axon.py scene8c.json OUT 310 55 "8-Bed Dorm Cutaway Axon" 200
  ADA:   WHITEFURN=1 prep2.py ada1_geom.json sceneA2.json '#E9E2D5' -10.4 796.6 '[[801.35,-6.3],[807.42,-8.2]]' 818 0.5 ; RIBC='#B9B1A3' axon.py sceneA2.json OUT 230 55 "ADA Guest Room Cutaway Axon" 200
- Cutaways v3: WHITEALL=1 (with WHITEFURN=1) also turns bed frames/drawers white (bedding unchanged); cut poche outlined as one union but filled per box
  (the union fill had filled enclosed rooms white); columns outlined on their own, not merged with the walls; lighter, sparser beam/column grain;
  no centre cross on the turning circles; 8B-2 jamb stub extended to x804.83 in prep2.py as in the plan.
- Cutaways v4: throw muted light blue #DDE4E9; CORR3D (default on) builds the skin as real sinusoidal corrugation (0.3 ft pitch), lit, with a wave cut profile; ADA column moved clear of the skin with COLSHIFT=-0.45,-0.6.
