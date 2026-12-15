# Floor plans v1 (F3, F4, F5): one sheet per floor, black and white, detailed furniture linework,
# accurate ruin section cut (sliced from the masonry meshes in Design V Site Model_pines_2.1_v12.3dm),
# grey bridges with no outline, structural grid, info strip under the plan.
# usage: python3 floor_plan.py F3|F4|F5
import json,pickle,sys,os
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Arc,Polygon as MPoly,FancyBboxPatch,Circle,PathPatch
from matplotlib.path import Path
from matplotlib import font_manager as fm
from shapely.geometry import box as sbox, Point
from shapely.ops import unary_union
for f in ('Regular','Medium','Bold'): fm.fontManager.addfont(f'/usr/share/fonts/opentype/inter/Inter-{f}.otf')
plt.rcParams['font.family']='Inter'; plt.rcParams['hatch.linewidth']=0.35
FLOOR=sys.argv[1]
STYLE=sys.argv[2]; OUTDIR=sys.argv[3]
import os as _os0
HERE=_os0.environ.get('PLAN_DIR','/home/user/repo/04_floor_plans/final_plans_v78/scripts/')+'/'
G=(875.5,38.0)
# RCP v1: ctx_f5.json is not in the repo; rebuild what F5 needs: core boxes (measured off Floor_5_Plan_v78.png) + timber columns (struct9)
C={'mass':[dict(layer='06 CORES::STAIR W',b=[835.5,30.55,0,844.9,52.55,60]),dict(layer='06 CORES::STAIR E',b=[905.5,30.55,0,915.5,52.55,60]),
           dict(layer='06 CORES::ELEVATOR W1',b=[829.0,30.55,0,835.5,37.55,60]),dict(layer='06 CORES::ELEVATOR W2',b=[829.0,37.55,0,835.5,44.55,60]),
           dict(layer='06 CORES::ELEVATOR E1',b=[915.5,30.55,0,925.5,38.55,60]),dict(layer='06 CORES::ELEVATOR E2',b=[915.5,38.55,0,925.5,44.55,60])],
   'cols':[b[:6] for b in pickle.load(open(HERE+'data/struct9.pkl','rb')) if b[6].startswith('02 STRUCTURE (') and b[5]-b[2]>3 and max(b[3]-b[0],b[4]-b[1])<3]}
# v78 (Cindi, long section pin: "move the core to the left so it doesn't intersect with the beam, ok if smaller"):
# west fire stair x835.5-844.9 (9.4 ft), clear of the grid-3 beams; east stair the same (card pick) x906.1-915.5, clear of the grid-6 beams
import os as _os
for _m in C['mass']:
    if 'STAIR' in _m['layer']:
        if abs(_m['b'][0]-835.5)<0.01: _m['b'][3]=844.9
        elif abs(_m['b'][0]-905.5)<0.01: _m['b'][0]=906.1
RZ=pickle.load(open(HERE+'data/ruin_zones9o.pkl','rb'))
sys.path.insert(0,HERE+'data'); from ruin_offset import offset as _ro
# v48: ruin cut from Hostel_Whole_Building_v9 walls (already placed off the columns), no warp
K='#1F2328'; FL='#4E5661'; FLW=0.42
CLTW='#1F2328'; CLTE='#1F2328'; FW='#C9B79F'; DECKW='#F7F4EF'; BOARD='#EDE6DB'   # RCP v1: bridges are open to the sky -> 50% lighter deck (her shadow-backdrop structure tone); COLW='#1F2328'
MGREY='#EDEEF0'; STONE='#FCFCFA'; STONEL='#40464F'; GLASS='#C2D1DC'; SOFT='#FCFCFA'
UCOL={'8-BED':'#DDB7BF','6-BED':'#C5D6C6','4-BED':'#C2D1DC','QUEEN':'#C2D1DC','PRIVATE':'#E9E2D5','ADA':'#E9E2D5','SHOWER':'#DCE8DB'}
# v77 (Cindi card 2026-12-07): privates + ADA = chalk #E9E2D5 (Soft Ivory washed out the corrugation) instead of Pale Lilac, no purple on any unit
def ucol(t):
    for k,v in UCOL.items():
        if k in t: return v
    return '#E9E2D5'

# ------------------------------------------------------------------ floor configs
CFG={
 'F3':dict(name='3RD FLOOR PLAN',lvl=24,scene=HERE+'data/scene_f3.json',ZF=0.0,
   deck=lambda: pickle.load(open(HERE+'data/deck_f3_v26.pkl','rb')),
   units={'ADA-1':(795.5,-11.45,815.84,-1.45),'ADA-2':(795.5,77.55,815.84,87.55),'P-5':(935.157,77.55,955.5,87.55),'P-6':(935.157,-11.45,955.5,-1.45),'4B-8':(870.25,48.45,880.75,68.55)},
   types={'ADA-1':'ADA PRIVATE','ADA-2':'ADA PRIVATE','P-5':'SINGLE PRIVATE','P-6':'SINGLE PRIVATE','4B-8':'4-BED BUNK'},
   lab={'ADA-1':(805.6,-6.2),'ADA-2':(805.6,82.4),'P-5':(946.5,79.7),'P-6':(946.5,-3.4),'4B-8':(875.0,61.3)}),
 'F4':dict(name='4TH FLOOR PLAN',lvl=36,scene=HERE+'data/scene_f4_f5.json',ZF=-12.0,
   deck=lambda: pickle.load(open(HERE+'data/deck_f4_v27.pkl','rb')),
   units={'4B-1':(795.5,39.105,806,59.2),'4B-2':(795.5,15.005,806,35.1),'4B-6':(945,39.305,955.5,59.4),'4B-7':(945,15.005,955.5,35.1),
       'P-1':(795.5,61.883,815.843,71.883),'P-2':(805.157,77.55,825.5,87.55),'P-3':(934.557,61.883,954.9,71.883),'P-4':(934.557,4.05,954.9,14.05),
       '6B-1':(798.05,-11.45,821.46,0.05),'6B-2':(926.0,76.05,949.41,87.55),'SR-1':(814.833,9.55,825.5,30.55),'SR-2':(926.5,-11.45,947.5,-0.783),
       '4B-3':(850.25,47.705,860.75,67.8),'4B-4':(865.45,30.55,885.55,41.05),'4B-5':(888.25,48.455,898.75,68.55)},
   types={'4B-1':'4-BED BUNK','4B-2':'4-BED BUNK','4B-6':'4-BED BUNK','4B-7':'4-BED BUNK','4B-4':'4-BED BUNK','4B-3':'QUEEN ROOM','4B-5':'QUEEN ROOM',
       'P-1':'SINGLE PRIVATE','P-2':'SINGLE PRIVATE','P-3':'SINGLE PRIVATE','P-4':'TWIN PRIVATE','6B-1':'6-BED DORM','6B-2':'6-BED DORM','SR-1':'SHOWERS','SR-2':'SHOWERS'},
   lab={'4B-1':(800.75,49.0),'4B-2':(800.75,25.0),'4B-6':(950.25,49.3),'4B-7':(950.25,25.0),'P-1':(806.0,67.3),'P-2':(815.0,82.9),'P-3':(944.3,67.3),'P-4':(944.3,8.4),
       '6B-1':(812.0,-5.4),'6B-2':(938.15,81.6),'SR-1':(820.2,20.0),'SR-2':(937.0,-5.6),'4B-3':(855.5,57.3),'4B-4':(875.5,35.8),'4B-5':(893.5,58.6)}),
 'F5':dict(name='5TH FLOOR (TOP) PLAN',lvl=48,scene=HERE+'data/scene_f4_f5.json',ZF=0.0,
   deck=lambda: unary_union([pickle.load(open(HERE+'data/deck_f5_e_v26.pkl','rb')),pickle.load(open(HERE+'data/deck_f5_w_v26.pkl','rb')),sbox(844.9,52.64,906.1,57.64)]),   # RCP v1: + v90 bridge grid 3-6 north of the cores
   units={'8B-1':(795.5,75.3,819.01,87.55),'8B-2':(795.5,-11.45,819.01,0.8),'8B-3':(931.99,75.3,955.5,87.55),'8B-4':(931.99,-11.45,955.5,0.8),
       'P-7':(795.5,35.55,815.84,45.55),'P-8':(795.5,20.55,815.84,30.55),'P-9':(795.5,5.55,815.84,15.55),
       'P-10':(935.16,60.55,955.5,70.55),'P-11':(935.16,45.55,955.5,55.55),'P-12':(935.16,30.55,955.5,40.55),
       '6B-3':(795.5,48.84,807.0,72.26),'6B-4':(944.0,3.84,955.5,27.26),'SR-3':(825.5,57.88,846.5,68.55),'SR-4':(905.5,57.88,926.5,68.55)},
   types={'8B-1':'8-BED DORM','8B-2':'8-BED DORM','8B-3':'8-BED DORM','8B-4':'8-BED DORM','P-7':'SINGLE PRIVATE','P-8':'TWIN PRIVATE','P-9':'SINGLE PRIVATE',
       'P-10':'SINGLE PRIVATE','P-11':'TWIN PRIVATE','P-12':'SINGLE PRIVATE','6B-3':'6-BED DORM','6B-4':'6-BED DORM','SR-3':'SHOWERS','SR-4':'SHOWERS'},
   lab={}),
}
from shapely.geometry import Polygon as SPoly
CFG['F1']=dict(name='1',lvl=0,scene=None,ZF=0.0,deck=lambda: SPoly(),units={},types={},lab={},
  rooms={'LOBBY':'101','LOBBY BAR/CAFE':'102','CAFE KITCHEN':'103','PUBLIC BATHROOM 1':['104','105'],'ADJACENT OFFICE':'106','ADMIN SUITE':'107',
         'SECONDARY PROGRAM':'108','TRASH ROOM':'109','work study lounge':'110'})
