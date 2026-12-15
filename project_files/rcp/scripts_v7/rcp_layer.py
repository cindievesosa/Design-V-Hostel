# RCP v2 layer (v1 + her reference RCP graphics), exec'd by rcp_base.py after the plan style pass (same axes, same feet coordinates).
# Adds what is overhead on Floor 5: unit ceilings (exposed CLT soffit / bath ceilings), the shower-room skylight strip,
# light fixtures from the model (scene_f4_f5.json 'lamp' + bunk 'shade' sconces), sprinklers, smoke/CO detectors,
# bath exhaust fans, stair-core ceilings, LED handrail glow on the open bridges, and Tree A/B/C canopies overhead.
import math
from shapely.geometry import MultiPoint as _MP, box as _bx2
from shapely.ops import unary_union as _uu2
from matplotlib.patches import PathPatch as _PP

CLT_CEIL='#EEE7DD'; CLT_JOINT='#C9B79F'; CLT_GRAIN='#D9CCB8'
WET_CEIL='#F4F5F6'
GLOW='#F7EED3'; LAMP='#FFF7E0'
SKY='#C2D1DC'
ZC0=3.6      # ceilings (above the unit white fill 3.5, below glazing 9 / walls 9.6)
ZF0=7.6      # fixtures

def _poly(g,**kw): fillgeom(g,**kw)

# ---------------------------------------------------------------- compartments per unit
BAR=[]
for w in WL:
    if cutp(w) and w['m']=='clt': BAR.append(sbox(*W(w['b'])))
for i in IT:
    if cutp(i) and i['m'] in ('clt','frost','frostdoor','door','glass','band','metal'): BAR.append(sbox(*W(i['b'])))
BARU=_uu2([b.buffer(0.06,join_style=2) for b in BAR])
WETPTS=[Point(*((lambda b:((b[0]+b[2])/2,(b[1]+b[3])/2))(W(i['b'])))) for i in S['items']
        if i['m'] in ('basin','mosaicfloor') and ZF-0.8<=i['b'][2]<=ZF+8]
COMP=[]   # (unit, polygon, wet)
# baths are found on a "closed" wall set (open bath-suite doorways up to ~3 ft bridged), so a bath with no door
# does not merge into the sleeping room; the sleeping room keeps everything that is not a bath
BARC=BARU.buffer(1.6,join_style=2).buffer(-1.6,join_style=2)
for k,(a,b,c,d) in UNITS.items():
    inner=sbox(a+0.5,b+0.5,c-0.5,d-0.5).difference(BARU)
    if k.startswith('SR'):
        for p in getattr(inner,'geoms',[inner]):
            if p.area>=3: COMP.append((k,p,True))
        continue
    closed=sbox(a+0.5,b+0.5,c-0.5,d-0.5).difference(BARC)
    wet=[q for q in getattr(closed,'geoms',[closed]) if q.area<90 and any(q.contains(pt) for pt in WETPTS)]
    # + the model's bath floor finishes (terrazzo bath suites in the 8/6-beds, mosaic shower pans)
    wet+=[sbox(*W(i['b'])) for i in S['items'] if i['m'] in ('terrazzo','mosaicfloor') and ZF-0.8<=i['b'][2]<=ZF+0.5
          and sbox(a,b,c,d).contains(Point(*sbox(*W(i['b'])).centroid.coords[0]))]
    wetU=_uu2([q.buffer(1.6,join_style=2).intersection(sbox(*q.bounds).buffer(0.6,join_style=2)) if q.geom_type=='Polygon' and q.area<90 else q.buffer(0.6,join_style=2) for q in wet]).intersection(inner) if wet else None
    for p in getattr(inner,'geoms',[inner]):
        if p.area<3: continue
        if wetU is not None and p.intersection(wetU).area>0.6*p.area: COMP.append((k,p,True)); continue
        dry=p.difference(wetU) if wetU is not None else p
        for q in getattr(dry,'geoms',[dry]):
            if q.area>=3: COMP.append((k,q,False))
        if wetU is not None:
            wp=p.intersection(wetU)
            for q in getattr(wp,'geoms',[wp]):
                if q.area>=3: COMP.append((k,q,True))
