import rhino3dm as r, pickle, numpy as np, collections
m=r.File3dm.Read('/mnt/project-files/Design V Site Model_pines_2.1_v12.3dm')
L={l.Index:l for l in m.Layers}; byid={l.Id:l for l in m.Layers}
def path(i):
    l=L[i]; n=[]
    while l: n.append(l.Name); l=byid.get(l.ParentLayerId)
    return '::'.join(reversed(n))
T=[]
for o in m.Objects:
    p=path(o.Attributes.LayerIndex)
    if not p.startswith('PINE'): continue
    g=o.Geometry
    if not isinstance(g,r.Mesh): continue
    b=g.GetBoundingBox()
    if b.Max.X<760 or b.Min.X>990 or b.Max.Y<-45 or b.Min.Y>120: continue
    V=np.array([[q.X-877,q.Y,q.Z] for q in g.Vertices],np.float32)
    F=[]
    for i in range(len(g.Faces)):
        q=g.Faces[i]; F.append([q[0],q[1],q[2]])
        if q[2]!=q[3]: F.append([q[0],q[2],q[3]])
    T.append(dict(name=o.Attributes.Name or '',layer=p,V=V,F=np.array(F,np.int32),gid=list(o.Attributes.GetGroupList() or [])))
pickle.dump(T,open('trees12.pkl','wb')); print(len(T), collections.Counter(t['layer'] for t in T))
