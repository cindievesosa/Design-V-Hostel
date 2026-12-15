# 6-bed dorm (F4 6B-1) exploded axon: split the plan geometry into assembly layers and pull each layer apart along its assembly direction.
# usage: python3 explode_prep.py 6b1_geom.json scene.json   (env: WALLD, WIND, SKIND, FLOORD, ROOFD, BASED, SOLAR=1 for a top unit)
import json,sys,os
import numpy as np
d=json.load(open(sys.argv[1])); OUT=sys.argv[2]
E=lambda k,v: float(os.environ.get(k,v))
WALLD,WIND,SKIND=E('WALLD',4.5),E('WIND',8.5),E('SKIND',12.5)   # horizontal pull-outs (ft)
FLOORD,ROOFD,BASED=E('FLOORD',-4.5),E('ROOFD',6.5),E('BASED',-9.0)
SAGE='#C5D6C6'; SAND='#C9B79F'; CLT='#E6DCCB'; WHITE='#FBFBF9'; FROST='#C2D1DC'
COL={'clt':CLT,'band':CLT,'liner':'#F5F5F2','mosaic':'#EEF1F2','floor':CLT,'woodfloor':'#DCCDB6','mosaicfloor':'#F0F1EF','terrazzo':'#EEEDEA',
 'linen':WHITE,'duvet':WHITE,'throw':'#DDE4E9','basin':WHITE,'chrome':'#B9BEC4','metal':'#B9BEC4','glass':FROST,'mirror':'#DDE3E8',
 'door':'#D8CAB3','frostdoor':'#EEF0F0'}
for m in ('slat','oak','counter','birchbase','shoe','coat1','coat2','towel','fabric','rug','shade','lamp','cushion','cane','drawer'): COL[m]=WHITE
# unit outline (plan): skin outer faces
X0,Y0,X1,Y1=json.loads(os.environ.get('UNITBOX','[798.05,-11.45,821.47,0.05]'))
CX0,CY0,CX1,CY1=X0+0.25,Y0+0.25,X1-0.25,Y1-0.25   # CLT outer faces
WTOP=10.67; RT=0.67; H=WTOP+RT                    # 12 ft box: 8 in floor + 10'-8" walls ... floor top = 0
def face_of(b):
    x0,y0,z0,x1,y1,z1=b
    if y0<=CY0+0.05 and (x1-x0)>=(y1-y0)-0.3: return 'S'
    if y1>=CY1-0.05 and (x1-x0)>=(y1-y0)-0.3: return 'N'
    if x0<=CX0+0.05: return 'W'
    if x1>=CX1-0.05: return 'E'
    if y0<=CY0+0.05: return 'S'
    if y1>=CY1-0.05: return 'N'
    dd={'W':x0-CX0,'E':CX1-x1,'S':y0-CY0,'N':CY1-y1}
    if (x1-x0)>(y1-y0): dd.pop('W'); dd.pop('E')
    else: dd.pop('S'); dd.pop('N')
    return min(dd,key=dd.get)
def perim(b,tol=0.62):
    x0,y0,z0,x1,y1,z1=b
    return x0<=X0+tol+0.25 or x1>=X1-tol-0.25 or y0<=Y0+tol+0.25 or y1>=Y1-tol-0.25
DIR={'W':(-1,0),'E':(1,0),'S':(0,-1),'N':(0,1)}
B=[]
def add(b,m,k,layer,face=None,cut=False,c=None):
    B.append(dict(b=[float(v) for v in b],m=m,k=k,c=c or COL.get(m,WHITE),layer=layer,face=face,cut=cut))
# ---------------- openings per face (window/door frames, from the band/glass/door items) -> used to cut the regenerated skin
OPEN={'W':[],'E':[],'S':[],'N':[]}
for i in d['items']:
    m=i['m']; b=i['b']
    if m in ('glass','door') and perim(b,0.9):
        f=face_of([b[0]-0.3 if b[0]<X0+1 else b[0],b[1]-0.3 if b[1]<Y0+1 else b[1],b[2],b[3]+0.3 if b[3]>X1-1 else b[3],b[4]+0.3 if b[4]>Y1-1 else b[4],b[5]])
        if b[3]-b[0]<0.1 and b[0]>X1-1: f='E'
        if b[3]-b[0]<0.1 and b[0]<X0+1: f='W'
        if f: OPEN[f].append(b)
