# Beam-column node v3 -> Rhino .3dm. Feet; placed at the real node grid 4/D, F4 (model x = plan x - 877, beam top +36 ft).
import rhino3dm as r, sys, math
def CIR(pl, rad):
    c = r.Circle(rad); c.Plane = pl; return c
OX, OY, OZ = 865.5 - 877, 49.55, 36.0
I = 1/12
def P(x, y, z): return r.Point3d(OX + x*I, OY + y*I, OZ + z*I)
m = r.File3dm(); m.Settings.ModelUnitSystem = r.UnitSystem.Feet
root = r.Layer(); root.Name = 'NODE 4-D F4 beam-column connection v3'; root.Color = (0, 0, 0, 255)
m.Layers.Add(root); rid = m.Layers.FindName(root.Name, r.Layer().ParentLayerId if False else None) if False else None
rid = m.Layers[len(m.Layers)-1].Id
def sub(name, rgb):
    L = r.Layer(); L.Name = name; L.Color = (*rgb, 255); L.ParentLayerId = rid; return m.Layers.Add(L)
LC = sub('column glulam 12x12', (0xC9, 0xB7, 0x9F)); LB = sub('beams glulam 12x12', (0xDD, 0xD1, 0xBF))
LP = sub('knife plates 1-2 in steel (with bolt holes)', (0x2b, 0x2c, 0x2e))
LBo = sub('bolts 3-4 in (head + shank)', (0x40, 0x41, 0x44)); LN = sub('nuts + washers', (0x60, 0x61, 0x65))
LD = sub('dowels 3-4 in', (0x55, 0x56, 0x5a))
cnt = {}
def attrs(li, name):
    a = r.ObjectAttributes(); a.LayerIndex = li; a.Name = name; cnt[li] = cnt.get(li, 0) + 1; return a
def box(x0, x1, y0, y1, z0, z1, li, name):
    bb = r.BoundingBox(P(min(x0,x1), min(y0,y1), min(z0,z1)), P(max(x0,x1), max(y0,y1), max(z0,z1)))
    m.Objects.AddBrep(r.Brep.CreateFromBoundingBox(bb), attrs(li, name))
def cyl(rad, a, b, li, name):
    A, B = P(*a), P(*b); v = r.Vector3d(B.X-A.X, B.Y-A.Y, B.Z-A.Z)
    c = r.Cylinder(CIR(r.Plane(A, v), rad*I), A.DistanceTo(B))
    m.Objects.AddBrep(r.Brep.CreateFromCylinder(c, True, True), attrs(li, name))
def prism(pts3, normal, depth, li, name, holes=()):
    """closed planar polygon (inch coords) extruded along +normal by depth (inches), optional circular holes [(centre, r)]"""
    pl = r.Polyline([P(*p) for p in pts3 + [pts3[0]]]); crv = pl.ToNurbsCurve()
    e = r.Extrusion.Create(crv, depth*I, True)
    # Extrusion.Create goes along the curve plane normal: flip if it went the wrong way
    bb = e.GetBoundingBox(); c = bb.Center; p0 = P(*pts3[0])
    d = r.Vector3d(c.X - p0.X, c.Y - p0.Y, c.Z - p0.Z); n = r.Vector3d(*[v for v in normal])
    if d.X*n.X + d.Y*n.Y + d.Z*n.Z < 0: e = r.Extrusion.Create(crv, -depth*I, True)
    for (hc, hr) in holes:
        pln = r.Plane(P(*hc), n); e.AddInnerProfile(r.Circle(pln, hr*I).ToNurbsCurve()) if False else None
    m.Objects.AddExtrusion(e, attrs(li, name)) if e else None
    return e
def hexp(rad, a, b, li, name):
    A, B = P(*a), P(*b); L = A.DistanceTo(B); v = r.Vector3d((B.X-A.X)/L, (B.Y-A.Y)/L, (B.Z-A.Z)/L)
    pl = r.Plane(A, v)
    pts = [pl.PointAt(rad*I*math.cos(k*math.pi/3), rad*I*math.sin(k*math.pi/3)) for k in range(7)]
    crv = r.Polyline(pts).ToNurbsCurve()
    e = r.Extrusion.Create(crv, L, True)
    bb = e.GetBoundingBox(); c = bb.Center
    if (c.X-A.X)*v.X + (c.Y-A.Y)*v.Y + (c.Z-A.Z)*v.Z < 0: e = r.Extrusion.Create(crv, -L, True)
    m.Objects.AddExtrusion(e, attrs(li, name))

h, T, KIN, BZ0, PUP = 6, 0.5, 9, -12, 6; PDN = BZ0 - 6; t2 = T/2
LOW, UP, BL = 48, 48, 60
BD, HEXR, HEADH, WR, WT, NUTH, PROJ, HOLE = 0.75, 0.65, 0.47, 0.875, 0.16, 0.66, 0.4, 0.8125
# timber (slotted pieces; dowel/bolt holes in timber not cut)
box(-h, h, -h, h, BZ0-LOW, PDN, LC, 'column below node'); box(-h, h, -h, h, PUP, UP, LC, 'column above node')
for sx in (-1, 1):
    for sy in (-1, 1): box(sx*t2, sx*h, sy*t2, sy*h, PDN, PUP, LC, 'column post around cross slot')
