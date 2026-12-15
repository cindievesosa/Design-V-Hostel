# v84: Cindi's updated sketch (lobby floor + east elevator landing as platform, loops through the trees in both wings).
# v83 (Cindi 7 Dec, sketch on F1 v82): ground-floor walking platform following her red lines. 5 ft CLT boardwalk in the bridge
# colours (deck #EEE8DF, boards #D8CCBB across the walking direction every 0.55 ft as in the v78 bridges, thin Sandstone edge).
# Curvy through the trees in the two wings (grid 1-2 and 7-8); rectilinear in the lobby / court zone. 4 ft where it passes a ruin opening.
# Only paints over light background pixels, so walls, piers, columns, glass, tree circles and text stay on top.
# usage: python3 f1_walkway.py Floor_1_Plan_v82.png Floor_1_Plan_v84.png
import sys, numpy as np
from PIL import Image
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union
X0,X1,Y0,Y1=783,966,-25,100
DECK='#EEE8DF'; BOARD='#D8CCBB'; EDGE='#C9B79F'; W=5.0; SP=0.55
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
 # west wing, curvy loop through the trees: right branch to cafe kitchen 103, left branch out through the ruin opening at y 7-11
 ([(809.0,50.5),(810.7,44.3),(814.1,38.6),(817.0,32.9),(817.0,22.6),(816.4,13.5),(816.4,6.8)],W,True),
 ([(809.0,50.5),(806.1,48.3),(802.4,42.6),(801.9,35.7),(804.4,28.9),(807.8,23.2),(810.0,18.1),(814.1,15.6),(817.5,13.2),(820.5,11.6),(825.5,10.0),(831.0,9.1)],W,True),
 # east wing, curvy loop: two branches off the main walk meet south of the cores, then down past Tree C to the y=0 walk
 ([(931.4,YM),(929.4,53.1),(929.2,44.0),(931.7,37.1),(937.9,29.8),(943.1,22.4),(944.2,17.9),(944.0,13.3),(939.7,9.9),(935.1,7.6),(932.8,3.0),(931.0,0.0)],W,True),
 ([(940.2,YM),(941.3,54.5),(945.6,47.0),(946.2,38.4),(943.1,33.8),(937.9,29.8)],W,True),
 ([(931.0,0.0),(940.7,0.0)],W,False),
 ([(931.0,0.0),(913.3,0.0)],4.0,False),
]
# whole lobby floor (between the cores, inside the C and D glazing, rooms 106/107 excluded) + landing in front of the east elevators
from shapely.geometry import box as _b
AREAS=[_b(844.9,31.05,906.1,52.55).difference(_b(845.0,29.0,855.6,39.9)).difference(_b(890.3,30.0,906.2,50.9)),
       _b(925.5,30.55,931.6,44.4)]
lines=[];polys=[]
for pts,w,curvy in PATHS:
    c=chaikin(pts) if curvy and len(pts)>2 else np.asarray(pts,float)
    ln=LineString(c); lines.append((ln,w))
    polys.append(ln.buffer(w/2,cap_style=2,join_style=1 if curvy else 2))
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