print({k:len(v) for k,v in OPEN.items()})
# frames: grow the glass openings to the band frame (approx 0.08 ft each side / to 8.27 head)
def span(f,b): return (b[0],b[3]) if f in 'SN' else (b[1],b[4])
# ---------------- classify items
for i in d['items']:
    m=i['m']; b=list(i['b'])
    if m=='skin': continue                                      # regenerated below
    if m=='band' and b[2]>=8.2: continue
    if m=='skin' or (m=='band' and b[2]>=8.2): continue                        # old roof fascia band (unit is now 12 ft)
    if m=='floor':
        add([b[0]+0.25,b[1]+0.25,-RT,b[3]-0.25,b[4]-0.25,0.0],'floor','floorclt','floor'); continue
    if m in ('woodfloor','terrazzo','mosaicfloor'):
        add(b,m,'floor','finish' if os.environ.get('RADIANT') else 'floor'); continue
    if m in ('clt','liner') and perim(b,0.6 if m=='liner' else 0.35):
        f=face_of(b)
        if b[5]>=8.9: b[5]=WTOP
        PLY=float(os.environ.get('PLYT','0'))
        if PLY and m=='clt':   # inner leaf = 3-ply CLT: keep the outer face on the CLT line, thin to PLY
            if f=='W' and b[3]-b[0]>PLY+0.05: b[3]=b[0]+PLY
            elif f=='E' and b[3]-b[0]>PLY+0.05: b[0]=b[3]-PLY
            elif f=='S' and b[4]-b[1]>PLY+0.05: b[4]=b[1]+PLY
            elif f=='N' and b[4]-b[1]>PLY+0.05: b[1]=b[4]-PLY
        add(b,m,'wall' ,'wall',f,cut=(m=='clt' and b[5]>=WTOP-0.01))
        if PLY and m=='clt': B[-1]['ply']=3
        continue
    if m in ('glass','band','door') or (m in ('metal','chrome') and perim(b,0.45) and b[5]>4.0):
        f=face_of(b) or ('E' if b[0]>X1-1 else 'W' if b[3]<X0+1 else 'S' if b[1]<Y0+1 else 'N')
        add(b,m,'glass' if m=='glass' else 'furn','window',f); continue
    # interior: partitions, bath tiles, sliding frosted doors, furniture
    if m=='clt':
        if b[5]>=8.9: b[5]=WTOP
        add(b,m,'wall','interior',cut=b[5]>=WTOP-0.01); continue
    if m=='mosaic':
        add(b,m,'wall','interior'); continue
    if os.environ.get('NOFURN') and not (m in ('frostdoor',) or (m in ('metal','chrome') and b[5]-b[2]>6.5 and min(b[3]-b[0],b[4]-b[1])<0.4)): continue
    add(b,m,'furn','interior')
# ---------------- radiant floor: grooved panel on the CLT with a serpentine PEX loop (own layer between CLT and finish floor)
RADL=[]
if os.environ.get('RADIANT'):
    ix0,iy0,ix1,iy1=CX0+0.5,CY0+0.5,CX1-0.5,CY1-0.5
    add([ix0,iy0,-0.12,ix1,iy1,0.0],'radpanel','floor','radiant',c=os.environ.get('RADC','#E7E9EA'))
    long_y=(iy1-iy0)>(ix1-ix0); SP=0.67; m_=0.35
    a0,a1=(ix0+m_,ix1-m_) if long_y else (iy0+m_,iy1-m_); r0,r1=(iy0+m_,iy1-m_) if long_y else (ix0+m_,ix1-m_)
    ks=np.arange(a0,a1+1e-6,SP); pts=[]
    for j,k_ in enumerate(ks):
        seg=[(k_,r0),(k_,r1)] if j%2==0 else [(k_,r1),(k_,r0)]
        pts+=seg
    P=[[p[0],p[1]] if long_y else [p[1],p[0]] for p in pts]
    # supply + return manifold stub at the first run
    for p,q in zip(P[:-1],P[1:]): RADL.append(([p[0],p[1],0.02],[q[0],q[1],0.02]))
