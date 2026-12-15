# compose perspective section: render + cut poche. usage compose.py cam.json render.png cut.pkl axis title out.png
import sys,json,pickle,numpy as np,matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import PathPatch, Polygon as MP, Circle
from matplotlib.path import Path
from shapely.geometry import Polygon,MultiPolygon,box,LineString
from shapely.ops import unary_union
from PIL import Image
for f in ('/root/.fonts/montserrat-latin-500-normal.ttf','/root/.fonts/montserrat-latin-700-normal.ttf'): fm.fontManager.addfont(f)
cam=json.load(open(sys.argv[1])); IM=Image.open(sys.argv[2]); CUTS=pickle.load(open(sys.argv[3],'rb')); AX=sys.argv[4]; TITLE=sys.argv[5]; OUT=sys.argv[6]
W,H=IM.size; DPI=W/34
# v24 (Cindi markup on v22): F4 west bridge is cut lengthwise along the cut line between unit 4B-1 and the west core -> no cut shown there
from shapely.geometry import box as _rb
REMOVE=[(_rb(-71.0,35.9,-58.5,36.75),'07'),(_rb(-82.1,22.9,-80.9,24.1),'02')]   # v32: floating cut beam at grid 1 / F3 removed (Cindi pin)   # v29: only between her two marks; cut kept from there to the core
for _k in list(CUTS):
    _o=[]
    for g,c,l in CUTS[_k]:
        for _r,_lp in REMOVE:
            if l.startswith(_lp): g=g.buffer(0).difference(_r)
        if not g.is_empty: _o.append((g,c,l))
    CUTS[_k]=_o
# v35 (Cindi: "the cut shouldnt rise above like this"): stair-core cut stops flush with the core seen behind it (no roof slab poking above)
for _k in list(CUTS):
    _o=[]
    for g,c,l in CUTS[_k]:
        if l.startswith('03') and 'shaft' in l: g=g.buffer(0).intersection(_rb(-500,-50,500,59.26))
        if not g.is_empty: _o.append((g,c,l))
    CUTS[_k]=_o
# v28 (Cindi: "move these thicknesses up"): slabs that sat just below grade (stair-core base slabs, F1 room floors) move up to sit on the ground line
from shapely import affinity as _af
for _k in list(CUTS):
    CUTS[_k]=[((_af.translate(g,0,-g.bounds[1]) if -0.6<g.bounds[1]<-0.05 else g),c,l) for g,c,l in CUTS[_k]]
ui=0 if AX=='y' else 1; ai=1-ui
Dd=abs(cam['p'][ai]-cam['c']); f=(H/2)/np.tan(np.radians(cam['fov']/2)); k=f/Dd
sgn=1
if AX=='y': sgn=1 if cam['p'][1]>cam['c'] else -1   # looking -y: +x is screen right
else: sgn=-1 if cam['p'][0]<cam['c'] else 1        # looking +x: +y is screen left
cu=cam['p'][ui]; cz=cam['p'][2]; sy=cam.get('sy',0)
def P(u,z): return W/2+sgn*k*(np.asarray(u)-cu), H/2-sy-k*(np.asarray(z)-cz)
K='#1F2328'; LW=1.3
fig=plt.figure(figsize=(34,22),dpi=DPI); ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,W); ax.set_ylim(H,0); ax.axis('off')
ax.imshow(np.asarray(IM.convert('RGBA')),extent=[0,W,H,0],zorder=1,interpolation='lanczos')
def patch(g,**kw):
    for p in getattr(g,'geoms',[g]):
        if p.is_empty or p.geom_type!='Polygon': continue
        rings=[p.exterior,*p.interiors]; vs=[];cs=[]
        for r in rings:
            x,y=P(*np.array(r.coords).T); pts=np.c_[x,y]; vs+=list(pts); cs+=[Path.MOVETO]+[Path.LINETO]*(len(pts)-2)+[Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(vs,cs),**kw))
# ground: earth poche below z=0 across the frame
U0,U1=-125,125
gr=box(U0,-7,U1,0)
brick=unary_union([g for g,c,l in CUTS.get('brick',[])]).buffer(0)
def hollow(g,l):
    g=g.buffer(0); b=g.bounds; w=b[2]-b[0]; h=b[3]-b[1]
    if min(w,h)>2.0 and g.area>0.7*w*h:
        t=0.17 if 'polycarbonate' in l else 0.4
        return g.difference(g.buffer(-t))
    return g
