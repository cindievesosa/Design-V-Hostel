# v38/v39: write the cleaned whole-building model (Cindi 7 Dec: "all the geometry clean in both the section and the 3d model")
# = v9 with the cleaned timber frame, footings, platforms, units, roofs, rooms and cores swapped in; everything else copied as is.
import sys, pickle, numpy as np, manifold3d as m3, rhino3dm as r
OUT = sys.argv[1]
src = r.File3dm.Read('/tmp/v9.3dm'); C = pickle.load(open('clean.pkl', 'rb'))
dst = r.File3dm(); dst.Settings.ModelUnitSystem = src.Settings.ModelUnitSystem
LAY = {}
def layer(path, color=None):
    if path in LAY: return LAY[path]
    parts = path.split('::'); parent = None
    for i in range(len(parts)):
        p = '::'.join(parts[:i + 1])
        if p not in LAY:
            l = r.Layer(); l.Name = parts[i]
            old = next((x for x in src.Layers if x.FullPath == p), None)
            l.Color = old.Color if old is not None else (color or (128, 128, 128, 255))
            if parent is not None: l.ParentLayerId = dst.Layers.FindIndex(LAY[parent]).Id
            LAY[p] = dst.Layers.Add(l)
        parent = p
    return LAY[path]
REPL = lambda L, g: (L[:2] in ('02', '03', '04', '05', '07') or (L.startswith('06') and 'books' not in L and 'furniture' not in L)
                     or (L.startswith('08') and L.endswith('shell')))   # v39: lobby roof joists + slab now come cleaned from clean.pkl too
n_copy = 0
for o in src.Objects:   # untouched layers (masonry, trees, furniture, cafe) copied; unit furniture rides up 8 in with its unit
    L = src.Layers[o.Attributes.LayerIndex].FullPath; g = o.Geometry
    bb = g.GetBoundingBox(); tall = bb.Max.Z - bb.Min.Z > 0.9
    if REPL(L, tall and 'Timber Roof' in L): continue
    g = g.Duplicate()
    if L[:2] in ('07', '08', '12'): g.Translate(r.Vector3d(0, 0, 0.667))
    a = o.Attributes; a.LayerIndex = layer(L); dst.Objects.Add(g, a); n_copy += 1
hexc = lambda h: (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
n_new = 0; n_box = 0
for o in C:
    L = o['layer']
    if not REPL(L, False) and not L[:2] in ('12', '13', '14') and 'Elevator' not in L: continue
    if L.startswith('13'): L = '13 CURTAIN WALL (stair core glazing, full height east face)::' + L.split('::')[-1]
    if L.startswith('14'): L = '14 FOUNDATIONS (concrete piers + footings, v38)::' + L.split('::')[-1]
    a = r.ObjectAttributes(); a.LayerIndex = layer(L, hexc(o['col'])); a.ObjectColor = hexc(o['col']); a.ColorSource = r.ObjectColorSource.ColorFromObject
    pieces = [(o['V'], o['F'])]
    if o['solid']:
        M = m3.Manifold(m3.Mesh(vert_properties=o['V'].astype(np.float32), tri_verts=o['F'].astype(np.uint32)))
        pieces = []
        for q in M.decompose():
            mm = q.to_mesh(); pieces.append((np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts)))
    for V, F in pieces:
        lo = V.min(0); hi = V.max(0)
        if len(V) == 8 and np.all(np.isclose(V, lo, atol=1e-4) | np.isclose(V, hi, atol=1e-4)):
            b = r.Brep.CreateFromBoundingBox(r.BoundingBox(r.Point3d(*map(float, lo)), r.Point3d(*map(float, hi)))); dst.Objects.AddBrep(b, a); n_box += 1
        else:
            m = r.Mesh()
            for v in V: m.Vertices.Add(float(v[0]), float(v[1]), float(v[2]))
            for f in F: m.Faces.AddFace(int(f[0]), int(f[1]), int(f[2]))
            m.Normals.ComputeNormals(); m.Compact(); dst.Objects.AddMesh(m, a)
        n_new += 1
dst.Write(OUT, 7); print('copied', n_copy, 'cleaned pieces', n_new, '(boxes as Breps:', n_box, ')')
