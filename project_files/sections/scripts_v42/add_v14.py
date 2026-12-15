# v14 = Hostel_Whole_Building_v13_clean.3dm + 25%-thinner piers/footings + door lever handles (from clean.pkl, v42)
import pickle, sys, numpy as np, rhino3dm as r, manifold3d as m3
src, dst = sys.argv[1], sys.argv[2]
f = r.File3dm.Read(src); C = pickle.load(open('clean.pkl', 'rb'))
LP = {l.Index: l.FullPath for l in f.Layers}
def addmesh(o, li):
    n = 0
    for q in m3.Manifold(m3.Mesh(vert_properties=o['V'].astype(np.float32), tri_verts=o['F'].astype(np.uint32))).decompose():
        mm = q.to_mesh(); V = np.asarray(mm.vert_properties)[:, :3]; F = np.asarray(mm.tri_verts); a = r.ObjectAttributes(); a.LayerIndex = li
        m = r.Mesh()
        for v in V: m.Vertices.Add(*map(float, v))
        for t in F: m.Faces.AddFace(*map(int, t))
        m.Normals.ComputeNormals(); m.Compact(); f.Objects.AddMesh(m, a); n += 1
    return n
# 1. foundations: drop the old pieces, add the thinner ones on the same layers
old = [o.Attributes.Id for o in f.Objects if LP[o.Attributes.LayerIndex].startswith('14 FOUNDATIONS')]
for i in old: f.Objects.Delete(i)
lidx = {l.FullPath.split('::')[-1]: l.Index for l in f.Layers if l.FullPath.startswith('14 FOUNDATIONS') and '::' in l.FullPath}
nf = sum(addmesh(o, lidx[o['layer'].split('::')[-1]]) for o in C if o['layer'].startswith('14'))
# 2. door handles
P = r.Layer(); P.Name = '15 DOOR HANDLES (lever sets, v42)'; P.Color = (64, 70, 79, 255); pi = f.Layers.Add(P)
L = r.Layer(); L.Name = 'lever handles'; L.ParentLayerId = f.Layers[pi].Id; L.Color = (64, 70, 79, 255); li = f.Layers.Add(L)
nh = sum(addmesh(o, li) for o in C if o['layer'].startswith('15'))
print('removed', len(old), 'foundation pieces; added', nf, 'foundation pieces,', nh, 'handle pieces')
f.Write(dst, 7)