print('compartments',len(COMP),'wet',sum(1 for c in COMP if c[2]))

# ---------------------------------------------------------------- ceilings
_rng=np.random.default_rng(23)
for k,p,wet in COMP:
    if wet:
        _poly(p,fc=WET_CEIL,ec='none',zorder=ZC0)
        continue
    _poly(p,fc=CLT_CEIL,ec='none',zorder=ZC0)
    # grain speckle (her beam/column wood texture, lighter)
    x0,y0,x1,y1=p.bounds; n=int(p.area*40)
    xs=x0+_rng.random(n)*(x1-x0); ys=y0+_rng.random(n)*(y1-y0)
    m=np.array([p.contains(Point(x,y)) for x,y in zip(xs,ys)])
    ax.scatter(xs[m],ys[m],s=0.3,c=CLT_GRAIN,lw=0,alpha=0.7,zorder=ZC0+0.01,rasterized=True)
# CLT panel joints: panels span the unit's short side, joints across the long side at <= 8 ft
for k,(a,b,c,d) in UNITS.items():
    if k.startswith('SR'): continue
    Lx,Ly=c-a,d-b; n=max(1,math.ceil(max(Lx,Ly)/8.0))
    dry=_uu2([p for kk,p,wet in COMP if kk==k and not wet])
    for j in range(1,n):
        if Lx>=Ly: x=a+Lx*j/n; ln=dry.intersection(sbox(x-0.001,b,x+0.001,d))
        else: y=b+Ly*j/n; ln=dry.intersection(sbox(a,y-0.001,c,y+0.001))
        for q in getattr(ln,'geoms',[ln]):
            if q.is_empty: continue
            qx0,qy0,qx1,qy1=q.bounds
            if Lx>=Ly: ax.plot([x,x],[qy0,qy1],color=CLT_JOINT,lw=0.55,zorder=ZC0+0.02)
            else: ax.plot([qx0,qx1],[y,y],color=CLT_JOINT,lw=0.55,zorder=ZC0+0.02)

# shower rooms SR-3/SR-4: frosted skylight strip + slats at the 10'-6" ceiling
for i in S['items']:
    if not (10.3<=i['b'][2]<=10.8): continue
    x0,y0,x1,y1=W(i['b'])
    if i['m']=='frost': R(x0,y0,x1,y1,fc=SKY,ec=K,lw=0.5,z=ZC0+0.05)
    elif i['m']=='band': Ln([(x0+x1)/2]*2,[y0,y1],lw=0.4,c='#6E7882',z=ZC0+0.06)

_MARK=set(id(o) for o in ax.get_children())   # v4: everything drawn before the fixtures (the plan + ceilings)
# ---------------------------------------------------------------- fixtures (v2: her reference RCP graphics: lettered circles,
# $ switches, dashed switching arcs, black linework, legend)
from matplotlib.patches import Wedge as _Wd
LF='Montserrat Medium'
FIX=[]
def _t(A,x,y,s,fs,z):
    if A is not ax: fs*=3
    A.text(x,y,s,ha='center',va='center',fontsize=fs,family=LF,color=K,zorder=z)
def recessed(x,y,A=None,r=0.45):
    A=A or ax; A.add_patch(Circle((x,y),r,fc='white',ec=K,lw=0.6,zorder=ZF0)); _t(A,x,y-0.02,'R',4.6,ZF0+0.01)
def linear(x0,y0,x1,y1,A=None):
    A=A or ax; A.add_patch(Rectangle((x0,y0-0.2),x1-x0,0.4,fc='white',ec=K,lw=0.6,zorder=ZF0))
def sconce(x,y,A=None):
    A=A or ax; A.add_patch(Circle((x,y),0.3,fc='white',ec=K,lw=0.55,zorder=ZF0)); A.add_patch(Circle((x,y),0.11,fc=K,ec='none',zorder=ZF0+0.01))
