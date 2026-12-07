# F4 v17: round tree landings -> squares (Cindi rule 2026-12-01)
import pickle,re
from shapely.geometry import box
from shapely.ops import unary_union
D='/mnt/project-files/floor_plans_v1/data/'
src=open('/mnt/project-files/floor_plans_v1/floor_plan_v16.py').read()
U=unary_union([box(*u) for u in eval(re.search(r" 'F4':dict\(.*?units=(\{.*?\}),\s*\n\s*types",src,re.S).group(1)).values()])
d=pickle.load(open(D+'deck_f4.pkl','rb'))
R=6.25
sq=[box(x-R,y-R,x+R,y+R) for x,y in [(819.7,46.25),(888.3,45.25),(930.3,23.25)]]
add=[box(835.6,52.4,846.3,59.3),      # above west stair core
     box(845.5,41.05,905.5,48.455),   # straight central E-W bridge between cores
     box(898.75,52.4,927.8,58.6),     # straight bridge 4B-5 -> east spine
     box(898.75,48.455,905.5,52.4),   # link between the two
     box(932.0,55.7,939.5,61.883),    # below P-3
     box(821.5,35.5,829.2,41.3),      # beside west elevators
     box(925.3,35.8,929.1,40.6),      # beside east elevators
     box(931.9,14.05,940.5,21.1)]     # between P-4 and 4B-7
add+=[box(823.0,52.4,825.95,61.0),    # v19: widen west route north of Tree B square
      box(811.0,30.55,818.0,41.0),     # v19: fill between west spine and SR-1/elevator bridge
      box(925.3,40.6,927.8,53.0),      # v19: widen east spine beside east core
      box(925.3,28.9,927.8,33.0),       # v19: notch below east elevators
      box(811.0,41.0,813.45,53.0),      # v19: close slot left between spine and Tree B square
      box(936.0,21.0,940.5,26.5)]      # v20: fill notch between P-4 fill and 4B-7 branch
sub=unary_union([box(845.4,36.3,865.45,41.05),box(885.55,36.0,905.5,41.05)])  # blue strip + tree-square jog below bar
d2=unary_union([d]+sq+add).difference(sub).difference(U).intersection(box(795.5,-11.45,955.5,87.55)).buffer(0.01).buffer(-0.01)
pickle.dump(d2,open(D+'deck_f4_v20.pkl','wb')); print(round(d.area),'->',round(d2.area),d2.geom_type)