CFG['F2']=dict(name='2',lvl=12,scene=None,ZF=0.0,deck=lambda: pickle.load(open(HERE+'data/deck_f2_v40.pkl','rb')),units={},types={},lab={},
  rooms={'Guest Kitchen':'201','FITNESS CENTER':'202','LOCKER ROOMS':'203','JANITORS ROOM':'204','PUBLIC BATHROOM 1':['205','206'],'GENERAL STORAGE':'207',
         'LAUNDRY ROOM':'208','HOUSEKEEPING':'209','work study lounge':['110','210']})
cf=CFG[FLOOR]; ZF=cf['ZF']; ZC=ZF+4.0; LV=cf['lvl']; CUT=LV+4
UNITS=cf['units']
S=json.load(open(cf['scene'])) if cf['scene'] else {'items':[],'walls':[],'curtains':[]}; deck=cf['deck']()
if FLOOR=='F2': deck=deck.difference(sbox(925.5,49.55,955.5,87.55))   # v30: library 210 + 110 gallery own that zone
# v27 (Cindi 2026-12-03: F4 6B-2 "not supposed to pop out the grid"): slide 6B-2 east 6.15 ft so its west face sits on the east wing frame's inner face (x926)
if FLOOR=='F4':
    _DX=6.15; _ob=(919.85-0.6,76.05-0.6,943.26+0.6,87.55+0.6)
    def _in(x,y): return _ob[0]<=x<=_ob[2] and _ob[1]<=y<=_ob[3]
    for _k in ('items','walls'):
        for _i in S[_k]:
            _b=_i['b']
            if -12.8<=_b[2]<=-2.5 and _in((_b[0]+_b[3])/2+G[0],(_b[1]+_b[4])/2+G[1]):
                _i['b']=[_b[0]+_DX,_b[1],_b[2],_b[3]+_DX,_b[4],_b[5]]
    for _c in S['curtains']:
        if -12.5<=_c['z0']<=-11 and _in((_c['p'][0]+_c['q'][0])/2+G[0],(_c['p'][1]+_c['q'][1])/2+G[1]):
            _c['p']=[_c['p'][0]+_DX,_c['p'][1]]; _c['q']=[_c['q'][0]+_DX,_c['q'][1]]
X0,X1,Y0,Y1=783,966,-25,100

fig=plt.figure(figsize=(34,22)); _pw=(X1-X0)/8/34; _ph=(Y1-Y0)/8/22; ax=fig.add_axes([(1-_pw)/2,0.155,_pw,_ph])
ax.set_xlim(X0,X1); ax.set_ylim(Y0,Y1); ax.set_aspect('equal'); ax.axis('off')
def W(b): return (b[0]+G[0],b[1]+G[1],b[3]+G[0],b[4]+G[1])
def fillgeom(g,**kw):
    for p in getattr(g,'geoms',[g]):
        if p.geom_type!='Polygon' or p.is_empty: continue
        verts=list(p.exterior.coords); codes=[Path.MOVETO]+[Path.LINETO]*(len(verts)-2)+[Path.CLOSEPOLY]
        for h in p.interiors:
            hv=list(h.coords); verts+=hv; codes+=[Path.MOVETO]+[Path.LINETO]*(len(hv)-2)+[Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(verts,codes),**kw))

# ------------------------------------------------------------------ structural grid
GX=[795.5,825.5,845.5,865.5,885.5,905.5,925.5,955.5]; GY=[-11.45,9.55,30.55,49.55,68.55,87.55]
for i,x in enumerate(GX):
    ax.plot([x,x],[Y0+3.2,Y1-3.2],color='#B8BCC1',lw=0.45,ls=(0,(14,3,2,3)),zorder=0.5)
for j,y in enumerate(GY):
    ax.plot([X0+3.2,X1-3.2],[y,y],color='#B8BCC1',lw=0.45,ls=(0,(14,3,2,3)),zorder=0.5)

# ------------------------------------------------------------------ ruin (section cut from the 3D model)
rz=RZ[LV]
# v51 (Cindi card): ruin that stops below this floor is not drawn
pass   # v67 (Cindi: "remove these grey parts"): uncut low masonry no longer drawn
def stone_hatch(g,z=3.3):
    # Cindi's brick hatch: white fill, thin 45 deg lines (lower-left to upper-right), black outline
    from matplotlib.collections import LineCollection
    if g.is_empty: return
    fillgeom(g,fc='white',ec='none',zorder=z)
    x0,y0,x1,y1=g.bounds; sp=0.75; segs=[]
    for c in np.arange(x0-(y1-y0)-1,x1+1,sp): segs.append([(c,y0-1),(c+(y1-y0)+2,y1+1)])
    lc=LineCollection(segs,colors=STONEL,linewidths=0.4,zorder=z+0.01); ax.add_collection(lc)
    vs=[];cs=[]
    for p in getattr(g,'geoms',[g]):
        if p.geom_type!='Polygon' or p.is_empty: continue
        v=list(p.exterior.coords); vs+=v; cs+=[Path.MOVETO]+[Path.LINETO]*(len(v)-2)+[Path.CLOSEPOLY]
        for h in p.interiors:
            hv=list(h.coords); vs+=hv; cs+=[Path.MOVETO]+[Path.LINETO]*(len(hv)-2)+[Path.CLOSEPOLY]
    clip=PathPatch(Path(vs,cs),fc="none",ec=K,lw=1.3/0.81,zorder=z+0.02); ax.add_patch(clip); lc.set_clip_path(clip)   # v68: same stroke as all poche (1.3)
stone_hatch(rz['cut'])

# ------------------------------------------------------------------ what is underneath (faint): courtyard, trees, lower units
from shapely.geometry import MultiPoint, Point as SP
FAINT='#b4b4b4'; UND='#8c8c8c'
def outline(g,**kw):
    for p in getattr(g,'geoms',[g]):
        if p.geom_type=='Polygon' and not p.is_empty:
            x,y=p.exterior.xy; ax.plot(x,y,**kw)
            for h in p.interiors: x,y=h.xy; ax.plot(x,y,**kw)
# courtyard (south + north courts) from 07 LANDSCAPE in the v12 model
LAND=pickle.load(open(HERE+'data/land.pkl','rb'))
for k,v in LAND.items():
    if 'removed for courtyard doors' in k or k.endswith('::Trees'): continue
    for n,g,z0,z1 in v:
        c=g.centroid
        if 'Planters + Flowers' in k and 860<c.x<890 and 80<c.y<86: continue   # v72 (Cindi pin F1: 'get rid of these'): 2 flower planters in the north court
        if FLOOR=='F1' and 826.5<c.x<922.5 and (c.y<28 or c.y>73): outline(g,color='#8c939b',lw=0.45,zorder=0.9)
# trees: soft scalloped crowns, trunk dot
TR=[]   # v6: trees removed (Cindi 2026-11-30)
for n,p,V in TR:
    if 'canopy' not in p: continue
    hull=MultiPoint(V[:,:2]).convex_hull
    if hull.area<4: continue
    core=hull.buffer(-1.4)
    ring=hull.exterior; L_=ring.length; k=max(9,int(L_/2.8))
    circ=[ring.interpolate(i*L_/k).buffer(1.6,resolution=10) for i in range(k)]
    crown=unary_union([core]+circ).buffer(0.05)
    from shapely.geometry import Polygon as _P
    crown=_P(max(getattr(crown,'geoms',[crown]),key=lambda g:g.area).exterior)
    above=V[:,2].min()>CUT
    outline(crown,color='#c4c4c4',lw=0.42,zorder=0.85,ls=(0,(3,2)) if above else '-')
for n,p,V in TR:
    if 'trunk' not in p: continue
    c=V[V[:,2]<V[:,2].min()+2][:,:2].mean(0)
    ax.add_patch(Circle((c[0],c[1]),0.45,fc='none',ec=FAINT,lw=0.5,zorder=0.86))
