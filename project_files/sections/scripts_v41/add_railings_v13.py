# v13 = Hostel_Whole_Building_v12_clean.3dm + the stair railings from clean.pkl (layer 03 CORES::Stair railings (steel))
import pickle, numpy as np, rhino3dm as r, manifold3d as m3
f = r.File3dm.Read('Hostel_Whole_Building_v12_clean.3dm')
C = [o for o in pickle.load(open('clean.pkl', 'rb')) if 'Stair railings' in o['layer']]
parent = next(l for l in f.Layers if l.FullPath == '03 CORES (concrete stairs + elevators)')
L = r.Layer(); L.Name = 'Stair railings (steel)'; L.ParentLayerId = parent.Id; L.Color = (110, 118, 127, 255); li = f.Layers.Add(L)
for o in C:
    for q in m3.Manifold(m3.Mesh(vert_properties=o['V'].astype(np.float32), tri_verts=o['F'].astype(np.uint32))).decompose():
        mm = q.to_mesh(); V = np.asarray(mm.vert_properties)[:, :3]; F = np.asarray(mm.tri_verts); a = r.ObjectAttributes(); a.LayerIndex = li
        m = r.Mesh()
        for v in V: m.Vertices.Add(*map(float, v))
        for t in F: m.Faces.AddFace(*map(int, t))
        m.Normals.ComputeNormals(); m.Compact(); f.Objects.AddMesh(m, a)
f.Write('Hostel_Whole_Building_v13_clean.3dm', 7)
