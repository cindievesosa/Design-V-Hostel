Long Section A v41 (7 Dec 2026) = scripts_v39/v40 plus:
- trees_parse.py Elevation-Trees_1-8in.ai trees/trees_v1.pkl  -> Cindi's 1/8" trees as paths (feet, trunk base at 0,0). Run before vec.py.
- vec.py: trees at the model's 09 TREES trunk positions (v9.pkl), flat to the section, sized to the model tree height, depth-clipped
  (only trees beyond the cut, hidden by anything in front). Species picked by height/width from: Large deciduous, Pine (forest-grown),
  Pine, Birch, Bare deciduous, Chestnut, Small maple, Fir/spruce (palm, olive, apricot, cypress left out). White fill 55%, light grey lines.
- vec.py: stone grain on the masonry fills (cool grey aggregate of mixed sizes + flecks, layer Existing masonry/Grain).
- clean.py: stair railings (well-side guard 3'-0" with 2 mid rails + posts ~4 ft, wall handrail 2'-10") on all 16 flights.
- Model v13 = v12 (stair glass Frost Blue, from the stair core thread) + layer 03 CORES::Stair railings (steel), built by add_railings_v13.py.