# v4 (Cindi: "dont show the bridges cut like this, extend the poche"): each cut bridge-deck strip runs on
# to the nearest cut element at its level (beam, column, core, unit, masonry) within 16 ft, so decks read as continuous floors
from shapely.geometry import box as _bx
_others=[g.buffer(0) for g,c,l in CUTS.get('cut',[]) if not l.startswith('07')]+[g.buffer(0) for g,c,l in CUTS.get('brick',[])]
_dk=[]
for g,c,l in CUTS.get('cut',[]):
    if not l.startswith('07'): continue
    for p in getattr(g.buffer(0),'geoms',[g.buffer(0)]):
        a0,z0,a1,z1=p.bounds; ext=[p]
        band=_bx(-500,z0+0.05,500,z1-0.05)
        hits=[o.intersection(band) for o in _others]; hits=[h for h in hits if not h.is_empty]
        R=[h.bounds[0] for h in hits if h.bounds[0]>=a1-0.05 and h.bounds[0]-a1<1.5]
        Lf=[h.bounds[2] for h in hits if h.bounds[2]<=a0+0.05 and a0-h.bounds[2]<1.5]
        if R: ext.append(_bx(a1-0.01,z0,min(R)+0.01,z1))
        if Lf: ext.append(_bx(max(Lf)-0.01,z0,a0+0.01,z1))
        _dk.append(unary_union(ext))
cut=unary_union([hollow(g,l) for g,c,l in CUTS.get('cut',[]) if not l[:2] in ('07','02')])
deckc=unary_union(_dk).difference(cut)
structc=unary_union([g.buffer(0) for g,c,l in CUTS.get('cut',[]) if l.startswith('02')]).difference(cut).buffer(0.02).buffer(-0.02)
# v23 (Cindi: "multilayer ground as an architecture detail section, soft ground to tougher ground"): 4 strata
# topsoil (dense dark stipple) -> subsoil (sparse dots) -> gravel (small outlined pebbles) -> bedrock (large packed stones)
from shapely.ops import voronoi_diagram
from shapely.geometry import MultiPoint
from matplotlib.patches import Ellipse
SG='#8B9097'
ZPAGE=cz-(H-H/2+sy)/k   # z at the bottom edge of the sheet
L1,L2,L3,L4=-3.0,-9.0,-15.0,ZPAGE-3.0   # v27 (Cindi): stones run off the bottom of the page   # v25 (Cindi): layers spaced out top to bottom
bands=[(0,L1,'white'),(L1,L2,'white'),(L2,L3,'white'),(L3,L4,'white')]   # v25 (Cindi): white fill
for z0,z1,fc in bands: patch(box(U0,z1,U1,z0).difference(brick),fc=fc,ec='none',zorder=2)
# v30 (Cindi: "make the fade and ombre more obvious")
_x0,_y0=P(U0,0); _x1,_y1=P(U1,L4)
# v30b (Cindi: "fade out the page, the farther down the lighter"): white veil over the ground marks, clear at the top -> almost white at the page bottom
_n=256; _t=np.linspace(0,1,_n)**1.15
_g=np.ones((_n,2,4)); _g[:,:,3]=(0.02+0.9*_t)[:,None]
_im=ax.imshow(_g,extent=[min(_x0,_x1),max(_x0,_x1),max(_y0,_y1),min(_y0,_y1)],zorder=2.5,interpolation='bicubic',aspect='auto')
_gp=box(U0,L4,U1,0).difference(brick)
_vs=[];_cs=[]
for _p in getattr(_gp,'geoms',[_gp]):
    for _r in [_p.exterior,*_p.interiors]:
        _xx,_yy=P(*np.array(_r.coords).T); _pts=np.c_[_xx,_yy]; _vs+=list(_pts); _cs+=[Path.MOVETO]+[Path.LINETO]*(len(_pts)-2)+[Path.CLOSEPOLY]
_cp=PathPatch(Path(_vs,_cs),fc='none',ec='none'); ax.add_patch(_cp); _im.set_clip_path(_cp)
rng=np.random.default_rng(3)
def dots(n,z0,z1,s,c,pw=1.0):
    us=rng.uniform(U0,U1,n); zs=z0-(z0-z1)*rng.random(n)**pw
    keep=np.array([not brick.contains(Point(u,z)) for u,z in zip(us,zs)]) if not brick.is_empty else np.ones(n,bool)
    x,y=P(us[keep],zs[keep]); ax.scatter(x,y,s=s,c=c,lw=0,zorder=2.1)
