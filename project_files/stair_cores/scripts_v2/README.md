# Plans v80 (7 Dec 2026), built on the v79 stair-core plans
- clear_cafe.py Floor_1_Plan_v79.png Floor_1_Plan_v80_cafe.png: removes the F1 cafe furniture (grid 1-2, B-F; toilets, room 103
  and the counter by 103 kept) and the round tree planter between grid 4-5 south of C (Cindi pins on F1 v79).
- pdftoppm -r 400 -png 04_floor_plans/midterm_plans/Hostel_First_Floor_Plan_v2.pdf mt  (same 6800x4400 sheet, same 1/16" scale)
- make_v80.py V79_DIR mt-1.png OUT_DIR: redraws the cafe grid lines exactly as floor_plan_v78.py, swaps the v78 scale bar + north arrow
  for the midterm ones (pasted at the midterm sheet position, bottom left under grid 1-3) on F1-F5.
