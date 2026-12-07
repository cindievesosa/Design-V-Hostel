# F3 v21: current F3 deck (deck_f3 + ADA stubs) with Tree A round landing -> 12.5 ft square
import pickle
from shapely.geometry import box
from shapely.ops import unary_union
D='/mnt/project-files/floor_plans_v1/data/'
d=unary_union([pickle.load(open(D+'deck_f3.pkl','rb')),box(805.92,-1.45,810.92,3.6),box(805.92,72.5,810.92,77.55)])
R=6.25; x,y=888.3,45.25
U=box(870.25,48.45,880.75,68.55)
d2=unary_union([d,box(x-R,y-R,x+R,y+R)]).difference(U).buffer(0.01).buffer(-0.01)
pickle.dump(d2,open(D+'deck_f3_v21.pkl','wb')); print(round(d.area),'->',round(d2.area))