from shapely.geometry import Point
# v26 (Cindi: "blend the layers together like a gradient, no lines sectioning each layer"): every layer's marks
# thin out gradually into the next one; no boundary lines, stones are never clipped flat
dots(56000,0,L3-7,1.1,'#5F666E',4.6); dots(9000,0,L1*0.35,1.6,'#40464F',1.4)     # soil: dense at the top, fading down
dots(6000,L1*0.5,L3-7,0.9,'#8B9097',1.3); dots(900,L1,L3-7,2.0,'#A9AEB5',1.3)           # grains through the middle
for i in range(3200):                                                               # pebbles: peak in the gravel zone, growing with depth
    z=rng.normal((L2+L3)/2-1.0,3.6)
    if not (L1-0.5>z>L3-8.0): continue
    u=rng.uniform(U0,U1)
    if brick.contains(Point(u,z)): continue
    t=np.clip((L1-z)/(L1-(L3-8.0)),0,1); w=rng.uniform(0.15,0.4)+0.6*t*rng.random(); h=w*rng.uniform(0.45,0.8); (x,y)=P(u,z)
    ax.add_patch(Ellipse((x,y),w*k,h*k,angle=rng.uniform(-25,25),fc='white',ec=SG,lw=0.4,zorder=2.2))
pts=MultiPoint(list(zip(rng.uniform(U0-3,U1+3,int(900*(L2-L4+4)/17)),rng.uniform(L4-4,L2,int(900*(L2-L4+4)/17)))))        # stones: appear gradually below the gravel
for cell in voronoi_diagram(pts,envelope=box(U0-6,L4-8,U1+6,L2+6)).geoms:
    c=cell.centroid
    if c.y>L3+rng.normal(-1.5,3.2) or c.y<L4 or not (U0-3<c.x<U1+3): continue
    _d=np.clip((L3+2-c.y)/9.0,0,1)                       # 0 at the top of the stone zone -> 1 deep down
    if rng.random()>0.25+0.75*_d: continue                # sparse, scattered stones first, packing tighter with depth
    sh=0.42+0.55*(1-_d)*rng.random()                      # smaller, looser stones near the top                               # smaller, looser stones near the top of the zone
    st=cell.buffer(-sh,join_style=1).buffer(0.28,join_style=1).difference(brick)
    if st.is_empty or st.area<0.15: continue
    patch(st,fc='white',ec=SG,lw=0.5,zorder=2.2)
x,y=P([U0,U1],[0,0]); ax.plot(x,y,color=K,lw=4.4,zorder=6,solid_capstyle='butt')
# grid lines (faint, like the plans) + bubbles at the top
GX=[795.5,825.5,845.5,865.5,885.5,905.5,925.5,955.5]; GY=[-11.45,9.55,30.55,49.55,68.55,87.55]
gl=[(g-877,str(i+1)) for i,g in enumerate(GX)] if AX=='y' else [(g,'ABCDEF'[i]) for i,g in enumerate(GY)]
for u,lab in gl:
    x,y=P([u,u],[-2,70]); ax.plot(x,y,color='#B8BCC1',lw=0.36,dashes=(14,3,2,3),zorder=1.5)
    bx,by=P(u,74); ax.add_patch(Circle((bx,by),1.6*k,fc='white',ec='#B8BCC1',lw=0.36,zorder=7))
    ax.text(bx,by,lab,ha='center',va='center',fontsize=13,family='Montserrat Medium',color='#8B9097',zorder=7.1)
# cut poche
for g,c,l in CUTS.get('furn',[]): patch(g.buffer(0),fc='white',ec='#A9AEB5',lw=0.4,zorder=4)
for g,c,l in CUTS.get('glass',[]):   # v18: like the plans' IGU, 3 thin panes in frost blue
    g=g.buffer(0); patch(g,fc='#EEF3F7',ec='none',zorder=4.5)
    for p in getattr(g,'geoms',[g]):
        if p.is_empty: continue
        a0,z0,a1,z1=p.bounds; vert=(z1-z0)>(a1-a0)
        for t in (0.2,0.5,0.8):
            ln=(LineString([(a0+t*(a1-a0),z0-1),(a0+t*(a1-a0),z1+1)]) if vert else LineString([(a0-1,z0+t*(z1-z0)),(a1+1,z0+t*(z1-z0))])).intersection(p)
            for q in getattr(ln,'geoms',[ln]):
                if q.geom_type=='LineString' and not q.is_empty: x,y=P(*np.array(q.coords).T); ax.plot(x,y,color='#8E9DA7',lw=0.35,zorder=4.6)
        patch(p,fc='none',ec=K,lw=0.5,zorder=4.7)
