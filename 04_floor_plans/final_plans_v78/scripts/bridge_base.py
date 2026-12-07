# Floor plans v1 (F3, F4, F5): one sheet per floor, black and white, detailed furniture linework,
# accurate ruin section cut (sliced from the masonry meshes in Design V Site Model_pines_2.1_v12.3dm),
# grey bridges with no outline, structural grid, info strip under the plan.
# usage: python3 floor_plan.py F3|F4|F5
import json,pickle,sys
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
HERE='/mnt/project-files/floor_plans_v1/'
G=(875.5,38.0)
C=json.load(open('/mnt/project-files/private_rooms_v1/site_v33/ctx_f5.json'))
RZ=pickle.load(open(HERE+'data/ruin_zones.pkl','rb'))
sys.path.insert(0,HERE+'data'); from ruin_offset import offset as _ro
RZ={k:{kk:_ro(vv) for kk,vv in v.items()} for k,v in RZ.items()}
K='#111111'; FL='#4a4a4a'; FLW=0.42

# ------------------------------------------------------------------ floor configs
CFG={
 'F3':dict(name='3RD FLOOR PLAN',lvl=24,scene=HERE+'data/scene_f3.json',ZF=0.0,
   deck=lambda: unary_union([pickle.load(open(HERE+'data/deck_f3.pkl','rb')),sbox(805.92,-1.45,810.92,3.6),sbox(805.92,72.5,810.92,77.55)]).buffer(0.01).buffer(-0.01),
   units={'ADA-1':(795.5,-11.45,815.84,-1.45),'ADA-2':(795.5,77.55,815.84,87.55),'P-5':(935.157,77.55,955.5,87.55),'P-6':(935.157,-11.45,955.5,-1.45),'4B-8':(870.25,47.7,880.75,67.8)},
   types={'ADA-1':'ADA PRIVATE','ADA-2':'ADA PRIVATE','P-5':'SINGLE PRIVATE','P-6':'SINGLE PRIVATE','4B-8':'4-BED BUNK'},
   lab={'ADA-1':(805.6,-6.2),'ADA-2':(805.6,82.4),'P-5':(946.5,79.7),'P-6':(946.5,-3.4),'4B-8':(875.0,61.3)}),
 'F4':dict(name='4TH FLOOR PLAN',lvl=36,scene=HERE+'data/scene_f4_f5.json',ZF=-12.0,
   deck=lambda: pickle.load(open(HERE+'data/deck_f4.pkl','rb')),
   units={'4B-1':(795.5,39.105,806,59.2),'4B-2':(795.5,15.005,806,35.1),'4B-6':(945,39.305,955.5,59.4),'4B-7':(945,15.005,955.5,35.1),
       'P-1':(795.5,61.883,815.843,71.883),'P-2':(805.157,77.55,825.5,87.55),'P-3':(934.557,61.883,954.9,71.883),'P-4':(934.557,4.05,954.9,14.05),
       '6B-1':(798.05,-11.45,821.46,0.05),'6B-2':(919.85,76.05,943.26,87.55),'SR-1':(814.833,9.55,825.5,30.55),'SR-2':(926.5,-11.45,947.5,-0.783),
       '4B-3':(850.25,47.705,860.75,67.8),'4B-4':(865.45,30.55,885.55,41.05),'4B-5':(888.25,48.455,898.75,68.55)},
   types={'4B-1':'4-BED BUNK','4B-2':'4-BED BUNK','4B-6':'4-BED BUNK','4B-7':'4-BED BUNK','4B-4':'4-BED BUNK','4B-3':'QUEEN ROOM','4B-5':'QUEEN ROOM',
       'P-1':'SINGLE PRIVATE','P-2':'SINGLE PRIVATE','P-3':'SINGLE PRIVATE','P-4':'TWIN PRIVATE','6B-1':'6-BED DORM','6B-2':'6-BED DORM','SR-1':'SHOWERS','SR-2':'SHOWERS'},
   lab={'4B-1':(800.75,49.0),'4B-2':(800.75,25.0),'4B-6':(950.25,49.3),'4B-7':(950.25,25.0),'P-1':(806.0,67.3),'P-2':(815.0,82.9),'P-3':(944.3,67.3),'P-4':(944.3,8.4),
       '6B-1':(812.0,-5.4),'6B-2':(932.0,81.6),'SR-1':(820.2,20.0),'SR-2':(937.0,-5.6),'4B-3':(855.5,57.3),'4B-4':(875.5,35.8),'4B-5':(893.5,58.6)}),
 'F5':dict(name='5TH FLOOR (TOP) PLAN',lvl=48,scene=HERE+'data/scene_f4_f5.json',ZF=0.0,
   deck=lambda: unary_union([pickle.load(open(HERE+'data/deck_f5_e.pkl','rb')),pickle.load(open(HERE+'data/deck_f5_w.pkl','rb'))]),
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
CFG['F2']=dict(name='2',lvl=12,scene=None,ZF=0.0,deck=lambda: pickle.load(open(HERE+'data/deck_f2.pkl','rb')),units={},types={},lab={},
  rooms={'Guest Kitchen':'201','FITNESS CENTER':'202','LOCKER ROOMS':'203','JANITORS ROOM':'204','PUBLIC BATHROOM 1':['205','206'],'GENERAL STORAGE':'207',
         'LAUNDRY ROOM':'208','HOUSEKEEPING':'209','work study lounge':['110','210']})
cf=CFG[FLOOR]; ZF=cf['ZF']; ZC=ZF+4.0; LV=cf['lvl']; CUT=LV+4
UNITS=cf['units']
S=json.load(open(cf['scene'])) if cf['scene'] else {'items':[],'walls':[],'curtains':[]}; deck=cf['deck']()
X0,X1,Y0,Y1=783,966,-25,100

fig=plt.figure(figsize=(30,21)); ax=fig.add_axes([0.03,0.03,0.94,0.90])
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
    ax.plot([x,x],[Y0+3.2,Y1-3.2],color='#9a9a9a',lw=0.45,ls=(0,(14,3,2,3)),zorder=0.5)
for j,y in enumerate(GY):
    ax.plot([X0+3.2,X1-3.2],[y,y],color='#9a9a9a',lw=0.45,ls=(0,(14,3,2,3)),zorder=0.5)

# ------------------------------------------------------------------ ruin (section cut from the 3D model)
rz=RZ[LV]
fillgeom(rz['beyond'],fc='none',ec='#8a8a8a',lw=0.6,zorder=1)
fillgeom(rz['low'],fc='#d2d2d2',ec='#3a3a3a',lw=0.5,zorder=3.2)
fillgeom(rz['cut'],fc='#7a7a7a',ec=K,lw=0.8,zorder=3.3)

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
        if 826.5<c.x<922.5 and (c.y<28 or c.y>73): outline(g,color=FAINT,lw=0.45,zorder=0.9)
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
for b in below: outline(b,color=UND,lw=0.75,zorder=0.95)
# ------------------------------------------------------------------ bridges: grey only
fillgeom(deck,fc='#e1e1e1',ec='none',lw=0,zorder=2)
_CL=json.load(open('/mnt/project-files/substructure_v1/bridges_cl.json'))
for _x0,_y0,_x1,_y1,_z in _CL['cl']:
    if abs(_z-LV)<0.5: ax.plot([_x0,_x1],[_y0,_y1],color='#5b86b8',lw=0.9,ls=(0,(6,3)),zorder=2.5)
for c in C['cols']:
    if c[2]<=CUT<c[5] and X0<c[0]<X1 and Y0<c[1]<Y1: ax.add_patch(Rectangle((c[0],c[1]),c[3]-c[0],c[4]-c[1],fc=K,ec=K,lw=0.5,zorder=4))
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
            ax.add_patch(Rectangle((r[0],r[1]),r[2]-r[0],r[3]-r[1],fc='#9a9a9a',ec='#9a9a9a',lw=0.3,zorder=8))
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
def stair(x0,y0,x1,y1):
    gx0,gx1=x0+TW,x1-TW; gy0,gy1=y0+TW,y1-TW
    door=(gx0+0.9,gx0+3.9)
    shaft(x0,y0,x1,y1,gaps=[('N',door[0],door[1])])
    door_swing((door[0]+door[1])/2,y1-TW,3.0,-1)
    mid=(gx0+gx1)/2; well=0.25
    rA=(gx0+0.1,mid-well); rB=(mid+well,gx1-0.1)
    land0=gy0+4.25; land1=gy1-5.25; n=12; tr=(land1-land0)/n
    for a,b in (rA,rB):
        Ln([a,a],[land0,land1],lw=0.55,c=K,z=7); Ln([b,b],[land0,land1],lw=0.55,c=K,z=7)
        Ln([a+0.18,a+0.18],[land0,land1],lw=0.35,c=FL,z=7); Ln([b-0.18,b-0.18],[land0,land1],lw=0.35,c=FL,z=7)
    # v10: inner rails wrap around the well at both landings, so the two runs read as one connected U
    import numpy as _np
    ri0,ri1=rA[1]-0.18,rB[0]+0.18; rc=(ri0+ri1)/2; rr=(ri1-ri0)/2
    for yE,sg in ((land0,-1),(land1,1)):
        t=_np.linspace(_np.pi,0,25); Ln(rc+rr*_np.cos(t),yE+sg*rr*_np.sin(t),lw=0.35,c=FL,z=7)
    # outer stringers + rails closed along both landing edges
    Ln([rA[0],rB[1]],[land0,land0],lw=0.55,c=K,z=7); Ln([rA[0],rB[1]],[land1,land1],lw=0.55,c=K,z=7)
    Ln([mid-well,mid+well],[land0,land0],lw=0.55,c=K,z=7); Ln([mid-well,mid+well],[land1,land1],lw=0.55,c=K,z=7)
    brk=land0+tr*6.5
    for i in range(n+1):
        yy=land0+i*tr
        Ln([rB[0],rB[1]],[yy,yy],lw=0.45,c=K,z=7)                         # down run: all below the cut
        if yy<=brk: Ln([rA[0],rA[1]],[yy,yy],lw=0.45,c=K,z=7)
        else: Ln([rA[0],rA[1]],[yy,yy],lw=0.35,c=FL,z=7,ls=(0,(2,1.5)))   # up run above the cut, dashed
    # break line across the up run
    bx=[rA[0]-0.1,(rA[0]+rA[1])/2-0.25,(rA[0]+rA[1])/2+0.25,rA[1]+0.1]; by=[brk-0.6,brk-0.1,brk+0.1,brk+0.6]
    ax.add_patch(MPoly([(rA[0]-0.1,brk-0.6),(rA[1]+0.1,brk+0.6),(rA[1]+0.1,brk+1.6),(rA[0]-0.1,brk+0.4)],closed=True,fc='white',ec='none',zorder=7.05))
    ax.plot(bx,[brk-0.6,brk-0.45,brk+0.45,brk+0.6],color=K,lw=0.5,zorder=7.1)
    # direction arrows (up on run A from the floor landing, down on run B)
    ca=(rA[0]+rA[1])/2; cb=(rB[0]+rB[1])/2
    # v10: one continuous travel line: from the floor landing down run B, across the lower landing, up run A to the break
    yl=gy0+1.5
    ax.plot([cb,cb,ca,ca],[land1+1.0,yl,yl,brk-0.9],color=K,lw=0.5,zorder=7.2,solid_joinstyle='round')
    ax.add_patch(Circle((cb,land1+1.0),0.18,fc=K,ec=K,zorder=7.2))
    ax.annotate('',xy=(ca,brk-0.7),xytext=(ca,brk-1.6),arrowprops=dict(arrowstyle='-|>,head_length=0.5,head_width=0.25',color=K,lw=0.5),zorder=7.2)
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
if cf.get('rooms'):
    groups={}
    for m in C['mass']:
        bb=m['b']
        if bb[2]<=CUT<bb[5] and m['layer'] in cf['rooms']:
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
if FLOOR in ('F1','F2'):
    INT=pickle.load(open(HERE+'data/interiors.pkl','rb'))
    keys=(['04 WALLS::F1','05 INTERIORS::F1::Bath + Kitchen Fixtures','Timber Frame + Transom','Sliding Glass','Tracks']
          if FLOOR=='F1' else ['04 WALLS::F2','05 INTERIORS::F2::Bath + Kitchen Fixtures'])
    for k in keys:
        for n,g,z0,z1 in INT.get(k,[]):
            if not (z0<CUT+0.5 and z1>LV-0.5): continue
            wall = k.startswith('04 WALLS') or (k=='Timber Frame + Transom' and z0<=CUT<z1 and g.area<4)
            for p in getattr(g,'geoms',[g]):
                if p.geom_type!='Polygon' or p.is_empty: continue
                if wall and z0<=CUT<z1: fillgeom(p,fc=K,ec=K,lw=0.3,zorder=8)
                elif k=='Sliding Glass': fillgeom(p,fc='white',ec=K,lw=0.45,zorder=8.5)
                elif not wall: fillgeom(p,fc='white',ec=FL,lw=0.4,zorder=6)
# ------------------------------------------------------------------ units
IT=[i for i in S['items'] if ZF-0.8<=i['b'][2]<=ZF+9.5 and not i.get('ceiling')]
WL=[w for w in S['walls'] if ZF-0.8<=w['b'][2]<=ZF+9.5]
cutp=lambda i:i['b'][2]<=ZC<i['b'][5]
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
        R(x0,y0,x1,y1,z=z,lw=0.45)
        for xx in np.arange(x0+0.33,x1-0.05,0.33): Ln([xx,xx],[y0,y1],lw=0.12,c='#9a9a9a',z=z+0.01)
        for yy in np.arange(y0+0.33,y1-0.05,0.33): Ln([x0,x1],[yy,yy],lw=0.12,c='#9a9a9a',z=z+0.01)
        ax.add_patch(Circle((cx,cy),0.16,fc='white',ec=FL,lw=0.4,zorder=z+0.02))
    elif m=='slat':
        R(x0,y0,x1,y1,z=z,lw=0.4)
        if lo>0.5:
            if dx>dy:
                for yy in np.arange(y0+0.2,y1-0.1,0.22): Ln([x0+0.05,x1-0.05],[yy,yy],lw=0.2,z=z+0.01)
            else:
                for xx in np.arange(x0+0.2,x1-0.1,0.22): Ln([xx,xx],[y0+0.05,y1-0.05],lw=0.2,z=z+0.01)
    elif m=='cane': R(x0,y0,x1,y1,z=z,lw=0.4,hatch='xxxxxx',fc='white')
    elif m=='shade':
        if 0.45<lo<0.7 and h<3.2:                                  # table lamp
            ax.add_patch(Circle((cx,cy),lo/2,fc='white',ec=FL,lw=0.4,zorder=z))
            Ln([cx-lo*0.35,cx+lo*0.35],[cy-lo*0.35,cy+lo*0.35],lw=0.3,z=z+0.01); Ln([cx-lo*0.35,cx+lo*0.35],[cy+lo*0.35,cy-lo*0.35],lw=0.3,z=z+0.01)
    elif m in ('oak','counter','birchbase','drawer','chrome'):
        if m=='chrome' and not (lo<0.2 and hi>0.3): return
        if m=='drawer': Ln([x0,x1] if dx>dy else [cx,cx],[cy,cy] if dx>dy else [y0,y1],lw=0.3,z=z); return
        R(x0,y0,x1,y1,z=z,lw=FLW if lo>0.3 else 0.35)
        if m=='counter' and lo>1.0 and hi>3: Ln([x0+0.08,x1-0.08] if dx>dy else [x0+0.12]*2,[y0+0.12]*2 if dx>dy else [y0+0.08,y1-0.08],lw=0.2,z=z+0.01)

FURN=('linen','duvet','throw','cushion','rug','basin','mosaicfloor','slat','cane','shade','oak','counter','birchbase','drawer')
items=[i for i in IT if i['m'] in FURN and i['b'][2]<ZC and inunit(*W(i['b'])[:2])]
for n,i in enumerate(sorted(items,key=lambda i:(i['b'][5],i['m']=='linen'))): furn(i,6+n*0.0001)

for i in IT:
    if i['m'] in ('frostdoor','frost') and cutp(i): R(*W(i['b']),fc='#f4f4f4',ec='#444',lw=0.5,z=7)
for c in S['curtains']:
    if ZF-0.5<=c['z0']<=ZF+1: Ln([c['p'][0]+G[0],c['q'][0]+G[0]],[c['p'][1]+G[1],c['q'][1]+G[1]],lw=0.5,c='#777',z=7,ls=(0,(1.2,1.2)))

# walls: black CLT with white lamella lines; skin = wave line
def lamella(x0,y0,x1,y1):
    if x1-x0>=y1-y0:
        for f in (1/3,2/3): yy=y0+(y1-y0)*f; ax.plot([x0+0.04,x1-0.04],[yy,yy],color='white',lw=0.35,zorder=8.5)
    else:
        for f in (1/3,2/3): xx=x0+(x1-x0)*f; ax.plot([xx,xx],[y0+0.04,y1-0.04],color='white',lw=0.35,zorder=8.5)
def wave(x0,y0,x1,y1):
    if x1-x0>=y1-y0:
        t=np.arange(x0,x1,0.04); yc=(y0+y1)/2; A=(y1-y0)*0.32; ax.plot(t,yc+A*np.sin(2*np.pi*(t-x0)/0.6),color=K,lw=0.45,zorder=8.5)
    else:
        t=np.arange(y0,y1,0.04); xc=(x0+x1)/2; A=(x1-x0)*0.32; ax.plot(xc+A*np.sin(2*np.pi*(t-y0)/0.6),t,color=K,lw=0.45,zorder=8.5)
for w in WL+[i for i in IT if i['m']=='clt']:
    if not cutp(w): continue
    x0,y0,x1,y1=W(w['b'])
    if not inunit((x0+x1)/2,(y0+y1)/2): continue
    if w['m']=='clt':
        ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fc=K,ec=K,lw=0.3,zorder=8))
        if min(x1-x0,y1-y0)>0.3: lamella(x0,y0,x1,y1)
    elif w['m'] in ('skin','skinflat'): wave(x0,y0,x1,y1)
