# Core print geometry (west fire stair core + its elevators), feet, local coords:
# x' = plan x - 835.5 (stair box west face = 0), y' = plan y - 30.55 (glass face = 0), z up.
# Physical model floor-to-floor = 14 ft (frame README), so floors 0,14,28,42,56.
import json, sys, numpy as np
import manifold3d as mf
FL=[0,14,28,42,56]; TOP=68.0; BASE=-1.0
W=9.4; D=22.0; T=0.5; CUT=W/2
def box(x0,x1,y0,y1,z0,z1):
    return mf.Manifold.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
def U(ms):
    out=ms[0]
    for m in ms[1:]: out=out+m
    return out
def flight(x0,x1,yA,yB,z0,rise=7.0,n=14,waist=0.55):
    """stair run from (yA,z0) to (yB,z0+rise); sawtooth profile in (y,z), extruded along x"""
    s=1 if yB>yA else -1; run=abs(yB-yA); g=run/(n-1)   # n risers, n-1 treads
    r=rise/n; pts=[(0.0,0.0)]
    u=0.0; z=0.0
    for i in range(n):
        z+=r; pts.append((u,z))
        if i<n-1: u+=g; pts.append((u,z))
    # underside (waist) back to start
    pts.append((run,rise-waist)); pts.append((0.0,-waist))
    poly=[(p[0],p[1]) for p in pts][::-1]
    cs=mf.CrossSection([poly])
    m=mf.Manifold.extrude(cs,x1-x0)          # profile in XY, extruded along Z
    # map: profile x->y(run), profile y->z, extrude z->x
    m=m.transform(np.array([[0,0,1,0],[s,0,0,0],[0,1,0,0]],dtype=float))
    return m.translate([x0,yA,z0])
def guard(x0,x1,yA,yB,z0,rise=7.0,h=3.0,th=0.3):
    run=abs(yB-yA); s=1 if yB>yA else -1
    poly=[(0,0),(run,rise),(run,rise+h),(0,h)]
    m=mf.Manifold.extrude(mf.CrossSection([poly]),x1-x0)
    m=m.transform(np.array([[0,0,1,0],[s,0,0,0],[0,1,0,0]],dtype=float))
    return m.translate([x0,yA,z0])
YN0,YN1=16.25,21.5     # north floor landing (door end)
YS0,YS1=0.5,4.75       # south half landing (glass end)
MUL=0.3                # mullion / transom size (ft) thickened for printing (~1 mm)
def half(side):
    a,b=(0.0,CUT) if side=='A' else (CUT,W)
    out_x=(0,T) if side=='A' else (W-T,W)
    ia,ib=(T,CUT) if side=='A' else (CUT,W-T)
    parts=[box(*out_x,0,D,BASE,TOP)]                     # long outer wall
    parts.append(box(a,b,0,D,BASE,0))                      # base plinth (F1 floor)
    parts.append(box(a,b,0,D,TOP-1,TOP))                   # roof slab
    parts.append(box(ia,ib,D-T,D,0,TOP-1))                 # north end wall (door end)
    # south curtain wall frame: jamb mullion + half of centre mullion + transoms every 7 ft
    jam=(T,T+MUL) if side=='A' else (W-T-MUL,W-T)
    cen=(CUT-MUL/2,CUT) if side=='A' else (CUT,CUT+MUL/2)
    parts+= [box(*jam,0,T,0,TOP-1), box(*cen,0,T,0,TOP-1)]
    for z in np.arange(7,TOP-1,7): parts.append(box(ia,ib,0,T,z-MUL/2,z+MUL/2))
    for L in FL[1:]: parts.append(box(ia,ib,YN0,YN1,L-0.55,L))      # floor landings
    for L in FL[:-1]: parts.append(box(ia,ib,YS0,YS1,L+7-0.55,L+7)) # half landings
    for L in FL[:-1]:
        if side=='A':   # run 1: floor (north) -> half landing (south)
            parts.append(flight(0.5,4.45,YN0,YS1,L)); parts.append(guard(4.15,4.45,YN0,YS1,L))
        else:           # run 2: half landing (south) -> next floor (north)
            parts.append(flight(4.95,8.9,YS1,YN0,L+7)); parts.append(guard(4.95,5.25,YS1,YN0,L+7))
    m=U(parts)
    # door indents (stair doors, north face, 3 ft x 7 ft, 0.25 ft deep) - door sits in half A
    if side=='A':
        for L in FL: m=m-box(1.5,4.4,D-0.25,D+0.1,L,L+7)
    # pin holes on the cut face (dia 1.9 mm = 0.6 ft, 3 mm = 0.95 ft deep) in plinth + roof slab
    holes=[]
    for yy in (3.0,19.0):
        for zz in (BASE+0.5,TOP-0.5):
            c=mf.Manifold.cylinder(2*0.95,0.3,0.3,24)       # along z, len 1.9 ft? -> use 0.95 each side
            c=c.translate([0,0,-0.95]).transform(np.array([[0,0,1,0],[0,1,0,0],[1,0,0,0]],dtype=float))
            holes.append(c.translate([CUT,yy,zz]))
    for h in holes: m=m-h
    return m
EL=dict(x0=-6.5,x1=0.0,y0=0.0,y1=14.0, doors=[(1.75,5.25),(8.75,12.25)])
def elevator(e=EL,depth=0.5,face='west'):
    m=box(e['x0'],e['x1'],e['y0'],e['y1'],BASE,TOP)
    fx=e['x0'] if face=='west' else e['x1']
    for L in FL:
        for (d0,d1) in e['doors']:
            if face=='west': m=m-box(fx-0.1,fx+depth,d0,d1,L,L+7)
            else: m=m-box(fx-depth,fx+0.1,d0,d1,L,L+7)
    return m
def tojson(m):
    me=m.to_mesh(); v=np.array(me.vert_properties)[:,:3]; f=np.array(me.tri_verts)
    return dict(v=np.round(v,4).flatten().tolist(),f=f.flatten().tolist())
if __name__=='__main__':
    A,B,E=half('A'),half('B'),elevator()
    for n,m in (('A',A),('B',B),('E',E)): print(n,m.status(),m.num_tri(),[round(x,2) for x in m.bounding_box()])
    json.dump(dict(A=tojson(A),B=tojson(B),E=tojson(E),cut=CUT,W=W,D=D,top=TOP,base=BASE),open(sys.argv[1],'w'))