def fan(x,y,s=0.9,A=None):
    A=A or ax; A.add_patch(Rectangle((x-s/2,y-s/2),s,s,fc='white',ec=K,lw=0.55,zorder=ZF0+0.1))
    for f in (0.25,0.5,0.75): A.plot([x-s/2+0.08,x+s/2-0.08],[y-s/2+s*f]*2,color=K,lw=0.3,zorder=ZF0+0.11)
def exitlight(x,y,A=None,r=0.45):
    A=A or ax; A.add_patch(Circle((x,y),r,fc='white',ec=K,lw=0.6,zorder=ZF0))
    for t0 in (45,225): A.add_patch(_Wd((x,y),r,t0,t0+90,fc=K,ec='none',zorder=ZF0+0.01))
    for t0 in (135,315): A.add_patch(_Wd((x,y),r,t0,t0+90,fc='white',ec=K,lw=0.4,zorder=ZF0+0.01))
def track(x,y,A=None):
    A=A or ax; A.add_patch(Circle((x,y),0.2,fc='white',ec=K,lw=0.45,zorder=ZF0))
def switch(x,y,A=None): _t(A or ax,x,y,'$',7,ZF0+0.2)
def arc(p,q,bulge=0.22,A=None):
    A=A or ax; (x0,y0),(x1,y1)=p,q; mx,my=(x0+x1)/2,(y0+y1)/2; dx,dy=x1-x0,y1-y0; L=math.hypot(dx,dy) or 1
    cx,cy=mx-dy*bulge,my+dx*bulge; t=np.linspace(0,1,40)
    X=(1-t)**2*x0+2*(1-t)*t*cx+t**2*x1; Y=(1-t)**2*y0+2*(1-t)*t*cy+t**2*y1
    A.plot(X,Y,color=K,lw=0.5,ls=(0,(3.5,2.5)),zorder=ZF0-0.02)

def best_spot(p,pref,avoid=1.6,inset=0.9):
    """point inside p (shrunk) nearest pref that keeps >= avoid ft from every placed fixture"""
    q=p.buffer(-inset)
    if q.is_empty: q=p.buffer(-0.3)
    if q.is_empty: return pref
    x0,y0,x1,y1=q.bounds; best=None
    for x in np.arange(x0,x1+0.01,0.25):
        for y in np.arange(y0,y1+0.01,0.25):
            if not q.contains(Point(x,y)): continue
            dmin=min([math.hypot(x-a,y-b) for a,b in FIX] or [99])
            score=(dmin>=avoid, -math.hypot(x-pref[0],y-pref[1]))
            if best is None or score>best[0]: best=(score,(x,y))
    return best[1] if best else pref

LIT=[]   # switched fixtures (x,y)
# v5 (Erickson: "the only symbol I want is the R"): every other symbol off; shower-room linear LEDs drawn as R lights at their centres
def linear(x0,y0,x1,y1,A=None): recessed((x0+x1)/2,(y0+y1)/2,A=A)
def sconce(x,y,A=None): pass
def fan(x,y,s=0.9,A=None): pass
def exitlight(x,y,A=None,r=0.45): pass
def track(x,y,A=None): pass
def switch(x,y,A=None): pass
def arc(p,q,bulge=0.22,A=None): pass
# v6 (Erickson: "move some of them to be in the center of the room"): the model's lights keep their count per room,
# but are re-placed on the room's centre line: 1 light = room centre, n lights = evenly spaced along the long axis
_LP=[]
for i in S['items']:
    if i['m']!='lamp' or not (ZF+8.5<=i['b'][2]<=ZF+10.6): continue
    x0,y0,x1,y1=W(i['b']); _LP.append(((x0+x1)/2,(y0+y1)/2))
