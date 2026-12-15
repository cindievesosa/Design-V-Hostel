import pickle,numpy as np,collections,shapely
from shapely.geometry import Polygon
D=pickle.load(open('v9.pkl','rb')); X=[]
def boxVF(x0,y0,z0,x1,y1,z1):
    V=np.array([[x0,y0,z0],[x1,y0,z0],[x1,y1,z0],[x0,y1,z0],[x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1]],np.float32)
    F=np.array([[0,2,1],[0,3,2],[4,5,6],[4,6,7],[0,1,5],[0,5,4],[1,2,6],[1,6,5],[2,3,7],[2,7,6],[3,0,4],[3,4,7]],np.int32); return V,F
def add(layer,color,VF): X.append(dict(layer=layer,vis=True,color=color,V=VF[0],F=VF[1],gid=[]))
def extrude_x(poly_yz,xa,xb):   # polygon in (y,z) extruded along x
    p=Polygon(poly_yz).buffer(0); V=[];F=[]
    for t in shapely.constrained_delaunay_triangles(p).geoms:
        c=list(t.exterior.coords)[:3]; n=len(V)
        for y,z in c: V.append([xa,y,z])
        for y,z in c: V.append([xb,y,z])
        F+=[[n,n+1,n+2],[n+3,n+5,n+4]]
    cs=list(p.exterior.coords)
    for (ya,za),(yb,zb) in zip(cs[:-1],cs[1:]):
        n=len(V); V+=[[xa,ya,za],[xa,yb,zb],[xb,yb,zb],[xb,ya,za]]; F+=[[n,n+1,n+2],[n,n+2,n+3]]
    return np.array(V,np.float32),np.array(F,np.int32)
TW=0.5; CONC='#c4c2bc'
for d in D:
    if 'Fire stairs' not in d['layer']: continue
    (x0,y0,_),(x1,y1,z1)=d['V'].min(0),d['V'].max(0)
    z1=z1-0.74   # v35 (Cindi: "the cut shouldnt rise above like this"): stair core top flush with the elevator shafts as seen in the section
    if abs(x1-(845.5-877))<0.01: x1=844.9-877
    if abs(x0-(905.5-877))<0.01: x0=906.1-877   # v14 (Cindi card): east stair core west face off the grid-6 beams (x905-906) -> x906.1-915.5
    # v13 (Cindi): west stair core east face pulled off the grid-3 beams (x845-846) -> core x835.5-844.9 (9.4 ft)
    L='03 CORES (concrete stairs + elevators)::Fire stair shaft'
    add(L,CONC,boxVF(x0,y0,0,x0+TW,y1,z1)); add(L,CONC,boxVF(x1-TW,y0,0,x1,y1,z1))
    # v31 (stair_cores v1 / v79 plans): south face on grid C = full-height Frost Blue curtain wall, mullions in 2 bays, transoms every 6 ft
    add('13 CURTAIN WALL::glass','#C2D1DC',boxVF(x0+TW,y0+0.2,0,x1-TW,y0+0.3,z1))
    for xm in (x0+TW,(x0+x1)/2-0.08,x1-TW-0.16): add('13 CURTAIN WALL::mullion','#4E5661',boxVF(xm,y0+0.15,0,xm+0.16,y0+0.5,z1))
    for zt in np.arange(6,z1,6.0): add('13 CURTAIN WALL::mullion','#4E5661',boxVF(x0+TW,y0+0.15,zt-0.08,x1-TW,y0+0.5,zt+0.08))
    gx0,gx1=x0+TW,x1-TW; gy0,gy1=y0+TW,y1-TW; door=(gx0+0.9,gx0+3.9)
    for lv in range(0,49,12):  # north wall with a door per floor
        ztop=min(lv+12,z1) if lv<48 else z1
        add(L,CONC,boxVF(x0+TW,y1-TW,lv,door[0],y1,ztop)); add(L,CONC,boxVF(door[1],y1-TW,lv,x1-TW,y1,ztop)); add(L,CONC,boxVF(door[0],y1-TW,lv+7,door[1],y1,ztop))
    add(L,CONC,boxVF(x0,y0,z1-0.67,x1,y1,z1))  # roof slab
    mid=(gx0+gx1)/2; well=0.25; rA=(gx0+0.1,mid-well); rB=(mid+well,gx1-0.1)
    land0=gy0+4.25; land1=gy1-5.25; n=12; tr=(land1-land0)/n; rz=6.0/n; th=0.55
    S='03 CORES (concrete stairs + elevators)::Fire stair flights'
    for lv in range(0,48,12):
        # run A: up going south from floor landing (north, z=lv) to mid landing (south, lv+6)
        P=[(land1,lv)]
        for i in range(n): P+=[(land1-i*tr,lv+(i+1)*rz),(land1-(i+1)*tr,lv+(i+1)*rz)]
        P+=[(land0,lv+6-th),(land1,lv-th)]
        add(S,CONC,extrude_x(P,rA[0],rA[1]))
        # run B: up going north from mid landing (south, lv+6) to next floor landing (north, lv+12)
        P=[(land0,lv+6)]
        for i in range(n): P+=[(land0+i*tr,lv+6+(i+1)*rz),(land0+(i+1)*tr,lv+6+(i+1)*rz)]
        P+=[(land1,lv+12-th),(land0,lv+6-th)]
        add(S,CONC,extrude_x(P,rB[0],rB[1]))
        add(S,CONC,boxVF(gx0,gy0,lv+6-th,gx1,land0,lv+6))        # mid landing (south)
        add(S,CONC,boxVF(gx0,land1,lv+12-th,gx1,gy1,lv+12))      # floor landing (north)
        # handrails (thin) on the outer edges + well
        for xr in (rA[0]+0.05,rA[1]-0.05,rB[0]+0.05,rB[1]-0.05):
            pass
    add(S,CONC,boxVF(gx0,land1,-0.5,gx1,gy1,0))
