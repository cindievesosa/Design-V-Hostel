# v85: smoother, more even curves (Cindi: 'make the curves more attractive than my sketch'): cubic B-splines, branches leave tangentially.
# v84: Cindi's updated sketch (lobby floor + east elevator landing as platform, loops through the trees in both wings).
# v83 (Cindi 7 Dec, sketch on F1 v82): ground-floor walking platform following her red lines. 5 ft CLT boardwalk in the bridge
# colours (deck #EEE8DF, boards #D8CCBB across the walking direction every 0.55 ft as in the v78 bridges, thin Sandstone edge).
# Curvy through the trees in the two wings (grid 1-2 and 7-8); rectilinear in the lobby / court zone. 4 ft where it passes a ruin opening.
# Only paints over light background pixels, so walls, piers, columns, glass, tree circles and text stay on top.
# usage: python3 f1_walkway.py Floor_1_Plan_v82.png Floor_1_Plan_v86.png
import sys, numpy as np
from PIL import Image
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union
X0,X1,Y0,Y1=783,966,-25,100
DECK='#EEE8DF'; BOARD='#D8CCBB'; EDGE='#C9B79F'; W=5.0; SP=0.55
def smooth(p,n=400):
    from scipy.interpolate import splprep, splev
    p=np.asarray(p,float); k=min(3,len(p)-1)
    tck,_=splprep([p[:,0],p[:,1]],k=k,s=0.6)
    u=np.linspace(0,1,n); x,y=splev(u,tck); return np.c_[x,y]
def chaikin(p,n=4):
    p=np.asarray(p,float)
    for _ in range(n):
        q=[p[0]]
        for a,b in zip(p[:-1],p[1:]): q+= [0.75*a+0.25*b, 0.25*a+0.75*b]
        q.append(p[-1]); p=np.array(q)
    return p
YM=58.5    # main east-west walk (clear of the north-court tree at 914.5,62.6)
XN=874.5   # north-south walk from the north ruin opening to the grid C ruin wall
# v84 (Cindi's updated sketch): (centreline points, width, curvy?)
PATHS=[
 # rectilinear: main E-W walk wing to wing, library leg, N-S walk, west spine, bathroom stubs
 ([(806.5,YM),(947.3,YM)],W,False),
 ([(944.8,YM-2.5),(944.8,68.55)],W,False),
 ([(XN,68.0),(XN,26.9)],W,False),
 ([(809.0,85.1),(809.0,48.0)],W,False),
 ([(806.5,82.6),(815.5,82.6)],W,False),
 ([(809.0,74.3),(815.5,74.3)],W,False),
 # west wing: a leaf-shaped loop around the two trees at (807.3,39.7) and (811.7,27.6); both branches leave the spine straight down
 # and swing out in long even arcs. Right branch -> cafe kitchen 103, left branch sweeps across it and out through the ruin opening
 ([(809.0,50.0),(809.6,46.0),(812.4,40.0),(816.4,33.0),(818.0,25.0),(817.2,17.0),(816.4,11.0),(816.4,6.8)],W,True),
 ([(809.0,50.0),(807.0,46.0),(802.4,40.0),(800.8,33.0),(803.6,25.5),(809.2,19.0),(816.0,14.4),(823.0,11.0),(831.0,9.1)],W,True),
 # east wing: the inner branch peels off the main walk in a wide turn, curves round the core landing and sweeps past Tree C
 # down to the y=0 walk; the outer branch leaves by the library leg, bows out round the tree at (940.6,44) and rejoins tangentially
 ([(925.0,YM),(928.6,57.4),(930.0,53.0),(930.0,46.0),(932.6,38.0),(937.6,31.0),(942.4,23.5),(943.2,15.5),(939.6,9.0),(934.0,4.2),(931.0,0.6)],W,True),
 ([(944.8,58.5),(945.4,54.0),(946.6,50.0),(947.4,44.0),(946.6,38.0),(943.6,33.0),(939.6,29.6),(937.6,31.0)][:-1]+[(938.4,30.2)],W,True),
 ([(931.0,0.0),(940.7,0.0)],W,False),
 ([(931.0,0.0),(913.3,0.0)],4.0,False),
]
# whole lobby floor (between the cores, inside the C and D glazing, rooms 106/107 excluded) + landing in front of the east elevators
from shapely.geometry import box as _b
AREAS=[_b(844.9,31.05,906.1,52.55).difference(_b(845.0,29.0,855.6,39.9)).difference(_b(890.3,30.0,906.2,50.9)),
       _b(925.5,30.55,931.6,44.4)]