for ax, s, nm in ((0,1,'E'),(0,-1,'W'),(1,1,'N'),(1,-1,'S')):
    for a0, a1, half in ((h, h+KIN, True), (h+KIN, h+BL, False)):
        for c0, c1 in ([(-h,-t2),(t2,h)] if half else [(-h,h)]):
            if ax == 0: box(s*a0, s*a1, c0, c1, BZ0, 0, LB, f'beam {nm}')
            else: box(c0, c1, s*a0, s*a1, BZ0, 0, LB, f'beam {nm}')
# fasteners + hole lists per plate
holes = {'x': [], 'N': [], 'S': []}
def bolt(A, B, name):
    import numpy as np
    A_, B_ = np.array(A, float), np.array(B, float); d = (B_-A_)/np.linalg.norm(B_-A_)
    at = lambda Pn, t: tuple(Pn + d*t)
    hexp(HEXR, at(A_, -WT-HEADH), at(A_, -WT), LBo, name + ' head')
    cyl(BD/2, at(A_, -WT), at(B_, WT+NUTH+PROJ), LBo, name + ' shank')
    cyl(WR, at(A_, -WT), at(A_, 0), LN, name + ' washer')
    cyl(WR, at(B_, 0), at(B_, WT), LN, name + ' washer')
    hexp(HEXR, at(B_, WT), at(B_, WT+NUTH), LN, name + ' nut')
for x in (-3, 3):
    for z in (4.5, -9, -3, PDN+1.5):
        if z > 0 or z < BZ0: bolt((x,-h,z), (x,h,z), 'column bolt N-S')
        else: cyl(BD/2, (x,-h,z), (x,h,z), LD, 'column dowel N-S')
        holes['x'].append((x, z))
for y in (-3, 3):
    for z in (2, -7.5, -4.5, PDN+4):
        if z > 0 or z < BZ0: bolt((h,y,z), (-h,y,z), 'column bolt E-W')
        else: cyl(BD/2, (-h,y,z), (h,y,z), LD, 'column dowel E-W')
        holes['N' if y > 0 else 'S'].append((y, z))
for ax, s, nm in ((0,1,'E'),(0,-1,'W'),(1,1,'N'),(1,-1,'S')):
    for al in (h+3, h+7):
        for z in (-9, -6, -3):
            c = s*al
            A, B = ((c,-h,z),(c,h,z)) if ax == 0 else ((h,c,z),(-h,c,z))
            if z == -6: cyl(BD/2, A, B, LD, f'beam {nm} dowel')
            else: bolt(A, B, f'beam {nm} bolt')
            holes['x' if ax == 0 else ('N' if s > 0 else 'S')].append((c, z))
# knife plates as extrusions with real bolt holes (inner profiles)
def plate(uz, along, key, name):
    # profile drawn in local XY (x = along the plate, y = height), holes as inner profiles, then placed in the world
    outer = r.Polyline([r.Point3d(u*I, z*I, 0) for u, z in uz + [uz[0]]]).ToNurbsCurve()
    e = r.Extrusion.Create(outer, T*I, True)
    if e.GetBoundingBox().Min.Z < -1e-6: e = r.Extrusion.Create(outer, -T*I, True)
    ok = 0
    for u, z in holes[key]:
        u0, z0 = uz[0]  # inner profiles are in the profile frame: origin = first point, x along the first edge (+u), polygon CCW
        ok += bool(e.AddInnerProfile(CIR(r.Plane(r.Point3d((u-u0)*I, (z-z0)*I, 0), r.Vector3d(0, 0, 1)), HOLE/2*I).ToNurbsCurve()))
    if along == 'x': tgt = r.Plane(r.Point3d(OX, OY + t2*I, OZ), r.Vector3d(1, 0, 0), r.Vector3d(0, 0, 1))   # local +Z -> world -y
    else: tgt = r.Plane(r.Point3d(OX - t2*I, OY, OZ), r.Vector3d(0, 1, 0), r.Vector3d(0, 0, 1))             # local +Z -> world +x
    e.Transform(r.Transform.PlaneToPlane(r.Plane.WorldXY(), tgt))
    bb = e.GetBoundingBox()
    print(name, 'bbox in', [round((bb.Min.X-OX)/I,2), round((bb.Max.X-OX)/I,2), round((bb.Min.Y-OY)/I,2), round((bb.Max.Y-OY)/I,2), round((bb.Min.Z-OZ)/I,2), round((bb.Max.Z-OZ)/I,2)])
    m.Objects.AddExtrusion(e, attrs(LP, name)); return ok, len(holes[key])
xp = [(-h-KIN,BZ0),(-h,BZ0),(-h,PDN),(h,PDN),(h,BZ0),(h+KIN,BZ0),(h+KIN,0),(h,0),(h,PUP),(-h,PUP),(-h,0),(-h-KIN,0)]
print('x plate holes', plate(xp, 'x', 'x', 'E-W through knife plate'))
for s, key in ((1,'N'),(-1,'S')):
    pts = [(t2,PDN),(h,PDN),(h,BZ0),(h+KIN,BZ0),(h+KIN,0),(h,0),(h,PUP),(t2,PUP)]
    poly = [(u, z) for u, z in pts] if s > 0 else [(-h,PDN),(-t2,PDN),(-t2,PUP),(-h,PUP),(-h,0),(-h-KIN,0),(-h-KIN,BZ0),(-h,BZ0)]
    print(key, 'plate holes', plate(poly, 'y', key, f'{key} half knife plate'))
print({m.Layers[k].Name: v for k, v in cnt.items()})
print('write', m.Write(sys.argv[1], 7))