# PV on F5 units (not showers): rows tilted 35 deg facing -x (south)
U=collections.defaultdict(lambda:[np.inf]*3+[-np.inf]*3)
for d in D:
    p=d['layer'].split('::')
    if p[0].startswith('08') and len(p)>2 and 'F5' in p[1] and not p[2].startswith('SR'):
        b=U[p[2]]; lo=d['V'].min(0); hi=d['V'].max(0); U[p[2]]=[min(b[0],lo[0]),min(b[1],lo[1]),min(b[2],lo[2]),max(b[3],hi[0]),max(b[4],hi[1]),max(b[5],hi[2])]
T=np.radians(35); Lp=3.4; run=Lp*np.cos(T); rise=Lp*np.sin(T); pitch=5.2
for tag,(x0,y0,z0,x1,y1,z1) in U.items():
    add('12 PV::rack','#c9c4ba',boxVF(x0+.4,y0+.4,z1,x1-.4,y1-.4,z1+.25))
    x=x0+1.0; zb=z1+0.5
    while x+run<=x1-0.8:
        a,b=y0+1.0,y1-1.0
        P=[(x,zb),(x+run,zb+rise),(x+run-0.12*np.sin(T),zb+rise+0.12*np.cos(T)),(x-0.12*np.sin(T),zb+0.12*np.cos(T))]
        # extrude along y: reuse extrude_x by swapping axes
        V,F=extrude_x([(p[0],p[1]) for p in P],a,b); V=V[:,[1,0,2]]; F=F[:,[0,2,1]]
        add('12 PV::panels','#f4f4f1',(V,F))
        for yy in np.linspace(a,b,max(2,round((b-a)/8)+1)):
            add('12 PV::rack','#c9c4ba',boxVF(x+run-.15,yy-.1,z1,x+run+.05,yy+.1,zb+rise))
        x+=pitch
print(len(X),list(U))
pickle.dump(X,open('extra.pkl','wb'))
