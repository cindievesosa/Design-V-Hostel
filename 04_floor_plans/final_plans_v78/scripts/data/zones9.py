import pickle,numpy as np,sys
sys.path.insert(0,'/mnt/project-files/floor_plans_v1/data')
from shapely.geometry import LineString
from shapely.ops import unary_union, polygonize
D='/tmp/claude-0/-home-user/db1ae335-6ea7-51c3-962a-155d7d1fc723/scratchpad/rr/scene9/'
V=np.fromfile(D+'B01_ruin_v.bin',dtype=np.float32).reshape(-1,3).astype(float); F=np.fromfile(D+'B01_ruin_f.bin',dtype=np.uint32).reshape(-1,3)
V[:,0]+=877
P=V[F]
def cut(z):
    zz=z+1e-4; d=P[:,:,2]-zz; m=(d.min(1)<0)&(d.max(1)>0); Q=P[m]; dq=d[m]
    segs=[]
    for i in range(len(Q)):
        pts=[]
        for k in range(3):
            a,b=Q[i,k],Q[i,(k+1)%3]; da,db=dq[i,k],dq[i,(k+1)%3]
            if da*db<0: t=da/(da-db); pts.append(tuple(a[:2]+(b[:2]-a[:2])*t))
        if len(pts)==2 and pts[0]!=pts[1]: segs.append(LineString(pts))
    g=unary_union(list(polygonize(unary_union(segs))))
    return g.buffer(0.05,join_style=2).buffer(-0.05,join_style=2).buffer(0)
S={}
def C(z):
    if z not in S: S[z]=cut(z)
    return S[z]
R={}
for fl in (0,12,24,36,48):
    c=C(fl+4)
    low=unary_union([C(fl+0.5+k*0.5) for k in range(7)]).difference(c.buffer(0.02))
    bz=list(range(3,fl,3)); beyond=unary_union([C(z) for z in bz]) if bz else c.difference(c)
    beyond=beyond.difference(unary_union([c,low]).buffer(0.02))
    R[fl]=dict(cut=c,low=low,beyond=beyond); print(fl,round(c.area),round(low.area),round(beyond.area),flush=True)
pickle.dump(R,open(sys.argv[1],'wb'))
