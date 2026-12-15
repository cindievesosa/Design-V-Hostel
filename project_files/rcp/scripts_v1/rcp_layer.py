# RCP v1 layer, exec'd by rcp_base.py after the plan style pass (same axes, same feet coordinates).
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

# ---------------------------------------------------------------- fixtures
FIX=[]   # (x,y) already placed
def light(x,y,r):
    ax.add_patch(Circle((x,y),r*2.6,fc=GLOW,ec='none',alpha=0.75,zorder=ZF0-0.05))
    ax.add_patch(Circle((x,y),r,fc=LAMP,ec=K,lw=0.55,zorder=ZF0))
    ax.add_patch(Circle((x,y),r*0.45,fc='none',ec=K,lw=0.3,zorder=ZF0+0.01))
    FIX.append((x,y))
def linear(x0,y0,x1,y1):
    R(x0-0.25,y0-0.15,x1+0.25,y1+0.15,fc=GLOW,ec='none',z=ZF0-0.05,alpha=0.75)
    R(x0,y0-0.06,x1,y1+0.06,fc=LAMP,ec=K,lw=0.5,z=ZF0)
    FIX.append(((x0+x1)/2,(y0+y1)/2))
def sconce(x,y):
    ax.add_patch(Circle((x,y),0.55,fc=GLOW,ec='none',alpha=0.75,zorder=ZF0-0.05))
    ax.add_patch(Circle((x,y),0.2,fc=LAMP,ec=K,lw=0.45,zorder=ZF0))
def sprinkler(x,y):
    ax.add_patch(Circle((x,y),0.17,fc='white',ec=K,lw=0.5,zorder=ZF0+0.1))
    for t in range(4):
        a=math.pi/4+t*math.pi/2; ax.plot([x+0.17*math.cos(a),x+0.36*math.cos(a)],[y+0.17*math.sin(a),y+0.36*math.sin(a)],color=K,lw=0.45,zorder=ZF0+0.1)
    FIX.append((x,y))
def smoke(x,y):
    ax.add_patch(Circle((x,y),0.32,fc='white',ec=K,lw=0.5,zorder=ZF0+0.1))
    ax.add_patch(Circle((x,y),0.11,fc=K,ec='none',zorder=ZF0+0.11))
    FIX.append((x,y))
def fan(x,y,s=0.9):
    R(x-s/2,y-s/2,x+s/2,y+s/2,fc='white',ec=K,lw=0.5,z=ZF0+0.1)
    for f in (0.25,0.5,0.75): Ln([x-s/2+0.08,x+s/2-0.08],[y-s/2+s*f]*2,lw=0.3,c=K,z=ZF0+0.11)
    FIX.append((x,y))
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

# lights from the model (ceiling discs in the units, linear strips in the shower rooms)
for i in S['items']:
    if i['m']!='lamp' or not (ZF+8.5<=i['b'][2]<=ZF+10.6): continue
    x0,y0,x1,y1=W(i['b'])
    if max(x1-x0,y1-y0)>2: linear(x0,(y0+y1)/2,x1,(y0+y1)/2)
    else: light((x0+x1)/2,(y0+y1)/2,max(x1-x0,y1-y0)/2)
# bunk reading lights (wall sconces, model 'shade' at bunk heights)
_sc=set()
for i in S['items']:
    if i['m']=='shade' and abs(i['b'][2]-(ZF+3.3))<0.05:
        x0,y0,x1,y1=W(i['b']); _sc.add((round((x0+x1)/2,2),round((y0+y1)/2,2)))
for x,y in _sc: sconce(x,y)