# ---------------- roof CLT (lowered onto the walls)
add([CX0,CY0,WTOP,CX1,CY1,WTOP+RT],'roof','floorclt','roof')
# ---------------- solar panels (top units): rows tilted 35 deg facing plan -x (true south), on a light rack, lifted with their own layer
MESH=[]; LINES=[]
if os.environ.get('SOLAR'):
    import math
    TILT=math.radians(35); PW=float(os.environ.get('PVW','3.5')); RZ=WTOP+RT+0.45   # panel slope width, rack low edge
    rows=json.loads(os.environ.get('PVROWS','[796.4,801.6]')); ya,yb=CY0+0.75,CY1-0.73
    def boxmesh(P):   # P: 8 corner pts (bottom 4, top 4)
        F=[(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)]
        return P,F
    for x0 in rows:
        run=PW*math.cos(TILT); rise=PW*math.sin(TILT)
        lo=[[x0,ya,RZ],[x0+run,ya,RZ+rise],[x0+run,yb,RZ+rise],[x0,yb,RZ]]
        P=[p[:] for p in lo]+[[p[0]-0.04*math.sin(TILT),p[1],p[2]+0.12*math.cos(TILT)+0.0] for p in lo]
        MESH.append(dict(P=P,c='#5F6E7D',layer='solar'))
        # cells: 2 across the slope, 1.65 ft modules along the row
        top=P[4:]
        for k in np.arange(ya,yb+1e-6,(yb-ya)/round((yb-ya)/1.65)):
            LINES.append(([top[0][0],k,top[0][2]],[top[1][0],k,top[1][2]]))
        LINES.append(([(top[0][0]+top[1][0])/2,ya,(top[0][2]+top[1][2])/2],[(top[0][0]+top[1][0])/2,yb,(top[0][2]+top[1][2])/2]))
        # rack: front + back legs every ~5 ft, rails
        for yy in np.linspace(ya+0.6,yb-0.6,5):
            add([x0+0.15,yy-0.08,WTOP+RT,x0+0.31,yy+0.08,RZ+0.1],'metal','furn','solar')
            add([x0+run-0.35,yy-0.08,WTOP+RT,x0+run-0.19,yy+0.08,RZ+rise-0.05],'metal','furn','solar')
# ---------------- corrugated skin regenerated: each face = full height minus the window/door frame openings
from shapely.geometry import box as sb
from shapely.ops import unary_union
ZS0,ZS1=-RT,H
FR=0.08
for f in 'WESN':
    if f in 'SN':
        a0,a1=X0,X1
        if f=='S': t0,t1=Y0,CY0
        else: t0,t1=CY1,Y1
        if f in 'SN': a0,a1=(X0+0.25,X1-0.25)       # W/E skins run the full depth, S/N sit between them
    else:
        a0,a1=Y0,Y1
        t0,t1=(X0,CX0) if f=='W' else (CX1,X1)
    poly=sb(a0,ZS0,a1,ZS1)
    holes=[]
    for b in OPEN[f]:
        s0,s1=span(f,b); z0,z1=b[2],b[5]
        if z1-z0>7.5: z1=8.27; z0=0.0 if z0<0.2 else z0      # full height glass: frame head at 8'-3"
        else: z0-=0.07; z1+=0.34                               # clerestory / door frames
        holes.append(sb(s0-FR,z0,s1+FR,z1))
    # corner glazing: south + east glass meet at the SE corner, open the skin through the corner
    g=poly.difference(unary_union(holes)) if holes else poly
    # decompose into rectangles by horizontal bands
    zs=sorted(set([ZS0,ZS1]+[c for h in holes for c in (h.bounds[1],h.bounds[3])]))
    for za,zb in zip(zs[:-1],zs[1:]):
        if zb-za<0.01: continue
        band=g.intersection(sb(a0-1,za,a1+1,zb))
        for p in getattr(band,'geoms',[band]):
            if p.is_empty or p.area<1e-4: continue
            bx=p.bounds
            if f in 'SN': add([bx[0],t0,bx[1],bx[2],t1,bx[3]],'skin','skin','skin',f,c=SAGE)
            else: add([t0,bx[0],bx[1],t1,bx[2],bx[3]],'skin','skin','skin',f,c=SAGE)
            if os.environ.get('BATT') and min(bx[3],WTOP)-max(bx[1],0)>0.05:   # 4 in batt between the CLT and the skin, same openings, floor to wall top
                BT=float(os.environ.get('BATTT','0.333'))
                if f=='W': q0,q1=CX0-BT,CX0
                elif f=='E': q0,q1=CX1,CX1+BT
                elif f=='S': q0,q1=CY0-BT,CY0
                else: q0,q1=CY1,CY1+BT
                if f in 'SN': add([max(bx[0],CX0),q0,max(bx[1],0),min(bx[2],CX1),q1,min(bx[3],WTOP)],'batt','batt','batt',f,c=os.environ.get('BATTC','#F8F5EC'))
                else: add([q0,max(bx[0],CY0),max(bx[1],0),q1,min(bx[2],CY1),min(bx[3],WTOP)],'batt','batt','batt',f,c=os.environ.get('BATTC','#F8F5EC'))
                if os.environ.get('SANDWICH'):   # outer CLT leaf outside the batt (Cindi card: CLT | batt | CLT | skin)
                    OT=float(os.environ.get('OUTT','0.333')); sg=1 if f in 'EN' else -1
                    r0,r1=(q1,q1+OT) if sg>0 else (q0-OT,q0)
                    top_=min(bx[3],WTOP); cut_=top_>=WTOP-0.01
                    if f in 'SN': add([max(bx[0],CX0),r0,max(bx[1],0),min(bx[2],CX1),r1,top_],'clt','wall','wallout',f,cut=cut_)
                    else: add([r0,max(bx[0],CY0),max(bx[1],0),r1,min(bx[2],CY1),top_],'clt','wall','wallout',f,cut=cut_)
                    if os.environ.get('PLYT'): B[-1]['ply']=3
