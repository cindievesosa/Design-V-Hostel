# v85: smoother, more even curves (Cindi: 'make the curves more attractive than my sketch'): cubic B-splines, branches leave tangentially.
# v84: Cindi's updated sketch (lobby floor + east elevator landing as platform, loops through the trees in both wings).
# v83 (Cindi 7 Dec, sketch on F1 v82): ground-floor walking platform following her red lines. 5 ft CLT boardwalk in the bridge
# colours (deck #EEE8DF, boards #D8CCBB across the walking direction every 0.55 ft as in the v78 bridges, thin Sandstone edge).
# Curvy through the trees in the two wings (grid 1-2 and 7-8); rectilinear in the lobby / court zone. 4 ft where it passes a ruin opening.
# Only paints over light background pixels, so walls, piers, columns, glass, tree circles and text stay on top.
# usage: python3 f1_walkway.py Floor_1_Plan_v82.png Floor_1_Plan_v88.png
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
# v87 (Cindi's third sketch, 7 Dec): all straight walks + a platform under each room she boxed. 5 ft walks.
YM=59.0    # her line sits at ~60; 59 keeps the walk clear of the north-court tree at (914.5,62.6)
PATHS=[
 ([(805.7,YM),(949.2,YM)],W,False),                      # main east-west walk
 ([(808.2,YM-2.5),(808.2,80.0)],W,False),                # west: up to the bathroom platform
 ([(812.2,YM),(812.2,36.0)],W,False),                    # west: down, then east to the west elevators
 ([(809.7,36.0),(826.0,36.0)],W,False),
 ([(816.2,36.0),(816.2,6.0)],W,False),                   # down to the cafe kitchen platform
 ([(874.8,68.1),(874.8,52.0)],W,False),                  # north ruin opening -> lobby
 ([(928.1,YM),(928.1,43.0)],W,False),                    # east: down to the east elevator landing
 ([(946.7,70.0),(946.7,19.2)],W,False),                  # library -> long east walk south
 ([(949.2,19.2),(930.6,19.2)],W,False),
 ([(933.1,21.7),(933.1,8.0)],W,False),
 ([(934.6,33.0),(934.6,19.2)],W,False),   # v91: her line on v89, east elevator platform down to the east walk                   # down to the trash room platform
]
from shapely.geometry import box as _b
AREAS=[_b(808.2,72.0,825.6,88.0),      # bathrooms 104/105 (+ the walk on their west side)
       _b(823.6,31.0,835.6,44.9),      # west elevators
       _b(795.6,-10.5,825.3,7.2),      # cafe kitchen 103
       _b(843.6,31.2,905.9,53.5),      # lobby 101 with 106 + 107
       _b(915.6,30.6,930.6,44.9),_b(925.6,30.6,937.1,35.6),      # east elevators + landing
       _b(925.3,68.7,955.6,88.4),      # library 110
       _b(924.5,-11.1,954.8,9.8),      # trash room 109 + the court beside it
       # v88 (her boxes on v87): close the gaps between the main walk and the lobby / cores / elevators
       _b(835.6,52.4,915.0,57.0),      # band along the north side of the lobby and both stair cores
       _b(823.6,44.8,835.7,57.0),      # above the west elevators
       _b(914.9,44.8,927.6,57.0),
       _b(795.5,72.0,815.5,87.6)]      # v91: NW corner west of the bathrooms (her box on v89)      # above the east elevators
# never deck inside shafts, stair cores or the bathroom stalls
EXCL=unary_union([_b(828.9,30.5,835.6,44.6),_b(915.5,30.5,925.6,44.6),_b(835.4,30.5,845.0,52.6),_b(906.0,30.5,915.6,52.6),_b(815.4,71.5,825.6,87.6),
  # v89: no platform inside the rooms she crossed out
  _b(795.5,-11.45,825.5,7.05),_b(845.6,30.0,855.2,39.5),_b(890.5,30.55,905.5,50.55),_b(940.5,-11.45,955.5,9.55),_b(925.0,68.55,956.0,88.6)])
AREAS=[g for g in (g.difference(EXCL) for g in AREAS) if not g.is_empty]
lines=[];polys=[]
for pts,w,curvy in PATHS:
    if curvy and len(pts)>2:
        ln,poly,_=organic(smooth(pts),w); lines.append((ln,w+1.2)); polys.append(poly); continue
    ln=LineString(np.asarray(pts,float)); lines.append((ln,w))
    polys.append(ln.buffer(w/2,cap_style=2,join_style=2))
deck=unary_union(polys+AREAS).difference(EXCL)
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
