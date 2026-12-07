# Shadow backdrop renders (v1)

A white "shadow only" render to sit behind each floor plan.

- Model: `Hostel_Whole_Building_v14_clean.zip` (Rhino .3dm, feet). Model x = plan x - 877, model y = plan y.
- Camera: top view, orthographic, looking straight down. Frame exactly model x -94 to +89, y -25 to +100
  (= plan x 783 to 966). Output 4575 x 3125 px (25 px per ft), so it lines up 1:1 with the plan PNGs.
- Cut: per floor, hide everything above floor level + 4.5 ft. Keep everything below (lower floors, ground, trunks).
  Floor levels: F1 0, F2 12, F3 24, F4 36, F5 48 (decks sit +8 in above these).
- Add a large white ground plane at z = 0 (under the ruin) to catch shadows.
- All materials pure white matte. Light: one sun from the plan's upper-left (from -x, +y), 40 deg altitude,
  so shadows fall to the lower-right; plus soft white ambient so nothing goes black. Only shadows should read.
- Engine: GPU on the RTX card (Cycles OptiX/CUDA, or Rhino 8 Cycles GPU), ~256 samples + denoise.
- Output: `renders/F5_shadow_v1.png` (then F1-F4 after the F5 test is approved).