for i in IT:
    if not cutp(i): continue
    if i['m']=='band': R(*W(i['b']),fc='white',ec=K,lw=0.5,z=9)
    if i['m']=='glass': R(*W(i['b']),fc='white',ec=K,lw=0.45,z=9)
    if i['m']=='metal': R(*W(i['b']),fc='white',ec=K,lw=0.5,z=9.2)
for k,(a,b,c,d) in UNITS.items(): ax.add_patch(Rectangle((a,b),c-a,d-b,fc='none',ec=K,lw=0.6,zorder=9.5))

# doors: leaf + swing (entry and interior)
def owner(x,y):
    for k,(a,b,c,d) in UNITS.items():
        if a-0.3<=x<=c+0.3 and b-0.3<=y<=d+0.3: return k
for i in IT:
    if i['m']!='door' or not cutp(i): continue
    x0,y0,x1,y1=W(i['b']); cx,cy=(x0+x1)/2,(y0+y1)/2; k=owner(cx,cy)
    if not k: continue
    a,bb,c,d=UNITS[k]; ux,uy=(a+c)/2,(bb+d)/2
    entry=min(abs(cx-a),abs(cx-c),abs(cy-bb),abs(cy-d))<=1.2
    if not entry: R(x0,y0,x1,y1,fc='white',ec=K,lw=0.6,z=10); continue
    ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fc='white',ec=K,lw=0.6,zorder=10))
    if x1-x0>y1-y0:
        w=x1-x0; s=1 if uy>cy else -1
        ax.add_patch(Rectangle((x0,cy),0.13,s*w,fc='white',ec=K,lw=0.8,zorder=10.5))
        ax.add_patch(Arc((x0,cy),2*w,2*w,theta1=0 if s>0 else 270,theta2=90 if s>0 else 360,color=K,lw=0.5,zorder=10.5))
    else:
        w=y1-y0; s=1 if ux>cx else -1
        ax.add_patch(Rectangle((cx,y0),s*w,0.13,fc='white',ec=K,lw=0.8,zorder=10.5))
        ax.add_patch(Arc((cx,y0),2*w,2*w,theta1=0 if s>0 else 90,theta2=90 if s>0 else 180,color=K,lw=0.5,zorder=10.5))

# cores
for m in C['mass']:
    bb=m['b']
    if bb[2]<=CUT<bb[5] and ('STAIR' in m['layer'] or 'ELEVATOR' in m['layer']):
        draw_core(m['layer'],bb)
# labels
for k,(a,b,c,d) in UNITS.items():
    x,y=cf['lab'].get(k,((a+c)/2,(b+d)/2))
    ax.text(x,y,k,ha='center',va='center',fontsize=11,weight='bold',color=K,zorder=12,bbox=dict(fc='white',ec='none',pad=0.5))

fig.text(0.5,0.955,f"FLOOR {FLOOR[1]} BRIDGES (CURRENT, +{LV} FT)",fontsize=30,weight='medium',ha='center')
OUT="/mnt/project-files/bridge_paths_v2/"+f"Floor_{FLOOR[1]}_Bridges_Current_v1.png"
fig.savefig(OUT,dpi=150,facecolor='white'); print('ok',OUT)
