# v83 (Cindi 7 Dec, sketch on F1 v82): ground-floor walking platform following her red lines. 5 ft CLT boardwalk in the bridge
# colours (deck #EEE8DF, boards #D8CCBB across the walking direction every 0.55 ft as in the v78 bridges, thin Sandstone edge).
# Curvy through the trees in the two wings (grid 1-2 and 7-8); rectilinear in the lobby / court zone. 4 ft where it passes a ruin opening.
# Only paints over light background pixels, so walls, piers, columns, glass, tree circles and text stay on top.
# usage: python3 f1_walkway.py Floor_1_Plan_v82.png Floor_1_Plan_v83.png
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
YM=59.3    # main east-west walk (clear of the north-court tree at 914.5,62.6)
XN=874.6   # north-south walk through the gaps in the ruin walls at E and C
# (centreline points, width, curvy?)
PATHS=[
 # rectilinear: main E-W walk between the wings, N-S walk, lobby walk office 106 -> admin 107 (+ stub to the office door)
 ([(824.0,YM),(927.0,YM)],W,False),
 ([(XN,71.2),(XN,19.2)],W,False),
 ([(848.1,44.6),(890.8,44.6)],W,False),
 ([(850.6,40.2),(850.6,44.0)],4.0,False),
 # west wing, curvy: bathrooms 104/105 -> spine -> cafe kitchen 103, joined to the main walk; branch out through the ruin opening
 ([(815.5,83.5),(810.5,83.3),(809.0,79.5),(810.8,74.6),(813.0,68.5),(816.0,63.0),(820.0,60.0),(826.0,YM)],W,True),
 ([(815.5,73.8),(811.0,73.6)],W,False),
 ([(816.0,63.0),(813.8,56.4),(811.6,49.5),(811.6,43.2),(814.0,38.0),(817.6,31.0),(818.0,24.5),(817.0,17.0),(816.4,11.0),(816.2,6.8)],W,True),
 ([(817.0,15.0),(820.5,10.6),(825.0,9.1),(830.5,9.1)],4.0,True),
 # east wing, curvy: main walk -> library 110 door; spine south past Tree C -> trash room 109, branch west through the ruin opening
 ([(925.0,YM),(931.0,YM),(937.5,61.0),(942.0,63.8),(945.3,68.5)],W,True),
 ([(931.0,YM),(930.2,52.0),(930.8,46.5),(934.0,41.0),(937.6,34.0),(939.6,26.5),(939.4,21.0),(935.8,16.5),(933.0,11.0),(932.4,5.0),(933.5,1.2),(936.5,0.0),(940.7,0.0)],W,True),
 ([(934.0,0.0),(920.0,0.0),(913.9,0.0)],4.0,False),
]
lines=[];polys=[]
for pts,w,curvy in PATHS:
    c=chaikin(pts) if curvy and len(pts)>2 else np.asarray(pts,float)
    ln=LineString(c); lines.append((ln,w))
    polys.append(ln.buffer(w/2,cap_style=2,join_style=1 if curvy else 2))
deck=unary_union(polys)
fig=plt.figure(figsize=(34,22),dpi=200)
_pw=(X1-X0)/8/34; _ph=(Y1-Y0)/8/22; ax=fig.add_axes([(1-_pw)/2,0.155,_pw,_ph])
ax.set_xlim(X0,X1); ax.set_ylim(Y0,Y1); ax.set_aspect('equal'); ax.axis('off')
for g in getattr(deck,'geoms',[deck]):
    ax.fill(*g.exterior.xy,fc=DECK,ec='none',zorder=1)
    for h in g.interiors: ax.fill(*h.xy,fc='white',ec='none',zorder=1.01)
# boards: short lines across each walk, every 0.55 ft along its centreline, clipped to the deck
for ln,w in lines:
    for s in np.arange(SP/2,ln.length,SP):
        p=ln.interpolate(s); q=ln.interpolate(min(s+0.05,ln.length)); r_=ln.interpolate(max(s-0.05,0))
        d=np.array([q.x-r_.x,q.y-r_.y]); d/=np.linalg.norm(d)+1e-9; n=np.array([-d[1],d[0]])*(w/2+0.5)
        seg=LineString([(p.x-n[0],p.y-n[1]),(p.x+n[0],p.y+n[1])]).intersection(deck)
        for k in getattr(seg,'geoms',[seg]):
            if k.geom_type=='LineString' and k.length>0.05: ax.plot(*k.xy,color=BOARD,lw=0.28*0.81,zorder=1.1,solid_capstyle='butt')
for g in getattr(deck,'geoms',[deck]):
    ax.plot(*g.exterior.xy,color=EDGE,lw=0.6,zorder=1.2)
fig.canvas.draw(); lay=np.asarray(fig.canvas.buffer_rgba())[:,:,:3].copy(); plt.close(fig)
base=np.array(Image.open(sys.argv[1]).convert('RGB'))
m=(lay.mean(axis=2)<254)&(base.mean(axis=2)>182)
out=base.copy(); out[m]=lay[m]
Image.fromarray(out).save(sys.argv[2]); print('ok', round(deck.area), 'sq ft')
