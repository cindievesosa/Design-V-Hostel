import rhino3dm as r, pickle, numpy as np, collections
m=r.File3dm.Read('/mnt/project-files/Design V Site Model_pines_2.1_v12.3dm')
L={l.Index:l for l in m.Layers}; byid={l.Id:l for l in m.Layers}
def path(i):
    l=L[i]; n=[]; vis=True
    while l: n.append(l.Name); vis&=l.Visible; l=byid.get(l.ParentLayerId)
    return '::'.join(reversed(n)),vis
T=[]; c=collections.Counter()
for o in m.Objects:
    p,v=path(o.Attributes.LayerIndex)
    if not p.startswith('PINE') or not v: continue
    g=o.Geometry
    if not isinstance(g,r.Mesh): continue
    b=g.GetBoundingBox()
    if b.Max.X<775 or b.Min.X>975 or b.Max.Y<-35 or b.Min.Y>110: continue
    V=np.array([[q.X,q.Y,q.Z] for q in g.Vertices]); T.append((o.Attributes.Name or '',p,V)); c[p]+=1
print(c); pickle.dump(T,open('trees.pkl','wb'))