# rooms and units on the floors below (slightly thicker than the trees)
below=[]
for fk,fc in CFG.items():
    if fc['lvl']<LV:
        below+=[sbox(*b) for b in fc['units'].values()]
        if fc.get('rooms') and fc['lvl']==LV-12:
            for m in C['mass']:
                bb=m['b']
                if m['layer'] in fc['rooms'] and bb[2]<=fc['lvl']+4<bb[5]: below.append(sbox(bb[0],bb[1],bb[3],bb[4]))
for m in C['mass']:
    bb=m['b']
    if 'Shower' in m['layer'] and bb[5]<=LV and bb[2]<LV: pass
pass   # v42: no lower floors (Cindi: only what is on that floor)
# ------------------------------------------------------------------ bridges: grey only
fillgeom(deck,fc=DECKW,ec='none',lw=0,zorder=2)
def boards(dk,sp=0.55):
    from shapely.geometry import LineString as _LSt, box as _bx
    if dk.is_empty: return
    bx0,by0,bx1,by1=dk.bounds; H=[];V=[]
    for cx in np.arange(np.floor(bx0)+0.5,bx1,1.0):
        for cy in np.arange(np.floor(by0)+0.5,by1,1.0):
            pt=Point(cx,cy)
            if not dk.contains(pt): continue
            def run(l):
                g=dk.intersection(l)
                for q in getattr(g,'geoms',[g]):
                    if q.distance(pt)<1e-6: return q.length
                return 0
            lx=run(_LSt([(bx0-1,cy),(bx1+1,cy)])); ly=run(_LSt([(cx,by0-1),(cx,by1+1)]))
            (H if ly>=lx else V).append(_bx(cx-0.5,cy-0.5,cx+0.5,cy+0.5))
    Hr=unary_union(H).intersection(dk) if H else None; Vr=unary_union(V).intersection(dk) if V else None
    def draw(reg,horiz):
        if reg is None or reg.is_empty: return
        a0,b0,a1,b1=reg.bounds
        rng=np.arange(np.floor(b0/sp)*sp,b1,sp) if horiz else np.arange(np.floor(a0/sp)*sp,a1,sp)
        for v in rng:
            l=_LSt([(a0-1,v),(a1+1,v)]) if horiz else _LSt([(v,b0-1),(v,b1+1)])
            g=reg.intersection(l)
            for q in getattr(g,'geoms',[g]):
                if q.geom_type=='LineString' and q.length>0.05:
                    xs,ys=q.xy; ax.plot(xs,ys,color=BOARD,lw=0.28,zorder=2.1,solid_capstyle='butt')
    draw(Hr,True); draw(Vr,False)
boards(deck)
for c in C['cols']:
    if c[2]<=CUT<c[5] and X0<c[0]<X1 and Y0<c[1]<Y1: ax.add_patch(Rectangle((c[0],c[1]),c[3]-c[0],c[4]-c[1],fc=COLW,ec=K,lw=0.5,zorder=4))
for t in []:
    if 'trunk' in str(t.get('kind')):
        v=t['v']; zs=[p[2] for p in v]
        cx=sum(p[0] for p in v)/len(v); cy=sum(p[1] for p in v)/len(v)
        if not deck.is_empty and min(zs)<CUT<max(zs) and deck.distance(Point(cx,cy))<4 and X0<cx<X1 and Y0<cy<Y1:
            ax.add_patch(Circle((cx,cy),0.9,fc='white',ec=K,lw=0.9,zorder=4)); ax.add_patch(Circle((cx,cy),0.5,fc='none',ec=K,lw=0.45,zorder=4))
            ax.add_patch(Circle((cx,cy),0.22,fc='none',ec=K,lw=0.35,zorder=4))


# ------------------------------------------------------------------ stairs + elevators (drawn, shaft walls from 06 CORES in the model)
TW=0.5   # v9: concrete cores, solid grey, original thickness (Cindi 2026-11-30)
def shaft(x0,y0,x1,y1,gaps=()):
    """concrete shaft walls (stipple hatch); gaps = [(side, a, b)] door openings"""
    sides={'S':(x0,y0,x1,y0+TW,'x'),'N':(x0,y1-TW,x1,y1,'x'),'W':(x0,y0,x0+TW,y1,'y'),'E':(x1-TW,y0,x1,y1,'y')}
    for sd,(a0,b0,a1,b1,d) in sides.items():
        segs=[(a0,a1) if d=='x' else (b0,b1)]
        for gs,ga,gb in gaps:
            if gs!=sd: continue
            nx=[]
            for u,v in segs:
                if gb<=u or ga>=v: nx.append((u,v))
                else:
                    if ga>u: nx.append((u,ga))
                    if gb<v: nx.append((gb,v))
            segs=nx
        for u,v in segs:
            r=(u,b0,v,b1) if d=='x' else (a0,u,a1,v)
            ax.add_patch(Rectangle((r[0],r[1]),r[2]-r[0],r[3]-r[1],fc='#A9AEB5',ec='#A9AEB5',lw=0.3,zorder=8))
import random as _rnd
def concrete_agg(x0,y0,x1,y1):
    r=_rnd.Random(int(x0*7+y0*13))
    n=int((x1-x0)*(y1-y0)*1.6)
    for _ in range(n):
        cx=r.uniform(x0+0.15,x1-0.15); cy=r.uniform(y0+0.15,y1-0.15); a=r.uniform(0,6.28); d=0.12
        import math
        pts=[(cx+d*math.cos(a+k*2.094),cy+d*math.sin(a+k*2.094)) for k in range(3)]
        ax.add_patch(plt.Polygon(pts,closed=True,fc='none',ec=K,lw=0.3,zorder=8.4))
def door_swing(cx,y,w,into):            # leaf on a horizontal wall at y, swinging into -1 (south) / +1 (north)
    x0=cx-w/2
    ax.add_patch(Rectangle((x0,y),0.13,into*w,fc='white',ec=K,lw=0.8,zorder=10.5))
    ax.add_patch(Arc((x0,y),2*w,2*w,theta1=270 if into<0 else 0,theta2=360 if into<0 else 90,color=K,lw=0.5,zorder=10.5))
# v76: break line in Cindi's reference style: one straight diagonal across the whole run, one zigzag, returns (yd, xd)
def brkline(xa,xb,yc,h=0.75,zt=0.72,ext=0.15,z=7.1):
    bx0,bx1=xa-ext,xb+ext; by0,by1=yc-h,yc+h
    L=((bx1-bx0)**2+(by1-by0)**2)**0.5; ux,uy=(bx1-bx0)/L,(by1-by0)/L; nx,ny=uy,-ux
    P=lambda t,o=0.0:(bx0+ux*L*t+nx*o,by0+uy*L*t+ny*o)
    zz=[P(0),P(zt-0.06),P(zt,0.45),P(zt,-0.45),P(zt+0.06),P(1)]
    ax.plot([p[0] for p in zz],[p[1] for p in zz],color=K,lw=0.5,zorder=z,solid_joinstyle='miter')
    return (lambda x:by0+(x-bx0)/(bx1-bx0)*(by1-by0)),(lambda y:bx0+(y-by0)/(by1-by0)*(bx1-bx0))
def stair(x0,y0,x1,y1):
    gx0,gx1=x0+TW,x1-TW; gy0,gy1=y0+TW,y1-TW
    door=(gx0+0.9,gx0+3.9)
    shaft(x0,y0,x1,y1,gaps=[('N',door[0],door[1])])
    return   # RCP v1: stair core = ceiling only, no treads or door
    mid=(gx0+gx1)/2; well=0.25
    rA=(gx0+0.1,mid-well); rB=(mid+well,gx1-0.1)
    land0=gy0+4.25; land1=gy1-5.25; n=12; tr=(land1-land0)/n
    # v76 (Cindi's reference: one diagonal break line across the up run with a zigzag in the middle; everything
    # below it solid, everything past it (treads, stringers, rails) dashed)
    brk=land0+tr*6.5
    _yd,_xd=brkline(rA[0],rA[1],brk)
    DS=dict(lw=0.35,c=FL,z=7,ls=(0,(2,1.5)))
    for x_,lw_,c_ in ((rA[0],0.55,K),(rA[1],0.55,K),(rA[0]+0.18,0.35,FL),(rA[1]-0.18,0.35,FL)):
        Ln([x_,x_],[land0,_yd(x_)],lw=lw_,c=c_,z=7); Ln([x_,x_],[_yd(x_),land1],**DS)
    a,b=rB; Ln([a,a],[land0,land1],lw=0.55,c=K,z=7); Ln([b,b],[land0,land1],lw=0.55,c=K,z=7)
    Ln([a+0.18,a+0.18],[land0,land1],lw=0.35,c=FL,z=7); Ln([b-0.18,b-0.18],[land0,land1],lw=0.35,c=FL,z=7)
    # v10: inner rails wrap around the well at both landings, so the two runs read as one connected U
    import numpy as _np
    ri0,ri1=rA[1]-0.18,rB[0]+0.18; rc=(ri0+ri1)/2; rr=(ri1-ri0)/2
    for yE,sg in ((land0,-1),(land1,1)):
        t=_np.linspace(_np.pi,0,25); Ln(rc+rr*_np.cos(t),yE+sg*rr*_np.sin(t),lw=0.35,c=FL,z=7)
    # outer stringers + rails closed along both landing edges
    Ln([rA[0],rB[1]],[land0,land0],lw=0.55,c=K,z=7); Ln([rA[0],rB[1]],[land1,land1],lw=0.55,c=K,z=7)
    Ln([mid-well,mid+well],[land0,land0],lw=0.55,c=K,z=7); Ln([mid-well,mid+well],[land1,land1],lw=0.55,c=K,z=7)
    for i in range(n+1):
        yy=land0+i*tr
        Ln([rB[0],rB[1]],[yy,yy],lw=0.45,c=K,z=7)                         # down run: all below the cut
        xi=min(max(_xd(yy),rA[0]),rA[1])                                   # where this tread meets the break line
        if xi<rA[1]: Ln([xi,rA[1]],[yy,yy],lw=0.45,c=K,z=7)                # solid below the break
        if xi>rA[0]: Ln([rA[0],xi],[yy,yy],**DS)                           # dashed past it
    # direction arrows (up on run A from the floor landing, down on run B)
    ca=(rA[0]+rA[1])/2; cb=(rB[0]+rB[1])/2
    # v10: one continuous travel line: from the floor landing down run B, across the lower landing, up run A to the break
    yl=gy0+1.5
    ax.plot([cb,cb,ca,ca],[land1+1.0,yl,yl,_yd(ca)-0.55],color=K,lw=0.5,zorder=7.2,solid_joinstyle='round')
    ax.add_patch(Circle((cb,land1+1.0),0.18,fc=K,ec=K,zorder=7.2))
    _ty=_yd(ca)-0.55; ax.plot([ca-0.4,ca,ca+0.4],[_ty-0.5,_ty,_ty-0.5],color=K,lw=0.5,zorder=7.2,solid_joinstyle='miter')   # v76: open chevron at the break, as in her reference