_left=_LP[:]
for k,p,wet in COMP:
    mine=[q for q in _left if p.buffer(0.3).contains(Point(q))]
    if not mine: continue
    for q in mine: _left.remove(q)
    c0=p.centroid; cx,cy=(c0.x,c0.y) if p.buffer(-0.5).contains(c0) else p.representative_point().coords[0]
    bx0,by0,bx1,by1=p.bounds; n=len(mine)
    if k.startswith('8B'): cy=(UNITS[k][1]+UNITS[k][3])/2   # v7 (Erickson): 8-bed bath + room lights on one line, the unit's centre line
    if n==1: pts=[(cx,cy)]
    elif bx1-bx0>=by1-by0: pts=[(bx0+(bx1-bx0)*(j+0.5)/n,cy) for j in range(n)]
    else: pts=[(cx,by0+(by1-by0)*(j+0.5)/n) for j in range(n)]
    for q in pts: recessed(*q); LIT.append(q)
for q in _left: recessed(*q); LIT.append(q)
print('lights recentred',len(_LP)-len(_left),'left as modelled',len(_left))
_sc=set()
for i in S['items']:
    if i['m']=='shade' and abs(i['b'][2]-(ZF+3.3))<0.05:
        x0,y0,x1,y1=W(i['b']); _sc.add((round((x0+x1)/2,2),round((y0+y1)/2,2)))
for x,y in _sc: sconce(x,y)
FANS=[]; FIX.extend(LIT)
for k,p,wet in sorted(COMP,key=lambda c:-c[1].area):
    if wet and (not k.startswith('SR') or p.area<25):
        a_,b_,c_,d_=UNITS[k]; cl=sbox(a_+0.5,b_+0.5,c_-0.5,d_-0.5).difference(BARC).intersection(p)
        subs=[q for q in getattr(cl,'geoms',[cl]) if q.geom_type=='Polygon' and q.area>=4] or [p]
        for q in subs:
            c1=q.centroid; pt=best_spot(q,(c1.x,c1.y),avoid=1.1,inset=0.55); fan(*pt); FANS.append(pt)

# switches at each room's door + dashed switching arcs through that room's lights and fans
DOORS=[W(i['b']) for i in IT if i['m'] in ('door','frostdoor') and cutp(i)]
for k,p,wet in COMP:
    pts=[q for q in LIT+FANS if p.buffer(0.2).contains(Point(q))]
    if not pts: continue
    ub=sbox(*UNITS[k]).buffer(0.6) if k in UNITS else p.buffer(1)
    near=[d for d in DOORS if ub.contains(sbox(*d))] or DOORS
    d=min(near,key=lambda d:p.distance(sbox(*d))); dc=((d[0]+d[2])/2,(d[1]+d[3])/2)
    sw=best_spot(p,dc,avoid=0.7,inset=0.45); switch(*sw)
    cur=sw; rest=pts[:]
    while rest:
        nx=min(rest,key=lambda q:math.hypot(q[0]-cur[0],q[1]-cur[1])); rest.remove(nx); arc(cur,nx); cur=nx

# ---------------------------------------------------------------- stair cores: concrete soffit, 2 landing lights, exit light at the bridge door
for m in C['mass']:
    bb=m['b']
    if 'STAIR' not in m['layer']: continue
    x0,y0,x1,y1=bb[0]+0.5,bb[1]+0.5,bb[3]-0.5,bb[4]-0.5
    cx=(x0+x1)/2; L1=(cx,y0+2.4); L2=(cx,y1-4.0)
    recessed(*L1); recessed(*L2); arc(L2,L1,0.12)
    dc=x0+0.9+1.5; exitlight(dc,y1-1.0); sw=(dc+2.3,y1-0.9); switch(*sw); arc(sw,L2,0.25)

# ---------------------------------------------------------------- open bridges: LED handrail = track-light row along the rail
_rp=[]
for _p in list(ax.patches):
    if isinstance(_p,_PP) and abs(_p.get_zorder()-2.2)<0.001:
        for poly in _p.get_path().to_polygons():
            if len(poly)<3: continue
            ring=sbox(0,0,0,0)
            from shapely.geometry import LineString as _LS3
            ln=_LS3(poly); n=int(ln.length/2.5)
            for j in range(n):
                q=ln.interpolate(j*2.5)
                if all(math.hypot(q.x-a_,q.y-b_)>1.2 for a_,b_ in _rp): _rp.append((q.x,q.y))
