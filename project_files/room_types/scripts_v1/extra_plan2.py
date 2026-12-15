import os as _os0
_LWF=float(_os0.environ.get('LWF','1'))
for _a in ax.lines: _a.set_linewidth(_a.get_linewidth()*_LWF)
for _a in ax.patches: _a.set_linewidth(_a.get_linewidth()*_LWF)
for _a in ax.collections:
    try: _a.set_linewidths(np.asarray(_a.get_linewidths())*_LWF)
    except Exception: pass
# 60" (5 ft) diameter wheelchair turning circles on the floor: bath + bedroom (ADA-1)
from matplotlib.patches import Circle as _TC
for _cx,_cy in __import__('json').loads(_os0.environ.get('CIRCLES','[]')):
    ax.add_patch(_TC((_cx,_cy),2.5,fc='#C2D1DC',ec='none',alpha=0.35,zorder=6.63))
    ax.add_patch(_TC((_cx,_cy),2.5,fc='none',ec='#4E5661',lw=0.9,ls=(0,(5,3)),zorder=6.9))
    for _d in (): ax.plot([_cx-_d[0],_cx+_d[0]],[_cy-_d[1],_cy+_d[1]],color='#4E5661',lw=0.6,zorder=6.9)
# dump the patched ADA-1 geometry for the axon
import json as _js, pickle as _pk2, os as _os
if _os.environ.get('DUMP'):
    _bb=__import__('json').loads(_os.environ['DUMPBOX'])
    def _inn(b): x0,y0,x1,y1=W(b); return _bb[0]<=(x0+x1)/2<=_bb[2] and _bb[1]<=(y0+y1)/2<=_bb[3]
    _items=[dict(m=i['m'],b=[i['b'][0]+G[0],i['b'][1]+G[1],i['b'][2]-ZF,i['b'][3]+G[0],i['b'][4]+G[1],i['b'][5]-ZF],top=i.get('top',0),kind=k) for k,L_ in (('i',IT),('w',WL)) for i in L_ if _inn(i['b'])]
    _dk=deck.intersection(sbox(X0,Y0,X1,Y1))
    _dkp=[list(p.exterior.coords) for p in getattr(_dk,'geoms',[_dk]) if p.geom_type=='Polygon']
    _beams=[list(b[:6]) for b in _pk2.load(open(HERE+'data/struct9.pkl','rb')) if b[6].startswith('02 STRUCTURE (') and b[5]<=LV+0.1 and b[5]>=LV-3 and b[0]<X1 and b[1]<Y1 and b[3]>X0 and b[4]>Y0]
    _cols=[c for c in C['cols'] if c[0]<X1 and c[1]<Y1 and c[3]>X0 and c[4]>Y0 and c[2]<LV+12 and c[5]>LV-12]
    _js.dump(dict(items=_items,deck=_dkp,beams=_beams,cols=_cols,LV=LV,curtains=[c for c in S['curtains'] if _bb[0]<c['p'][0]+G[0]<_bb[2] and _bb[1]<c['p'][1]+G[1]<_bb[3]]),open(_os.environ['DUMPOUT'],'w'))
    print('dumped',len(_items),len(_beams),len(_cols))