# per compartment: sprinklers on <= 12 ft spacing, smoke/CO in every sleeping room, exhaust fan in every bath
for k,p,wet in sorted(COMP,key=lambda c:-c[1].area):
    x0,y0,x1,y1=p.bounds; cx,cy=p.representative_point().x,p.representative_point().y
    c0=p.centroid; cx,cy=(c0.x,c0.y) if p.contains(c0) else (cx,cy)
    if wet and (not k.startswith('SR') or p.area<25):
        # one exhaust fan + one sprinkler in every closed-off bath room / WC / shower stall of the suite
        a_,b_,c_,d_=UNITS[k]; cl=sbox(a_+0.5,b_+0.5,c_-0.5,d_-0.5).difference(BARC).intersection(p)
        subs=[q for q in getattr(cl,'geoms',[cl]) if q.geom_type=='Polygon' and q.area>=4] or [p]
        for q in subs:
            c1=q.centroid; pr=(c1.x,c1.y)
            fan(*best_spot(q,pr,avoid=0.9,inset=0.55))
            if q.area>=9: sprinkler(*best_spot(q,pr,avoid=1.1,inset=0.45))
        continue
    Lx,Ly=x1-x0,y1-y0; n=max(1,math.ceil(max(Lx,Ly)/12.0))
    for j in range(n):
        t=(j+0.5)/n
        pref=(x0+Lx*t,cy) if Lx>=Ly else (cx,y0+Ly*t)
        sprinkler(*best_spot(p,pref,avoid=1.8))
    if not k.startswith('SR') and p.area>40: smoke(*best_spot(p,(cx,cy),avoid=2.0))

# ---------------------------------------------------------------- stair cores: concrete soffit at the core roof
for m in C['mass']:
    bb=m['b']
    if 'STAIR' not in m['layer']: continue
    x0,y0,x1,y1=bb[0]+0.5,bb[1]+0.5,bb[3]-0.5,bb[4]-0.5
    R(x0,y0,x1,y1,fc='#F1F2F3',ec='none',z=6.6)
    n=int((x1-x0)*(y1-y0)*6); xs=x0+_rng.random(n)*(x1-x0); ys=y0+_rng.random(n)*(y1-y0)
    ax.scatter(xs,ys,s=0.5,c='#B8BCC1',lw=0,alpha=0.8,zorder=6.61,rasterized=True)
    cx=(x0+x1)/2
    for yy in (y0+2.4,y1-3.0): light(cx,yy,0.5)
    sprinkler(cx,(y0+y1)/2+3.0); sprinkler(cx,(y0+y1)/2-3.0); smoke(cx,(y0+y1)/2)

# ---------------------------------------------------------------- open bridges: LED handrail glow along the rail line
for _p in list(ax.patches):
    if isinstance(_p,_PP) and abs(_p.get_zorder()-2.2)<0.001:
        ax.add_patch(_PP(_p.get_path(),fc='none',ec=GLOW,lw=4.0,alpha=0.95,zorder=2.15))
        _p.set_edgecolor('#B5A386')

# ---------------------------------------------------------------- Tree A/B/C canopies overhead (+56 to +73 ft), hidden where a unit roof or core is in between
try:
    _TR=pickle.load(open(HERE+'data/trees.pkl','rb'))
except Exception: _TR=[]
_cover=_uu2([sbox(a,b,c,d) for a,b,c,d in UNITS.values()]+[sbox(m['b'][0],m['b'][1],m['b'][3],m['b'][4]) for m in C['mass']])
from shapely import concave_hull as _ch
for n_,pth,V in _TR:
    if n_ not in ('Tree A','Tree B','Tree C') or not pth.endswith('canopy'): continue
    hull=_ch(_MP([tuple(v) for v in V[::3,:2]]),ratio=0.25).buffer(1.2).buffer(-1.2)
    vis=hull.difference(_cover)
    _poly(vis,fc='#C5D6C6',ec='none',alpha=0.22,zorder=2.5)
    ln=hull.boundary.difference(_cover)
    for l in getattr(ln,'geoms',[ln]):
        if l.is_empty: continue
        xs,ys=l.xy; ax.plot(xs,ys,color='#7F9482',lw=0.8,ls=(0,(6,3)),zorder=2.55)