def elevator(x0,y0,x1,y1,face):
    gx0,gx1=x0+TW,x1-TW; gy0,gy1=y0+TW,y1-TW
    if face=='W': op=('W',(y0+y1)/2-1.75,(y0+y1)/2+1.75)
    else: op=('E',(y0+y1)/2-1.75,(y0+y1)/2+1.75)
    shaft(x0,y0,x1,y1,gaps=[op])
    # car
    if face=='W': c=(gx0+0.35,gy0+0.35,gx1-0.75,gy1-0.35)
    else: c=(gx0+0.75,gy0+0.35,gx1-0.35,gy1-0.35)
    ax.add_patch(Rectangle((c[0],c[1]),c[2]-c[0],c[3]-c[1],fc='white',ec=K,lw=0.6,zorder=7))
    Ln([c[0],c[2]],[c[1],c[3]],lw=0.5,c=K,z=7.1); Ln([c[0],c[2]],[c[3],c[1]],lw=0.5,c=K,z=7.1)
    # counterweight on the back wall, guide rails
    if face=='W': ax.add_patch(Rectangle((gx1-0.55,(gy0+gy1)/2-1.0),0.35,2.0,fc='white',ec=K,lw=0.5,zorder=7))
    else: ax.add_patch(Rectangle((gx0+0.2,(gy0+gy1)/2-1.0),0.35,2.0,fc='white',ec=K,lw=0.5,zorder=7))
    # 2-panel doors in the opening
    a,b=op[1],op[2]; xx=(x0+TW*0.5) if face=='W' else (x1-TW*0.5)
    for u,v in ((a,(a+b)/2-0.02),((a+b)/2+0.02,b)):
        ax.add_patch(Rectangle((xx-0.08,u),0.16,v-u,fc='white',ec=K,lw=0.6,zorder=9))
    sx=-1 if face=='W' else 1
    Ln([xx+sx*0.25,xx+sx*0.25],[a,b],lw=0.4,c=K,z=9)
def draw_core(layer,bb):
    x0,y0,x1,y1=bb[0],bb[1],bb[3],bb[4]
    ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fc='white',ec='none',zorder=6.5))
    if 'STAIR' in layer: stair(x0,y0,x1,y1)
    else: elevator(x0,y0,x1,y1,'W' if x0<875 else 'E')
# ------------------------------------------------------------------ program rooms (F1, F2) from the massing
from shapely.ops import polylabel
if cf.get('rooms') and FLOOR not in ('F1','F2'):
    groups={}
    for m in C['mass']:
        bb=m['b']
        if bb[2]<=CUT<bb[5] and m['layer'] in cf['rooms']:
            if FLOOR=='F1' and m['layer']=='CAFE KITCHEN': continue   # v34: 103 drawn from the model below
            groups.setdefault(m['layer'],[]).append(sbox(bb[0],bb[1],bb[3],bb[4]))
    RM=[]
    for lay,bxs in groups.items():
        nums=cf['rooms'][lay]
        if isinstance(nums,list): parts=bxs
        else: g=unary_union(bxs); parts=list(getattr(g,'geoms',[g])); nums=[nums]*len(parts)
        for p,n in zip(sorted(parts,key=lambda p:(p.centroid.x,p.centroid.y)),nums): RM.append((p,n))
    for p,n in RM:
        x,y=p.exterior.xy; ax.plot(x,y,color=K,lw=2.4,zorder=8,solid_joinstyle='miter')
        inner=p
        for q,_ in RM:
            if q is not p and q.area<p.area and q.intersects(p): inner=inner.difference(q.buffer(0.6))
        inner=max(getattr(inner,'geoms',[inner]),key=lambda g:g.area)
        lp=polylabel(inner,tolerance=0.2)
        ax.text(lp.x,lp.y,n,ha='center',va='center',fontsize=11,weight='bold',color=K,zorder=12,bbox=dict(fc='white',ec='none',pad=0.5))

# ------------------------------------------------------------------ F1/F2 interiors from the model (05 INTERIORS, 04 WALLS, F1 LOBBY)
if False:
    INT=pickle.load(open(HERE+'data/interiors.pkl','rb'))
    keys=(['04 WALLS::F1','05 INTERIORS::F1::Bath + Kitchen Fixtures','Timber Frame + Transom','Sliding Glass','Tracks']
          if FLOOR=='F1' else ['04 WALLS::F2','05 INTERIORS::F2::Bath + Kitchen Fixtures'])
    for k in keys:
        for n,g,z0,z1 in INT.get(k,[]):
            if not (z0<CUT+0.5 and z1>LV-0.5): continue
            if FLOOR=='F1' and 795<g.centroid.x<826 and -12<g.centroid.y<7.1: continue   # v34: old 103 fixtures
            wall = k.startswith('04 WALLS') or (k=='Timber Frame + Transom' and z0<=CUT<z1 and g.area<4)
            for p in getattr(g,'geoms',[g]):
                if p.geom_type!='Polygon' or p.is_empty: continue
                if wall and z0<=CUT<z1: fillgeom(p,fc=K,ec=K,lw=0.3,zorder=8)
                elif k=='Sliding Glass': fillgeom(p,fc='white',ec=K,lw=0.45,zorder=8.5)
                elif not wall: fillgeom(p,fc='white',ec=FL,lw=0.4,zorder=6)
# ------------------------------------------------------------------ units
IT=[i for i in S['items'] if ZF-0.8<=i['b'][2]<=ZF+9.5 and not i.get('ceiling')]
WL=[w for w in S['walls'] if ZF-0.8<=w['b'][2]<=ZF+9.5]
# v57 (Cindi pin on F3 4-bed bath): sliding bath door 2.5 ft, sitting right at the bath's south (bottom) inner face;
# the bottom wall stub goes, and the door slides south into a frosted pocket panel on the room side.
if FLOOR=='F3':
    def _m(o,bb): return all(abs(u-v)<0.02 for u,v in zip(W(o['b']),bb))
    for _L in (WL,IT):
        for _o in list(_L):
            if _o['m']=='clt' and _m(_o,(874.0,63.97,874.33,64.6)): _L.remove(_o)
            elif _o['m']=='clt' and _m(_o,(874.0,66.5,874.33,67.8)): _o['b']=list(_o['b']); _o['b'][1]=66.8-G[1]
            elif _o['m']=='clt' and _m(_o,(874.0,64.6,874.33,66.5)): _o['b']=list(_o['b']); _o['b'][1]=64.3-G[1]; _o['b'][4]=66.8-G[1]
            elif _o['m']=='frostdoor' and _m(_o,(874.11,65.17,874.22,67.07)): _o['b']=list(_o['b']); _o['b'][1]=64.3-G[1]; _o['b'][4]=66.8-G[1]
            elif _o['m'] in ('metal','chrome') and 873.85<W(_o['b'])[0]<874.3 and 64.5<W(_o['b'])[1]<67.1:   # door frame, track, stop, pull follow the door
                _y0,_y1=W(_o['b'])[1],W(_o['b'])[3]; _o['b']=list(_o['b'])
                if abs(_y0-64.6)<0.01 and _y1-_y0<0.1: _L.remove(_o); continue
                if abs(_y0-66.44)<0.01: _n=(66.8,66.86)
                elif abs(_y0-64.6)<0.01: _n=(64.3,66.8)
                elif abs(_y0-65.17)<0.01 and _y1>67: _n=(64.3,66.8)
                else: _n=(_y0-0.87,_y1-0.87)
                _o['b'][1]=_n[0]-G[1]; _o['b'][4]=_n[1]-G[1]
            elif _o['m'] in ('oak','metal') and 873.04<W(_o['b'])[0]<874.3 and 61.0<W(_o['b'])[1]<62.4:   # chair tucked 0.45 ft under the desk, clear of the pocket
                _o['b']=list(_o['b']); _o['b'][0]-=0.45; _o['b'][3]-=0.45
