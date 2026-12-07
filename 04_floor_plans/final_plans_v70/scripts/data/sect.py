import pickle, numpy as np, sys
from shapely.geometry import LineString, Polygon, MultiPoint, box
from shapely.ops import unary_union, polygonize
M=pickle.load(open('/tmp/claude-0/fp/mason_mesh.pkl','rb'))
NB=pickle.load(open('/tmp/claude-0/fp/mason_nomesh.pkl','rb'))   # objects without cached meshes: bounding boxes
def tri_slice(V,F,z):
    F=np.asarray(F)
    if F.shape[1]==4:
        q=F[:,3]!=F[:,2]
        F=np.vstack([F[:,[0,1,2]],F[q][:,[0,2,3]]])
    P=V[F]; d=P[:,:,2]-z
    segs=[]
    for k in range(3):
        a=P[:,k]; b=P[:,(k+1)%3]; da=d[:,k]; db=d[:,(k+1)%3]
        m=(da*db<0)
        t=da[m]/(da[m]-db[m]); pt=a[m][:,:2]+(b[m][:,:2]-a[m][:,:2])*t[:,None]
        segs.append((np.nonzero(m)[0],pt))
    idx=np.concatenate([s[0] for s in segs]); pts=np.concatenate([s[1] for s in segs])
    o=np.argsort(idx,kind='stable'); idx=idx[o]; pts=pts[o]
    out=[]
    u,st,cn=np.unique(idx,return_index=True,return_counts=True)
    for s,c in zip(st,cn):
        if c==2: out.append((tuple(pts[s]),tuple(pts[s+1])))
    return out
def cut(z,kind=None):
    polys=[]
    for V,F,p in M:
        if len(V)==0 or not (V[:,2].min()<z<V[:,2].max()): continue
        if kind=='back' and 'backing' not in p: continue
        if kind=='mas' and 'backing' in p: continue
        sg=tri_slice(V,F,z)
        if not sg: continue
        P=list(polygonize([LineString(s) for s in sg if s[0]!=s[1]]))
        if P: g=unary_union(P)
        else: g=MultiPoint([q for s in sg for q in s]).convex_hull
        if g.area>0.002: polys.append(g.buffer(0.02))
    for b,p in NB:
        if not (b[2]<z<b[5]): continue
        if kind=='back' and 'backing' not in p: continue
        if kind=='mas' and 'backing' in p: continue
        if (b[3]-b[0])*(b[4]-b[1])<300: polys.append(box(b[0],b[1],b[3],b[4]).buffer(0.02))
    return unary_union(polys).buffer(-0.02)
def below(z):
    # footprint of masonry lower than the cut (top view outline)
    polys=[]
    for V,F,p in M:
        if len(V)==0 or V[:,2].min()>=z: continue
        x0,y0=V[:,:2].min(0); x1,y1=V[:,:2].max(0)
        if (x1-x0)*(y1-y0)<300: polys.append(MultiPoint(V[V[:,2]<z][:,:2]).convex_hull.buffer(0.02))
    return unary_union(polys).buffer(-0.02)
if __name__=='__main__':
    R={}
    for z in (28,40,52):
        R[z]=(cut(z),below(z)); print(z,R[z][0].area,R[z][1].area)
    pickle.dump(R,open('/tmp/claude-0/fp/ruin_cuts.pkl','wb'))
