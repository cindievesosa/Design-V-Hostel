# F3 v21: current F3 deck (deck_f3 + ADA stubs) with Tree A round landing -> 12.5 ft square
import pickle
from shapely.geometry import box
from shapely.ops import unary_union
D='/mnt/project-files/floor_plans_v1/data/'
d=unary_union([pickle.load(open(D+'deck_f3.pkl','rb')),box(805.92,-1.45,810.92,3.6),box(805.92,72.5,810.92,77.55)])
R=6.25; x,y=888.3,45.25
U=box(870.25,48.45,880.75,68.55)
add=[box(835.6,52.4,845.5,55.6),   # v22: above west stair core
     box(905.5,52.4,915.3,55.1),   # v22: above east stair core
     box(815.5,36.4,829.2,38.1),   # v22: join the two west elevator bridges
     box(925.3,37.9,935.1,39.6),   # v22: join the two east elevator bridges
     box(815.5,30.55,829.2,44.5),  # v23: west elevator landing = full core length
     box(925.3,30.55,935.1,44.5)]  # v23: east elevator landing = full core length
d2=unary_union([d,box(x-R,y-R,x+R,y+R)]+add).difference(U).buffer(0.01).buffer(-0.01)
pickle.dump(d2,open(D+'deck_f3_v23.pkl','wb')); print(round(d.area),'->',round(d2.area))
