# B-rep (OpenCascade via CadQuery) version of geom_v3.py: same pieces, exact solids for STEP export.
import cadquery as cq
from cadquery import Solid, Vector, Face, Wire
import geom_v3 as G
class S:
    def __init__(s,sh): s.sh=sh
    def __add__(s,o): return S(s.sh.fuse(o.sh).clean())
    def __sub__(s,o): return S(s.sh.cut(o.sh).clean())
def box(x0,x1,y0,y1,z0,z1): return S(Solid.makeBox(x1-x0,y1-y0,z1-z0,pnt=Vector(x0,y0,z0)))
def U(ms):
    sh=ms[0].sh.fuse(*[m.sh for m in ms[1:]]).clean(); return S(sh)
def flight(x0,x1,yA,yB,z0,rise=7.0,n=14,waist=0.62):
    s=1 if yB>yA else -1; run=abs(yB-yA); g=run/(n-1); r=rise/n
    pts=[(0.0,0.0)]; u=0.0; z=0.0
    for i in range(n):
        z+=r; pts.append((u,z))
        if i<n-1: u+=g; pts.append((u,z))
    pts.append((run,rise-waist)); pts.append((0.0,-waist))
    w=Wire.makePolygon([Vector(x0,yA+s*p,z0+q) for p,q in pts],close=True)
    return S(Solid.extrudeLinear(Face.makeFromWires(w),Vector(x1-x0,0,0)))
class _MF:  # stand-in for manifold3d's cylinder used for pin holes
    pass
def pinhole(yy,zz):
    return S(Solid.makeCylinder(0.3,1.9,pnt=Vector(G.CUT-0.95,yy,zz),dir=Vector(1,0,0)))
# reuse the exact piece logic from geom_v3 by swapping its primitives
G.box=box; G.U=U; G.flight=flight
_src=open(G.__file__).read()
def half(side):
    code=_src[_src.index('def half('):_src.index('EL=dict')]
    code=code.replace('''    holes=[]
    for yy in (3.0,19.0):
        for zz in (BASE+0.5,TOP-0.5):
            c=mf.Manifold.cylinder(2*0.95,0.3,0.3,24)       # along z, len 1.9 ft? -> use 0.95 each side
            c=c.translate([0,0,-0.95]).transform(np.array([[0,0,1,0],[0,1,0,0],[1,0,0,0]],dtype=float))
            holes.append(c.translate([CUT,yy,zz]))''','''    holes=[pinhole(yy,zz) for yy in (3.0,19.0) for zz in (BASE+0.5,TOP-0.5)]''')
    assert 'pinhole' in code
    ns=dict(vars(G)); ns['pinhole']=pinhole; exec(code,ns); return ns['half'](side).sh
def elevator(e,face): return G.elevator(e,face=face).sh