# ---- v25 (Cindi 2026-12-03 blue markup on F5): no windows on the marked sides of the 8-bed + 6-bed dorms -> solid CLT wall + facade skin
def _pb(x0,y0,x1,y1): return [x0-G[0],y0-G[1],ZF,x1-G[0],y1-G[1],ZF+9.0]
if FLOOR=='F5':
    REM=[(804.84,75.0,819.1,75.7),(804.84,0.4,819.1,1.1),(931.9,75.0,945.99,75.7),(931.9,0.4,945.99,1.1),
         (795.9,49.2,806.7,49.5),(806.3,49.2,807.1,56.6),(943.9,26.6,955.1,26.9),(943.9,19.4,944.8,26.9)]
    def _gone(i):
        if i['m'] not in ('glass','metal','band'): return False
        x0,y0,x1,y1=W(i['b']); cx,cy=(x0+x1)/2,(y0+y1)/2
        return any(a<=cx<=c and b<=cy<=d for a,b,c,d in REM)
    IT=[i for i in IT if not _gone(i)]
    TRIM={(818.72,75.55):('y0',75.8),(932.24,75.55):('y0',75.8),(818.72,-3.83):('y1',0.3),(932.24,-3.83):('y1',0.3),
          (796.0,49.37):('y0',49.59),(954.97,12.82):('y1',26.51)}
    for i in IT:
        if i['m']!='glass': continue
        x0,y0,x1,y1=W(i['b']); k=(round(x0,2),round(y0,2))
        if k in TRIM:
            f,v=TRIM[k]; i['b']=list(i['b'])
            if f=='y0': i['b'][1]=v-G[1]
            else: i['b'][4]=v-G[1]
    NEW=[('clt',805,75.3,819.01,75.8),('skin',805,75.05,819.01,75.3),
         ('clt',805,0.3,819.01,0.8),('skin',805,0.8,819.01,1.05),
         ('clt',931.99,75.3,945.99,75.8),('skin',931.99,75.05,945.99,75.3),
         ('clt',931.99,0.3,945.99,0.8),('skin',931.99,0.8,945.99,1.05),
         ('clt',795.75,49.09,806.75,49.59),('skin',795.5,48.84,807.0,49.09),('clt',806.25,49.59,806.75,56.57),('skin',806.75,49.09,807.0,56.57),
         ('clt',944.25,26.51,955.25,27.01),('skin',944.0,27.01,955.5,27.26),('clt',944.25,19.53,944.75,26.51),('skin',944.0,19.53,944.25,27.01)]
    WL=WL+[dict(m=m,b=_pb(x0,y0,x1,y1),top=1) for m,x0,y0,x1,y1 in NEW]
# ---- v28 (Cindi 2026-12-03 F4 markup: blue = wall, red = window)
if FLOOR=='F4':
    REM=[(805.2,39.8,805.8,51.46),(804.9,39.8,805.3,40.2),            # 4B-1 east glass below door + corner band
         (795.4,39.0,806.1,39.95),                                      # 4B-1 south: solid wall -> window (clt/skin/bands)
         (805.2,15.6,805.8,27.36),                                      # 4B-2 east glass below door
         (944.9,40.0,945.8,51.66),                                      # 4B-6 west glass below door
         (944.9,15.6,945.8,27.36),(945.3,15.3,955.2,15.7),              # 4B-7 west + south glass
         (850.2,48.0,851.1,53.48),(850.6,48.0,860.4,48.4),              # 4B-3 west lower + south glass
         (850.2,67.0,860.8,67.85),                                      # 4B-3 north: solid wall -> window
         (871.0,40.2,885.2,40.7),                                       # 4B-4 north glass
         (813.7,-0.8,821.1,-0.3)]                                       # 6B-1 north glass over the bunks
    KEEPM=('glass','metal','band','clt','skin')
    def _gone4(i):
        if i['m'] not in KEEPM: return False
        x0,y0,x1,y1=W(i['b']); cx,cy=(x0+x1)/2,(y0+y1)/2
        if i['m'] in ('clt','skin'):   # only the two faces turning into windows
            return any(a<=x0+0.01 and x1<=c+0.01 and b<=y0+0.01 and y1<=d+0.01 for a,b,c,d in [(795.4,39.0,806.1,39.9),(850.2,67.0,860.8,67.85)]) and (x1-x0)>5
        return any(a<=cx<=c and b<=cy<=d for a,b,c,d in REM)
    IT=[i for i in IT if not _gone4(i)]; WL=[w for w in WL if not _gone4(w)]
    TRIM={(954.97,15.53):('y0',15.755),(885.02,31.08):('y1',40.3),(820.94,-10.92):('y1',-0.7),(796.0,39.85):('y0',39.63)}
    for i in IT:
        if i['m']!='glass': continue
        x0,y0,x1,y1=W(i['b']); k=(round(x0,2),round(y0,2))
        if k in TRIM:
            f,v=TRIM[k]; i['b']=list(i['b'])
            if f=='y0': i['b'][1]=v-G[1]
            else: i['b'][4]=v-G[1]
    NEW4=[('clt',805.25,39.6,805.75,51.45),('skin',805.75,39.85,806.0,51.45),                    # 4B-1 east
          ('clt',805.25,15.53,805.75,27.35),('skin',805.75,15.005,806.0,27.35),                  # 4B-2 east
          ('clt',945.25,40.05,945.75,51.65),('skin',945.0,40.05,945.25,51.65),                   # 4B-6 west
          ('clt',945.25,15.255,945.75,27.35),('skin',945.0,15.005,945.25,27.35),                 # 4B-7 west
          ('clt',945.75,15.255,955.25,15.755),('skin',945.25,15.005,955.5,15.255),               # 4B-7 south
          ('clt',850.5,47.955,851.0,53.47),('skin',850.25,47.705,850.5,53.47),                   # 4B-3 west
          ('clt',851.0,47.955,860.5,48.455),('skin',850.5,47.705,860.75,47.955),                 # 4B-3 south
          ('clt',871.0,40.3,885.3,40.8),('skin',871.0,40.8,885.55,41.05),                        # 4B-4 north
          ('clt',813.74,-0.7,821.21,-0.2),('skin',813.74,-0.2,821.46,0.05)]                      # 6B-1 north
    WL=WL+[dict(m=m,b=_pb(x0,y0,x1,y1),top=1) for m,x0,y0,x1,y1 in NEW4]
    # new windows = the designed window assembly (glass 6in in, white metal posts/mullion, spruce frame bands, curtain track + curtains)
    # copied from the matching unit end: 4B-2 south end -> 4B-1 south end (+24.1 y); 4B-3 south end mirrored -> 4B-3 north end
    def _src(zone):
        a,b,c,d=zone; out=[]
        for i in S['items']:
            bb=i['b']
            if -12.8<=bb[2]<=-2.5 and i['m'] in ('glass','metal','band','chrome') and a<=(bb[0]+bb[3])/2+G[0]<=c and b<=(bb[1]+bb[4])/2+G[1]<=d: out.append(i)
        return out
    def _srcc(zone):
        a,b,c,d=zone
        return [cu for cu in S['curtains'] if -12.5<cu['z0']<-11 and a<=(cu['p'][0]+cu['q'][0])/2+G[0]<=c and b<=(cu['p'][1]+cu['q'][1])/2+G[1]<=d]
    def _ty(y,mode,v): return y+v if mode=='shift' else v-y
    NEWI=[]; NEWC=[]
    for zone,mode,v in (((795.3,14.9,806.2,16.3),'shift',24.1),((850.1,47.6,860.9,49.0),'mirror',115.505)):
        for i in _src(zone):
            bb=list(i['b']); y0,y1=bb[1]+G[1],bb[4]+G[1]; ny=sorted([_ty(y0,mode,v),_ty(y1,mode,v)])
            NEWI.append(dict(m=i['m'],b=[bb[0],ny[0]-G[1],bb[2],bb[3],ny[1]-G[1],bb[5]]))
        for cu in _srcc(zone):
            NEWC.append(dict(p=[cu['p'][0],_ty(cu['p'][1]+G[1],mode,v)-G[1]],q=[cu['q'][0],_ty(cu['q'][1]+G[1],mode,v)-G[1]],z0=cu['z0'],z1=cu['z1']))
    IT=IT+[i for i in NEWI if ZF-0.8<=i['b'][2]<=ZF+9.5]
    # drop curtain stacks that belonged to the glass that is now wall
    _CREM=[(804.6,39.8,805.8,51.5),(804.6,15.4,805.8,27.4),(944.9,40.0,946.2,51.7),(944.9,15.0,946.2,27.4),(945.0,15.0,955.3,16.2),
           (850.2,47.6,851.3,53.5),(850.2,47.6,860.8,49.0),(870.9,39.7,885.3,40.8),(813.6,-1.3,821.2,-0.2)]
    S['curtains']=[cu for cu in S['curtains'] if not (-12.5<cu['z0']<-11 and any(a<=(cu['p'][0]+cu['q'][0])/2+G[0]<=c and b<=(cu['p'][1]+cu['q'][1])/2+G[1]<=d for a,b,c,d in _CREM))]+NEWC
