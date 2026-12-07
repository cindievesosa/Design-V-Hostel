# F2 v24: round tree landings -> squares (Cindi rule 2026-12-01), clipped by rooms, cores and ruin walls
import pickle,json,sys
from shapely.geometry import box
from shapely.ops import unary_union
H='/mnt/project-files/floor_plans_v1/'
sys.path.insert(0,H+'data'); from ruin_offset import offset as _ro
C=json.load(open('/mnt/project-files/private_rooms_v1/site_v33/ctx_f5.json'))
rooms=['Guest Kitchen','FITNESS CENTER','LOCKER ROOMS','JANITORS ROOM','PUBLIC BATHROOM 1','GENERAL STORAGE','LAUNDRY ROOM','HOUSEKEEPING','work study lounge']
obs=[]
for m in C['mass']:
    b=m['b']
    if b[2]<=16<b[5] and (m['layer'] in rooms or 'STAIR' in m['layer'] or 'ELEVATOR' in m['layer']):
        obs.append(box(b[0],b[1],b[3],b[4]))
RZ=pickle.load(open(H+'data/ruin_zones.pkl','rb'))[12]
walls=unary_union([_ro(RZ['cut']),_ro(RZ['low'])]).buffer(0.25)
d=pickle.load(open(H+'data/deck_f2.pkl','rb'))
sq=[]
for x,y,r in [(852.774,55.175,0.95),(932.181,32.719,0.95),(812.865,16.177,0.95),(819.7,46.25,1.25),(930.3,23.25,1.25)]:
    R=r+5.0; sq.append(box(x-R,y-R,x+R,y+R))
new=unary_union(sq).difference(unary_union(obs)).difference(walls)
d2=unary_union([d,new]).buffer(0.01).buffer(-0.01)
pickle.dump(d2,open(H+'data/deck_f2_v24.pkl','wb')); print(round(d.area),'->',round(d2.area),d2.geom_type)
