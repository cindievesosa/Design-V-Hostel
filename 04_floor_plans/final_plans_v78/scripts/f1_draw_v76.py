# v41 Floor 1 (Cindi 2026-12-03 10:08pm ET: "lets move on to floor 1"): drawn from Hostel_Whole_Building_v8.3dm like Floor 2 v39/v40
# rooms = CLT boxes + flat polycarbonate (clean walls per cluster), lobby glass + timber (04b), reception desk, room furniture,
# kitchen 103 (reference style), cafe 102 (Cafe v1 design), library 110 level 1 (Library A v15). exec'd inside floor_plan_v41.py.
import importlib, sys as _sys, json as _json
from shapely.geometry import box as _bx, Polygon as _SP
from shapely.ops import unary_union as _uu
from matplotlib import transforms as _tr
_D=pickle.load(open(HERE+'data/f1_wb_v8.pkl','rb'))
CUTZ=4.0; CUTLW=1.1
ROOMBOX={'CAFE KITCHEN':(795.5,-11.45,825.5,7.05),'TRASH ROOM':(940.5,-11.45,955.5,9.55),'PUBLIC BATHROOMS 104/105':(815.5,71.55,825.5,87.55),
         'ADJACENT OFFICE':(845.5,30.55,855.5,40.55),'ADMIN SUITE':(890.5,30.55,905.5,50.55)}
def _lab(t,x,y,c=K,fs=11): ax.text(x,y,t,ha='center',va='center',fontsize=fs,weight='bold',color=c,zorder=12,bbox=dict(fc='white',ec='none',pad=0.5))
def _box(b): return b[0],b[1],b[3],b[4]
for a,b,c,d in ROOMBOX.values(): ax.add_patch(Rectangle((a,b),c-a,d-b,fc='white',ec='none',zorder=3.5))

# ---------------- doors (model) ; 104/105: the vanity moved off the door wall, 105 door hinged at its north jamb (mirror of 104)
doors=[]; partitions=[]; furn=[]
for p,n,b,t in _D:
    if p.startswith('04 F1'):
        room=p.split('::')[1]
        if n=='timber door': doors.append([room,list(b)])
        if n=='CLT partition': partitions.append(_bx(*_box(b)))
    if p.startswith('10 FURNITURE') and b[2]<CUTZ: furn.append((p.split('::')[1],b))
HINGE_TOP={82.0}
# ---------------- clean walls (same rule as Floor 2 v39): outer CLT ring 0.2-0.7 ft inside each room cluster, continuous corners,
# partitions from the model, one continuous polycarbonate sheet outside, door cuts
_BX=[_bx(*v) for v in ROOMBOX.values()]; _U=_uu(_BX)
_ring=_U.buffer(-0.2,join_style=2).difference(_U.buffer(-0.7,join_style=2))
_cuts=[]
for room,b in doors:
    x0,y0,_,x1,y1,_=b
    _cuts.append(_bx(x0,y0-0.8,x1,y1+0.8) if x1-x0>y1-y0 else _bx(x0-0.8,y0,x1+0.8,y1))
_wall=_uu([_ring]+partitions).difference(_uu(_cuts))
_poly=_U.difference(_U.buffer(-0.15,join_style=2)).difference(_uu(_cuts))
fillgeom(_wall,fc=K,ec=K,lw=0.3,zorder=8)
_core=_wall.buffer(-0.5/6,join_style=2)
for p_ in getattr(_core,'geoms',[_core]):
    if p_.is_empty: continue
    for r_ in [p_.exterior]+list(p_.interiors): x,y=r_.xy; ax.plot(x,y,color='white',lw=0.35,zorder=9.7)
polyline(_U,_cuts)   # v71
for room,b in doors:
    x0,y0,_,x1,y1,_=b; a,bb,c,d=ROOMBOX[room]; cx,cy=(x0+x1)/2,(y0+y1)/2
    if x1-x0>y1-y0:
        s=1 if (bb+d)/2>cy else -1; w=x1-x0
        ax.add_patch(Rectangle((x0,cy),0.13,s*w,fc='white',ec=K,lw=0.8,zorder=10.5))
        ax.add_patch(Arc((x0,cy),2*w,2*w,theta1=0 if s>0 else 270,theta2=90 if s>0 else 360,color=K,lw=0.5,zorder=10.5))
    else:
        s=1 if (a+c)/2>cx else -1; w=y1-y0; hy=y1 if round(y0,2) in HINGE_TOP else y0; up=-1 if hy==y1 else 1
        ax.add_patch(Rectangle((cx,hy),s*w,up*0.13,fc='white',ec=K,lw=0.8,zorder=10.5))
        if s>0: t1,t2=(0,90) if up>0 else (270,360)
        else: t1,t2=(90,180) if up>0 else (180,270)
        ax.add_patch(Arc((cx,hy),2*w,2*w,theta1=t1,theta2=t2,color=K,lw=0.5,zorder=10.5))