# ---- v29 (Cindi 2026-12-03 F3 markup: blue = wall, red = window; the ADA rooms get the same designed window)
if FLOOR=='F3':
    def _cin(i,boxes):
        x0,y0,x1,y1=W(i['b']); cx,cy=(x0+x1)/2,(y0+y1)/2
        return any(a<=cx<=c and b<=cy<=d for a,b,c,d in boxes)
    # ADA-1 / ADA-2: old 4 ft pop-out + east end wall -> the private rooms' whole-end window (copied from P-6 / P-5, same y)
    ADAEND=[(814.8,77.6,816.8,87.5),(814.8,-11.4,816.8,-1.5)]
    R4=[(870.6,48.6,870.95,56.46),(870.2,56.1,871.05,56.47),                 # 4B-8 west glass below the door -> wall
        (870.6,48.8,880.4,49.1),                                             # south glass -> wall
        (880.1,48.9,880.4,62.7),(879.9,62.6,880.8,63.0),                     # east glass (lower) + head jamb
        (879.9,62.9,880.8,68.6),(870.2,67.7,880.8,68.6)]                     # east upper + north end walls (become window)
    def _g3(i):
        if i['m'] in ('clt','skin','skinflat','glass','metal','band','chrome') and _cin(i,ADAEND): return True
        if i['m'] in ('glass','metal','band') and _cin(i,R4[:5]): return True
        if i['m'] in ('clt','skin') and _cin(i,R4[5:]):
            x0,y0,x1,y1=W(i['b']); return (x1-x0)>3 or x0>879.8
        return False
    IT=[i for i in IT if not _g3(i)]; WL=[w for w in WL if not _g3(w)]
    NEWI=[]
    for zone,dx in (((952.3,77.0,956.0,88.1),815.67-955.5),((952.3,-12.0,956.0,-0.9),815.67-955.5)):
        for i in S['items']:
            bb=i['b']
            if not (-0.8<=bb[2]<=9.5) or i['m'] not in ('glass','metal','band','chrome'): continue
            x0,y0,x1,y1=bb[0]+G[0],bb[1]+G[1],bb[3]+G[0],bb[4]+G[1]
            if zone[0]<=(x0+x1)/2<=zone[2] and zone[1]<=(y0+y1)/2<=zone[3] and x0>954.0:     # skip the window seat
                NEWI.append(dict(m=i['m'],b=[bb[0]+dx,bb[1],bb[2],bb[3]+dx,bb[4],bb[5]]))
    NEWC=[]
    for cu in S['curtains']:
        x=(cu['p'][0]+cu['q'][0])/2+G[0]; y=(cu['p'][1]+cu['q'][1])/2+G[1]
        if 954<x<956 and (77<y<88 or -12<y<-1): NEWC.append(dict(p=[cu['p'][0]+815.67-955.5,cu['p'][1]],q=[cu['q'][0]+815.67-955.5,cu['q'][1]],z0=cu['z0'],z1=cu['z1']))
    # 4B-8: walls on the west (below door), south and east (lower); window wraps the NE corner over the bunks (north end from the WC partition)
    W3=[('clt',870.5,48.7,871.0,56.45),('skin',870.25,48.45,870.5,56.45),
        ('clt',871.0,48.7,880.5,49.2),('skin',870.5,48.45,880.75,48.7),
        ('clt',880.0,49.2,880.5,57.0),('skin',880.5,48.7,880.75,57.0),
        ('clt',870.5,67.8,874.33,68.3),('skin',870.25,68.3,874.33,68.55)]
    WL=WL+[dict(m=m,b=_pb(x0,y0,x1,y1),top=1) for m,x0,y0,x1,y1 in W3]
    G3=[('band',879.98,57.0,880.75,57.28),('glass',880.22,57.28,880.25,68.02),('metal',880.17,62.57,880.3,62.73),('metal',880.16,67.95,880.32,68.11),
        ('glass',874.61,68.02,880.22,68.05),('band',874.33,67.78,874.61,68.55),('metal',877.33,67.97,877.49,68.1)]
    NEWI+=[dict(m=m,b=_pb(x0,y0,x1,y1)) for m,x0,y0,x1,y1 in G3]
    IT=IT+NEWI
    S['curtains']=[cu for cu in S['curtains'] if not (869<(cu['p'][0]+cu['q'][0])/2+G[0]<882 and 47<(cu['p'][1]+cu['q'][1])/2+G[1]<70) and not (814<(cu['p'][0]+cu['q'][0])/2+G[0]<817.5)]+NEWC+[
        dict(p=[880.1-G[0],57.5-G[1]],q=[880.1-G[0],58.3-G[1]],z0=0.25,z1=7),dict(p=[880.1-G[0],66.9-G[1]],q=[880.1-G[0],67.7-G[1]],z0=0.25,z1=7),
        dict(p=[874.8-G[0],67.9-G[1]],q=[875.6-G[0],67.9-G[1]],z0=0.25,z1=7),dict(p=[879.0-G[0],67.9-G[1]],q=[879.8-G[0],67.9-G[1]],z0=0.25,z1=7)]
cutp=lambda i:i['b'][2]<=ZC<i['b'][5]
def owner(x,y):
    for k,(a,b,c,d) in UNITS.items():
        if a-0.3<=x<=c+0.3 and b-0.3<=y<=d+0.3: return k
inunit=lambda x,y:any(a-0.3<=x<=c+0.3 and b-0.3<=y<=d+0.3 for a,b,c,d in UNITS.values())
for k,(a,b,c,d) in UNITS.items(): ax.add_patch(Rectangle((a,b),c-a,d-b,fc='white',ec='none',zorder=3.5))

def R(x0,y0,x1,y1,r=0.0,fc='white',ec=FL,lw=FLW,z=6,**kw):
    if r>0: ax.add_patch(FancyBboxPatch((x0,y0),x1-x0,y1-y0,boxstyle=f'round,pad=0,rounding_size={min(r,(x1-x0)/2,(y1-y0)/2)}',fc=fc,ec=ec,lw=lw,zorder=z,**kw))
    else: ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fc=fc,ec=ec,lw=lw,zorder=z,**kw))
def Ln(xs,ys,lw=FLW*0.8,c=FL,z=6.05,ls='-'): ax.plot(xs,ys,color=c,lw=lw,zorder=z,ls=ls,solid_capstyle='butt')

