import rhino3dm as r, pickle, numpy as np, collections
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
m=r.File3dm.Read('/mnt/project-files/Design V Site Model_pines_2.1_v12.3dm')
L={l.Index:l for l in m.Layers}; byid={l.Id:l for l in m.Layers}
def path(i):
    l=L[i]; n=[]
    while l: n.append(l.Name); l=byid.get(l.ParentLayerId)
    return '::'.join(reversed(n))
def foot(g):
    ms=[]
    if isinstance(g,r.Mesh): ms=[g]
    elif isinstance(g,r.Extrusion):
        mm=g.GetMesh(r.MeshType.Any); ms=[mm] if mm else []
    elif isinstance(g,r.Brep): ms=[f.GetMesh(r.MeshType.Any) for f in g.Faces if f.GetMesh(r.MeshType.Any)]
    tris=[]; zs=[]
    for mm in ms:
        V=np.array([[q.X,q.Y,q.Z] for q in mm.Vertices]); zs+=list(V[:,2])
        for j in range(len(mm.Faces)):
            f=mm.Faces[j]; idx=[f[0],f[1],f[2]]+([f[3]] if f[3]!=f[2] else [])
            P=Polygon(V[idx][:,:2])
            if P.is_valid and P.area>1e-4: tris.append(P)
    if tris: return unary_union(tris).buffer(0.005).buffer(-0.005),min(zs),max(zs)
    b=g.GetBoundingBox(); return box(b.Min.X,b.Min.Y,b.Max.X,b.Max.Y),b.Min.Z,b.Max.Z
out=collections.defaultdict(list)
for o in m.Objects:
    p=path(o.Attributes.LayerIndex)
    if not ('05 INTERIORS::F1' in p or '05 INTERIORS::F2' in p or p.startswith('F1 LOBBY') or '06 CORES' in p or '04 WALLS::F' in p): continue
    try: g,z0,z1=foot(o.Geometry)
    except Exception as e: continue
    out[p.split('::',1)[-1]].append((o.Attributes.Name or '',g,z0,z1))
for k,v in out.items():
    b=unary_union([x[1] for x in v]).bounds; print(k,len(v),[round(q,1) for q in b],round(min(x[2] for x in v),1),round(max(x[3] for x in v),1))
pickle.dump(dict(out),open('interiors.pkl','wb'))