# ---------------- furniture
def chair(x0,y0,x1,y1,back):            # rounded seat + back band on the far side from the desk/table
    R(x0,y0,x1,y1,r=0.22,z=6.1); bw=0.3
    if back=='S': R(x0,y0,x1,y0+bw,r=0.1,z=6.15,lw=0.3)
    if back=='N': R(x0,y1-bw,x1,y1,r=0.1,z=6.15,lw=0.3)
    if back=='E': R(x1-bw,y0,x1,y1,r=0.1,z=6.15,lw=0.3)
    if back=='W': R(x0,y0,x0+bw,y1,r=0.1,z=6.15,lw=0.3)
def shelfc(x0,y0,x1,y1):
    R(x0,y0,x1,y1,ec=K,lw=CUTLW,z=6.3)
    if x1-x0>=y1-y0: Ln([x0,x1],[(y0+y1)/2]*2,lw=0.3,c=K,z=6.35)
    else: Ln([(x0+x1)/2]*2,[y0,y1],lw=0.3,c=K,z=6.35)
def wcE(x0,y0,x1,y1):                  # wall-hung WC on the east wall, bowl to the west
    R(x1-0.55,y0+0.15,x1,y1-0.15,r=0.08,z=6.2,lw=0.45); cy=(y0+y1)/2
    ax.add_patch(matplotlib.patches.Ellipse((x1-0.55-0.62,cy),1.35,1.15,fc='white',ec=FL,lw=0.45,zorder=6.25))
    ax.add_patch(matplotlib.patches.Ellipse((x1-0.55-0.66,cy),1.0,0.8,fc='none',ec=FL,lw=0.28,zorder=6.3))
def basin(cx,cy,w=1.1,h=0.85):
    ax.add_patch(matplotlib.patches.Ellipse((cx,cy),w,h,fc='white',ec=FL,lw=0.45,zorder=6.4)); ax.add_patch(Circle((cx,cy),0.06,fc='white',ec=FL,lw=0.3,zorder=6.45))
for room,b in furn:
    x0,y0,z0,x1,y1,z1=b; dx,dy=x1-x0,y1-y0; h=z1-z0
    if z0>2.0: continue                                             # counter/table top slabs
    if 'CAFE KITCHEN' in room: continue                             # 103 drawn by kitchens_draw
    if 'PUBLIC' in room:
        if min(dx,dy)<0.15: ax.add_patch(Rectangle((x0,y0),dx,dy,fc=K,ec=K,lw=0.3,zorder=6.5)); continue   # stall partitions (cut)
        if dx<2 and dy<2: wcE(x0,y0,x1,y1); continue
        continue                                                     # old vanities on the door wall -> redrawn below
    if 'TRASH' in room:
        R(x0,y0,x1,y1,ec=K,lw=CUTLW if z1>CUTZ else 0.5,z=6.3)
        if dx>5: Ln([x0,x1],[y0,y1],lw=0.25,c=K,z=6.35); Ln([x0,x1],[y1,y0],lw=0.25,c=K,z=6.35)    # dumpsters (lids)
        else: Ln([x0,x1],[(y0+y1)/2]*2,lw=0.25,c=K,z=6.35)                                          # recycling bins
        continue
    if h>4: shelfc(x0,y0,x1,y1); continue                           # storage walls (cut)
    if abs(dx-1.5)<0.05 and dy<1.6:                                 # task / meeting chairs
        rc=ROOMBOX['ADMIN SUITE'] if 'ADMIN' in room else ROOMBOX['ADJACENT OFFICE']
        back='N' if y0<36 and y1<36.5 and y0>33 else ('S' if y0>45 else ('S' if y1<38.5 else 'N'))
        if 'ADMIN' in room and 36<y0<39: back='S'
        if 'ADMIN' in room and 41<y0<44: back='N'
        chair(x0,y0,x1,y1,back); continue
    if 'ADMIN' in room and dx<2 and h>3: R(x0,y0,x1,y1,z=6.2,lw=0.5); continue                       # reception counter
    R(x0,y0,x1,y1,z=6.2,lw=0.5); R(x0+0.12,y0+0.12,x1-0.12,y1-0.12,z=6.21,lw=0.18)               # desks / tables
