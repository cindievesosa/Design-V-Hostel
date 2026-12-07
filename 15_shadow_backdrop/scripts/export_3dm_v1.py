"""Step 1 of the shadow-backdrop render: Rhino .3dm -> JSON geometry for Blender.

Run with plain Python + rhino3dm (pip install rhino3dm):
    python export_3dm_v1.py Hostel_Whole_Building_v14_clean.3dm scene_F5.json --zcut 52.5

Blender cannot read .3dm and rhino3dm cannot mesh NURBS, so:
  * objects with a cached render mesh (Mesh, or Brep/Extrusion saved with meshes) -> that mesh
  * Breps without one (all of them have planar faces here) -> each face's trim loops as
    3D polylines; Blender triangulates them (holes included) with triangle_fill
  * Extrusions without one -> ToBrep(), then the same as above
Objects entirely above --zcut, hidden objects/layers, and objects too far outside the frame
to cast a shadow into it are dropped. Units: feet (model units), written as-is.
"""
import argparse, json, math, sys
import rhino3dm as r

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--zcut", type=float, default=52.5)
ap.add_argument("--frame", type=float, nargs=4, default=[-94, 89, -25, 100])  # xmin xmax ymin ymax
ap.add_argument("--margin", type=float, default=80.0)  # shadow reach: 52.5 / tan(40) ~ 63 ft
a = ap.parse_args()

m = r.File3dm.Read(a.src)
layers = {l.Index: l for l in m.Layers}

def layer_visible(idx):
    # a layer is visible only if it and all its parents are
    l = layers.get(idx)
    while l is not None:
        if not l.Visible: return False
        pid = l.ParentLayerId
        l = next((x for x in m.Layers if x.Id == pid), None) if str(pid) != "00000000-0000-0000-0000-000000000000" else None
    return True

vis_cache = {}
def P(p): return [round(p.X, 5), round(p.Y, 5), round(p.Z, 5)]

def mesh_data(mesh):
    v = [P(mesh.Vertices[i]) for i in range(len(mesh.Vertices))]
    f = []
    for i in range(mesh.Faces.Count):
        q = mesh.Faces[i]
        f.append(list(q[:3]) if q[2] == q[3] else list(q))
    return v, f

def edge_points(edge, rev):
    d = edge.Domain
    if edge.IsLinear():
        n = 1
    else:
        n = 24
    pts = [edge.PointAt(d.T0 + (d.T1 - d.T0) * k / n) for k in range(n + 1)]
    if rev: pts.reverse()
    return [P(p) for p in pts]

def brep_faces(brep):
    """returns (meshes, loopfaces). meshes: cached per-face meshes; loopfaces: list of list-of-loops"""
    meshes, loopfaces, curved = [], [], 0
    for fi in range(len(brep.Faces)):
        face = brep.Faces[fi]
        mh = face.GetMesh(r.MeshType.Any)
        if mh is not None and mh.Faces.Count:
            meshes.append(mesh_data(mh)); continue
        if not face.IsPlanar():
            curved += 1
            # untrimmed UV grid of the surface (fallback; not expected in this model)
            srf = face.UnderlyingSurface(); du, dv = srf.Domain(0), srf.Domain(1); n = 16
            v = [P(srf.PointAt(du.T0 + (du.T1-du.T0)*i/n, dv.T0 + (dv.T1-dv.T0)*j/n)) for i in range(n+1) for j in range(n+1)]
            f = [[i*(n+1)+j, (i+1)*(n+1)+j, (i+1)*(n+1)+j+1, i*(n+1)+j+1] for i in range(n) for j in range(n)]
            meshes.append((v, f)); continue
        loops = []
        for loop in face.Loops:
            pts = []
            for t in loop.Trims:
                if t.EdgeIndex < 0: continue
                seg = edge_points(brep.Edges[t.EdgeIndex], t.IsReversed)
                pts.extend(seg[:-1])  # drop shared end point
            if len(pts) >= 3: loops.append(pts)
        if loops: loopfaces.append(loops)
    return meshes, loopfaces, curved

fx0, fx1, fy0, fy1 = a.frame; M = a.margin
out, stats = [], {"kept": 0, "above": 0, "outside": 0, "hidden": 0, "cached": 0, "loops": 0, "curved_faces": 0}
for o in m.Objects:
    g, at = o.Geometry, o.Attributes
    if not at.Visible or not vis_cache.setdefault(at.LayerIndex, layer_visible(at.LayerIndex)):
        stats["hidden"] += 1; continue
    if not isinstance(g, (r.Mesh, r.Brep, r.Extrusion)): continue
    bb = g.GetBoundingBox()
    if bb.Min.Z >= a.zcut: stats["above"] += 1; continue
    if bb.Max.X < fx0 - M or bb.Min.X > fx1 + M or bb.Max.Y < fy0 - M or bb.Min.Y > fy1 + M:
        stats["outside"] += 1; continue
    rec = {"name": str(at.Name or ""), "layer": layers[at.LayerIndex].FullPath, "meshes": [], "loops": []}
    if isinstance(g, r.Mesh):
        rec["meshes"].append(mesh_data(g)); stats["cached"] += 1
    else:
        mh = g.GetMesh(r.MeshType.Any) if isinstance(g, r.Extrusion) else None
        if mh is not None and mh.Faces.Count:
            rec["meshes"].append(mesh_data(mh)); stats["cached"] += 1
        else:
            brep = g.ToBrep(True) if isinstance(g, r.Extrusion) else g
            ms, lf, cv = brep_faces(brep)
            rec["meshes"] += ms; rec["loops"] += lf; stats["curved_faces"] += cv
            stats["loops" if lf else "cached"] += 1
    out.append(rec); stats["kept"] += 1

json.dump({"zcut": a.zcut, "objects": out}, open(a.dst, "w"))
print(json.dumps(stats))
