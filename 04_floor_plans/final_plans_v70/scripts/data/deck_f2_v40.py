# F2 bridge v32 (Cindi 2026-12-03 8:22pm ET: "this is the outline of the bridge that i want", black outline on Floor_2_Plan_v31)
# her outline traced, then squared to the real faces: rooms, cores, 210 glass, kitchen/housekeeping walls
import pickle
from shapely.geometry import box
from shapely.ops import unary_union
B=[(814.0,9.55,819.0,68.55),      # west spine: 201 kitchen door -> gym door
   (801.5,61.5,814.0,68.55),      # arm to 204 janitor door, out to the locker/gym south wall
   (819.0,30.55,829.0,44.55),     # landing in front of the west elevators
   (819.0,44.55,825.0,52.55),     # link elevator landing -> main bridge
   (819.0,52.55,925.5,59.0),      # main E-W bridge along the stair-core north faces
   (845.5,40.55,861.5,52.55),     # 205/206 bath branch (full width of the bath block)
   (891.0,45.55,897.0,52.55),     # 207 door branch
   (915.5,44.55,926.0,52.55),     # over the east elevators to the east spine
   (925.5,9.55,935.04,49.55),   # v40: west edge pushed to grid line 7 (x925.5)     # east spine: 209 door, 208 door, 210 door
   (925.5,30.55,926.0,44.55)]     # v33: spine reaches the east elevator doors (closes the 6 in gap)
CUT=[(795.5,-11.45,825.5,9.55),(805.5,68.55,825.5,87.55),(795.5,68.55,805.5,87.55),(795.5,60.55,801.5,68.55),(845.5,30.55,861.5,40.55),
     (890.5,30.55,905.5,45.55),(935.04,9.55,955.5,30.55),(925.5,-11.45,955.5,9.55),(925.5,49.55,955.5,87.55),
     (915.5,30.55,925.5,44.55),(829.0,30.55,835.5,44.55),(905.5,30.55,915.5,52.55),(835.5,30.55,845.5,52.55)]
deck=unary_union([box(*b) for b in B]).difference(unary_union([box(*c) for c in CUT]))
pickle.dump(deck,open('/mnt/project-files/floor_plans_v1/data/deck_f2_v40.pkl','wb'))
print(deck.geom_type, round(deck.area))