# 104/105 vanities (2 basins) on the outer walls, clear of the doors; stall fronts with 2 ft doors swinging in
R(816.2,72.25,820.0,73.95,z=6.2,lw=0.5); basin(817.15,73.1); basin(819.05,73.1)
R(816.2,85.15,820.0,86.85,z=6.2,lw=0.5); basin(817.15,86.0); basin(819.05,86.0)
for ya,yb,dy0 in ((72.25,74.85,72.55),(74.95,78.05,75.5),(79.8,82.85,80.3),(82.95,86.05,83.5)):
    for s0,s1 in [(ya,dy0),(dy0+2.0,yb)]:
        if s1-s0>0.05: ax.add_patch(Rectangle((820.2,s0),0.1,s1-s0,fc=K,ec=K,lw=0.3,zorder=6.5))
    ax.add_patch(Rectangle((820.25,dy0),2.0,0.1,fc='white',ec=K,lw=0.6,zorder=6.6)); ax.add_patch(Arc((820.25,dy0),4.0,4.0,theta1=0,theta2=90,color=K,lw=0.4,zorder=6.6))
# kitchen 103
exec(open(HERE+'kitchens_draw.py').read()); kitchen_103()

# ---------------- lobby 101: sliding glass panels in timber frames (cut at 4 ft), end posts, reception desk
_STL=[]; _SGL=[]
for p,n,b,t in _D:
    if not p.startswith('04b'): continue
    if 'Sliding Glass' in p and b[2]<=CUTZ<b[5]: _SGL.append(b)
    x0,y0,z0,x1,y1,z1=b
    if 'Reception' in p: R(x0,y0,x1,y1,z=6.2,lw=0.55); continue
    if not (z0<=CUTZ<z1): continue
    if 'Sliding Glass' in p: _tg(x0,y0,x1,y1)                                      # v71 triple IGU
    elif x1-x0<0.6 or y1-y0<0.6 and x1-x0<0.6: _STL.append((x0,y0,x1,y1))   # v71 timber stiles: merged per panel joint below
# v71: one mullion (2.5 x 6 in, white + outward stroke) per panel joint instead of the overlapping stile pairs
_cl=[]
for s_ in _STL:
    c_=((s_[0]+s_[2])/2,(s_[1]+s_[3])/2)
    for g_ in _cl:
        if abs(g_[0][0]-c_[0])<0.8 and abs(g_[0][1]-c_[1])<0.8: g_.append(c_); break
    else: _cl.append([c_])
for g_ in _cl:
    cx_=sum(q[0] for q in g_)/len(g_); cy_=sum(q[1] for q in g_)/len(g_)
    gb=min(_SGL,key=lambda q:sbox(q[0],q[1],q[3],q[4]).distance(Point(cx_,cy_))) if _SGL else None
    hz_=(gb[3]-gb[0])>=(gb[4]-gb[1]) if gb else True
    if gb: cy_=(gb[1]+gb[4])/2 if hz_ else cy_; cx_=cx_ if hz_ else (gb[0]+gb[3])/2
    _mullr(cx_,cy_,hz_)
Ln([846.0,855.0],[50.65-1.2,50.65-1.2],lw=0.25,c=FL,z=6.25,ls=(0,(2,1.5)))     # desk work surface line