def furn(i,z):
    m=i['m']; x0,y0,x1,y1=W(i['b']); dx,dy=x1-x0,y1-y0; lo,hi=min(dx,dy),max(dx,dy); h=i['b'][5]-ZF; ht=i['b'][5]-i['b'][2]
    cx,cy=(x0+x1)/2,(y0+y1)/2
    if m=='linen':
        if hi<=2.6 and lo<=1.4 and ht<=0.65:                     # pillow: soft rounded, with a seam
            R(x0+0.03,y0+0.03,x1-0.03,y1-0.03,r=0.32*lo,z=z,lw=FLW)
            if dx>dy: Ln([x0+0.25,x1-0.25],[cy,cy],lw=0.25,z=z+0.01)
            else: Ln([cx,cx],[y0+0.25,y1-0.25],lw=0.25,z=z+0.01)
        elif hi<=1.3: R(x0,y0,x1,y1,r=0.12,z=z)                   # folded linen stack
        else: R(x0,y0,x1,y1,r=0.18,z=z,lw=FLW)                   # mattress / sheet
    elif m=='duvet':
        R(x0,y0,x1,y1,r=0.2,z=z,lw=FLW)
        # turn-down at the head end (side facing the pillows)
        P=[p for p in IT if p['m']=='linen' and max(p['b'][3]-p['b'][0],p['b'][4]-p['b'][1])<=2.6]
        best=None
        for p in P:
            px,py=(p['b'][0]+p['b'][3])/2+G[0],(p['b'][1]+p['b'][4])/2+G[1]
            d=abs(px-cx)+abs(py-cy)
            if d<6 and (best is None or d<best[0]): best=(d,px,py)
        if best:
            _,px,py=best; f=0.85
            if abs(px-cx)/max(dx,0.1)>abs(py-cy)/max(dy,0.1):
                xe=x1-f if px>cx else x0+f; Ln([xe,xe],[y0+0.06,y1-0.06],lw=0.4,z=z+0.01)
                xs=x1 if px>cx else x0
                ax.add_patch(MPoly([(xe,y0+0.06),(xe,y0+0.06+1.1),(xe+(-1 if px>cx else 1)*0.9,y0+0.06)],fc='white',ec=FL,lw=0.35,zorder=z+0.02))
            else:
                ye=y1-f if py>cy else y0+f; Ln([x0+0.06,x1-0.06],[ye,ye],lw=0.4,z=z+0.01)
                ax.add_patch(MPoly([(x0+0.06,ye),(x0+0.06+1.1,ye),(x0+0.06,ye+(-1 if py>cy else 1)*0.9)],fc='white',ec=FL,lw=0.35,zorder=z+0.02))
    elif m=='throw':
        if hi<=1.3: R(x0,y0,x1,y1,r=0.12,z=z); return
        R(x0,y0,x1,y1,r=0.08,z=z,lw=0.35)
        if dx>dy:
            for f in (0.3,0.7): Ln([x0+0.1,x1-0.1],[y0+dy*f]*2,lw=0.22,z=z+0.01)
        else:
            for f in (0.3,0.7): Ln([x0+dx*f]*2,[y0+0.1,y1-0.1],lw=0.22,z=z+0.01)
    elif m=='cushion': R(x0,y0,x1,y1,r=0.3,z=z)
    elif m=='rug': R(x0,y0,x1,y1,r=0.15,z=z,ls=(0,(2,1.5)),lw=0.35,fc='none')
    elif m=='basin':
        if h<1.9 and lo>0.5:                                       # wall-hung WC bowl
            if dx>dy:
                wall_left = any(abs(x0-(W(w['b'])[2]))<0.3 for w in WL)
            R(x0,y0,x1,y1,r=0.45*lo,z=z,lw=0.5)
            R(x0+0.12,y0+0.12,x1-0.12,y1-0.12,r=0.38*lo,z=z+0.01,lw=0.3)
        elif lo<=0.3: R(x0,y0,x1,y1,z=z,lw=0.45)                    # cistern plate
        else:                                                      # sink basin + drain
            R(x0,y0,x1,y1,r=0.3*lo,z=z,lw=0.5); R(x0+0.1,y0+0.1,x1-0.1,y1-0.1,r=0.25*lo,z=z+0.01,lw=0.3)
            ax.add_patch(Circle((cx,cy),0.05,fc='white',ec=FL,lw=0.3,zorder=z+0.02))
    elif m=='mosaicfloor':                                         # shower pan: tile grid + drain
        z=5.9   # v70 (Cindi: "tile pattern below all the furniture in the bathrooms"): floor tiles under every fixture
        R(x0,y0,x1,y1,z=z,lw=0.45)
        for xx in np.arange(x0+0.33,x1-0.05,0.33): Ln([xx,xx],[y0,y1],lw=0.12,c='#9a9a9a',z=z+0.01)
        for yy in np.arange(y0+0.33,y1-0.05,0.33): Ln([x0,x1],[yy,yy],lw=0.12,c='#9a9a9a',z=z+0.01)
        ax.add_patch(Circle((cx,cy),0.16,fc='white',ec=FL,lw=0.4,zorder=z+0.02))
    elif m=='slat':
        R(x0,y0,x1,y1,z=z,lw=0.4,fc=FW)
        if lo>0.5:
            if dx>dy:
                for yy in np.arange(y0+0.2,y1-0.1,0.22): Ln([x0+0.05,x1-0.05],[yy,yy],lw=0.2,z=z+0.01)
            else:
                for xx in np.arange(x0+0.2,x1-0.1,0.22): Ln([xx,xx],[y0+0.05,y1-0.05],lw=0.2,z=z+0.01)
    elif m=='cane': R(x0,y0,x1,y1,z=z,lw=0.4,hatch='xxxxxx',fc=FW)
    elif m=='shade':
        if 0.45<lo<0.7 and h<3.2:                                  # table lamp
            ax.add_patch(Circle((cx,cy),lo/2,fc='white',ec=FL,lw=0.4,zorder=z))
            Ln([cx-lo*0.35,cx+lo*0.35],[cy-lo*0.35,cy+lo*0.35],lw=0.3,z=z+0.01); Ln([cx-lo*0.35,cx+lo*0.35],[cy+lo*0.35,cy-lo*0.35],lw=0.3,z=z+0.01)
    elif m in ('oak','counter','birchbase','drawer','chrome'):
        if m=='chrome' and not (lo<0.2 and hi>0.3): return
        if m=='drawer': Ln([x0,x1] if dx>dy else [cx,cx],[cy,cy] if dx>dy else [y0,y1],lw=0.3,z=z); return
        R(x0,y0,x1,y1,z=z,lw=FLW if lo>0.3 else 0.35,fc=FW if m in ('oak','birchbase','counter') else 'white')
        if m=='counter' and lo>1.0 and hi>3: Ln([x0+0.08,x1-0.08] if dx>dy else [x0+0.12]*2,[y0+0.12]*2 if dx>dy else [y0+0.08,y1-0.08],lw=0.2,z=z+0.01)

FURN=('linen','duvet','throw','cushion','rug','basin','mosaicfloor','slat','cane','shade','oak','counter','birchbase','drawer')
items=[i for i in IT if i['m'] in FURN and i['b'][2]<ZC and inunit(*W(i['b'])[:2])]   # RCP v3 (Erickson): furniture back, as in the plan
for n,i in enumerate(sorted(items,key=lambda i:(i['b'][5],i['m']=='linen'))):
    _k0=len(ax.patches); furn(i,6+n*0.0001)
    if i['m'] in ('linen','duvet','throw','cushion','rug'):
        for _p in ax.patches[_k0:]:
            _p.set_gid('soft')
            if _p.get_facecolor()[:3]==(1.0,1.0,1.0): _p.set_facecolor(SOFT)

def _half(x0,y0,x1,y1):
    if x1-x0>=y1-y0: c=(y0+y1)/2; t=(y1-y0)/4; return x0,c-t,x1,c+t
    c=(x0+x1)/2; t=(x1-x0)/4; return c-t,y0,c+t,y1
for i in IT:
    if i['m']=='frost' and cutp(i): R(*_half(*W(i['b'])),fc='#F7F7F4',ec='#4E5661',lw=0.45,z=7)
_GUIDE=[W(w['b']) for w in WL if w['m']=='clt' and cutp(w)]+[W(i['b']) for i in IT if i['m'] in ('frost','clt') and cutp(i)]
_BLOCK=[W(i['b']) for i in IT if i['m'] in ('linen','duvet','oak','counter','basin','mosaicfloor','slat','birchbase') and i['b'][2]<ZC]
def _cover(seg,horiz,c,others):
    a,b=seg; tot=0
    for o in others:
        oa,ob,oc0,oc1=(o[0],o[2],o[1],o[3]) if horiz else (o[1],o[3],o[0],o[2])
        if oc0-0.35<=c<=oc1+0.35: tot+=max(0,min(b,ob)-max(a,oa))
    return tot
SLIDERS=[]
for i in IT:
    if i['m']!='frostdoor' or not cutp(i): continue
    x0,y0,x1,y1=W(i['b']); hz=(x1-x0)>=(y1-y0)
    a,b=(x0,x1) if hz else (y0,y1); c=(y0+y1)/2 if hz else (x0+x1)/2; w=b-a
    oth=[g for g in _GUIDE if not (abs(g[0]-x0)<1e-3 and abs(g[1]-y0)<1e-3)]
    L=_cover((a-w,a),hz,c,oth); Rr=_cover((b,b+w),hz,c,oth)
    if max(L,Rr)>=0.8*w: side=-1 if L>=Rr else 1; new=False
    else:
        def clash(seg):
            sb=sbox(seg[0],c-0.6,seg[1],c+0.6) if hz else sbox(c-0.6,seg[0],c+0.6,seg[1])
            return sum(sb.intersection(sbox(*q)).area for q in _BLOCK)
        side=-1 if clash((a-w,a))<=clash((b,b+w)) else 1; new=True
    if FLOOR=='F3' and not hz and abs(c-874.165)<0.05: side=-1; new=True   # v58: pocket slides south on the room side
    SLIDERS.append((hz,a,b,c,w,side,new))
