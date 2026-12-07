# objects whose meshes were not cached in the .3dm: keep their bounding boxes
import rhino3dm as r, pickle, collections
m=r.File3dm.Read('/mnt/project-files/Design V Site Model_pines_2.1_v12.3dm')
L={l.Index:l for l in m.Layers}; byid={l.Id:l for l in m.Layers}
def path(i):
    l=L[i]; n=[]
    while l: n.append(l.Name); l=byid.get(l.ParentLayerId)
    return '::'.join(reversed(n))
out=[]; c=collections.Counter()
for o in m.Objects:
    p=path(o.Attributes.LayerIndex)
    if not p.startswith('MASONRY'): continue
    g=o.Geometry; ok=False
    if isinstance(g,r.Mesh): ok=True
    elif isinstance(g,r.Extrusion): ok=g.GetMesh(r.MeshType.Any) is not None
    elif isinstance(g,r.Brep): ok=any(f.GetMesh(r.MeshType.Any) for f in g.Faces)
    if not ok:
        b=g.GetBoundingBox(); out.append(((b.Min.X,b.Min.Y,b.Min.Z,b.Max.X,b.Max.Y,b.Max.Z),p)); c[p]+=1
print(c); pickle.dump(out,open('mason_nomesh.pkl','wb'))
