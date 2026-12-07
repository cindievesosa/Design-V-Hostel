import os
# exec'd as the STYLE file: runs style_v76 then dumps every furniture/fixture artist (z 5.92-6.62) grouped into pieces
exec(open(HERE+'style_v76.py').read())
import json as _json, numpy as _np
from matplotlib.patches import Arc as _ArcX, Rectangle as _RectX
from matplotlib.lines import Line2D as _L2
from matplotlib.colors import to_hex as _hex
_OUT=os.environ.get('FURN_OUT','/tmp/')
_arts=[]
for a in list(ax.patches)+list(ax.lines):
    z=a.get_zorder()
    if not (5.92<=z<=6.62) or isinstance(a,_ArcX) or not a.get_visible(): continue
    if isinstance(a,_RectX) and a.get_facecolor()[3]>0 and _hex(a.get_facecolor())=='#1f2328': continue   # cut partitions
    if isinstance(a,_RectX) and a.get_width()*a.get_height()>50: continue   # core/room interior fills, not furniture
    try:
        T=a.get_transform()-ax.transData; P=a.get_path().transformed(T) if not isinstance(a,_L2) else None
        if isinstance(a,_L2): xy=_np.asarray(a.get_xydata(),float); xy=(a.get_transform()-ax.transData).transform(xy)
        else: xy=P.vertices
    except Exception as e: continue
    if len(xy)==0 or not _np.isfinite(xy).all(): continue
    if isinstance(a,_L2):
        fc='none'; ec=_hex(a.get_color()); lw=a.get_linewidth(); ls=a.get_linestyle(); closed=False; codes=None
    else:
        fc=_hex(a.get_facecolor()) if a.get_facecolor()[3]>0 and a.get_fill() else 'none'; ec=_hex(a.get_edgecolor()) if a.get_edgecolor()[3]>0 else 'none'
        lw=a.get_linewidth(); ls=a.get_linestyle(); closed=True; codes=P.codes.tolist() if P.codes is not None else None
    _arts.append(dict(xy=xy.tolist(),codes=codes,fc=fc,ec=ec,lw=float(lw),ls=str(ls),closed=closed,z=float(z),line=isinstance(a,_L2),art=a))
# group: patches by bbox overlap (union-find), lines join the patch group containing their midpoint
def _bb(xy): xy=_np.asarray(xy); return xy[:,0].min(),xy[:,1].min(),xy[:,0].max(),xy[:,1].max()
P_=[i for i,a in enumerate(_arts) if not a['line']]
par={i:i for i in range(len(_arts))}
def f(i):
    while par[i]!=i: par[i]=par[par[i]]; i=par[i]
    return i
B={i:_bb(_arts[i]['xy']) for i in range(len(_arts))}
def _solo(i):   # planting mounds = their own piece each
    a=_arts[i]; return (not a['line']) and len(a['xy'])>=40 and abs(a['z']-6.0)<0.01
from shapely.geometry import Polygon as _PG
_PGc={}
def _pg(i):
    if i not in _PGc:
        try: _PGc[i]=_PG(_arts[i]['xy']).buffer(0)
        except Exception: _PGc[i]=None
    return _PGc[i]
def _polyov(i,j):
    if len(_arts[i]['xy'])<=6 and len(_arts[j]['xy'])<=6: return True
    a,b=_pg(i),_pg(j)
    if a is None or b is None or a.is_empty or b.is_empty: return True
    return a.intersection(b).area>0.02
order=sorted(P_,key=lambda i:B[i][0])
for k,i in enumerate(order):
    a=B[i]
    for j in order[k+1:]:
        b=B[j]
        if b[0]>a[2]+0.02: break
        if _solo(i) or _solo(j): continue
        ox=min(a[2],b[2])-max(a[0],b[0]); oy=min(a[3],b[3])-max(a[1],b[1])
        if ox>0.03 and oy>0.03 and _polyov(i,j): par[f(i)]=f(j)   # real overlap only (touching pieces stay separate)
for i,a in enumerate(_arts):
    if not a['line']: continue
    x0,y0,x1,y1=B[i]; mx,my=(x0+x1)/2,(y0+y1)/2
    best=None
    for j in P_:
        b=B[j]
        if b[0]-0.05<=mx<=b[2]+0.05 and b[1]-0.05<=my<=b[3]+0.05:
            ar=(b[2]-b[0])*(b[3]-b[1])
            if best is None or ar<best[0]: best=(ar,j)
    if best: par[i]=f(best[1])
groups={}
for i in range(len(_arts)): groups.setdefault(f(i),[]).append(i)
def _owner(x,y):
    for k,(a_,b_,c_,d_) in UNITS.items():
        if a_-0.3<=x<=c_+0.3 and b_-0.3<=y<=d_+0.3: return k
    if 'ROOMBOX' in globals():
        for k,v in ROOMBOX.items():
            if v[0]-0.3<=x<=v[2]+0.3 and v[1]-0.3<=y<=v[3]+0.3: return (v[4] if len(v)>4 else k)
    return ''
pieces=[]
for g,idx in groups.items():
    xs=[];ys=[]
    for i in idx: x0,y0,x1,y1=B[i]; xs+=[x0,x1]; ys+=[y0,y1]
    bb=(min(xs),min(ys),max(xs),max(ys)); cx,cy=(bb[0]+bb[2])/2,(bb[1]+bb[3])/2
    prims=[{k:v for k,v in _arts[i].items() if k!='art'} for i in sorted(idx,key=lambda i:_arts[i]['z'])]
    pieces.append(dict(floor=FLOOR,bbox=[round(v,3) for v in bb],cx=round(cx,3),cy=round(cy,3),owner=_owner(cx,cy),
                       unittype=cf['types'].get(_owner(cx,cy),'') if 'cf' in globals() else '',prims=prims,n=len(idx)))
_json.dump(dict(floor=FLOOR,pieces=pieces),open(_OUT+f'raw_{FLOOR}.json','w'))
print('PIECES',FLOOR,len(pieces),len(_arts))
# background without furniture for the editor + feet->px mapping
for a in _arts: a['art'].set_visible(False)
fig.canvas.draw()
_p00=ax.transData.transform((0,0)); _p11=ax.transData.transform((1,1)); H=fig.bbox.height
_json.dump(dict(sx=float(_p11[0]-_p00[0]),ox=float(_p00[0]),sy=float(-(_p11[1]-_p00[1])),oy=float(H-_p00[1]),W=float(fig.bbox.width),H=float(H)),open(_OUT+f'map_{FLOOR}.json','w'))
fig.savefig(_OUT+f'bg_{FLOOR}.png',dpi=fig.dpi,facecolor='white')
for a in _arts: a['art'].set_visible(True)