for hz,a,b,c,w,side,new in []:   # RCP v1: no door leaves
    t=0.03; o=0.075                                  # half-thickness panel, offset to the face of the wall it slides along
    pa,pb=(a-w,a) if side<0 else (b,b+w)
    if new:                                          # no wall there: a fixed frosted pocket panel for the door to slide behind
        r=(pa,c-t,pb,c+t) if hz else (c-t,pa,c+t,pb); R(*r,fc='#F7F7F4',ec='#4E5661',lw=0.45,z=7)
    r=(a,c+o-t,b,c+o+t) if hz else (c+o-t,a,c+o+t,b); R(*r,fc='white',ec=K,lw=0.55,z=10.6)
    r=(pa,c+o-t,pb,c+o+t) if hz else (c+o-t,pa,c+o+t,pb); R(*r,fc='none',ec=K,lw=0.4,z=10.6,ls=(0,(2,1.5)))
    if hz: Ln([min(a,pa),max(b,pb)],[c+o+t+0.05]*2,lw=0.25,c=K,z=10.6)
    else: Ln([c+o+t+0.05]*2,[min(a,pa),max(b,pb)],lw=0.25,c=K,z=10.6)
for c in S['curtains']:
    if ZF-0.5<=c['z0']<=ZF+1: Ln([c['p'][0]+G[0],c['q'][0]+G[0]],[c['p'][1]+G[1],c['q'][1]+G[1]],lw=0.5,c='#777',z=7,ls=(0,(1.2,1.2)))

# walls: black CLT with white lamella lines; skin = wave line
def lamella(x0,y0,x1,y1):
    if x1-x0>=y1-y0:
        for f in (1/3,2/3): yy=y0+(y1-y0)*f; ax.plot([x0+0.04,x1-0.04],[yy,yy],color='#E4E0D9',lw=0.35,zorder=9.7)
    else:
        for f in (1/3,2/3): xx=x0+(x1-x0)*f; ax.plot([xx,xx],[y0+0.04,y1-0.04],color='#E4E0D9',lw=0.35,zorder=9.7)
def wave(x0,y0,x1,y1,c='#5E6973',lw=0.4):
    if x1-x0>=y1-y0:
        t=np.arange(x0,x1,0.04); yc=(y0+y1)/2; A=(y1-y0)*0.8; ax.plot(t,yc+A*np.sin(2*np.pi*(t-x0)/0.6),color=c,lw=lw,zorder=8.5)
    else:
        t=np.arange(y0,y1,0.04); xc=(x0+x1)/2; A=(x1-x0)*0.8; ax.plot(xc+A*np.sin(2*np.pi*(t-y0)/0.6),t,color=c,lw=lw,zorder=8.5)
for w in WL+[i for i in IT if i['m']=='clt']:
    if not cutp(w): continue
    x0,y0,x1,y1=W(w['b'])
    if not inunit((x0+x1)/2,(y0+y1)/2): continue
    if w['m']=='clt':
        ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fc=CLTW,ec=CLTE,lw=0.3,zorder=9.6 if w.get('top') else 8))
        if min(x1-x0,y1-y0)>0.3: lamella(x0,y0,x1,y1)
    elif w['m'] in ('skin','skinflat'):
        _k=owner((x0+x1)/2,(y0+y1)/2); _c=ucol(cf['types'].get(_k,'')) if _k else '#E9E2D5'
        ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fc='white',ec='none',zorder=8.45)); wave(x0,y0,x1,y1,c=_c,lw=1.6)   # v73 (Cindi: 'thicker line that comes a bit out of the border, thicker stroke'): amplitude 0.8 x band (pokes ~0.14 ft past the skin), stroke doubled   # v55: unit colour as stroke, no fill, double stroke
# v64 (Cindi: "redraw all these windows and mullions. the glass is triple, reference real triple glass thicknesses and mullions"):
# triple IGU 4-16-4-16-4 mm = 44 mm (1 3/4") overall, drawn as 3 panes; mullions/jambs = timber-aluminium triple-glazing
# frame, 4 1/2" sightline x 4 3/4" deep, cut = wall poche with black outline. Glass sits mid-depth in the frame.
IGU=1.75/12; PANE=0.157/12; MSL=1.875/12; MDP=6.0/12   # v74 (Cindi: "mullions slightly thinner, like by 0.25"): sightline 2 1/2" -> 1 7/8" (25% thinner)
#   # v67 (Cindi: "mullions rectangle not square"): 2 1/2" sightline x 6" deep, long side across the glass
_GL=[g for g in IT if g['m']=='glass' and cutp(g)]
def _tg(x0,y0,x1,y1):
    hz=(x1-x0)>=(y1-y0); c=(y0+y1)/2 if hz else (x0+x1)/2
    a,b=(x0,x1) if hz else (y0,y1)
    r=(a,c-IGU/2,b,c+IGU/2) if hz else (c-IGU/2,a,c+IGU/2,b)
    ax.add_patch(Rectangle((r[0],r[1]),r[2]-r[0],r[3]-r[1],fc='white',ec='none',zorder=9))
    for o in (-IGU/2+PANE/2,0,IGU/2-PANE/2):
        if hz: ax.plot([a,b],[c+o,c+o],color=K,lw=0.3,zorder=9.05,solid_capstyle='butt')
        else: ax.plot([c+o,c+o],[a,b],color=K,lw=0.3,zorder=9.05,solid_capstyle='butt')
def _mull(x0,y0,x1,y1):
    cx,cy=(x0+x1)/2,(y0+y1)/2
    # depth runs across the glass line: find the nearest glass to orient
    g=min(_GL,key=lambda g:sbox(*W(g['b'])).distance(Point(cx,cy))); gx0,gy0,gx1,gy1=W(g['b']); hz=(gx1-gx0)>=(gy1-gy0)
    if hz: cy=(gy0+gy1)/2; w,h=MSL,MDP
    else: cx=(gx0+gx1)/2; w,h=MDP,MSL
    ax.add_patch(Rectangle((cx-w/2,cy-h/2),w,h,fc='white',ec=K,lw=0.6,zorder=9.25))
# v71: shared mullion helper (same section everywhere): hz = glass runs along x
_MDONE=[]
def _mullr(cx,cy,hz):
    if any(abs(cx-a)<0.4 and abs(cy-b)<0.4 for a,b in _MDONE): return   # v75: no doubled mullion at door jambs
    _MDONE.append((cx,cy))
    w,h=(MSL,MDP) if hz else (MDP,MSL)
    ax.add_patch(Rectangle((cx-w/2,cy-h/2),w,h,fc='white',ec=K,lw=0.6,zorder=9.25))
# v71: flat polycarbonate on F1/F2 rooms = thin stroke in its colour, no fill (as the unit skins since v55)
def polyline(U,cuts):
    from shapely.ops import unary_union as _u2
    ln=U.buffer(-0.075,join_style=2).boundary
    if cuts: ln=ln.difference(_u2(cuts).buffer(0.02))
    for l in getattr(ln,'geoms',[ln]):
        if l.is_empty or l.length<0.2: continue
        x,y=l.xy; ax.plot(x,y,color='#A7B0B8',lw=0.8,zorder=8.45,solid_capstyle='butt')
for i in IT:
    if not cutp(i): continue
    if i['m']=='band': R(*W(i['b']),fc='white',ec=K,lw=0.5,z=9)
    if i['m']=='glass': _tg(*W(i['b']))
    if i['m']=='metal':
        _mb=W(i['b'])
        if any(sbox(*_mb).distance(sbox(*W(g['b'])))<0.15 for g in _GL): _mull(*_mb)
        else: R(*_mb,fc='white',ec=K,lw=0.5,z=9.2)
for k,(a,b,c,d) in UNITS.items(): ax.add_patch(Rectangle((a,b),c-a,d-b,fc='none',ec=K,lw=0.6,zorder=9.5))

# doors: leaf + swing (entry and interior)
def owner(x,y):
    for k,(a,b,c,d) in UNITS.items():
        if a-0.3<=x<=c+0.3 and b-0.3<=y<=d+0.3: return k
# RCP v1: door openings = head only (thin double line across the wall), no leaf or swing
for i in IT:
    if i['m']!='door' or not cutp(i): continue
    x0,y0,x1,y1=W(i['b']); cx,cy=(x0+x1)/2,(y0+y1)/2
    if not owner(cx,cy): continue
    if x1-x0>y1-y0: R(x0,cy-0.25,x1,cy+0.25,fc='white',ec=K,lw=0.45,z=10)
    else: R(cx-0.25,y0,cx+0.25,y1,fc='white',ec=K,lw=0.45,z=10)

# v30: Floor 2 designed rooms + library
if FLOOR=='F2': exec(open(HERE+'f2_rooms_draw_v71.py').read())
if FLOOR=='F1': exec(open(HERE+'f1_draw_v76.py').read())   # v41: whole F1 designed plan
# cores
for m in C['mass']:
    bb=m['b']
    if bb[2]<=CUT<bb[5] and ('STAIR' in m['layer'] or 'ELEVATOR' in m['layer']):
        draw_core(m['layer'],bb)
# labels
exec(open(STYLE).read())
exec(open(os.environ.get('RCP_LAYER',HERE+'rcp_layer.py')).read())   # RCP v1: ceilings, fixtures, canopies
OUT=OUTDIR+f"Floor_{FLOOR[1]}_RCP_overlay_v6.png"
fig.savefig(OUT,dpi=int(os.environ.get("DPI","100")),transparent=True); print('ok',OUT)
