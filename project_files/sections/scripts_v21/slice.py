# slice the model at a plane; out: pickle of {kind: [shapely polygons in (u,z)]}. usage slice.py y|x cut out.pkl
import os
import colorsys
XBEAM=lambda d: 'Timber Roof' in d['layer'] and (d['V'][:,2].max()-d['V'][:,2].min())>0.9   # Cindi: only the original structure's beams (no lobby roof joists)
NOFURN=lambda L: os.environ.get('NOFURN') and (L[:2] in ('10','11') or 'furniture' in L.lower() or 'reception' in L.lower())   # set NOFURN=1 to hide furniture (Cindi showed it again 2026-12-07)
import sys,pickle,numpy as np,shapely,collections
from shapely.geometry import LineString,Polygon,MultiPolygon
from shapely.ops import polygonize,unary_union
AX,CUT,OUT=sys.argv[1],float(sys.argv[2]),sys.argv[3]; ai=1 if AX=='y' else 0
_s=open('scene.py').read(); exec(_s[_s.index('SKIN='):_s.index('G=collections')])
AX,CUT,OUT=sys.argv[1],float(sys.argv[2]),sys.argv[3]; ai=1 if AX=='y' else 0; ui=0 if AX=='y' else 1
D=[d for d in pickle.load(open('v9.pkl','rb')) if 'Fire stairs' not in d['layer'] and not NOFURN(d['layer']) and not XBEAM(d)]+pickle.load(open('extra.pkl','rb'))
for d in D:   # Cindi: bridges sit ON TOP of the beams -> lift the 8 in decks so their underside = beam top (floor level)
    if d['layer'][:2] in ('07','08','12'): d['V']=d['V'].copy(); d['V'][:,2]+=0.667   # v21 (Cindi): units + their PV move up with the bridges so unit floors align with the platform
def sl(V,F):
    P=V[F]; s=P[:,:,ai]-CUT
    segs=[]
    m=(s.min(1)<0)&(s.max(1)>0)
    for tri,ss in zip(P[m],s[m]):
        pts=[]
        for i in range(3):
            a,b=tri[i],tri[(i+1)%3]; sa,sb=ss[i],ss[(i+1)%3]
            if (sa<0)!=(sb<0) and sa!=sb:
                t=sa/(sa-sb); q=a+(b-a)*t; pts.append((round(float(q[ui]),4),round(float(q[2]),4)))
        if len(pts)==2 and pts[0]!=pts[1]: segs.append(LineString(pts))
    if not segs: return None
    polys=list(polygonize(unary_union(segs)))
    if not polys: return None
    g=Polygon()
    for p in polys: g=g.symmetric_difference(p)
    return g
R=collections.defaultdict(list)
for d in D:
    if d['layer'].startswith('09'): continue
    lo=d['V'][:,ai].min(); hi=d['V'][:,ai].max()
    if not (lo<CUT<hi): continue
    g=sl(d['V'],d['F'])
    if g is None or g.is_empty: continue
    col,op,kind=remap(d['layer'],d['color']); L=d['layer'].lower()
    if kind=='ruin': k='brick'
    elif kind=='glass': k='glass'
    elif kind=='pv': k='pv'
    elif 'furniture' in L or L.startswith('10') or L.startswith('11') or 'reception' in L or 'flights' in L and False: k='furn'
    else: k='cut'
    R[k].append((g,col,d['layer']))
pickle.dump(dict(R),open(OUT,'wb')); print({k:len(v) for k,v in R.items()})