# ---------------- cafe 102 (Cafe v1): planter islands with seat ledges, low tables + lounge chairs, coffee bar, planting
_C=_json.load(open('/mnt/project-files/f1_cafe_v1/cafe_v1.json'))
for it in _C['items']:
    k=it['kind']; m=it.get('mat')
    if k=='extrude':
        for P in it['poly']:
            g=_SP(P[0],P[1:])
            if m=='soil': fillgeom(g,fc='white',ec='none',zorder=5.9)
            elif m=='seat': fillgeom(g,fc='white',ec=FL,lw=0.45,zorder=6.05)
            elif m=='timber_dark': pass
            else: fillgeom(g,fc='white',ec=K,lw=0.6,zorder=5.95)
    elif k=='box':
        b=it['b']; R(b[0],b[1],b[3],b[4],z=6.2,lw=0.55 if 'top' not in it['name'] else 0.35)
    elif k=='cyl': ax.add_patch(Circle((it['x'],it['y']),it['r'],fc='white',ec=FL,lw=0.5,zorder=6.2))
    elif k=='chair':
        tr=_tr.Affine2D().rotate(it['rot']).translate(it['x'],it['y'])+ax.transData; w,d=it['w'],it['d']
        ax.add_patch(FancyBboxPatch((-d/2,-w/2),d,w,boxstyle='round,pad=0,rounding_size=0.35',fc='white',ec=FL,lw=0.45,zorder=6.1,transform=tr))
        ax.add_patch(FancyBboxPatch((-d/2,-w/2),0.45,w,boxstyle='round,pad=0,rounding_size=0.2',fc='white',ec=FL,lw=0.4,zorder=6.15,transform=tr))
        ax.add_patch(FancyBboxPatch((-d/2+0.6,-w/2+0.25),d-0.85,w-0.5,boxstyle='round,pad=0,rounding_size=0.3',fc='white',ec=FL,lw=0.25,zorder=6.15,transform=tr))
    elif k=='mound':                                                # planting: soft scalloped outlines
        t_=np.linspace(0,2*np.pi,48); rr=it['r']*(1+0.12*np.sin(7*t_+it['x']*3))
        ax.add_patch(MPoly(np.c_[it['x']+rr*np.cos(t_),it['y']+rr*np.sin(t_)],closed=True,fc='white',ec=FL,lw=0.3,zorder=6.0))

# ---------------- library 110 level 1 (Library A v15)
_sys.path.insert(0,'/mnt/project-files/whole_building_v1/scripts'); LA=importlib.import_module('libA15_fixed')
ax.add_patch(Rectangle((925.5,68.55),30,19,fc='white',ec='none',zorder=3.6))
def lglass(x0,y0,x1,y1,door=None):
    horiz=abs(y1-y0)<abs(x1-x0); a,b=(x0,x1) if horiz else (y0,y1); c=y0 if horiz else x0
    def rect(s0,s1,t0,t1,**kw):
        if horiz: ax.add_patch(Rectangle((s0,t0),s1-s0,t1-t0,**kw))
        else: ax.add_patch(Rectangle((t0,s0),t1-t0,s1-s0,**kw))
    for s0,s1 in ([(a,b)] if not door else [(a,door[0]),(door[1],b)]): (_tg(s0,c,s1,c) if horiz else _tg(c,s0,c,s1))   # v71 triple IGU
    n=max(1,round((b-a)/5)); ps=[a+i*(b-a)/n for i in range(n+1)]
    if door: ps=[p for p in ps if not (door[0]-0.2<p<door[1]+0.2)]+[door[0]-0.15,door[1]+0.15]
    for p in ps: (_mullr(p,c,True) if horiz else _mullr(c,p,False))   # v71 mullion 2.5x6 in, white + outward stroke
    if door and horiz:      # double door swinging out to the bridge side (south)? -> into the library (north)
        w=(door[1]-door[0])/2
        for hx,t1,t2,sg in [(door[0],0,90,1),(door[1],90,180,-1)]:
            ax.add_patch(Arc((hx,y0),2*w,2*w,theta1=t1,theta2=t2,color=K,lw=0.5,zorder=10.5))
            ax.add_patch(Rectangle((hx if sg>0 else hx-0.13,y0),0.13,w,fc='white',ec=K,lw=0.8,zorder=10.5))
lglass(925.5,68.55,925.5,87.55); lglass(925.5,87.55,955.5,87.55); lglass(955.5,68.55,955.5,87.55); lglass(925.5,68.55,955.5,68.55,door=LA.DOOR_F1)
def books(r,along,cut=False):
    x0,y0,x1,y1=r; R(x0,y0,x1,y1,ec=K,lw=CUTLW if cut else 0.5,z=6)
    import random; random.seed(7)
    if along[0]=='x':
        t=x0+0.15
        while t<x1-0.15: Ln([t,t],[y0+0.12,y1-0.12],lw=0.2,z=6.1); t+=random.uniform(0.3,0.65)
    else:
        t=y0+0.15
        while t<y1-0.15: Ln([x0+0.12,x1-0.12],[t,t],lw=0.2,z=6.1); t+=random.uniform(0.3,0.65)