# v86 (Cindi: "more organic, not perfect curves"): each curved walk gets a slow irregular sideways drift (two mixed sine waves
# with fixed random phases, long wavelengths, up to ~0.8 ft) and a slowly breathing width (about 4.4 to 5.6 ft), so the edges read hand-laid.
# Ends stay put (drift fades to 0 at both ends) so the walks still meet doors and the straight walks cleanly.
rng=np.random.default_rng(7)
def organic(c,w):
    ln=LineString(c); L=ln.length; n=max(int(L/0.25),20)
    ss=np.linspace(0,L,n); P=np.array([[ln.interpolate(t).x,ln.interpolate(t).y] for t in ss])
    d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; N=np.c_[-d[:,1],d[:,0]]
    f=np.sin(np.pi*ss/L)**0.6                                   # fade at the ends
    ph=rng.uniform(0,2*np.pi,4); l1,l2=rng.uniform(14,20),rng.uniform(7,10)
    off=(0.6*np.sin(2*np.pi*ss/l1+ph[0])+0.18*np.sin(2*np.pi*ss/l2+ph[1]))*f
    wid=w+(0.45*np.sin(2*np.pi*ss/rng.uniform(11,16)+ph[2])+0.12*np.sin(2*np.pi*ss/rng.uniform(6,8)+ph[3]))*f
    Q=P+N*off[:,None]
    # polygon from left/right edges with the local width
    left=Q+N*(wid/2)[:,None]; right=Q-N*(wid/2)[:,None]
    poly=Polygon(np.vstack([left,right[::-1]])).buffer(0)
    return LineString(Q),poly,wid
lines=[];polys=[]
for pts,w,curvy in PATHS:
    if curvy and len(pts)>2:
        ln,poly,_=organic(smooth(pts),w); lines.append((ln,w+1.2)); polys.append(poly); continue
    ln=LineString(np.asarray(pts,float)); lines.append((ln,w))
    polys.append(ln.buffer(w/2,cap_style=2,join_style=2))
deck=unary_union(polys+AREAS)
fig=plt.figure(figsize=(34,22),dpi=200)
_pw=(X1-X0)/8/34; _ph=(Y1-Y0)/8/22; ax=fig.add_axes([(1-_pw)/2,0.155,_pw,_ph])
ax.set_xlim(X0,X1); ax.set_ylim(Y0,Y1); ax.set_aspect('equal'); ax.axis('off')
for g in getattr(deck,'geoms',[deck]):
    ax.fill(*g.exterior.xy,fc=DECK,ec='none',zorder=1)
    for h in g.interiors: ax.fill(*h.xy,fc='white',ec='none',zorder=1.01)
# area boards: run north-south every 0.55 ft
for A in AREAS:
    x0_,y0_,x1_,y1_=A.bounds
    for x in np.arange(x0_+SP/2,x1_,SP):
        seg=LineString([(x,y0_-1),(x,y1_+1)]).intersection(A)
        for k in getattr(seg,'geoms',[seg]):
            if k.geom_type=='LineString' and k.length>0.05: ax.plot(*k.xy,color=BOARD,lw=0.28*0.81,zorder=1.1,solid_capstyle='butt')
# boards: short lines across each walk, every 0.55 ft along its centreline, clipped to the deck
for ln,w in lines:
    lnA=unary_union(AREAS)
    for s in np.arange(SP/2,ln.length,SP):
        p=ln.interpolate(s); q=ln.interpolate(min(s+0.05,ln.length)); r_=ln.interpolate(max(s-0.05,0))
        d=np.array([q.x-r_.x,q.y-r_.y]); d/=np.linalg.norm(d)+1e-9; n=np.array([-d[1],d[0]])*(w/2+0.5)
        if lnA.contains(p): continue
        seg=LineString([(p.x-n[0],p.y-n[1]),(p.x+n[0],p.y+n[1])]).intersection(deck.difference(lnA))
        for k in getattr(seg,'geoms',[seg]):
            if k.geom_type=='LineString' and k.length>0.05: ax.plot(*k.xy,color=BOARD,lw=0.28*0.81,zorder=1.1,solid_capstyle='butt')
for g in getattr(deck,'geoms',[deck]):
    ax.plot(*g.exterior.xy,color=EDGE,lw=0.6,zorder=1.2)
fig.canvas.draw(); lay=np.asarray(fig.canvas.buffer_rgba())[:,:,:3].copy(); plt.close(fig)
base=np.array(Image.open(sys.argv[1]).convert('RGB'))
m=(lay.mean(axis=2)<254)&(base.mean(axis=2)>182)
out=base.copy(); out[m]=lay[m]
Image.fromarray(out).save(sys.argv[2]); print('ok', round(deck.area), 'sq ft')
