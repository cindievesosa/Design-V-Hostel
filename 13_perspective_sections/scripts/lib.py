# export v8 whole building + v12 site context into render groups (bins) for the three.js viewer
import sys, os, json, collections, numpy as np, rhino3dm as r, shapely
from shapely.geometry import Polygon
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
G = collections.defaultdict(lambda: [[], [], 0]); META = {}
def add(key, V, F, color, op=1.0, edges=0.0):
    if not len(F): return
    g = G[key]; g[0].append(np.asarray(V, np.float32).reshape(-1, 3)); g[1].append(np.asarray(F, np.int64).reshape(-1, 3) + g[2]); g[2] += len(V)
    META[key] = dict(color=color, op=op, edges=edges)
def mm(m):
    V = [[m.Vertices[i].X, m.Vertices[i].Y, m.Vertices[i].Z] for i in range(len(m.Vertices))]; F = []
    for i in range(len(m.Faces)):
        q = m.Faces[i]; F.append([q[0], q[1], q[2]])
        if q[2] != q[3]: F.append([q[0], q[2], q[3]])
    return V, F
def pts(c):
    if hasattr(c, 'PointCount'): return [(c.Point(i).X, c.Point(i).Y, c.Point(i).Z) for i in range(c.PointCount)]
    d = c.Domain; return [(lambda p: (p.X, p.Y, p.Z))(c.PointAt(d.T0 + (d.T1 - d.T0) * k / 32)) for k in range(33)]
def extr(g):
    pl = g.GetProfilePlane(0); o, X, Y = pl.Origin, pl.XAxis, pl.YAxis
    P0 = [pts(g.Profile3d(i, 0)) for i in range(g.ProfileCount)]
    P1 = pts(g.Profile3d(0, 1))[0]; d = np.array(P1) - np.array(P0[0][0])
    O = np.array([o.X, o.Y, o.Z]); Xa = np.array([X.X, X.Y, X.Z]); Ya = np.array([Y.X, Y.Y, Y.Z])
    loc = lambda p: ((np.array(p) - O) @ Xa, (np.array(p) - O) @ Ya)
    rings = [[loc(p) for p in ring] for ring in P0]
    try: poly = Polygon(rings[0], rings[1:]).buffer(0)
    except Exception: return [], []
    to3 = lambda x, y: O + x * Xa + y * Ya
    V = []; F = []
    for p in getattr(poly, 'geoms', [poly]):
        if p.is_empty: continue
        for t in shapely.constrained_delaunay_triangles(p).geoms:
            c = list(t.exterior.coords)[:3]; n = len(V)
            for x, y in c: V.append(to3(x, y))
            for x, y in c: V.append(to3(x, y) + d)
            F += [[n, n + 1, n + 2], [n + 3, n + 5, n + 4]]
        for ring in [p.exterior, *p.interiors]:
            cs = list(ring.coords)
            for (xa, ya), (xb, yb) in zip(cs[:-1], cs[1:]):
                a, b = to3(xa, ya), to3(xb, yb); n = len(V); V += [a, b, b + d, a + d]; F += [[n, n + 1, n + 2], [n, n + 2, n + 3]]
    return V, F
def geom(g):
    t = type(g).__name__
    if t == 'Mesh': return mm(g)
    if t == 'Extrusion':
        m = g.GetMesh(r.MeshType.Any)
        return mm(m) if m else extr(g)
    if t == 'Brep':
        V = []; F = []
        for fc in g.Faces:
            m = fc.GetMesh(r.MeshType.Any)
            if m: v, f = mm(m); F += [[a + len(V), b + len(V), c + len(V)] for a, b, c in f]; V += v
        if not F:   # no cached mesh: planar faces via their outer loop
            for fc in g.Faces:
                try:
                    c = fc.OuterLoop.To3dCurve() if hasattr(fc, 'OuterLoop') else None
                except Exception: c = None
        return V, F
    return [], []
def col(m, o):
    a = o.Attributes; L = m.Layers[a.LayerIndex]
    c = a.ObjectColor if str(a.ColorSource).endswith('ColorFromObject') else L.Color
    return '#%02x%02x%02x' % (c[0], c[1], c[2])