def odk(a,b,c,d):
    R(a,b,c,d,ec=K,lw=0.5,z=6.2)
    if c-a>=d-b: R(a,b,a+0.12,d,ec=K,lw=0.3,z=6.3); R(c-0.12,b,c,d,ec=K,lw=0.3,z=6.3)
    else: R(a,b,c,b+0.12,ec=K,lw=0.3,z=6.3); R(a,d-0.12,c,d,ec=K,lw=0.3,z=6.3)
def stool(x,y,w=1.4,h=1.4): R(x,y,x+w,y+h,r=0.22,z=6.1); R(x+0.18,y+0.18,x+w-0.18,y+h-0.18,r=0.16,lw=0.22,z=6.15)
for r_,z0,z1,al in LA.SHELF1+LA.STACKS1: books(r_,al,cut=(z1-z0)>4)
# stair (up run broken past the 4 ft cut)
x0,y0,x1,y1=LA.STAIR; nu=LA.NR-LA.NLOW; run=(y1-y0)/(nu-1)
a,b,c,d=LA.LAND; R(a,b,c,d,ec=K,lw=0.5,z=6)
la,lb,lc,ld=LA.LOWF; rl=(lc-la)/(LA.NLOW-1); R(la,lb,lc,ld,ec=K,lw=0.5,z=6)
for i in range(1,LA.NLOW-1): Ln([lc-i*rl]*2,[lb,ld],lw=0.3,c=K)
yb=y0+2.2*run
# v76: break line as in Cindi's reference (diagonal + zigzag); treads/sides solid below it, dashed past it
_yd,_xd=brkline(x0,x1,yb,h=0.6)
_DS=dict(lw=0.3,c=FL,z=6,ls=(0,(2,1.5)))
Ln([x0,x1],[y0,y0],lw=0.5,c=K,z=6); Ln([x0,x1],[y1,y1],**_DS)
for xs_ in (x0,x1): Ln([xs_,xs_],[y0,_yd(xs_)],lw=0.5,c=K,z=6); Ln([xs_,xs_],[_yd(xs_),y1],**_DS)
for i in range(1,nu-1):
    yy=y0+i*run; xi=min(max(_xd(yy),x0),x1)
    if xi<x1: Ln([xi,x1],[yy,yy],lw=0.3,c=K)
    if xi>x0: Ln([x0,xi],[yy,yy],**_DS)
xm=(x0+x1)/2; ym=(b+d)/2
ax.add_patch(Circle((lc-0.35,ym),0.13,fc=K,ec=K,zorder=7)); Ln([lc-0.35,xm],[ym,ym],lw=0.5,c=K,z=7); _ty=_yd(xm)-0.5; Ln([xm,xm],[ym,_ty],lw=0.5,c=K,z=7); Ln([xm-0.35,xm,xm+0.35],[_ty-0.45,_ty,_ty-0.45],lw=0.5,c=K,z=7)
Ln([x1+0.08,x1+0.08],[y0,_yd(x1)],lw=0.6,c=K,z=7); Ln([x1+0.08,x1+0.08],[_yd(x1),y1],**_DS)
b0,b1=LA.BOOTH_Y
for k,a,c in LA.BOOTHS:
    if k=='P': R(a,b0,c,b1-0.1,ec=K,lw=CUTLW,z=6.3)
    elif k=='S': R(a,b0+0.2,c,b1-0.15,r=0.25,z=6.1); R(a+0.18,b0+0.4,c-0.18,b1-0.35,r=0.2,lw=0.22,z=6.15)
    else: odk(a,b0+0.6,c,b1-0.15)
for a,b,c,d,sd in LA.PRIV1:
    odk(a,b,c,d)
    if sd=='ER': stool(a+0.5,d+0.15)
for a,b,c,d in LA.TABLES1:
    odk(a,b,c,d); ym_=(b+d)/2; stool(a-1.6,ym_-0.7); stool(c+0.2,ym_-0.7)
Ln([925.7,949.5],[81.5,81.5],lw=0.45,c=FL,z=7,ls=(0,(5,3))); Ln([949.5,949.5],[68.75,81.5],lw=0.45,c=FL,z=7,ls=(0,(5,3)))   # gallery edge above

# ---------------- room numbers
for t,(x,y) in {'101':(875.5,42.0),'102':(812.0,62.0),'103':(813.0,0.2),'104':(819.3,78.0),'105':(819.3,80.9),'106':(852.0,37.6),
                '107':(899.0,44.8),'108':(940.0,30.0),'109':(946.0,7.2),'110':(946.0,76.8)}.items(): _lab(t,x,y)