for x,y in _rp: track(x,y)

# v4 (Erickson: "the original floor plan, no legend, just RCP"): overlay only = fixtures, switches, switching, handrail LEDs,
# composited onto Floor_5_Plan_v98.png by overlay_v4.py
for o in ax.get_children():
    if id(o) in _MARK: o.set_visible(False)
for t in fig.texts: t.set_visible(False)
fig.patch.set_alpha(0)
if False:
    # ---------------------------------------------------------------- legend (her reference: symbol + name, Montserrat), bottom right of the sheet
    lg=fig.add_axes([0.45,0.045,0.5,0.11]); lg.set_xlim(0,136/3); lg.set_ylim(0,19.36/3); lg.set_aspect('equal'); lg.axis('off')
    ITEMS=[('Switch',lambda x,y:switch(x,y,A=lg)),
           ('Recessed Light',lambda x,y:recessed(x,y,A=lg)),
           ('Linear LED Fixture',lambda x,y:linear(x-0.6,y,x+0.6,y,A=lg)),
           ('Wall Sconce (bunk reading light)',lambda x,y:sconce(x,y,A=lg)),
           ('Exhaust Fan',lambda x,y:fan(x,y,A=lg)),
           ('Exit Light',lambda x,y:exitlight(x,y,A=lg)),
           ('LED Handrail Lighting',lambda x,y:[track(x-0.6+0.4*j,y,A=lg) for j in range(4)]),
           ('Switching',lambda x,y:arc((x-0.6,y-0.15),(x+0.6,y-0.15),0.25,A=lg))]
    for n_,(lab,fn) in enumerate(ITEMS):
        col,row=n_//4,n_%4; x=(2+col*44)/3; y=(16-row*4.2)/3
        fn(x,y); lg.text(x+1.2,y,lab,ha='left',va='center',fontsize=15,family=LF,color=K)
    X3=(2+2*44)/3
    lg.add_patch(Rectangle((X3-0.35,16/3-0.27),0.75,0.55,fc=CLT_CEIL,ec=K,lw=0.5)); lg.text(X3+1.2,16/3,'CLT ceiling',ha='left',va='center',fontsize=15,family=LF,color=K)
    lg.add_patch(Rectangle((X3-0.35,11.8/3-0.27),0.75,0.55,fc=WET_CEIL,ec=K,lw=0.5)); lg.text(X3+1.2,11.8/3,'Moisture-resistant bath ceiling',ha='left',va='center',fontsize=15,family=LF,color=K)
    lg.add_patch(Rectangle((X3-0.35,7.6/3-0.27),0.75,0.55,fc=SKY,ec=K,lw=0.5)); lg.text(X3+1.2,7.6/3,'Frosted skylight',ha='left',va='center',fontsize=15,family=LF,color=K)

# ---------------------------------------------------------------- Tree A/B/C canopies overhead (+56 to +73 ft), hidden where a unit roof or core is in between
try:
    _TR=pickle.load(open(HERE+'data/trees.pkl','rb'))
except Exception: _TR=[]
_cover=_uu2([sbox(a,b,c,d) for a,b,c,d in UNITS.values()]+[sbox(m['b'][0],m['b'][1],m['b'][3],m['b'][4]) for m in C['mass']])
from shapely import concave_hull as _ch
for n_,pth,V in []:   # RCP v3 (Erickson): tree canopies removed
    if n_ not in ('Tree A','Tree B','Tree C') or not pth.endswith('canopy'): continue
    hull=_ch(_MP([tuple(v) for v in V[::3,:2]]),ratio=0.25).buffer(1.2).buffer(-1.2)
    vis=hull.difference(_cover)
    _poly(vis,fc='#C5D6C6',ec='none',alpha=0.22,zorder=2.5)
    ln=hull.boundary.difference(_cover)
    for l in getattr(ln,'geoms',[ln]):
        if l.is_empty: continue
        xs,ys=l.xy; ax.plot(xs,ys,color='#7F9482',lw=0.8,ls=(0,(6,3)),zorder=2.55)