for g,c,l in CUTS.get('pv',[]): patch(g.buffer(0),fc='white',ec=K,lw=0.5,zorder=4.5)
patch(cut,fc='white',ec='none',zorder=5); patch(cut,fc='none',ec=K,lw=LW,zorder=5.6,joinstyle='miter')
# bridges (on top of the beams): light bridge wood #EEE8DF with 3 thin CLT lamella lines; beams/columns: plan beam colour + grain
patch(deckc,fc='#EEE8DF',ec='none',zorder=5.1)
for p in getattr(deckc,'geoms',[deckc]):
    if p.is_empty: continue
    a0,z0,a1,z1=p.bounds
    for t in (1/3,2/3):
        ln=LineString([(a0-1,z0+t*(z1-z0)),(a1+1,z0+t*(z1-z0))]).intersection(p)
        for q in getattr(ln,'geoms',[ln]):
            if q.geom_type=='LineString' and not q.is_empty: x,y=P(*np.array(q.coords).T); ax.plot(x,y,color='#C9B79F',lw=0.35,zorder=5.2)
patch(deckc,fc='none',ec=K,lw=LW,zorder=5.6,joinstyle='miter')
_isc=lambda p:(p.bounds[3]-p.bounds[1])>2.5*(p.bounds[2]-p.bounds[0])   # tall = column
for p in getattr(structc,'geoms',[structc]):
    if not p.is_empty: patch(p,fc='#C9B79F' if _isc(p) else '#DDD1BF',ec='none',zorder=5.1)
_r=np.random.default_rng(11)
for p in getattr(structc,'geoms',[structc]):
    if p.is_empty: continue
    a0,z0,a1,z1=p.bounds; n=int((a1-a0)*(z1-z0)*40)+3
    us=_r.uniform(a0,a1,n); zs=_r.uniform(z0,z1,n); x,y=P(us,zs)
    ax.scatter(x,y,s=1.2,c=np.where(_r.random(n)<0.6,'#9E8865' if _isc(p) else '#B5A386','#EFE8DC' if _isc(p) else '#F3EEE6'),lw=0,alpha=0.7,zorder=5.15)
patch(structc,fc='none',ec='#33383F',lw=0.9,ls=(0,(6,2)),zorder=5.6,joinstyle='miter')
# brick hatch (45 deg lines 0.75 ft apart) clipped to the masonry
patch(brick,fc='white',ec='none',zorder=5)
if not brick.is_empty:
    b0,z0,b1,z1=brick.bounds; lines=[]
    for c0 in np.arange(b0-(z1-z0)-1,b1+1,0.75):
        lines.append(LineString([(c0,z0-1),(c0+(z1-z0)+2,z1+1)]))
    hat=unary_union(lines).intersection(brick)
    for ln in getattr(hat,'geoms',[hat]):
        if ln.geom_type=='LineString' and not ln.is_empty:
            x,y=P(*np.array(ln.coords).T); ax.plot(x,y,color='#40464F',lw=0.32,zorder=5.2)
    patch(brick,fc='none',ec=K,lw=LW,zorder=5.6,joinstyle='miter')
# v22 (Cindi: "these cut pieces need to have the same cut style as the floor plans"): every cut piece (walls, decks, beams,
# columns, cores) = white fill + one 1.3 pt black outline, touching pieces merged into one silhouette, no inner lines
ALLC=unary_union([cut.buffer(0.03,join_style=2),deckc.buffer(0.03,join_style=2)]).buffer(-0.03,join_style=2)
patch(ALLC,fc='white',ec='none',zorder=5.7); patch(ALLC,fc='none',ec=K,lw=LW,zorder=5.8,joinstyle='miter')
# v34 (Cindi: "a complete border around all column cuts, not integrated with the bridges"): each cut beam/column = its own white box with a full black border, drawn over the deck
for _p in getattr(structc,'geoms',[structc]):
    if _p.is_empty: continue
    patch(_p,fc='white',ec='none',zorder=5.9); patch(_p,fc='none',ec=K,lw=LW,zorder=5.95,joinstyle='miter')
fig.text(0.045,0.925,TITLE,fontsize=48,family='Montserrat Medium',color=K,va='center')
fig.savefig(OUT,dpi=DPI,facecolor='white'); print(OUT,W,H,'px/ft at cut',round(k,2))
