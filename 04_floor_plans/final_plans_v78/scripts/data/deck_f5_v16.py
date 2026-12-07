import pickle
from shapely.geometry import box
from shapely.ops import unary_union
D='/mnt/project-files/floor_plans_v1/data/'
w=pickle.load(open(D+'deck_f5_w.pkl','rb')); e=pickle.load(open(D+'deck_f5_e.pkl','rb'))
units=[(795.5,75.3,819.01,87.55),(795.5,-11.45,819.01,0.8),(931.99,75.3,955.5,87.55),(931.99,-11.45,955.5,0.8),
 (795.5,35.55,815.84,45.55),(935.16,60.55,955.5,70.55),(935.16,45.55,955.5,55.55),(935.16,30.55,955.5,40.55),
 (795.5,48.84,807.0,72.26),(944.0,3.84,955.5,27.26),(825.5,57.88,846.5,68.55),(905.5,57.88,926.5,68.55)]
U=unary_union([box(*u) for u in units])
env=box(795.5,-11.45,955.5,87.55)
addW=[box(819.01,75.0,825.4,87.3),    # A (as drawn) porch east of 8B-1
      box(819.01,-11.45,826.2,0.1),   # B (as drawn) porch east of 8B-2
      box(820.8,43.7,825.5,52.7),     # E rectangle east of spine at Tree B
      box(820.5,36.8,829.0,38.7)]     # F join the two elevator bridges
addE=[box(924.1,74.2,931.99,87.55),   # C (as drawn) porch west of 8B-3
      box(925.9,-11.45,931.99,-1.6),  # D (as drawn) porch west of 8B-4
      box(931.9,47.4,935.16,56.2)]    # H landing to P-11
subW=box(809.0,44.6,815.84,52.8)      # G remove west half of Tree B ring
# v12 edits (Cindi 2026-12-01 markup 2): straight edges, square tree landing
addW+=[]; subW2=box(825.5,43.7,830,52.7)          # straighten bulge east of Tree B rectangle
addE+=[box(905.5,52.7,916.2,57.88),             # square off west end of SR-4 bridge, flush with core/SR-4
       box(925.5,36.0,927.9,40.0),              # fill notch between east elevator bridges
       box(924.05,16.95,936.55,29.45)]          # Tree C landing: circle -> square
# v13 (Cindi 2026-12-01 4pm): bridges must land on door openings; widen path above 8B-2
subW3=[box(807,62.4,815.84,67.6)]; addW+=[box(807,59.3,815.84,64.3),          # 6B-3 branch moved onto its door
                                          box(820.8,-0.5,826.2,5.55)]          # wider path above 8B-2
subE3=[box(932.8,62.1,935.16,67.3), box(936.56,24,944,30.6), box(932.8,5.5,944,11.0)]
addE+=[box(932.8,64.7,935.16,69.7),   # P-10 landing on its door
       box(932.8,31.4,935.16,36.4),   # P-12 landing on its door (old branch to its south wall removed)
       box(932.8,11.8,944.0,16.95)]   # 6B-4 branch moved onto its door
# v14 (Cindi 2026-12-01 4:02pm): fill gaps
addW+=[box(825.5,52.7,846.5,57.88)]            # SR-3 bridge squared to SR-3 east end
addE+=[box(925.5,29.0,927.8,32.3),             # notch below east elevators
       box(932.8,29.0,935.16,31.5), box(932.8,29.0,936.55,30.55)]  # notch under P-12 landing
# v15 (Cindi 4:04pm): path below 8B-1 too small -> widen to porch width down to SR-3 branch
addW+=[box(820.8,57.7,825.4,75.3)]
# v16 (Cindi 4:05pm): path below 8B-3 too small -> widen to porch width, down to SR-4
addE+=[box(924.1,68.55,927.8,75.0), box(926.5,57.7,927.8,68.55)]
w2=unary_union([w.difference(unary_union(subW3))]+addW).difference(subW).difference(subW2).difference(U).intersection(env).buffer(0.01).buffer(-0.01)
e2=unary_union([e.difference(unary_union(subE3))]+addE).difference(U).intersection(env).buffer(0.01).buffer(-0.01)
pickle.dump(w2,open(D+'deck_f5_w_v16.pkl','wb')); pickle.dump(e2,open(D+'deck_f5_e_v16.pkl','wb'))
print('W',round(w.area),'->',round(w2.area),w2.geom_type,'E',round(e.area),'->',round(e2.area),e2.geom_type)
