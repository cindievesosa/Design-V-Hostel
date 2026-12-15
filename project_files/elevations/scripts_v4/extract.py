# elevations v1: Hostel_Whole_Building_v14_clean.3dm -> list of meshes (layer, colour, V, F) in model feet
import sys, pickle, numpy as np, rhino3dm as r
from shapely.geometry import Polygon
from shapely.ops import triangulate
SRC, OUT = sys.argv[1], sys.argv[2]
SITE = len(sys.argv) > 3 and sys.argv[3] == 'site'   # v2: context from the site model (plan coords -> x - 877)
CTX = ('site buildings', 'Buildings::Buildings', 'PINE TREES (render style)::Southpoint', 'PINE TREES (render style)::Manhattan', 'PINE TREES (render style)::Four Freedoms')
m = r.File3dm.Read(SRC); LAY = {l.Index: l for l in m.Layers}
def mesh_arr(ms):
    ms.Faces.ConvertQuadsToTriangles() if hasattr(ms.Faces, 'ConvertQuadsToTriangles') else None
    V = np.array([[p.X, p.Y, p.Z] for p in ms.Vertices], float); F = []
    for i in range(len(ms.Faces)):
        f = ms.Faces[i]; F.append(f[:3]);
        if len(f) == 4 and f[2] != f[3]: F.append((f[0], f[2], f[3]))
    return V, np.array(F, int).reshape(-1, 3)
def samp(c, n=24):
    if c is None: return None
    d = c.Domain; pl = c.TryGetPolyline() if hasattr(c, 'TryGetPolyline') else None
    if c.IsLinear() if hasattr(c, 'IsLinear') else False: ts = [d.T0, d.T1]
    else: ts = np.linspace(d.T0, d.T1, n)
    return np.array([[c.PointAt(t).X, c.PointAt(t).Y, c.PointAt(t).Z] for t in ts])
def face_tris(br, fi):
    face = br.Faces[fi]
    loops = []
    for lp in face.Loops:
        pts = []
        for ti in range(lp.TrimCount):
            tr = lp.Trims[ti]
            if tr.EdgeIndex < 0: continue
            q = samp(br.Edges[tr.EdgeIndex])
            if tr.IsReversed: q = q[::-1]
            pts.append(q[:-1])
        if pts: loops.append((lp.LoopType, np.vstack(pts)))
    if not loops: return None
    P = np.vstack([p for _, p in loops]); c0 = P.mean(0); Q = P - c0
    u, s, vt = np.linalg.svd(Q, full_matrices=False)
    if s[-1] / max(s[0], 1e-9) > 1e-3:   # non-planar: sample the surface grid
        srf = face.UnderlyingSurface() if hasattr(face, 'UnderlyingSurface') else face
        du, dv = srf.Domain(0), srf.Domain(1); n = 16
        us = np.linspace(du.T0, du.T1, n); vs = np.linspace(dv.T0, dv.T1, n)
        V = np.array([[srf.PointAt(a, b).X, srf.PointAt(a, b).Y, srf.PointAt(a, b).Z] for a in us for b in vs])
        F = []
        for i in range(n - 1):
            for j in range(n - 1):
                a = i * n + j; F += [(a, a + n, a + n + 1), (a, a + n + 1, a + 1)]
        return V, np.array(F)
    e1, e2 = vt[0], vt[1]
    outer = [p for t, p in loops if str(t).endswith('Outer')] or [loops[0][1]]
    inner = [p for t, p in loops if str(t).endswith('Inner')]
    pg = Polygon([((q - c0) @ e1, (q - c0) @ e2) for q in outer[0]], [[((q - c0) @ e1, (q - c0) @ e2) for q in h] for h in inner]).buffer(0)
    V = []; F = []
    for t in triangulate(pg):
        if not t.representative_point().within(pg) or t.area < 1e-9: continue
        if t.intersection(pg).area < 0.5 * t.area: continue
        for (x, y) in list(t.exterior.coords)[:3]: V.append(c0 + x * e1 + y * e2)
        F.append((len(V) - 3, len(V) - 2, len(V) - 1))
    if not F: return None
    return np.array(V), np.array(F)
out = []; nb = 0
for o in m.Objects:
    g = o.Geometry; L = LAY[o.Attributes.LayerIndex]; path = L.FullPath
    if SITE:
        if not path.startswith(CTX) or not L.Visible: continue
        bb = g.GetBoundingBox()
        if bb.Min.X > 5000 or bb.Max.X < -3000: continue
    elif path.startswith('15') or 'Timber Roof joists' in path: continue
    a = o.Attributes
    col = a.ObjectColor if a.ColorSource == r.ObjectColorSource.ColorFromObject else L.Color
    hexc = '#%02x%02x%02x' % tuple(col[:3])
    parts = []
    t = type(g).__name__
    if t not in ('Mesh', 'Extrusion', 'Brep'): continue
    if t == 'Mesh': parts.append(mesh_arr(g))
    elif t == 'Extrusion':
        ms = g.GetMesh(r.MeshType.Any)
        if ms is not None: parts.append(mesh_arr(ms))
        else: g = g.ToBrep(False); t = 'Brep'
    if t == 'Brep':
        for fi in range(len(g.Faces)):
            ms = g.Faces[fi].GetMesh(r.MeshType.Any)
            if ms is not None: parts.append(mesh_arr(ms)); continue
            try:
                res = face_tris(g, fi)
            except Exception as e:
                res = None
            if res is not None: parts.append(res); nb += 1
    parts = [p for p in parts if len(p[1])]
    if not parts: continue
    V = []; F = []; off = 0
    for v, f in parts: V.append(v); F.append(f + off); off += len(v)
    VV = np.vstack(V)
    if SITE: VV[:, 0] -= 877.0
    out.append(dict(layer=path, col=hexc, V=VV.astype(np.float32), F=np.vstack(F).astype(np.int32)))
print('objects', len(out), 'self-meshed faces', nb, 'tris', sum(len(o['F']) for o in out))
pickle.dump(out, open(OUT, 'wb'))
