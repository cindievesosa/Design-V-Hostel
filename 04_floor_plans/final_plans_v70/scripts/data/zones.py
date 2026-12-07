import pickle,sys
sys.path.insert(0,'/tmp/claude-0/fp')
from sect import cut
from shapely.ops import unary_union
def close(g,r=1.05): return g.buffer(r,join_style=2).buffer(-r,join_style=2).buffer(0)
S={}
def C(z):
    if z not in S: S[z]=unary_union([close(cut(z,'mas'),0.3),close(cut(z,'back'),1.05)])
    return S[z]
R={}
for fl in (0,12,24,36,48):
    c=C(fl+4)
    low=unary_union([C(fl+0.5+k*0.5) for k in range(7)]).difference(c.buffer(0.02))
    bz=list(range(3,fl,3)); beyond=unary_union([C(z) for z in bz]) if bz else c.buffer(0).difference(c)
    beyond=beyond.difference(unary_union([c,low]).buffer(0.02))
    R[fl]=dict(cut=c,low=low,beyond=beyond); print(fl,c.area,low.area,beyond.area)
pickle.dump(R,open('ruin_zones.pkl','wb'))
