# Beam-column node v1 (7 Dec 2026)
Node: grid 4/D (plan x 865.5, y 49.55), Floor 4 beams (top +36 ft), from Hostel_Whole_Building_v11_clean.3dm.
12x12 glulam column, four 12x12 glulam beams flush to its faces. Units in node.js: inches, origin = column centre at beam top.
Parts: lower column with cruciform slot; steel hub = cruciform 1/2" knife plates (12" deep in column, 10" x 9" into each beam)
welded to a 16x16x3/4" cap plate; 3/4" dowels (6 per beam, 6 through column); T-plate (16x16x3/4" base + 1/2" knife plate);
upper column slotted over it with 9 dowels; 4 x 7/8" bolts + nuts at plate corners (outside the beams). No cross bracing.
Run: npm i three@0.170 playwright-core; python3 -m http.server 8765 (in this folder);
  node shoot.mjs assembled 3000 3000 ass.png ; node shoot.mjs exploded 2400 3400 exp.png
