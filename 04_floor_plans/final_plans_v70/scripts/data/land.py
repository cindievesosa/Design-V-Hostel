import rhino3dm as r, pickle, numpy as np, collections
from shapely.geometry import Polygon
from shapely.ops import unary_union
m=r.File3dm.Read('/mnt/project-files/Design V Site Model_pines_2.1_v12.3dm')
L={l.Index:l for l in m.Layers}; byid={l.Id:l for l in m.Layers}
def path(i):
    l=L[i]; n=[]
    while l: n.append(l.Name); l=byid.get(l.ParentLayerId)
    return '::'.join(reversed(n))
def meshes(g):
    if isinstance(g,r.Mesh): return [g]
    if isinstance(g,r.Extrusion): mm=g.GetMesh(r.MeshType.Any); return [mm] if mm else []
    if isinstance(g,r.Brep): return [f.GetMesh(r.MeshType.Any) for f in g.Faces if f.GetMesh(r.MeshType.Any)]
    return []
out=collections.defaultdict(list)
for o in m.Objects:
    p=path(o.Attributes.LayerIndex)
    if '07 LANDSCAPE' not in p and 'removed for courtyard doors' not in p: continue
    tris=[]; zs=[]
    for mm in meshes(o.Geometry):
        V=np.array([[q.X,q.Y,q.Z] for q in mm.Vertices]); zs+=list(V[:,2])
        for j in range(len(mm.Faces)):
            f=mm.Faces[j]; idx=[f[0],f[1],f[2]]+([f[3]] if f[3]!=f[2] else [])
            P=Polygon(V[idx][:,:2])
            if P.is_valid and P.area>1e-4: tris.append(P)
    if not tris: continue
    g=unary_union(tris).buffer(0.01).buffer(-0.01)
    out[p.split('::',1)[1]].append((o.Attributes.Name or '',g,min(zs),max(zs)))
for k,v in out.items():
    b=unary_union([x[1] for x in v]).bounds; print(k,len(v),[round(q,1) for q in b])
pickle.dump(dict(out),open('land.pkl','wb'))
