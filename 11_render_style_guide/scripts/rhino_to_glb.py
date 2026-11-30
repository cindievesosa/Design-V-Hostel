#!/usr/bin/env python3
"""
rhino_to_glb.py - STEP 1 helper: Rhino .3dm -> model.glb for the plate renderer, without Rhino.

If you have Rhino (or SketchUp / Revit / Blender) open, you do NOT need this:
just export the visible model as glTF binary (.glb) in metres. This script is
for a headless Claude that only has the .3dm file.

- one glTF node per Rhino layer, named by the full layer path ("02 STRUCTURE::Columns")
  so style.json can map layers to palette roles by keyword
- only visible layers (a layer hidden in Rhino, or under a hidden parent, is skipped)
- block instances are expanded, block definition geometry is skipped
- Meshes, Extrusions (meshed from profiles) and Breps (from their cached render
  meshes; save the .3dm from Rhino in a shaded view so the cache exists) are exported
- converts the model unit to metres and Rhino Z-up to glTF Y-up

usage: pip install rhino3dm trimesh numpy mapbox_earcut
       python3 -I rhino_to_glb.py model.3dm model.glb [--include "RUIN,STRUCTURE"] [--exclude "DIAGRAMS,REFERENCE"]
       [--bbox x0,y0,z0,x1,y1,z1]   (model units; keep only objects whose bbox centre is inside, e.g. one room)
"""
import argparse, sys
import numpy as np
import rhino3dm as r
import trimesh

UNIT_TO_M = {"Millimeters": 0.001, "Centimeters": 0.01, "Meters": 1.0, "Inches": 0.0254, "Feet": 0.3048, "None": 1.0}

def mesh_arrays(me):
    me.Faces.ConvertQuadsToTriangles() if hasattr(me.Faces, "ConvertQuadsToTriangles") else None
    v = np.array([[me.Vertices[i].X, me.Vertices[i].Y, me.Vertices[i].Z] for i in range(len(me.Vertices))], dtype=np.float64)
    f = []
    for i in range(me.Faces.Count):
        a, b, c, d = me.Faces[i]
        f.append((a, b, c))
        if c != d: f.append((a, c, d))
    return v, np.array(f, dtype=np.int64).reshape(-1, 3)

def poly_pts(curve):
    if isinstance(curve, r.PolylineCurve):
        return [(curve.Point(i).X, curve.Point(i).Y, curve.Point(i).Z) for i in range(curve.PointCount)]
    pts = []
    if hasattr(curve, "SegmentCount"):
        for k in range(curve.SegmentCount):
            p = curve.SegmentCurve(k).PointAtStart; pts.append((p.X, p.Y, p.Z))
    else:  # smooth curve: sample it
        d = curve.Domain
        for t in np.linspace(d.T0, d.T1, 48, endpoint=False):
            p = curve.PointAt(t); pts.append((p.X, p.Y, p.Z))
    p = curve.PointAtEnd; pts.append((p.X, p.Y, p.Z)); return pts

def extrusion_arrays(g):
    try:
        me = g.GetMesh(r.MeshType.Any)
        if me is not None and len(me.Vertices): return mesh_arrays(me)
    except Exception: pass
    p0 = np.array(poly_pts(g.Profile3d(0, 0.0))); p1 = np.array(poly_pts(g.Profile3d(0, 1.0)))
    if np.allclose(p0[0], p0[-1]): p0, p1 = p0[:-1], p1[:-1]
    n = len(p0); v = np.vstack([p0, p1]); f = []
    for i in range(n):
        j = (i + 1) % n; f += [(i, j, n + j), (i, n + j, n + i)]
    try:
        import mapbox_earcut as earcut
        nrm = np.cross(p0[1] - p0[0], p0[2] - p0[0]); ax = int(np.argmax(np.abs(nrm)))
        tri = earcut.triangulate_float64(np.delete(p0, ax, axis=1), np.array([n], dtype=np.uint32)).reshape(-1, 3)
    except Exception:
        tri = np.array([[0, k, k + 1] for k in range(1, n - 1)])
    for t in tri: f.append(tuple(t)); f.append(tuple(n + t[::-1]))
    return v, np.array(f, dtype=np.int64)