# ---------------- apply the explosion
OFF={}
for o in B:
    L=o['layer']; dx=dy=dz=0.0
    if L in ('wall','window','skin','batt','wallout') and o['face']:
        dd={'wall':WALLD,'window':WIND,'skin':SKIND,'batt':float(os.environ.get('BATTD','12.5')),'wallout':float(os.environ.get('OUTD','17'))}[L]; ux,uy=DIR[o['face']]; dx,dy=ux*dd,uy*dd
    elif L=='floor': dz=FLOORD
    elif L=='roof': dz=ROOFD
    elif L=='finish': dz=float(os.environ.get('FIND','-3'))
    elif L=='radiant': dz=float(os.environ.get('RADD','-6'))
    elif L=='solar': dz=ROOFD+float(os.environ.get('SOLARD','6'))
    b=o['b']; o['b']=[b[0]+dx,b[1]+dy,b[2]+dz,b[3]+dx,b[4]+dy,b[5]+dz]; o['off']=[dx,dy,dz]
# ---------------- base: bridge/platform deck + beams under the unit (assembled, not exploded)
deck=[]
from shapely.geometry import Polygon
dk=unary_union([Polygon(r) for r in d['deck']]+[sb(X0,Y0,X1,Y1)]).intersection(sb(X0-3.0,Y0-1.0,X1+5.0,Y1+5.0))   # platform under the unit + bridge at the door
for p in getattr(dk,'geoms',[dk]):
    if p.geom_type=='Polygon' and not p.is_empty: deck.append([[x,y] for x,y in p.exterior.coords])
LV=d['LV']; beams=[]
for bm in d['beams']:
    x0,y0,z0,x1,y1,z1=bm
    if z1-z0>2: continue
    x0=max(x0,X0-3.0); x1=min(x1,X1+5.0); y0=max(y0,Y0-1.0); y1=min(y1,Y1+3.0)
    if x1-x0<0.2 or y1-y0<0.2: continue
    B.append(dict(b=[x0,y0,BASED-RT-1.0,x1,y1,BASED-RT],m='beam',k='beam',c='#DDD1BF',layer='base',face=None,cut=False,off=[0,0,0]))
SD_=ROOFD+float(os.environ.get('SOLARD','6'))
meshes=[]
for M in MESH:
    P=np.array(M['P'])+[0,0,SD_]; _,F=boxmesh(P.tolist()); F=np.array(F)
    N=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); N/=np.linalg.norm(N,axis=1)[:,None]
    ed={}
    for fi,f in enumerate(F):
        for a_,b_ in ((f[0],f[1]),(f[1],f[2]),(f[2],f[0])): ed.setdefault(tuple(sorted((int(a_),int(b_)))),[]).append(fi)
    adj=[];adje=[]
    for e,fs in ed.items():
        if len(fs)==2 and abs(np.dot(N[fs[0]],N[fs[1]]))<0.99: adj.append(fs); adje.append(list(e))
    # every box edge drawn: treat all hard edges as creases
    meshes.append(dict(v=P.tolist(),f=F.tolist(),n=N.tolist(),adj=[[0,0]],adje=[[0,0]],crease=adje,c=M['c']))
lines=[[ [a[0],a[1],a[2]+SD_+0.005],[b[0],b[1],b[2]+SD_+0.005],'pv'] for a,b in LINES]+[[[a[0],a[1],a[2]+float(os.environ.get('RADD','-6'))],[b[0],b[1],b[2]+float(os.environ.get('RADD','-6'))],'pex'] for a,b in RADL]
json.dump(dict(boxes=B,meshes=meshes,lines3d=lines,deck=deck,deckz=BASED,circles=[],
               groups=dict(walld=WALLD,wind=WIND,skind=SKIND,floord=FLOORD,roofd=ROOFD,based=BASED,radiant=bool(os.environ.get('RADIANT')),find=float(os.environ.get('FIND','-3')),radd=float(os.environ.get('RADD','-6')),solard=float(os.environ.get('SOLARD','6')) if os.environ.get('SOLAR') else 0,box=[X0,Y0,X1,Y1],wtop=WTOP,rt=RT)),open(OUT,'w'))
import collections; print(len(B),collections.Counter((o['layer'],o['face']) for o in B))