def geom_arrays(g):
    out = []
    if isinstance(g, r.Mesh): out.append(mesh_arrays(g))
    elif isinstance(g, r.Extrusion): out.append(extrusion_arrays(g))
    elif isinstance(g, r.Brep):
        for i in range(len(g.Faces)):
            me = g.Faces[i].GetMesh(r.MeshType.Any)
            if me is not None and len(me.Vertices): out.append(mesh_arrays(me))
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--include", default=""); ap.add_argument("--exclude", default="")
    ap.add_argument("--bbox", default="")
    a = ap.parse_args()
    m = r.File3dm.Read(a.src)
    unit = str(m.Settings.ModelUnitSystem).split(".")[-1]
    k = UNIT_TO_M.get(unit, 1.0)
    inc = [s.strip().lower() for s in a.include.split(",") if s.strip()]
    exc = [s.strip().lower() for s in a.exclude.split(",") if s.strip()]
    box = [float(t) for t in a.bbox.split(",")] if a.bbox else None
    layers = {i: m.Layers[i] for i in range(len(m.Layers))}
    by_id = {str(l.Id): l for l in layers.values()}
    def visible(l):
        while l is not None:
            if not l.Visible: return False
            l = by_id.get(str(l.ParentLayerId))
        return True
    defs = {str(d.Id): d for d in m.InstanceDefinitions}
    objs_by_id = {str(o.Attributes.Id): o for o in m.Objects}

    buckets = {}  # layer path -> list of (v, f), plus colour
    skipped = 0
    def add(o, xf=None, layer=None):
        nonlocal skipped
        L = layer or layers[o.Attributes.LayerIndex]
        g = o.Geometry
        if isinstance(g, r.InstanceReference):
            d = defs.get(str(g.ParentIdefId))
            if d is None: return
            X = g.Xform if xf is None else xf * g.Xform
            for gid in d.GetObjectIds():
                so = objs_by_id.get(str(gid))
                if so is not None: add(so, X, L)   # instance geometry takes the instance's layer
            return
        arrs = geom_arrays(g)
        if not arrs: skipped += 1; return
        for v, f in arrs:
            if xf is not None:
                M = np.array([[xf.M00, xf.M01, xf.M02, xf.M03], [xf.M10, xf.M11, xf.M12, xf.M13],
                              [xf.M20, xf.M21, xf.M22, xf.M23], [xf.M30, xf.M31, xf.M32, xf.M33]])
                v = (np.c_[v, np.ones(len(v))] @ M.T)[:, :3]
            if box is not None:
                c = v.mean(0)
                if not (box[0] <= c[0] <= box[3] and box[1] <= c[1] <= box[4] and box[2] <= c[2] <= box[5]): continue
            key = L.FullPath
            buckets.setdefault(key, {"parts": [], "color": tuple(L.Color)[:3]})["parts"].append((v, f))

    for o in m.Objects:
        if o.Attributes.Mode == r.ObjectMode.InstanceDefinitionObject: continue
        L = layers[o.Attributes.LayerIndex]
        if not visible(L) or not o.Attributes.Visible: continue
        p = L.FullPath.lower()
        if inc and not any(s in p for s in inc): continue
        if any(s in p for s in exc): continue
        add(o)

    scene = trimesh.Scene()
    for path, b in buckets.items():
        vs, fs, off = [], [], 0
        for v, f in b["parts"]:
            vs.append(v); fs.append(f + off); off += len(v)
        v = np.vstack(vs) * k
        v = np.c_[v[:, 0], v[:, 2], -v[:, 1]]          # Z-up -> Y-up
        mesh = trimesh.Trimesh(v, np.vstack(fs), process=False)
        mesh.visual = trimesh.visual.ColorVisuals(mesh, face_colors=np.tile([*b["color"], 255], (len(mesh.faces), 1)))
        scene.add_geometry(mesh, node_name=path, geom_name=path)
    scene.export(a.out)
    print(f"{a.out}: {len(buckets)} layers, unit {unit} -> m x{k}, {skipped} objects without a mesh skipped")
    for path in sorted(buckets): print("  ", path)

if __name__ == "__main__":
    main()
